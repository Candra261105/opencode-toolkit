"""Poster design and data charts."""

from __future__ import annotations

import csv
import math
import random
from pathlib import Path

from .common import CraftError, parse_size
from .fonts import find_font

THEMES = {
    "midnight": {
        "bg1": "#0B1220", "bg2": "#17233B", "fg": "#F4E3C1",
        "accent": "#E8B04B", "muted": "#93A4B8",
    },
    "paper": {
        "bg1": "#F7F2E6", "bg2": "#E6DCC6", "fg": "#1B2A41",
        "accent": "#B4562A", "muted": "#5E6B7A",
    },
    "ember": {
        "bg1": "#1A0E0A", "bg2": "#3A1710", "fg": "#FFE9C9",
        "accent": "#FF6B35", "muted": "#C9A38F",
    },
    "forest": {
        "bg1": "#0D1F18", "bg2": "#17382B", "fg": "#F1EBDD",
        "accent": "#8FBF6B", "muted": "#9DB3A4",
    },
}
CHART_COLORS = ["#E8B04B", "#5B8C8A", "#B4562A", "#6A7FDB", "#9DBF6B", "#D96C8A"]


def _hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    if len(value) != 6:
        raise CraftError(f"invalid color: #{value}")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _gradient(width: int, height: int, start: str, end: str):
    from PIL import Image

    top, bottom = _hex_rgb(start), _hex_rgb(end)
    image = Image.new("RGB", (width, height))
    pixels = image.load()
    for y in range(height):
        t = y / max(1, height - 1)
        color = tuple(round(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        for x in range(width):
            pixels[x, y] = color
    return image


def _wrap(draw, text: str, font, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width or not current:
            current = candidate
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _fitted(draw, text: str, font_path: str, max_width: int, max_height: int,
            start: int):
    from PIL import ImageFont

    size = start
    while size >= 18:
        font = ImageFont.truetype(font_path, size)
        lines = _wrap(draw, text, font, max_width)
        line_height = size * 1.12
        if len(lines) <= 5 and len(lines) * line_height <= max_height:
            return font, lines, line_height
        size -= 4
    font = ImageFont.truetype(font_path, 18)
    return font, _wrap(draw, text, font, max_width), 20


def poster(title: str, subtitle: str | None, footer: str | None, size: str,
           out: Path, pdf: Path | None = None, theme: str = "midnight",
           accent: str | None = None) -> dict:
    from PIL import Image, ImageDraw, ImageFont

    width, height = parse_size(size)
    palette = dict(THEMES.get(theme, THEMES["midnight"]))
    if accent:
        palette["accent"] = accent
    image = _gradient(width, height, palette["bg1"], palette["bg2"])
    draw = ImageDraw.Draw(image, "RGBA")
    rng = random.Random(f"{title}|{width}x{height}")

    # Subtle texture: dots and a large offset ring.
    for _ in range(max(80, width * height // 9000)):
        x, y = rng.randrange(width), rng.randrange(height)
        draw.point((x, y), fill=(255, 255, 255, 12))
    ring_r = round(width * 0.42)
    cx, cy = round(width * 0.86), round(height * 0.18)
    draw.ellipse(
        [cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
        outline=_hex_rgb(palette["accent"]) + (42,), width=max(2, width // 360),
    )

    margin = round(width * 0.085)
    content_width = width - margin * 2
    serif_bold = find_font(None, bold=True, serif=True)
    sans = find_font(None)
    sans_bold = find_font(None, bold=True)

    eyebrow = "CRAFT STUDIO"
    eyebrow_font = ImageFont.truetype(sans_bold, max(12, round(width * 0.022)))
    draw.text((margin, margin), eyebrow, font=eyebrow_font,
              fill=_hex_rgb(palette["accent"]))

    title_font, lines, line_height = _fitted(
        draw, title.upper(), serif_bold, content_width,
        int(height * 0.55), round(width * 0.115),
    )
    block_height = len(lines) * line_height
    title_y = round(height * 0.30) - block_height // 2
    title_y = max(margin + 80, title_y)
    rule_y = title_y - round(height * 0.035)
    draw.rectangle(
        [margin, rule_y, margin + round(width * 0.16), rule_y + max(3, height // 220)],
        fill=_hex_rgb(palette["accent"]),
    )
    for line in lines:
        draw.text((margin, title_y), line, font=title_font, fill=palette["fg"])
        title_y += line_height

    if subtitle:
        subtitle_font = ImageFont.truetype(sans, max(18, round(width * 0.032)))
        subtitle_y = title_y + round(height * 0.035)
        for line in _wrap(draw, subtitle, subtitle_font, content_width)[:4]:
            draw.text((margin, subtitle_y), line, font=subtitle_font,
                      fill=palette["muted"])
            subtitle_y += round(width * 0.045)

    draw.line([(margin, height - margin - 34), (width - margin, height - margin - 34)],
              fill=_hex_rgb(palette["muted"]) + (90,), width=1)
    footer_font = ImageFont.truetype(sans, max(12, round(width * 0.021)))
    if footer:
        draw.text((margin, height - margin - 24), footer, font=footer_font,
                  fill=palette["muted"])
    mark = f"{width} × {height}"
    text_width = draw.textlength(mark, font=footer_font)
    draw.text((width - margin - text_width, height - margin - 24), mark,
              font=footer_font, fill=palette["muted"])

    image.save(out, "PNG", optimize=True)
    result = {"out": str(out), "width": width, "height": height, "theme": theme}
    if pdf:
        image.save(pdf, "PDF", resolution=150.0)
        result["pdf"] = str(pdf)
    return result


def _read_table(path: Path, x_col: str | None, y_col: str | None):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        sample = handle.read(4096)
        handle.seek(0)
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        except csv.Error:
            dialect = csv.excel
        rows = list(csv.DictReader(handle, dialect=dialect))
    if not rows:
        raise CraftError(f"no data rows in {path}")
    fields = list(rows[0].keys())
    x_name = x_col or fields[0]
    if x_name not in fields:
        raise CraftError(f"column not found: {x_name}; available: {', '.join(fields)}")
    if y_col:
        y_name = y_col
    else:
        y_name = None
        for field in fields:
            if field == x_name:
                continue
            try:
                float(rows[0][field])
                y_name = field
                break
            except (TypeError, ValueError):
                continue
        if not y_name:
            raise CraftError("no numeric column found; pass --y COLUMN")
    try:
        x_values = [row[x_name] for row in rows]
        y_values = [float(row[y_name]) for row in rows]
    except (KeyError, TypeError, ValueError) as exc:
        raise CraftError(f"could not read numeric values from column {y_name}") from exc
    return x_name, y_name, x_values, y_values


def chart(path: Path, out: Path, kind: str = "bar", x_col: str | None = None,
          y_col: str | None = None, title: str | None = None,
          theme: str = "dark") -> dict:
    try:
        import matplotlib
    except ImportError as exc:  # pragma: no cover
        raise CraftError("matplotlib is required for charts") from exc
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    if path.suffix.lower() == ".json":
        import json

        raw = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(raw, list) or not raw:
            raise CraftError("chart JSON must be a non-empty list of objects")
        fields = list({key for row in raw for key in row})
        x_name = x_col or fields[0]
        y_name = y_col
        if not y_name:
            for field in fields:
                if field != x_name:
                    try:
                        float(raw[0][field])
                        y_name = field
                        break
                    except (TypeError, ValueError):
                        continue
        if not y_name:
            raise CraftError("no numeric column found; pass --y COLUMN")
        x_values = [str(row.get(x_name, "")) for row in raw]
        y_values = [float(row[y_name]) for row in raw]
    else:
        x_name, y_name, x_values, y_values = _read_table(path, x_col, y_col)

    dark = theme != "light"
    bg = "#0F1724" if dark else "#F7F3EA"
    fg = "#F4E3C1" if dark else "#1B2A41"
    muted = "#8FA0B5" if dark else "#5E6B7A"
    fig, ax = plt.subplots(figsize=(10, 6), dpi=160)
    fig.patch.set_facecolor(bg)
    ax.set_facecolor(bg)
    if kind == "line":
        ax.plot(range(len(x_values)), y_values, color=CHART_COLORS[0], linewidth=3,
                marker="o", markersize=7, markerfacecolor=CHART_COLORS[1])
        ax.set_xticks(range(len(x_values)), x_values)
    elif kind == "pie":
        ax.pie(y_values, labels=x_values, colors=CHART_COLORS,
               autopct="%1.0f%%", textprops={"color": fg},
               wedgeprops={"linewidth": 2, "edgecolor": bg})
    elif kind == "scatter":
        ax.scatter(range(len(x_values)), y_values, s=90, color=CHART_COLORS[0])
        ax.set_xticks(range(len(x_values)), x_values)
    else:
        bars = ax.bar(range(len(x_values)), y_values, color=CHART_COLORS[0], width=0.62)
        ax.set_xticks(range(len(x_values)), x_values)
        for bar, value in zip(bars, y_values):
            ax.annotate(f"{value:g}", (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                        ha="center", va="bottom", color=fg, fontsize=11,
                        xytext=(0, 5), textcoords="offset points")
    if kind != "pie":
        ax.set_title(title or f"{y_name} by {x_name}", color=fg, fontsize=20,
                     loc="left", pad=18, fontweight="bold")
        ax.tick_params(colors=muted, labelsize=11)
        for label in ax.get_xticklabels() + ax.get_yticklabels():
            label.set_color(fg)
        ax.grid(axis="y", color=muted, alpha=0.22, linewidth=1)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_color(muted)
        ax.set_ylabel(y_name, color=muted, fontsize=12)
    fig.tight_layout()
    fig.savefig(out, facecolor=bg, bbox_inches="tight")
    plt.close(fig)
    return {"out": str(out), "type": kind, "x": x_name, "y": y_name,
            "rows": len(x_values), "title": title or f"{y_name} by {x_name}"}
