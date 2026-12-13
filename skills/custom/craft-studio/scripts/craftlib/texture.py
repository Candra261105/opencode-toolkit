"""Procedural PBR texture sets from tileable FFT noise."""

from __future__ import annotations

import json
from pathlib import Path

from .common import CraftError

TEXTURE_TYPES = ("noise", "marble", "wood", "voronoi")

PALETTES = {
    "noise": ["#1B2A41", "#52667A", "#9BAAB8", "#E4E8EC"],
    "marble": ["#2A2A2A", "#8B8375", "#E8E2D4", "#FCF9F2"],
    "wood": ["#2A160D", "#6B3F22", "#B57945", "#E0B07A"],
    "voronoi": ["#1C1F26", "#565D6B", "#9AA3B2", "#E3E6EC"],
}


def _hex_rgb(value: str) -> tuple[int, int, int]:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def _normalize(array):
    import numpy as np

    low, high = float(array.min()), float(array.max())
    if high - low < 1e-9:
        return np.zeros_like(array)
    return (array - low) / (high - low)


def _fbm(size: int, seed: int, octaves: int = 5):
    import numpy as np

    rng = np.random.default_rng(seed)
    freq_y = np.fft.fftfreq(size)[:, None]
    freq_x = np.fft.fftfreq(size)[None, :]
    radius2 = freq_x ** 2 + freq_y ** 2
    result = np.zeros((size, size), dtype=np.float64)
    amplitude = 1.0
    total = 0.0
    for octave in range(octaves):
        sigma = 2.0 ** (octave + 1)
        gaussian = np.exp(-2 * (np.pi ** 2) * (sigma ** 2) * radius2)
        white = rng.normal(size=(size, size))
        layer = np.fft.ifft2(np.fft.fft2(white) * gaussian).real
        result += amplitude * _normalize(layer)
        total += amplitude
        amplitude *= 0.55
    return _normalize(result / total)


def _voronoi(size: int, seed: int):
    import numpy as np

    rng = np.random.default_rng(seed)
    points = max(8, size // 14)
    px = rng.uniform(0, size, points)
    py = rng.uniform(0, size, points)
    y, x = np.mgrid[0:size, 0:size]
    nearest = np.full((size, size), np.inf)
    second = np.full((size, size), np.inf)
    for cx, cy in zip(px, py):
        dx = np.minimum(np.abs(x - cx), size - np.abs(x - cx))
        dy = np.minimum(np.abs(y - cy), size - np.abs(y - cy))
        distance = np.sqrt(dx * dx + dy * dy)
        closer = distance < nearest
        second = np.where(closer, nearest, np.minimum(second, distance))
        nearest = np.where(closer, distance, nearest)
    edge = _normalize(second - nearest)
    return _normalize(edge * 0.8 + _fbm(size, seed + 1, octaves=4) * 0.2)


def _height(kind: str, size: int, seed: int):
    import numpy as np

    base = _fbm(size, seed)
    y, x = np.mgrid[0:size, 0:size]
    u = x / size
    v = y / size
    if kind == "marble":
        warped = np.sin((u * 5.0 + base * 5.5) * np.pi)
        return _normalize(0.5 + 0.5 * warped)
    if kind == "wood":
        cx, cy = 0.62, 0.48
        dx = np.minimum(np.abs(u - cx), 1 - np.abs(u - cx))
        dy = np.minimum(np.abs(v - cy), 1 - np.abs(v - cy))
        dist = np.sqrt(dx * dx + dy * dy)
        rings = np.sin(dist * 42 + base * 4.0)
        return _normalize(0.5 + 0.5 * rings)
    if kind == "voronoi":
        return _voronoi(size, seed)
    return base


def _colorize(height, palette: list[str]):
    import numpy as np

    stops = np.linspace(0, 1, len(palette))
    colors = np.array([_hex_rgb(color) for color in palette], dtype=np.float64)
    result = np.zeros((*height.shape, 3), dtype=np.float64)
    for channel in range(3):
        result[..., channel] = np.interp(height, stops, colors[:, channel])
    return result.astype(np.uint8)


def _save_gray(array, path: Path) -> None:
    import numpy as np
    from PIL import Image

    Image.fromarray((np.clip(array, 0, 1) * 255).astype(np.uint8), "L").save(path)


def texture_set(outdir: Path, size: int = 512, kind: str = "noise",
                seed: int = 7, normal_strength: float = 2.5) -> dict:
    try:
        import numpy as np
        from PIL import Image
    except ImportError as exc:  # pragma: no cover
        raise CraftError("numpy and Pillow are required for texture generation") from exc
    if kind not in TEXTURE_TYPES:
        raise CraftError(f"texture type must be one of: {', '.join(TEXTURE_TYPES)}")
    if size < 32 or size > 4096:
        raise CraftError("texture size must be between 32 and 4096")

    height = _height(kind, size, seed).astype(np.float64)

    dy, dx = np.gradient(height)
    nx = -dx * normal_strength
    ny = -dy * normal_strength
    nz = np.ones_like(height)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    normal = np.stack([nx / length, ny / length, nz / length], axis=-1)
    normal_rgb = ((normal * 0.5 + 0.5) * 255).astype(np.uint8)

    albedo = _colorize(height, PALETTES[kind])
    roughness = np.clip(0.32 + 0.52 * (1.0 - height), 0, 1)
    ambient = np.clip(1.0 - (1.0 - height) * 0.55, 0, 1)

    outdir.mkdir(parents=True, exist_ok=True)
    Image.fromarray(albedo, "RGB").save(outdir / "albedo.png", "PNG")
    Image.fromarray(normal_rgb, "RGB").save(outdir / "normal.png", "PNG")
    _save_gray(roughness, outdir / "roughness.png")
    _save_gray(height, outdir / "height.png")
    _save_gray(ambient, outdir / "ao.png")
    metadata = {
        "type": kind,
        "size": size,
        "seed": seed,
        "normal_strength": normal_strength,
        "maps": ["albedo.png", "normal.png", "roughness.png", "height.png", "ao.png"],
        "note": "Procedural, tileable approximations generated locally; not a MaterialCraft node graph.",
    }
    (outdir / "material.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return {"out_dir": str(outdir), **metadata}
