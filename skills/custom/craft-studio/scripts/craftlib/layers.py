"""OpenRaster (.ora) layered documents.

True layered PSD writing is not available locally; ORA is the honest, widely
readable layered format (Krita, GIMP, MyPaint, and others).
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from .common import CraftError, parse_size, require_file


def _parse_layers(specs: list[str]) -> list[tuple[str, Path]]:
    layers: list[tuple[str, Path]] = []
    for spec in specs:
        if "=" in spec:
            name, path_s = spec.split("=", 1)
        else:
            path_s = spec
            name = Path(path_s).stem
        path = require_file(path_s.strip(), "layer")
        layers.append((name.strip() or path.stem, path))
    if not layers:
        raise CraftError("ORA needs at least one --layer 'Name=file.png'")
    return layers


def ora(layers: list[str], out: Path, canvas: str | None = None) -> dict:
    try:
        from PIL import Image
    except ImportError as exc:
        raise CraftError("Pillow is required for ORA output") from exc

    parsed = _parse_layers(layers)
    images = []
    for name, path in parsed:
        with Image.open(path) as source:
            image = source.convert("RGBA")
            image.load()
        images.append((name, image))
    if canvas:
        width, height = parse_size(canvas)
    else:
        width = max(image.width for _, image in images)
        height = max(image.height for _, image in images)

    prepared = []
    for name, image in images:
        layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        layer.paste(image, (0, 0))
        prepared.append((name, layer))

    composite = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    for _, layer in prepared:
        composite = Image.alpha_composite(composite, layer)

    stack = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        f'<image version="0.0.1" w="{width}" h="{height}">',
        '  <stack name="root">',
    ]
    for index, (name, _) in enumerate(prepared, start=1):
        stack.append(
            f'    <layer name="{escape(name)}" src="data/layer{index}.png" '
            f'x="0" y="0" opacity="1.0" visibility="visible"/>'
        )
    stack.append("  </stack>")
    stack.append("</image>")
    stack_xml = "\n".join(stack) + "\n"

    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
        info = zipfile.ZipInfo("mimetype")
        info.compress_type = zipfile.ZIP_STORED
        archive.writestr(info, "image/openraster")
        archive.writestr("stack.xml", stack_xml)
        for index, (_, layer) in enumerate(prepared, start=1):
            buffer = io.BytesIO()
            layer.save(buffer, "PNG")
            archive.writestr(f"data/layer{index}.png", buffer.getvalue())
        merged = io.BytesIO()
        composite.save(merged, "PNG")
        archive.writestr("mergedimage.png", merged.getvalue())
        thumb = composite.copy()
        thumb.thumbnail((256, 256), Image.Resampling.LANCZOS)
        thumb_buffer = io.BytesIO()
        thumb.save(thumb_buffer, "PNG")
        archive.writestr("Thumbnails/thumbnail.png", thumb_buffer.getvalue())

    return {
        "out": str(out),
        "width": width,
        "height": height,
        "layers": [name for name, _ in prepared],
        "bytes": out.stat().st_size,
    }
