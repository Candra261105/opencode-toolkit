"""Documents, slides, spreadsheets, and LibreOffice conversion."""

from __future__ import annotations

import csv
import html
import json
import re
import shutil
import tempfile
from pathlib import Path

from .common import CraftError, MissingDependency, require_file, run, slug

TMP_ROOT = Path("/tmp/opencode")

SLIDE_THEMES = {
    "dark": {
        "bg": "0E1626", "title": "F4E3C1", "body": "D8DEE9",
        "accent": "E8B04B", "muted": "93A4B8", "rule": "2A3A52",
    },
    "light": {
        "bg": "F7F3EA", "title": "1B2A41", "body": "2E3B4E",
        "accent": "B4562A", "muted": "5E6B7A", "rule": "D8CDB6",
    },
}


def _markdown():
    try:
        import markdown
    except ImportError as exc:
        raise MissingDependency("the 'markdown' module is not available") from exc
    return markdown


def strip_frontmatter(text: str) -> str:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            return text[end + 4:].lstrip("\n")
    return text


def _read(path: Path) -> str:
    require_file(path)
    return strip_frontmatter(path.read_text(encoding="utf-8"))


def html_shell(title: str, body: str, theme: str = "light") -> str:
    dark = theme == "dark"
    bg = "#0F1724" if dark else "#FBFAF6"
    fg = "#E7E3D8" if dark else "#1B2430"
    heading = "#F4E3C1" if dark else "#16233A"
    accent = "#E8B04B" if dark else "#B4562A"
    muted = "#9AA8B8" if dark else "#5E6B7A"
    code_bg = "#1B2536" if dark else "#F0ECE2"
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
@page {{ size: A4; margin: 18mm 17mm 20mm 17mm; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: {bg}; color: {fg};
  font-family: 'DejaVu Serif', 'Liberation Serif', Georgia, serif;
  font-size: 11.5pt; line-height: 1.62; }}
main {{ max-width: 760px; margin: 0 auto; padding: 56px 28px 72px; }}
header.doc {{ border-bottom: 2px solid {accent}; padding-bottom: 18px; margin-bottom: 34px; }}
header.doc .eyebrow {{ font-family: 'DejaVu Sans', sans-serif; font-size: 9pt;
  letter-spacing: .18em; text-transform: uppercase; color: {accent}; margin-bottom: 10px; }}
header.doc h1 {{ font-family: 'DejaVu Sans', sans-serif; color: {heading};
  font-size: 30pt; line-height: 1.12; margin: 0; letter-spacing: -0.01em; }}
header.doc .meta {{ color: {muted}; font-family: 'DejaVu Sans', sans-serif;
  font-size: 9pt; margin-top: 12px; }}
h1, h2, h3, h4 {{ font-family: 'DejaVu Sans', 'Liberation Sans', sans-serif;
  color: {heading}; line-height: 1.2; margin: 1.7em 0 .55em; }}
h2 {{ font-size: 19pt; border-bottom: 1px solid {accent}55; padding-bottom: 6px; }}
h3 {{ font-size: 14pt; }}
p {{ margin: 0 0 .85em; }}
a {{ color: {accent}; text-decoration: none; border-bottom: 1px solid {accent}66; }}
ul, ol {{ margin: .4em 0 1em 1.25em; padding: 0; }}
li {{ margin: .28em 0; }}
blockquote {{ margin: 1.4em 0; padding: .2em 1.15em; border-left: 4px solid {accent};
  color: {muted}; font-style: italic; }}
code {{ font-family: 'DejaVu Sans Mono', monospace; font-size: .88em;
  background: {code_bg}; padding: .12em .35em; border-radius: 3px; }}
pre {{ background: {code_bg}; padding: 16px 18px; border-radius: 6px; overflow-x: auto;
  border: 1px solid {accent}22; }}
pre code {{ background: none; padding: 0; font-size: .82em; line-height: 1.5; }}
table {{ border-collapse: collapse; width: 100%; margin: 1.2em 0 1.6em;
  font-family: 'DejaVu Sans', sans-serif; font-size: 9.5pt; }}
th {{ background: {heading}; color: {bg}; text-align: left; padding: 8px 10px;
  font-weight: 600; }}
