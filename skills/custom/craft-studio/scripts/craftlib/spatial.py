"""Mesh generation (binary STL) and R2000 ASCII DXF drafting."""

from __future__ import annotations

import math
import struct
from pathlib import Path

from .common import CraftError, parse_points

Point = tuple[float, float, float]
Triangle = tuple[Point, Point, Point]


def _sub(a: Point, b: Point) -> Point:
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _cross(a: Point, b: Point) -> Point:
    return (
        a[1] * b[2] - a[2] * b[1],
        a[2] * b[0] - a[0] * b[2],
        a[0] * b[1] - a[1] * b[0],
    )


def _dot(a: Point, b: Point) -> float:
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _normal(tri: Triangle) -> Point:
    normal = _cross(_sub(tri[1], tri[0]), _sub(tri[2], tri[0]))
    length = math.sqrt(_dot(normal, normal))
    if length == 0:
        return (0.0, 0.0, 0.0)
    return (normal[0] / length, normal[1] / length, normal[2] / length)


def _orient(tri: Triangle, center: Point) -> Triangle:
    normal = _normal(tri)
    centroid = tuple(sum(vertex[i] for vertex in tri) / 3 for i in range(3))
    if _dot(normal, _sub(centroid, center)) < 0:
        return (tri[0], tri[2], tri[1])
    return tri


def write_stl(path: Path, triangles: list[Triangle]) -> None:
    with path.open("wb") as handle:
        handle.write(b"craft-studio binary STL".ljust(80, b" "))
        handle.write(struct.pack("<I", len(triangles)))
        for tri in triangles:
            normal = _normal(tri)
            handle.write(struct.pack("<3f", *normal))
            for vertex in tri:
                handle.write(struct.pack("<3f", *vertex))
            handle.write(struct.pack("<H", 0))


def _cube(size: float) -> list[Triangle]:
    s = size
    v = [(x, y, z) for z in (0.0, s) for y in (0.0, s) for x in (0.0, s)]
    # index = z*4 + y*2 + x
    faces = [
        (0, 2, 3, 1),  # bottom
        (4, 5, 7, 6),  # top
        (0, 1, 5, 4),  # front y=0
        (2, 6, 7, 3),  # back y=s
        (0, 4, 6, 2),  # left x=0
        (1, 3, 7, 5),  # right x=s
    ]
    tris: list[Triangle] = []
    center = (s / 2, s / 2, s / 2)
    for a, b, c, d in faces:
        tris.append(_orient((v[a], v[b], v[c]), center))
        tris.append(_orient((v[a], v[c], v[d]), center))
    return tris


def _sphere(radius: float, segments: int, rings: int) -> list[Triangle]:
    tris: list[Triangle] = []
    center = (0.0, 0.0, 0.0)
    grid: list[list[Point]] = []
    for i in range(rings + 1):
        theta = math.pi * i / rings
        row = []
        for j in range(segments):
            phi = 2 * math.pi * j / segments
            row.append((
                radius * math.sin(theta) * math.cos(phi),
                radius * math.sin(theta) * math.sin(phi),
                radius * math.cos(theta),
            ))
        grid.append(row)
    for i in range(rings):
        for j in range(segments):
            j2 = (j + 1) % segments
            p00, p01 = grid[i][j], grid[i][j2]
            p10, p11 = grid[i + 1][j], grid[i + 1][j2]
            if i != 0:
                tris.append(_orient((p00, p10, p11), center))
            if i != rings - 1:
                tris.append(_orient((p00, p11, p01), center))
    return tris


def _cylinder(radius: float, height: float, segments: int) -> list[Triangle]:
    tris: list[Triangle] = []
    center = (0.0, 0.0, height / 2)
    bottom_center = (0.0, 0.0, 0.0)
    top_center = (0.0, 0.0, height)
    for j in range(segments):
        a0 = 2 * math.pi * j / segments
        a1 = 2 * math.pi * (j + 1) / segments
        p0b = (radius * math.cos(a0), radius * math.sin(a0), 0.0)
        p1b = (radius * math.cos(a1), radius * math.sin(a1), 0.0)
        p0t = (p0b[0], p0b[1], height)
        p1t = (p1b[0], p1b[1], height)
        tris.append(_orient((p0b, p1b, p1t), center))
        tris.append(_orient((p0b, p1t, p0t), center))
        tris.append(_orient((bottom_center, p1b, p0b), center))
        tris.append(_orient((top_center, p0t, p1t), center))
    return tris


