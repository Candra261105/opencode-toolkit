"""End-to-end tests for the craft-studio CLI.

Run with the system interpreter (Pillow is available there):
    python3 -m unittest discover -s tests -v
The CLI re-execs itself into an existing uv environment when a command needs
pypdf, python-pptx, openpyxl, numpy, or matplotlib.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "craft.py"
PY = sys.executable
FFMPEG = shutil.which("ffmpeg")
FFPROBE = shutil.which("ffprobe")
GS = shutil.which("gs")
PDFINFO = shutil.which("pdfinfo")
CHROME_CANDIDATES = sorted(
    Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome")
)
CHROME = str(CHROME_CANDIDATES[-1]) if CHROME_CANDIDATES else shutil.which("chromium")


def run(*args: object, timeout: int = 240) -> subprocess.CompletedProcess:
    cmd = [PY, str(SCRIPT), *[str(a) for a in args]]
    return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)


def make_pdf(path: Path, text: str = "Page one") -> None:
    ps = f"""%!PS
/Helvetica findfont 18 scalefont setfont
72 500 moveto ({text}) show
showpage
"""
    subprocess.run(
        [GS, "-q", "-dBATCH", "-dNOPAUSE", "-sDEVICE=pdfwrite", f"-sOutputFile={path}", "-"],
        input=ps,
        text=True,
        check=True,
    )


def make_video(path: Path) -> None:
    subprocess.run(
        [
            FFMPEG, "-hide_banner", "-loglevel", "error", "-y",
            "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=15",
            "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
            "-t", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-shortest", str(path),
        ],
        check=True,
        timeout=120,
    )


def probe_duration(path: Path) -> float:
    out = subprocess.run(
        [FFPROBE, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(json.loads(out.stdout)["format"]["duration"])


class CraftTestCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = Path(tempfile.mkdtemp(prefix="craft-test-", dir="/tmp/opencode"))
        cls.png = cls.tmp / "source.png"
        cls.png2 = cls.tmp / "source2.png"
        from PIL import Image, ImageDraw

        img = Image.new("RGB", (400, 300), "#1b2a41")
        d = ImageDraw.Draw(img)
        for x in range(400):
            d.line([(x, 0), (x, 300)], fill=(x % 255, (x * 2) % 255, 180))
        d.ellipse((80, 60, 320, 240), fill="#e8b04b")
        img.save(cls.png)
        img2 = Image.new("RGBA", (200, 150), (30, 40, 90, 255))
        ImageDraw.Draw(img2).rectangle((40, 30, 160, 120), fill=(240, 90, 60, 220))
        img2.save(cls.png2)

        cls.csv = cls.tmp / "data.csv"
        cls.csv.write_text("month,sales\nJan,10\nFeb,25\nMar,18\nApr,32\n", encoding="utf-8")

        cls.md = cls.tmp / "deck.md"
        cls.md.write_text(
            "# The Open Studio\nA craft workflow for everyone\n\n---\n\n"
            "## What we make\n\n- Posters\n- Slides\n- Spreadsheets\n\n---\n\n"
            "## Numbers\n\n| Month | Sales |\n|---|---|\n| Jan | 10 |\n| Feb | 25 |\n",
            encoding="utf-8",
        )

        cls.html = cls.tmp / "page.html"
        cls.html.write_text(
            "<!doctype html><html><head><meta charset='utf-8'><style>"
            "body{margin:0;background:#0d1b2a;color:#f4e3c1;font:48px 'DejaVu Serif';"
            "display:grid;place-items:center;height:100vh}"
            "</style></head><body><h1>Hello Craft</h1></body></html>",
            encoding="utf-8",
        )

        cls.svg = cls.tmp / "shape.svg"
        cls.svg.write_text(
            "<svg xmlns='http://www.w3.org/2000/svg' width='200' height='120' viewBox='0 0 200 120'>"
            "<rect width='200' height='120' fill='#102030'/>"
            "<circle cx='100' cy='60' r='40' fill='#e8b04b'/></svg>",
            encoding="utf-8",
        )

        cls.pdf1 = cls.tmp / "one.pdf"
        cls.pdf2 = cls.tmp / "two.pdf"
        make_pdf(cls.pdf1, "Page one")
        make_pdf(cls.pdf2, "Page two")

        cls.video = None
        if FFMPEG and FFPROBE:
            cls.video = cls.tmp / "clip.mp4"
            try:
                make_video(cls.video)
            except Exception:
                cls.video = None

    @classmethod
    def tearDownClass(cls) -> None:
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def out(self, name: str) -> Path:
        return self.tmp / name

    def assert_ok(self, proc: subprocess.CompletedProcess) -> None:
        self.assertEqual(
            proc.returncode, 0,
            msg=f"stdout={proc.stdout[-2000:]}\nstderr={proc.stderr[-4000:]}",
        )

    def assert_fails(self, proc: subprocess.CompletedProcess, code: int = 2) -> None:
        self.assertEqual(
            proc.returncode, code,
            msg=f"stdout={proc.stdout[-2000:]}\nstderr={proc.stderr[-4000:]}",
        )


class TestDoctor(CraftTestCase):
    def test_doctor_json_reports_core_tools(self) -> None:
        proc = run("doctor", "--json")
        self.assert_ok(proc)
        data = json.loads(proc.stdout)
        self.assertTrue(data["tools"].get("ffmpeg"))
        self.assertTrue(data["tools"].get("soffice"))
        self.assertTrue(data["modules"].get("PIL"))
        self.assertTrue(data["chrome"])


class TestImaging(CraftTestCase):
    def test_info_json(self) -> None:
        proc = run("image", "info", self.png, "--json")
        self.assert_ok(proc)
        data = json.loads(proc.stdout)
        self.assertEqual((data["width"], data["height"]), (400, 300))
        self.assertEqual(data["format"], "PNG")

    def test_resize_keeps_aspect_ratio(self) -> None:
        out = self.out("resized.png")
        proc = run("image", "resize", self.png, "--width", 200, "--out", out)
        self.assert_ok(proc)
        from PIL import Image

        with Image.open(out) as im:
            self.assertEqual(im.size, (200, 150))

    def test_resize_refuses_existing_output_without_force(self) -> None:
        out = self.out("no-clobber.png")
        self.assert_ok(run("image", "resize", self.png, "--width", 100, "--out", out))
        proc = run("image", "resize", self.png, "--width", 120, "--out", out)
        self.assert_fails(proc)
        self.assertIn("exists", proc.stderr.lower())

    def test_refuses_output_equal_to_input(self) -> None:
        proc = run("image", "convert", self.png, "--out", self.png)
        self.assert_fails(proc)
        self.assertIn("same", proc.stderr.lower())

    def test_palette_refuses_output_equal_to_input(self) -> None:
        proc = run("image", "palette", self.png, "--out", self.png)
        self.assert_fails(proc)
        self.assertIn("same", proc.stderr.lower())

    def test_convert_to_jpeg(self) -> None:
        out = self.out("converted.jpg")
        self.assert_ok(run("image", "convert", self.png, "--out", out, "--quality", 82))
        from PIL import Image

        with Image.open(out) as im:
            self.assertEqual(im.format, "JPEG")

    def test_crop_and_rotate(self) -> None:
        crop = self.out("crop.png")
        self.assert_ok(run("image", "crop", self.png, "--box", "50,40,250,190", "--out", crop))
        from PIL import Image

        with Image.open(crop) as im:
            self.assertEqual(im.size, (200, 150))
        rot = self.out("rot.png")
        self.assert_ok(run("image", "rotate", self.png, "--degrees", 90, "--out", rot))
        with Image.open(rot) as im:
            self.assertEqual(im.size, (300, 400))

    def test_watermark(self) -> None:
        out = self.out("watermark.png")
        self.assert_ok(run("image", "watermark", self.png, "--text", "CRAFT", "--out", out))
        self.assertGreater(out.stat().st_size, 1000)

    def test_icon_set(self) -> None:
        outdir = self.out("icons")
        self.assert_ok(run("image", "icon", self.png, "--out-dir", outdir))
        for size in (16, 32, 48, 64, 128, 256, 512):
            self.assertTrue((outdir / f"icon-{size}.png").is_file())
        self.assertTrue((outdir / "favicon.ico").is_file())

    def test_palette_json(self) -> None:
        out = self.out("palette.json")
        self.assert_ok(run("image", "palette", self.png, "--colors", 5, "--out", out))
        data = json.loads(out.read_text())
        self.assertEqual(len(data["colors"]), 5)
        for item in data["colors"]:
            self.assertRegex(item["hex"], r"^#[0-9a-f]{6}$")

    def test_collage(self) -> None:
        out = self.out("collage.png")
        self.assert_ok(run("image", "collage", self.png, self.png2, "--cols", 2,
                           "--width", 600, "--out", out))
        from PIL import Image

        with Image.open(out) as im:
            self.assertEqual(im.width, 600)


class TestDesign(CraftTestCase):
    def test_poster_png_and_pdf(self) -> None:
        png = self.out("poster.png")
        pdf = self.out("poster.pdf")
        proc = run("poster", "--title", "Open Studio", "--subtitle", "A craft workflow",
                   "--footer", "2026", "--size", "900x1200", "--out", png, "--pdf", pdf)
        self.assert_ok(proc)
        from PIL import Image

        with Image.open(png) as im:
            self.assertEqual(im.size, (900, 1200))
        self.assertTrue(pdf.read_bytes().startswith(b"%PDF"))

    def test_poster_force_replaces_existing_output(self) -> None:
        out = self.out("force-poster.png")
        out.write_bytes(b"stale")
        self.assert_ok(run("poster", "--title", "Force", "--out", out, "--force"))
        self.assertTrue(out.read_bytes().startswith(b"\x89PNG"))

    def test_render_html_png(self) -> None:
        if not CHROME:
            self.skipTest("Chromium not found")
        out = self.out("render.png")
        proc = run("render", self.html, "--out", out, "--width", 800, "--height", 600)
        self.assert_ok(proc)
        from PIL import Image

        with Image.open(out) as im:
            self.assertEqual(im.size, (800, 600))

    def test_render_svg_png(self) -> None:
        if not CHROME:
            self.skipTest("Chromium not found")
        out = self.out("svg.png")
        self.assert_ok(run("render", self.svg, "--out", out))
        from PIL import Image

        with Image.open(out) as im:
            self.assertEqual(im.size, (200, 120))

    def test_qr_png(self) -> None:
        out = self.out("qr.png")
        self.assert_ok(run("vector", "qr", "--text", "https://example.com/craft", "--out", out))
        self.assertGreater(out.stat().st_size, 800)

    def test_stencil_svg_renders_shape(self) -> None:
        if not CHROME:
            self.skipTest("Chromium not found")
        from PIL import Image, ImageDraw

        src = self.out("stencil-src.png")
        img = Image.new("L", (120, 80), 255)
        ImageDraw.Draw(img).rectangle((20, 20, 100, 60), fill=0)
        img.save(src)
        svg = self.out("stencil.svg")
        self.assert_ok(run("vector", "stencil", src, "--out", svg))
        text = svg.read_text()
        self.assertIn("<svg", text)
        # A solid rectangle must merge into a handful of runs, not one rect per row.
        self.assertLess(text.count("<rect"), 15)
        png = self.out("stencil.png")
        self.assert_ok(run("render", svg, "--out", png))
        with Image.open(png).convert("L") as rendered:
            self.assertLess(rendered.getpixel((60, 40)), 80)
            self.assertGreater(rendered.getpixel((2, 2)), 200)

    def test_font_list_json(self) -> None:
        proc = run("font", "list", "--json")
        self.assert_ok(proc)
        data = json.loads(proc.stdout)
        self.assertIn("DejaVu Sans", data["fonts"])

    def test_font_specimen(self) -> None:
        out = self.out("specimen.png")
        proc = run("font", "specimen", "--font", "DejaVu Sans", "--text", "Craft Studio",
                   "--out", out)
        self.assert_ok(proc)
        self.assertGreater(out.stat().st_size, 1000)

    def test_chart_bar_png(self) -> None:
        out = self.out("chart.png")
        proc = run("chart", self.csv, "--type", "bar", "--x", "month", "--y", "sales",
                   "--title", "Sales", "--out", out)
        self.assert_ok(proc)
        from PIL import Image

        with Image.open(out) as im:
            self.assertGreater(im.width, 300)


class TestOffice(CraftTestCase):
    def test_markdown_to_docx(self) -> None:
        out = self.out("doc.docx")
        proc = run("doc", "md2docx", self.md, "--title", "Open Studio", "--out", out)
        self.assert_ok(proc)
        with zipfile.ZipFile(out) as z:
            self.assertIn("word/document.xml", z.namelist())
            xml = z.read("word/document.xml").decode("utf-8", "ignore")
        self.assertIn("Open Studio", xml)

    def test_markdown_to_pdf(self) -> None:
        out = self.out("doc.pdf")
        proc = run("doc", "md2pdf", self.md, "--title", "Open Studio", "--out", out)
        self.assert_ok(proc)
        self.assertTrue(out.read_bytes().startswith(b"%PDF"))

    def test_slides_pptx_has_three_slides(self) -> None:
        out = self.out("deck.pptx")
        proc = run("slides", self.md, "--theme", "dark", "--out", out)
        self.assert_ok(proc)
        with zipfile.ZipFile(out) as z:
            slides = [n for n in z.namelist()
                      if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
            self.assertEqual(len(slides), 3)

    def test_csv_to_xlsx(self) -> None:
        src = self.out("sheet.csv")
        src.write_text("name,value\nA,1\nB,2\nC,=SUM(B2:B3)\n", encoding="utf-8")
        out = self.out("sheet.xlsx")
        proc = run("sheet", src, "--title", "Data", "--out", out)
        self.assert_ok(proc)
        with zipfile.ZipFile(out) as z:
            names = z.namelist()
            self.assertIn("xl/workbook.xml", names)
            self.assertIn("xl/worksheets/sheet1.xml", names)
            body = "".join(z.read(n).decode("utf-8", "ignore")
                           for n in names if n.startswith("xl/"))
        self.assertIn("SUM(B2:B3)", body)


class TestPdf(CraftTestCase):
    def test_info_json(self) -> None:
        proc = run("pdf", "info", self.pdf1, "--json")
        self.assert_ok(proc)
        data = json.loads(proc.stdout)
        self.assertEqual(data["pages"], 1)
        self.assertFalse(data["encrypted"])

    def test_merge(self) -> None:
        out = self.out("merged.pdf")
        self.assert_ok(run("pdf", "merge", self.pdf1, self.pdf2, "--out", out))
        proc = run("pdf", "info", out, "--json")
        self.assert_ok(proc)
        self.assertEqual(json.loads(proc.stdout)["pages"], 2)

    def test_rotate(self) -> None:
        out = self.out("rotated.pdf")
        self.assert_ok(run("pdf", "rotate", self.pdf1, "--degrees", 90, "--out", out))
        proc = run("pdf", "info", out, "--json")
        self.assert_ok(proc)
        self.assertEqual(json.loads(proc.stdout)["rotation"], [90])

    def test_extract_text(self) -> None:
        out = self.out("text.txt")
        self.assert_ok(run("pdf", "extract", self.pdf1, "--out", out))
        self.assertIn("Page one", out.read_text())

    def test_encrypt_decrypt_roundtrip(self) -> None:
        enc = self.out("secret.pdf")
        self.assert_ok(run("pdf", "encrypt", self.pdf1, "--password", "s3cret", "--out", enc))
        proc = run("pdf", "info", enc, "--json")
        self.assert_ok(proc)
        self.assertTrue(json.loads(proc.stdout)["encrypted"])
        dec = self.out("open.pdf")
        self.assert_ok(run("pdf", "decrypt", enc, "--password", "s3cret", "--out", dec))
        proc = run("pdf", "info", dec, "--json")
        self.assert_ok(proc)
        self.assertFalse(json.loads(proc.stdout)["encrypted"])

    def test_split(self) -> None:
        outdir = self.out("split")
        self.assert_ok(run("pdf", "split", self.pdf1, "--out-dir", outdir, "--pages", "1"))
        self.assertTrue((outdir / "one-p1.pdf").is_file())


class TestMedia(CraftTestCase):
    def setUp(self) -> None:
        if not self.video:
            self.skipTest("ffmpeg unavailable")

    def test_probe_json(self) -> None:
        proc = run("media", "probe", self.video, "--json")
        self.assert_ok(proc)
        data = json.loads(proc.stdout)
        self.assertAlmostEqual(data["duration"], 2.0, delta=0.4)
        self.assertEqual((data["width"], data["height"]), (320, 240))

    def test_thumbnail(self) -> None:
        out = self.out("thumb.jpg")
        self.assert_ok(run("media", "thumbnail", self.video, "--time", 0.5,
                           "--width", 160, "--out", out))
        from PIL import Image

        with Image.open(out) as im:
            self.assertEqual(im.width, 160)

    def test_trim(self) -> None:
        out = self.out("cut.mp4")
        self.assert_ok(run("media", "trim", self.video, "--start", 0, "--duration", 1,
                           "--out", out))
        self.assertAlmostEqual(probe_duration(out), 1.0, delta=0.4)

    def test_extract_audio(self) -> None:
        out = self.out("audio.mp3")
        self.assert_ok(run("media", "extract-audio", self.video, "--out", out))
        self.assertGreater(out.stat().st_size, 1000)

    def test_frames(self) -> None:
        outdir = self.out("frames")
        self.assert_ok(run("media", "frames", self.video, "--fps", 1,
                           "--out-dir", outdir, "--width", 160))
        frames = sorted(outdir.glob("*.jpg"))
        self.assertGreaterEqual(len(frames), 2)

    def test_gif(self) -> None:
        out = self.out("anim.gif")
        self.assert_ok(run("media", "gif", self.video, "--start", 0, "--duration", 1,
                           "--fps", 8, "--width", 160, "--out", out))
        self.assertGreater(out.stat().st_size, 1000)


class TestAudio(CraftTestCase):
    def test_synth_wav(self) -> None:
        out = self.out("melody.wav")
        proc = run("audio", "synth", "--notes", "C4:0.25,E4:0.25,G4:0.5,R:0.25",
                   "--wave", "sine", "--out", out)
        self.assert_ok(proc)
        with wave.open(str(out)) as w:
            self.assertEqual(w.getnchannels(), 1)
            self.assertAlmostEqual(w.getnframes() / w.getframerate(), 1.25, delta=0.05)

    def test_tone_wav(self) -> None:
        out = self.out("tone.wav")
        self.assert_ok(run("audio", "tone", "--freq", 440, "--duration", 0.5, "--out", out))
        with wave.open(str(out)) as w:
            self.assertGreater(w.getnframes(), 1000)

    def test_midi_header(self) -> None:
        out = self.out("melody.mid")
        self.assert_ok(run("audio", "midi", "--notes", "C4:0.5,E4:0.25,G4:0.25", "--out", out))
        self.assertEqual(out.read_bytes()[:4], b"MThd")


class TestSpatial(CraftTestCase):
    def _stl(self, path: Path) -> tuple[int, list[tuple[float, float, float]]]:
        raw = path.read_bytes()
        count = struct.unpack_from("<I", raw, 80)[0]
        verts = []
        for i in range(count):
            off = 84 + i * 50 + 12
            for j in range(3):
                verts.append(struct.unpack_from("<3f", raw, off + j * 12))
        return count, verts

    def test_cube_stl(self) -> None:
        out = self.out("cube.stl")
        self.assert_ok(run("spatial", "stl", "--shape", "cube", "--size", 20, "--out", out))
        count, verts = self._stl(out)
        self.assertEqual(count, 12)
        xs = [v[0] for v in verts]
        self.assertAlmostEqual(max(xs) - min(xs), 20, places=4)

    def test_sphere_stl(self) -> None:
        out = self.out("sphere.stl")
        self.assert_ok(run("spatial", "stl", "--shape", "sphere", "--size", 10,
                           "--segments", 16, "--out", out))
        count, _ = self._stl(out)
        self.assertGreater(count, 100)

    def test_dxf_entities(self) -> None:
        out = self.out("drawing.dxf")
        proc = run("spatial", "dxf", "--out", out,
                   "--line", "0,0,100,0", "--circle", "50,50,20",
                   "--polygon", "0,0;40,0;40,30", "--text", "10,80,4,PLAN")
        self.assert_ok(proc)
        text = out.read_text(errors="ignore")
        for token in ("SECTION", "ENTITIES", "LINE", "CIRCLE", "LWPOLYLINE", "TEXT", "EOF"):
            self.assertIn(token, text)


class TestTextureAndLayers(CraftTestCase):
    def test_texture_pbr_set(self) -> None:
        outdir = self.out("tex")
        proc = run("texture", "--out-dir", outdir, "--size", 128, "--type", "noise",
                   "--seed", 7)
        self.assert_ok(proc)
        from PIL import Image

        for name in ("albedo.png", "normal.png", "roughness.png", "height.png"):
            path = outdir / name
            self.assertTrue(path.is_file(), name)
            with Image.open(path) as im:
                self.assertEqual(im.size, (128, 128))
        with Image.open(outdir / "normal.png") as im:
            self.assertEqual(im.mode, "RGB")

    def test_ora_layers(self) -> None:
        out = self.out("layers.ora")
        proc = run("layers", "ora", "--out", out,
                   "--layer", f"Background={self.png}",
                   "--layer", f"Subject={self.png2}")
        self.assert_ok(proc)
        with zipfile.ZipFile(out) as z:
            self.assertEqual(z.namelist()[0], "mimetype")
            self.assertEqual(z.read("mimetype"), b"image/openraster")
            self.assertIn("stack.xml", z.namelist())
            self.assertIn("data/layer1.png", z.namelist())
            stack = z.read("stack.xml").decode("utf-8")
            self.assertIn("Background", stack)
            self.assertIn("Subject", stack)


class TestValidate(CraftTestCase):
    def test_validate_png_and_pdf(self) -> None:
        for path in (self.png, self.pdf1):
            proc = run("validate", path, "--json")
            self.assert_ok(proc)
            self.assertTrue(json.loads(proc.stdout)["ok"])

    def test_validate_rejects_garbage_png(self) -> None:
        bad = self.out("fake.png")
        bad.write_text("this is not a png", encoding="utf-8")
        proc = run("validate", bad, "--json")
        self.assert_fails(proc, code=4)

    def test_validate_zip_kind_names_suffix(self) -> None:
        pptx = self.out("deck.pptx")
        self.assert_ok(run("slides", self.md, "--out", pptx))
        proc = run("validate", pptx, "--json")
        self.assert_ok(proc)
        data = json.loads(proc.stdout)
        self.assertEqual(data["kind"], "pptx")
        self.assertEqual(data["details"]["slides"], 3)

    def test_validate_xlsx_zip(self) -> None:
        book = self.out("book.xlsx")
        with zipfile.ZipFile(book, "w") as z:
            z.writestr("[Content_Types].xml", "<Types/>")
            z.writestr("xl/workbook.xml", "<workbook/>")
            z.writestr("xl/worksheets/sheet1.xml", "<worksheet/>")
        self.assert_ok(run("validate", book))


if __name__ == "__main__":
    unittest.main(verbosity=2)