td {{ border-bottom: 1px solid {accent}33; padding: 7px 10px; }}
tr:nth-child(even) td {{ background: {accent}0d; }}
hr {{ border: 0; border-top: 1px solid {accent}66; margin: 2.2em 0; }}
img {{ max-width: 100%; height: auto; }}
.small {{ color: {muted}; font-size: 9pt; }}
</style></head><body><main>
<header class="doc"><div class="eyebrow">Craft Studio</div>
<h1>{html.escape(title)}</h1><div class="meta">Created locally · craft-studio</div></header>
{body}
</main></body></html>
"""


def markdown_to_html(text: str) -> str:
    md = _markdown()
    return md.markdown(
        text,
        extensions=["tables", "fenced_code", "sane_lists", "nl2br"],
        output_format="html5",
    )


def md2html(source: Path, out: Path, title: str | None = None,
            theme: str = "light") -> dict:
    text = _read(source)
    page_title = title or source.stem.replace("-", " ").replace("_", " ").title()
    body = markdown_to_html(text)
    out.write_text(html_shell(page_title, body, theme), encoding="utf-8")
    return {"out": str(out), "title": page_title, "bytes": out.stat().st_size}


def _tempdir(prefix: str) -> Path:
    TMP_ROOT.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=TMP_ROOT))


def soffice_convert(source: Path, out: Path, convert_to: str | None = None) -> Path:
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        raise MissingDependency("LibreOffice (soffice) is not installed")
    source = source.resolve()
    suffix = out.suffix.lower().lstrip(".")
    filters = {
        "pdf": "pdf",
        "docx": "docx:MS Word 2007 XML",
        "odt": "odt",
        "pptx": "pptx:Impress MS PowerPoint 2007 XML",
        "xlsx": "xlsx:Calc MS Excel 2007 XML",
        "html": "html",
        "txt": "txt:Text",
        "rtf": "rtf",
        "csv": "csv:Text - txt - csv (StarCalc)",
    }
    target = convert_to or filters.get(suffix)
    if not target:
        raise CraftError(f"unsupported LibreOffice output: .{suffix}")
    temp = _tempdir("lo-")
    profile = temp / "profile"
    target_dir = temp / "out"
    target_dir.mkdir()
    try:
        run(
            [
                soffice,
                f"-env:UserInstallation=file://{profile}",
                "--headless",
                "--norestore",
                "--nodefault",
                "--nolockcheck",
                "--convert-to",
                target,
                "--outdir",
                str(target_dir),
                str(source),
            ],
            timeout=240,
        )
        produced = sorted(target_dir.iterdir())
        if not produced:
            raise CraftError("LibreOffice produced no output")
        chosen = produced[0]
        for candidate in produced:
            if candidate.suffix.lower() == out.suffix.lower():
                chosen = candidate
                break
        shutil.move(str(chosen), str(out))
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    return out


def md2docx(source: Path, out: Path, title: str | None = None,
            theme: str = "light") -> dict:
    text = _read(source)
    page_title = title or source.stem.replace("-", " ").replace("_", " ").title()
    body = markdown_to_html(text)
    temp = _tempdir("md-docx-")
    try:
        html_path = temp / (slug(source.stem) + ".html")
        html_path.write_text(html_shell(page_title, body, theme), encoding="utf-8")
        soffice_convert(html_path, out)
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    return {"out": str(out), "title": page_title, "bytes": out.stat().st_size}


def md2pdf(source: Path, out: Path, title: str | None = None,
           theme: str = "light") -> dict:
    from .render import render

    text = _read(source)
    page_title = title or source.stem.replace("-", " ").replace("_", " ").title()
    body = markdown_to_html(text)
    temp = _tempdir("md-pdf-")
    try:
        html_path = temp / (slug(source.stem) + ".html")
        html_path.write_text(html_shell(page_title, body, theme), encoding="utf-8")
        render(html_path, out)
    finally:
        shutil.rmtree(temp, ignore_errors=True)
    return {"out": str(out), "title": page_title, "bytes": out.stat().st_size}


def convert(source: Path, out: Path) -> dict:
    require_file(source)
    soffice_convert(source, out)
    return {"out": str(out), "bytes": out.stat().st_size}


# --------------------------------------------------------------------------- slides

def clean_inline(text: str) -> str:
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
    text = re.sub(r"__([^_]+)__", r"\1", text)
    text = re.sub(r"\*([^*]+)\*", r"\1", text)
    text = re.sub(r"_([^_]+)_", r"\1", text)
    return text.strip()


def parse_slides(text: str) -> list[dict]:
    text = strip_frontmatter(text)
    blocks = re.split(r"(?m)^\s*---\s*$", text)
    slides: list[dict] = []
    for block in blocks:
        lines = block.splitlines()
        while lines and not lines[0].strip():
            lines.pop(0)
        while lines and not lines[-1].strip():
            lines.pop()
        if not lines:
            continue
        slide = {"title": "", "subtitle": "", "bullets": [], "paragraphs": [],
                 "table": [], "notes": ""}
        content: list[str] = []
        table_lines: list[str] = []
        for line in lines:
            note = re.search(r"<!--\s*notes?:\s*(.*?)\s*-->", line, re.IGNORECASE)
            if note:
                slide["notes"] += note.group(1) + "\n"
                continue
            if line.strip().startswith("|"):
                table_lines.append(line.strip())
                continue
            if table_lines:
                slide["table"] = _parse_table(table_lines)
                table_lines = []
            heading = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
            if heading:
                level = len(heading.group(1))
                title = clean_inline(heading.group(2))
                if not slide["title"]:
                    slide["title"] = title
                elif level >= 2 and not slide["subtitle"]:
                    slide["subtitle"] = title
                else:
                    content.append(title)
                continue
            bullet = re.match(r"^(\s*)[-*+]\s+(.*)$", line)
            if bullet:
                depth = 1 if len(bullet.group(1)) >= 2 else 0
                slide["bullets"].append((depth, clean_inline(bullet.group(2))))
                continue
            if line.strip():
                content.append(line.strip())
        if table_lines:
            slide["table"] = _parse_table(table_lines)
        for line in content:
            cleaned = clean_inline(line)
            if not slide["title"]:
                slide["title"] = cleaned
            elif not slide["subtitle"] and not slide["bullets"]:
                slide["subtitle"] = cleaned
            else:
                slide["paragraphs"].append(cleaned)
        if slide["title"] or slide["bullets"] or slide["table"]:
            slides.append(slide)
    return slides


def _parse_table(lines: list[str]) -> list[list[str]]:
    rows: list[list[str]] = []
    for line in lines:
        cells = [clean_inline(cell.strip()) for cell in line.strip().strip("|").split("|")]
        if cells and all(re.fullmatch(r":?-{2,}:?", cell) for cell in cells if cell):
            continue
        rows.append(cells)
    return rows


def slides(source: Path, out: Path, theme: str = "dark") -> dict:
    try:
        from pptx import Presentation
        from pptx.dml.color import RGBColor
        from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
        from pptx.util import Emu, Inches, Pt
    except ImportError as exc:
        raise MissingDependency("python-pptx is not available") from exc

    palette = SLIDE_THEMES.get(theme, SLIDE_THEMES["dark"])
    slides_data = parse_slides(_read(source))
    if not slides_data:
        raise CraftError(f"no slides found in {source}")

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def rgb(value: str):
        return RGBColor.from_string(value)

    def fill_background(slide):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = rgb(palette["bg"])

    def textbox(slide, x, y, w, h):
        shape = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
        frame = shape.text_frame
        frame.word_wrap = True
        frame.margin_left = 0
        frame.margin_right = 0
        frame.margin_top = 0
        frame.margin_bottom = 0
        return shape, frame

    def add_rule(slide, x, y, w, color=None):
        from pptx.enum.shapes import MSO_SHAPE

        shape = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.055)
        )
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(color or palette["accent"])
        shape.line.fill.background()

    deck_title = slides_data[0]["title"] if slides_data else ""

    for index, data in enumerate(slides_data, start=1):
        slide = prs.slides.add_slide(blank)
        fill_background(slide)
        is_title = index == 1 and not data["bullets"] and not data["table"]
        if is_title:
            _, frame = textbox(slide, 0.95, 1.35, 11.4, 0.5)
            p = frame.paragraphs[0]
            p.text = "CRAFT STUDIO"
            p.font.name = "Arial"
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = rgb(palette["accent"])
            add_rule(slide, 0.95, 1.95, 1.6)
            _, frame = textbox(slide, 0.95, 2.35, 11.3, 2.3)
            p = frame.paragraphs[0]
            p.text = data["title"]
            p.font.name = "Arial"
            p.font.size = Pt(54 if len(data["title"]) < 46 else 42)
            p.font.bold = True
            p.font.color.rgb = rgb(palette["title"])
            frame.vertical_anchor = MSO_ANCHOR.TOP
            subtitle = data["subtitle"] or (data["paragraphs"][0] if data["paragraphs"] else "")
            if subtitle:
                _, frame = textbox(slide, 0.95, 4.75, 10.4, 1.2)
                p = frame.paragraphs[0]
                p.text = subtitle
                p.font.name = "Arial"
                p.font.size = Pt(22)
                p.font.color.rgb = rgb(palette["muted"])
        else:
            _, frame = textbox(slide, 0.75, 0.45, 11.9, 1.1)
            p = frame.paragraphs[0]
            p.text = data["title"]
            p.font.name = "Arial"
            p.font.size = Pt(38 if len(data["title"]) < 58 else 30)
            p.font.bold = True
            p.font.color.rgb = rgb(palette["title"])
            add_rule(slide, 0.78, 1.46, 1.35)
            y = 1.85
            if data["bullets"]:
                _, frame = textbox(slide, 0.78, y, 11.7, 4.7)
                for i, (depth, text) in enumerate(data["bullets"]):
                    p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
                    p.text = ("•  " if depth == 0 else "–  ") + text
                    p.level = depth
                    p.font.name = "Arial"
                    p.font.size = Pt(24 if depth == 0 else 20)
                    p.font.color.rgb = rgb(palette["body"] if depth == 0 else palette["muted"])
                    p.space_after = Pt(10)
            elif data["table"]:
                rows = data["table"]
                cols = max(len(row) for row in rows)
                rows = [row + [""] * (cols - len(row)) for row in rows]
                height = min(4.7, 0.42 * len(rows) + 0.2)
                shape = slide.shapes.add_table(
                    len(rows), cols, Inches(0.78), Inches(1.9),
                    Inches(11.7), Inches(height),
                )
                table = shape.table
                for r, row in enumerate(rows):
                    for c, value in enumerate(row):
                        cell = table.cell(r, c)
                        cell.text = value
                        cell.margin_left = Inches(0.08)
                        cell.margin_right = Inches(0.08)
                        for paragraph in cell.text_frame.paragraphs:
                            paragraph.font.name = "Arial"
                            paragraph.font.size = Pt(14)
                            paragraph.font.color.rgb = rgb(
                                palette["bg"] if r == 0 else palette["body"]
                            )
                        cell.fill.solid()
                        cell.fill.fore_color.rgb = rgb(
                            palette["accent"] if r == 0
                            else ("17233B" if theme == "dark" else "EFE8D8")
                        )
            elif data["paragraphs"]:
                _, frame = textbox(slide, 0.78, 1.95, 11.2, 4.5)
                for i, text in enumerate(data["paragraphs"]):
                    p = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
                    p.text = text
                    p.font.name = "Arial"
                    p.font.size = Pt(23)
                    p.font.color.rgb = rgb(palette["body"])
                    p.space_after = Pt(10)

        # Footer: deck title left, page number right.
        _, frame = textbox(slide, 0.78, 6.95, 8.0, 0.32)
        p = frame.paragraphs[0]
        p.text = deck_title
        p.font.name = "Arial"
        p.font.size = Pt(10)
        p.font.color.rgb = rgb(palette["muted"])
        _, frame = textbox(slide, 11.7, 6.95, 0.85, 0.32)
        p = frame.paragraphs[0]
        p.text = str(index)
        p.font.name = "Arial"
        p.font.size = Pt(10)
        p.font.color.rgb = rgb(palette["muted"])
        p.alignment = PP_ALIGN.RIGHT

        if data["notes"]:
            slide.notes_slide.notes_text_frame.text = data["notes"].strip()

    prs.save(out)
    return {"out": str(out), "slides": len(slides_data), "theme": theme,
            "bytes": out.stat().st_size}


# --------------------------------------------------------------------------- sheets

def _coerce(value):
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return value
    text = str(value).strip()
    if text == "":
        return None
    if text.startswith("="):
        return text
    for kind in (int, float):
        try:
            return kind(text)
        except ValueError:
            continue
    return text


def _read_rows(source: Path) -> tuple[list[str], list[list]]:
    if source.suffix.lower() == ".json":
        raw = json.loads(source.read_text(encoding="utf-8"))
        if isinstance(raw, dict):
            raw = [raw]
        if not isinstance(raw, list) or not raw or not isinstance(raw[0], dict):
            raise CraftError("sheet JSON must be an object or a non-empty list of objects")
        headers: list[str] = []
        for row in raw:
            for key in row:
                if key not in headers:
                    headers.append(str(key))
        return headers, [[row.get(header) for header in headers] for row in raw]
    with source.open(newline="", encoding="utf-8-sig") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        reader = csv.reader(handle, dialect=dialect)
        rows = [row for row in reader if any(cell.strip() for cell in row)]
    if not rows:
        raise CraftError(f"no rows in {source}")
    headers = [cell.strip() or f"Column {i + 1}" for i, cell in enumerate(rows[0])]
    return headers, rows[1:]


def sheet(source: Path, out: Path, title: str | None = None,
          chart_kind: str | None = None) -> dict:
    try:
        from openpyxl import Workbook
        from openpyxl.chart import BarChart, LineChart, Reference
        from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
        from openpyxl.utils import get_column_letter
    except ImportError as exc:
        raise MissingDependency("openpyxl is not available") from exc

    headers, rows = _read_rows(source)
    workbook = Workbook()
    ws = workbook.active
    safe_title = re.sub(r"[\[\]:*?/\\]", " ", title or source.stem)[:31].strip() or "Data"
    ws.title = safe_title
    ws.sheet_view.showGridLines = False

    header_fill = PatternFill("solid", fgColor="1B2A41")
    header_font = Font(name="Arial", bold=True, color="FFFFFF", size=11)
    body_font = Font(name="Arial", color="1B2430", size=10.5)
    zebra = PatternFill("solid", fgColor="F4F1EA")
    thin = Side(style="thin", color="D8D2C4")
    border = Border(bottom=thin)
    for col, header in enumerate(headers, start=1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(vertical="center", horizontal="left")
        cell.border = border
    ws.row_dimensions[1].height = 24
    for r, row in enumerate(rows, start=2):
        for c in range(1, len(headers) + 1):
            value = _coerce(row[c - 1]) if c - 1 < len(row) else None
            cell = ws.cell(row=r, column=c, value=value)
            cell.font = body_font
            cell.border = border
            if r % 2 == 0:
                cell.fill = zebra
            if isinstance(value, float):
                cell.number_format = "#,##0.00"
            elif isinstance(value, int):
                cell.number_format = "#,##0"
    widths: dict[int, int] = {}
    for c, header in enumerate(headers, start=1):
        longest = len(str(header))
        for row in rows:
            if c - 1 < len(row):
                longest = max(longest, len(str(row[c - 1])))
        widths[c] = min(48, max(10, longest + 3))
        ws.column_dimensions[get_column_letter(c)].width = widths[c]
    ws.freeze_panes = "A2"
    if len(headers) > 0:
        ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0

    if chart_kind and rows:
        numeric = [
            i for i, header in enumerate(headers)
            if all(isinstance(_coerce(row[i]), (int, float))
                   for row in rows if i < len(row))
        ]
        if len(numeric) >= 1 and len(rows) >= 2:
            chart = BarChart() if chart_kind == "bar" else LineChart()
            chart.title = title or "Chart"
            chart.style = 10
            chart.y_axis.majorGridlines = None
            data = Reference(ws, min_col=numeric[0] + 1, min_row=1,
                             max_row=len(rows) + 1)
            categories = Reference(ws, min_col=1, min_row=2, max_row=len(rows) + 1)
            chart.add_data(data, titles_from_data=True)
            chart.set_categories(categories)
            chart.height = 8
            chart.width = 16
            ws.add_chart(chart, f"{get_column_letter(len(headers) + 2)}2")

    workbook.save(out)
    return {"out": str(out), "rows": len(rows), "columns": len(headers),
            "sheet": ws.title, "chart": chart_kind, "bytes": out.stat().st_size}
