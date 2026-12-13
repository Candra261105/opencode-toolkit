"""HTML/SVG rendering through the already-installed Playwright Chromium."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from .common import CraftError
from .runtime import find_chrome

TMP_ROOT = Path("/tmp/opencode")


def _svg_dimensions(path: Path, fallback: tuple[int, int] = (1200, 800)) -> tuple[int, int]:
    try:
        head = path.read_text(encoding="utf-8", errors="ignore")[:4000]
    except OSError:
        return fallback
    match = re.search(r"<svg\b[^>]*>", head, re.IGNORECASE | re.DOTALL)
    if not match:
        return fallback
    tag = match.group(0)

    def attr(name: str) -> float | None:
        found = re.search(rf"\b{name}\s*=\s*['\"]\s*([0-9.]+)", tag, re.IGNORECASE)
        return float(found.group(1)) if found else None

    width = attr("width")
    height = attr("height")
    if width and height:
        return max(1, round(width)), max(1, round(height))
    view = re.search(r"viewBox\s*=\s*['\"]\s*[-\d.]+\s+[-\d.]+\s+([\d.]+)\s+([\d.]+)",
                     tag, re.IGNORECASE)
    if view:
        return max(1, round(float(view.group(1)))), max(1, round(float(view.group(2))))
    return fallback


def render(source: Path, out: Path, width: int | None = None, height: int | None = None,
           full_page: bool = False) -> dict:
    chrome = find_chrome()
    if not chrome:
        raise CraftError(
            "Chromium not found. Set CRAFT_CHROME to a Chromium/Chrome executable."
        )
    source = source.resolve()
    if not source.is_file():
        raise CraftError(f"input not found: {source}")
    suffix = out.suffix.lower()
    if suffix not in (".png", ".pdf", ".jpg", ".jpeg"):
        raise CraftError("render output must be .png, .jpg, or .pdf")
    wrapper: Path | None = None
    render_source = source
    crop: tuple[int, int] | None = None
    if source.suffix.lower() == ".svg":
        natural_w, natural_h = _svg_dimensions(source)
        if width and not height:
            height = max(1, round(natural_h * width / natural_w))
        elif height and not width:
            width = max(1, round(natural_w * height / natural_h))
        width = width or natural_w
        height = height or natural_h
        TMP_ROOT.mkdir(parents=True, exist_ok=True)
        wrap_dir = Path(tempfile.mkdtemp(prefix="svg-wrap-", dir=TMP_ROOT))
        wrapper = wrap_dir / "wrapper.html"
        svg_markup = source.read_text(encoding="utf-8", errors="replace")
        svg_markup = re.sub(r"^\s*<\?xml[^>]*\?>", "", svg_markup, count=1)
        wrapper.write_text(
            "<!doctype html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;padding:0;overflow:hidden;background:#fff}"
            f"@page{{size:{width}px {height}px;margin:0}}"
            f"svg{{display:block;width:{width}px;height:{height}px}}"
            "</style></head><body>"
            f"{svg_markup}"
            "</body></html>",
            encoding="utf-8",
        )
        render_source = wrapper
    width = width or 1280
    height = height or 800
    if full_page and suffix != ".pdf":
        height = max(height, 4000)
    window_w, window_h = max(width, 800), max(height, 600)
    if suffix != ".pdf" and source.suffix.lower() in (".html", ".htm", ".xhtml") \
            and (window_w != width or window_h != height):
        TMP_ROOT.mkdir(parents=True, exist_ok=True)
        wrap_dir = Path(tempfile.mkdtemp(prefix="html-wrap-", dir=TMP_ROOT))
        wrapper = wrap_dir / "wrapper.html"
        wrapper.write_text(
            "<!doctype html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;padding:0;overflow:hidden;background:#fff}"
            "iframe{border:0;display:block}</style></head><body>"
            f"<iframe src='{source.as_uri()}' width='{width}' height='{height}' "
            "scrolling='no'></iframe></body></html>",
            encoding="utf-8",
        )
        render_source = wrapper
        crop = (width, height)

    TMP_ROOT.mkdir(parents=True, exist_ok=True)
    profile = Path(tempfile.mkdtemp(prefix="chrome-", dir=TMP_ROOT))
    try:
        base = [
            chrome,
            "--headless=new",
            "--no-sandbox",
            "--disable-gpu",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            "--mute-audio",
            "--no-first-run",
            "--disable-extensions",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=3000",
            "--default-background-color=ffffffff",
            f"--user-data-dir={profile}",
        ]
        if suffix == ".pdf":
            cmd = [
                *base,
                "--no-pdf-header-footer",
                f"--print-to-pdf={out.resolve()}",
                render_source.as_uri(),
            ]
        else:
            if wrapper is not None and crop is None and (window_w > width or window_h > height):
                crop = (width, height)
            cmd = [
                *base,
                f"--window-size={window_w},{window_h}",
                f"--screenshot={out.resolve()}",
                render_source.as_uri(),
            ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if proc.returncode != 0:
            raise CraftError(
                "Chromium failed: " + ((proc.stderr or proc.stdout or "").strip()[-1500:])
            )
    finally:
        shutil.rmtree(profile, ignore_errors=True)
        if wrapper is not None:
            shutil.rmtree(wrapper.parent, ignore_errors=True)

    if not out.is_file() or out.stat().st_size == 0:
        raise CraftError("Chromium did not produce an output file")
    from PIL import Image

    if suffix in (".png", ".jpg", ".jpeg"):
        if crop:
            with Image.open(out) as image:
                image = image.crop((0, 0, crop[0], crop[1]))
                image.save(out)
        with Image.open(out) as image:
            return {"out": str(out), "width": image.width, "height": image.height,
                    "kind": "image", "renderer": "chromium"}
    return {"out": str(out), "kind": "pdf", "renderer": "chromium",
            "size_bytes": out.stat().st_size}