def _extrude(points: list[tuple[float, float]], height: float) -> list[Triangle]:
    area = 0.0
    for i, (x0, y0) in enumerate(points):
        x1, y1 = points[(i + 1) % len(points)]
        area += x0 * y1 - x1 * y0
    if area < 0:
        points = list(reversed(points))
    cx = sum(x for x, _ in points) / len(points)
    cy = sum(y for _, y in points) / len(points)
    center = (cx, cy, height / 2)
    bottom = [(x, y, 0.0) for x, y in points]
    top = [(x, y, height) for x, y in points]
    bc = (cx, cy, 0.0)
    tc = (cx, cy, height)
    tris: list[Triangle] = []
    n = len(points)
    for i in range(n):
        j = (i + 1) % n
        tris.append(_orient((bc, bottom[j], bottom[i]), center))
        tris.append(_orient((tc, top[i], top[j]), center))
        tris.append(_orient((bottom[i], bottom[j], top[j]), center))
        tris.append(_orient((bottom[i], top[j], top[i]), center))
    return tris


def stl(shape: str, out: Path, size: float = 20.0, height: float | None = None,
        segments: int = 24, rings: int | None = None,
        polygon: str | None = None) -> dict:
    if size <= 0:
        raise CraftError("size must be positive")
    segments = max(6, min(256, segments))
    rings = rings or max(6, segments // 2)
    if shape == "cube":
        triangles = _cube(size)
    elif shape == "sphere":
        triangles = _sphere(size / 2, segments, rings)
    elif shape == "cylinder":
        triangles = _cylinder(size / 2, height or size, segments)
    elif shape == "cone":
        h = height or size
        r = size / 2
        tris: list[Triangle] = []
        center = (0.0, 0.0, h / 2)
        apex = (0.0, 0.0, h)
        base = (0.0, 0.0, 0.0)
        for j in range(segments):
            a0 = 2 * math.pi * j / segments
            a1 = 2 * math.pi * (j + 1) / segments
            p0 = (r * math.cos(a0), r * math.sin(a0), 0.0)
            p1 = (r * math.cos(a1), r * math.sin(a1), 0.0)
            tris.append(_orient((p0, p1, apex), center))
            tris.append(_orient((base, p1, p0), center))
        triangles = tris
    elif shape == "extrude":
        if not polygon:
            raise CraftError("extrude needs --polygon 'x,y;x,y;...'")
        triangles = _extrude(parse_points(polygon), height or size)
    else:
        raise CraftError("shape must be cube, sphere, cylinder, cone, or extrude")
    if not triangles:
        raise CraftError("mesh generation produced no triangles")
    write_stl(out, triangles)
    xs = [v[0] for tri in triangles for v in tri]
    ys = [v[1] for tri in triangles for v in tri]
    zs = [v[2] for tri in triangles for v in tri]
    return {
        "out": str(out),
        "shape": shape,
        "triangles": len(triangles),
        "bbox": [round(min(xs), 4), round(min(ys), 4), round(min(zs), 4),
                 round(max(xs), 4), round(max(ys), 4), round(max(zs), 4)],
        "bytes": out.stat().st_size,
    }


# --------------------------------------------------------------------------- DXF

def _pair(code: int, value: object) -> str:
    return f"{code}\n{value}\n"


def _entity_line(x1: float, y1: float, x2: float, y2: float) -> str:
    return (
        _pair(0, "LINE") + _pair(8, "0")
        + _pair(10, f"{x1:.6f}") + _pair(20, f"{y1:.6f}") + _pair(30, "0.0")
        + _pair(11, f"{x2:.6f}") + _pair(21, f"{y2:.6f}") + _pair(31, "0.0")
    )


def _entity_circle(x: float, y: float, r: float) -> str:
    return (
        _pair(0, "CIRCLE") + _pair(8, "0")
        + _pair(10, f"{x:.6f}") + _pair(20, f"{y:.6f}") + _pair(30, "0.0")
        + _pair(40, f"{r:.6f}")
    )


def _entity_polyline(points: list[tuple[float, float]], closed: bool = True) -> str:
    body = _pair(0, "LWPOLYLINE") + _pair(8, "0") + _pair(90, len(points))
    body += _pair(70, 1 if closed else 0)
    for x, y in points:
        body += _pair(10, f"{x:.6f}") + _pair(20, f"{y:.6f}")
    return body


def _entity_text(x: float, y: float, height: float, text: str) -> str:
    return (
        _pair(0, "TEXT") + _pair(8, "0")
        + _pair(10, f"{x:.6f}") + _pair(20, f"{y:.6f}") + _pair(30, "0.0")
        + _pair(40, f"{height:.6f}") + _pair(1, text.replace("\n", " "))
    )


def dxf(out: Path, lines: list[str] | None = None, circles: list[str] | None = None,
        polygons: list[str] | None = None, texts: list[str] | None = None,
        rects: list[str] | None = None) -> dict:
    lines = lines or []
    circles = circles or []
    polygons = polygons or []
    texts = texts or []
    rects = rects or []
    entities: list[str] = []
    counts = {"line": 0, "circle": 0, "polyline": 0, "text": 0}

    def floats(value: str, count: int, label: str) -> list[float]:
        parts = [part.strip() for part in value.split(",")]
        if len(parts) != count:
            raise CraftError(f"{label} expects {count} numbers separated by commas")
        try:
            return [float(part) for part in parts]
        except ValueError as exc:
            raise CraftError(f"invalid number in {label}: {value!r}") from exc

    for item in lines:
        x1, y1, x2, y2 = floats(item, 4, "--line")
        entities.append(_entity_line(x1, y1, x2, y2))
        counts["line"] += 1
    for item in circles:
        x, y, r = floats(item, 3, "--circle")
        if r <= 0:
            raise CraftError("circle radius must be positive")
        entities.append(_entity_circle(x, y, r))
        counts["circle"] += 1
    for item in polygons:
        entities.append(_entity_polyline(parse_points(item), closed=True))
        counts["polyline"] += 1
    for item in rects:
        x, y, w, h = floats(item, 4, "--rect")
        if w <= 0 or h <= 0:
            raise CraftError("rectangle width/height must be positive")
        entities.append(_entity_polyline(
            [(x, y), (x + w, y), (x + w, y + h), (x, y + h)], closed=True
        ))
        counts["polyline"] += 1
    for item in texts:
        parts = item.split(",", 3)
        if len(parts) != 4:
            raise CraftError("--text expects 'x,y,height,text'")
        try:
            x, y, height = (float(parts[0]), float(parts[1]), float(parts[2]))
        except ValueError as exc:
            raise CraftError("invalid --text coordinates") from exc
        entities.append(_entity_text(x, y, height, parts[3]))
        counts["text"] += 1
    if not entities:
        raise CraftError("no DXF entities requested; use --line/--circle/--polygon/--rect/--text")

    content = ""
    content += _pair(0, "SECTION") + _pair(2, "HEADER")
    content += _pair(9, "$ACADVER") + _pair(1, "AC1015")
    content += _pair(9, "$INSUNITS") + _pair(70, 4)
    content += _pair(0, "ENDSEC")
    content += _pair(0, "SECTION") + _pair(2, "TABLES")
    content += _pair(0, "TABLE") + _pair(2, "LAYER") + _pair(70, 1)
    content += _pair(0, "LAYER") + _pair(2, "0") + _pair(70, 0)
    content += _pair(62, 7) + _pair(6, "CONTINUOUS")
    content += _pair(0, "ENDTAB")
    content += _pair(0, "ENDSEC")
    content += _pair(0, "SECTION") + _pair(2, "ENTITIES")
    content += "".join(entities)
    content += _pair(0, "ENDSEC") + _pair(0, "EOF")
    out.write_text(content, encoding="ascii", errors="replace")
    return {"out": str(out), "entities": counts,
            "total": sum(counts.values()), "bytes": out.stat().st_size}
