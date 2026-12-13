"""Image editing, icon sets, palettes, collages, QR and block stencils."""

from __future__ import annotations

import json
import os
import random
from pathlib import Path

from .common import CraftError, fmt_bytes, guard_output, parse_box, require_file
from .fonts import find_font

SUFFIX_FORMATS = {
    ".png": "PNG",
    ".jpg": "JPEG",
    ".jpeg": "JPEG",
    ".webp": "WEBP",
    ".tif": "TIFF",
    ".tiff": "TIFF",
    ".bmp": "BMP",
    ".gif": "GIF",
    ".ico": "ICO",
}


def _pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont, ImageOps
    except ImportError as exc:  # pragma: no cover - guarantees clear error
        raise CraftError("Pillow is not available in this Python environment") from exc
    return Image, ImageDraw, ImageFont, ImageOps


def load_rgb(path):
    Image, _, _, ImageOps = _pillow()
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source)
        image.load()
        return image.convert("RGB")


def load_rgba(path):
    Image, _, _, ImageOps = _pillow()
    with Image.open(path) as source:
        image = ImageOps.exif_transpose(source)
        image.load()
        return image.convert("RGBA")


def save_image(image, out: Path, quality: int = 90) -> None:
    suffix = out.suffix.lower()
    fmt = SUFFIX_FORMATS.get(suffix)
    if not fmt:
        raise CraftError(
            f"unsupported output format {suffix or '(none)'}; use png, jpg, webp, tif, bmp, gif, ico"
        )
    if fmt == "JPEG":
        if image.mode in ("RGBA", "LA", "P"):
            rgba = image.convert("RGBA")
            from PIL import Image as PILImage

            flat = PILImage.new("RGB", rgba.size, "white")
            flat.paste(rgba, mask=rgba.getchannel("A"))
            image = flat
        image.save(out, fmt, quality=quality, optimize=True)
    elif fmt == "PNG":
        image.save(out, fmt, optimize=True)
    elif fmt == "WEBP":
        image.save(out, fmt, quality=quality, method=6)
    elif fmt == "GIF":
        image.convert("P", palette=1).save(out, fmt, optimize=True)
    elif fmt == "ICO":
        image.save(out, fmt, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    else:
        image.save(out, fmt)


def info(path: Path) -> dict:
    Image, _, _, _ = _pillow()
    with Image.open(path) as image:
        return {
            "path": str(path),
            "format": image.format,
            "mode": image.mode,
            "width": image.width,
            "height": image.height,
            "size_bytes": path.stat().st_size,
            "size": fmt_bytes(path.stat().st_size),
        }


def resize(path: Path, out: Path, width: int | None, height: int | None,
           fit: str = "contain") -> dict:
    Image, _, _, ImageOps = _pillow()
    image = load_rgb(path)
    original = image.size
    if not width and not height:
        raise CraftError("resize needs --width and/or --height")
    if fit == "stretch" and width and height:
        image = image.resize((width, height), Image.Resampling.LANCZOS)
    elif fit == "cover" and width and height:
        image = ImageOps.fit(image, (width, height), method=Image.Resampling.LANCZOS)
    elif fit == "contain" and width and height:
        image.thumbnail((width, height), Image.Resampling.LANCZOS)
    else:
        if width and not height:
            height = round(original[1] * width / original[0])
        if height and not width:
            width = round(original[0] * height / original[1])
        image = image.resize((width, height), Image.Resampling.LANCZOS)
    save_image(image, out)
    return {"out": str(out), "width": image.width, "height": image.height,
            "source": {"width": original[0], "height": original[1]}}


def convert(path: Path, out: Path, quality: int = 90) -> dict:
    image = load_rgba(path)
    save_image(image, out, quality=quality)
    return {"out": str(out), "format": out.suffix.lstrip(".").upper(),
            "size_bytes": out.stat().st_size}


def crop(path: Path, out: Path, box: tuple[int, int, int, int]) -> dict:
    image = load_rgba(path)
    left, top, right, bottom = box
    if left < 0 or top < 0 or right > image.width or bottom > image.height:
        raise CraftError(
            f"crop box {box} exceeds image bounds {image.width}x{image.height}"
        )
    image = image.crop(box)
    save_image(image, out)
    return {"out": str(out), "width": image.width, "height": image.height}


def rotate(path: Path, out: Path, degrees: float) -> dict:
    Image, _, _, _ = _pillow()
    image = load_rgba(path)
    image = image.rotate(-degrees, expand=True, resample=Image.Resampling.BICUBIC)
    save_image(image, out)
    return {"out": str(out), "width": image.width, "height": image.height}


def watermark(path: Path, out: Path, text: str, opacity: int = 150) -> dict:
    Image, ImageDraw, ImageFont, _ = _pillow()
    image = load_rgba(path)
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    size = max(16, round(image.width * 0.045))
    font = ImageFont.truetype(find_font(None, bold=True), size)
    margin = round(image.width * 0.04)
    box = draw.textbbox((0, 0), text, font=font)
    tw, th = box[2] - box[0], box[3] - box[1]
    x, y = image.width - tw - margin, image.height - th - margin
    draw.rectangle(
        [x - margin // 2, y - margin // 3, x + tw + margin // 2, y + th + margin // 2],
        fill=(8, 14, 24, min(190, opacity)),
    )
    draw.text((x, y), text, font=font, fill=(244, 227, 193, opacity))
    result = Image.alpha_composite(image, overlay)
    save_image(result, out)
    return {"out": str(out), "width": result.width, "height": result.height}


def icon_set(path: Path, outdir: Path, force: bool = False) -> dict:
    sizes = (16, 32, 48, 64, 128, 256, 512)
    targets = [outdir / f"icon-{size}.png" for size in sizes]
    ico = outdir / "favicon.ico"
    for target in [*targets, ico]:
        guard_output(target, inputs=(path,), force=force)
    Image, _, _, ImageOps = _pillow()
    image = load_rgba(path)
    side = min(image.size)
    square = ImageOps.fit(image, (side, side), method=Image.Resampling.LANCZOS)
    written = []
    for size, out in zip(sizes, targets):
        square.resize((size, size), Image.Resampling.LANCZOS).save(out, "PNG", optimize=True)
        written.append(str(out))
    square.resize((256, 256), Image.Resampling.LANCZOS).save(
        ico, "ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)]
    )
    written.append(str(ico))
    return {"out_dir": str(outdir), "sizes": list(sizes), "files": written}


def palette(path: Path, colors: int = 6, swatch: Path | None = None) -> dict:
    Image, ImageDraw, ImageFont, _ = _pillow()
    image = load_rgb(path)
    quantized = image.quantize(colors=max(2, min(64, colors)), method=Image.Quantize.MEDIANCUT)
    raw = quantized.getpalette() or []
    counts = sorted((quantized.getcolors() or []), reverse=True)
    result = []
    for count, index in counts[:colors]:
        rgb = tuple(raw[index * 3:index * 3 + 3])
        if len(rgb) != 3:
            continue
        result.append({"hex": "#%02x%02x%02x" % rgb, "rgb": list(rgb), "count": count})
    data = {"source": str(path), "colors": result}
    if swatch:
        cell_w, cell_h = 220, 300
        board = Image.new("RGB", (cell_w * len(result), cell_h), "#101722")
        draw = ImageDraw.Draw(board)
        font = ImageFont.truetype(find_font(None), 20)
        for i, item in enumerate(result):
            draw.rectangle([i * cell_w, 0, (i + 1) * cell_w - 1, cell_h - 70], fill=item["hex"])
            draw.text((i * cell_w + 16, cell_h - 52), item["hex"], fill="#F4E3C1", font=font)
        board.save(swatch, "PNG")
        data["swatch"] = str(swatch)
    return data


def collage(paths: list[Path], out: Path, cols: int = 3, width: int = 1200,
            gap: int = 12, background: str = "#101722") -> dict:
    Image, _, _, ImageOps = _pillow()
    if not paths:
        raise CraftError("collage needs at least one input image")
    cols = max(1, cols)
    rows = (len(paths) + cols - 1) // cols
    cell = max(40, (width - gap * (cols + 1)) // cols)
    cell_height = round(cell * 0.75)
    height = rows * cell_height + gap * (rows + 1)
    canvas = Image.new("RGB", (width, height), background)
    for index, path in enumerate(paths):
        image = load_rgb(path)
        thumb = ImageOps.fit(image, (cell, cell_height), method=Image.Resampling.LANCZOS)
        col = index % cols
        row = index // cols
        x = gap + col * (cell + gap)
        y = gap + row * (cell_height + gap)
        canvas.paste(thumb, (x, y))
    canvas.save(out, "PNG", optimize=True)
    return {"out": str(out), "width": width, "height": height, "images": len(paths)}


def qr(text: str, out: Path, size: int | None = None, border: int = 4) -> dict:
    try:
        import qrcode
    except ImportError as exc:  # pragma: no cover
        raise CraftError("the 'qrcode' module is not available") from exc
    qr_obj = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=12,
        border=border,
    )
    qr_obj.add_data(text)
    qr_obj.make(fit=True)
    image = qr_obj.make_image(fill_color="#101722", back_color="white").convert("RGB")
    if size:
        from PIL import Image

        image = image.resize((size, size), Image.Resampling.NEAREST)
    image.save(out, "PNG")
    return {"out": str(out), "width": image.width, "height": image.height,
            "modules": qr_obj.modules_count, "text": text}


def stencil(path: Path, out: Path, threshold: int = 128, levels: int = 1,
            max_width: int = 240, color: str = "#111111") -> dict:
    """Emit an axis-aligned block stencil as SVG.

    This is an honest, cut-friendly approximation: tone masks become merged
    rectangles, not smooth traced curves.
    """
    try:
        import numpy as np
    except ImportError as exc:  # pragma: no cover
        raise CraftError("numpy is required for stencil tracing") from exc
    Image, _, _, _ = _pillow()
    with Image.open(path) as source:
        image = source.convert("L")
        if image.width > max_width:
            ratio = max_width / image.width
            image = image.resize((max_width, max(1, round(image.height * ratio))),
                                 Image.Resampling.LANCZOS)
        array = np.asarray(image, dtype=np.uint8)
    height, width = array.shape
    layers: list[np.ndarray] = []
    if levels <= 1:
        layers = [array < threshold]
    else:
        edges = [round(255 * (i + 1) / (levels + 1)) for i in range(levels)]
        layers = [array < edge for edge in edges]
    rects: list[str] = []
    for layer_index, mask in enumerate(layers):
        fill = color if layer_index == 0 else f"rgba(0,0,0,{max(0.15, 0.9 - layer_index * 0.25):.2f})"
        open_runs: dict[tuple[int, int], int] = {}
        for y in range(height + 1):
            runs: set[tuple[int, int]] = set()
            if y < height:
                row = mask[y]
                x = 0
                while x < width:
                    if not row[x]:
                        x += 1
                        continue
                    start = x
                    while x < width and row[x]:
                        x += 1
                    runs.add((start, x))
            for key in list(open_runs):
                if key not in runs:
                    start, end = key
                    start_y = open_runs.pop(key)
                    rects.append(
                        f'<rect x="{start}" y="{start_y}" width="{end - start}" '
                        f'height="{y - start_y}" fill="{fill}"/>'
                    )
            for key in runs:
                open_runs.setdefault(key, y)
    svg = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}">\n'
        + "\n".join(rects)
        + "\n</svg>\n"
    )
    out.write_text(svg, encoding="utf-8")
    return {"out": str(out), "width": width, "height": height,
            "rectangles": len(rects), "levels": len(layers)}
