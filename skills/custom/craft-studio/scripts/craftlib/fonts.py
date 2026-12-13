"""Font lookup through fontconfig (no extra Python dependencies)."""

from __future__ import annotations

import subprocess
import sys
from functools import lru_cache
from pathlib import Path

from .common import CraftError, run

FALLBACKS = {
    "serif": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf",
    ],
    "serif-bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
    ],
    "sans": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ],
    "sans-bold": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ],
    "mono": [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationMono-Regular.ttf",
    ],
}


@lru_cache(maxsize=None)
def list_families() -> list[str]:
    try:
        proc = subprocess.run(
            ["fc-list", "--format", "%{family}\n"],
            capture_output=True,
            text=True,
            timeout=30,
        )
        families: set[str] = set()
        for line in proc.stdout.splitlines():
            for family in line.split(","):
                family = family.strip()
                if family:
                    families.add(family)
        return sorted(families, key=str.casefold)
    except (OSError, subprocess.SubprocessError):
        return []


@lru_cache(maxsize=256)
def find_font(family: str | None = None, bold: bool = False, serif: bool = False) -> str:
    """Return a usable TTF/OTF path. Falls back to DejaVu/Liberation."""
    if family:
        query = family + (":bold" if bold else "")
        try:
            proc = subprocess.run(
                ["fc-match", "-f", "%{file}", query],
                capture_output=True,
                text=True,
                timeout=20,
            )
            path = proc.stdout.strip()
            if path and Path(path).is_file():
                return path
        except (OSError, subprocess.SubprocessError):
            pass
    key = ("serif" if serif else "sans") + ("-bold" if bold else "")
    for candidate in FALLBACKS[key]:
        if Path(candidate).is_file():
            return candidate
    for values in FALLBACKS.values():
        for candidate in values:
            if Path(candidate).is_file():
                return candidate
    raise CraftError("no usable TrueType font found on this system")


def specimen(family: str, out, text: str = "Craft Studio", dark: bool = False):
    from PIL import Image, ImageDraw, ImageFont

    path = find_font(family)
    width, height = 1400, 980
    bg = "#101722" if dark else "#F7F3EA"
    fg = "#F4E3C1" if dark else "#1B2A41"
    muted = "#A9B4C2" if dark else "#5E6B7A"
    image = Image.new("RGB", (width, height), bg)
    draw = ImageDraw.Draw(image)
    title_font = ImageFont.truetype(path, 64)
    draw.text((72, 64), family, fill=fg, font=title_font)
    draw.text((72, 148), Path(path).name, fill=muted, font=ImageFont.truetype(path, 24))
    draw.line([(72, 196), (width - 72, 196)], fill=muted, width=2)
    y = 240
    for size in (18, 24, 32, 44, 60, 76):
        if y + size + 24 > height - 60:
            break
        font = ImageFont.truetype(path, size)
        draw.text((72, y), text, fill=fg, font=font)
        label = f"{size} pt"
        draw.text((width - 150, y + size / 3), label, fill=muted,
                  font=ImageFont.truetype(find_font(None), 18))
        y += size + 34
    draw.text((72, height - 52), "Craft Studio · local font specimen",
              fill=muted, font=ImageFont.truetype(find_font(None), 18))
    image.save(out)
    return path
