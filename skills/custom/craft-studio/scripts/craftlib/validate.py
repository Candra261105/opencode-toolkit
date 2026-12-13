"""Artifact validation: signatures, re-open checks, and container structure."""

from __future__ import annotations

import json
import struct
import subprocess
import wave
import zipfile
from pathlib import Path
from xml.etree import ElementTree

from .common import CraftError, ValidationError, fmt_bytes, require_file, require_tool

ZIP_REQUIRED = {
    ".docx": ("[Content_Types].xml", "word/document.xml"),
    ".pptx": ("[Content_Types].xml", "ppt/presentation.xml"),
    ".xlsx": ("[Content_Types].xml", "xl/workbook.xml"),
    ".ora": ("mimetype", "stack.xml"),
}
MEDIA_SUFFIXES = {
    ".mp4": "video", ".mov": "video", ".mkv": "video", ".webm": "video",
    ".avi": "video", ".m4v": "video", ".mp3": "audio", ".m4a": "audio",
    ".aac": "audio", ".flac": "audio", ".ogg": "audio", ".opus": "audio",
}


def _detect(path: Path) -> str:
    suffix = path.suffix.lower()
    with path.open("rb") as handle:
        head = handle.read(32)
    if head.startswith(b"%PDF"):
        return "pdf"
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    if head[:6] in (b"GIF87a", b"GIF89a"):
        return "gif"
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return "wav"
    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "webp"
    if head.startswith(b"PK\x03\x04"):
        if suffix in ZIP_REQUIRED:
            return suffix.lstrip(".")
        return "zip"
    if head.startswith(b"fLaC"):
        return "flac"
    if head.startswith(b"OggS"):
        return "ogg"
    if head[:4] == b"ID3" or (len(head) > 1 and head[0] == 0xFF and head[1] & 0xE0 == 0xE0):
        return "mp3"
    if len(head) >= 12 and head[4:8] == b"ftyp":
        return "mp4"
    if head.startswith(b"\x1aE\xdf\xa3"):
        return "webm"
    if suffix == ".stl":
        return "stl"
    if suffix == ".dxf":
        return "dxf"
    if suffix == ".svg":
        return "svg"
    if suffix == ".json":
        return "json"
    if suffix in MEDIA_SUFFIXES:
        return MEDIA_SUFFIXES[suffix]
    return suffix.lstrip(".") or "unknown"


def _validate_pdf(path: Path, details: dict) -> None:
    pdfinfo = require_tool("pdfinfo")
    proc = subprocess.run(
        [pdfinfo, str(path)], capture_output=True, text=True, timeout=60
    )
    if proc.returncode == 0:
        for line in proc.stdout.splitlines():
            if line.lower().startswith("pages:"):
                details["pages"] = int(line.split(":", 1)[1].strip())
                break
    elif b"/Encrypt" not in path.read_bytes()[:4096]:
        raise ValidationError("pdfinfo cannot read the PDF structure")
    details["encrypted"] = b"/Encrypt" in path.read_bytes()[:4096]


def _validate_zip(path: Path, suffix: str, details: dict) -> None:
    if not zipfile.is_zipfile(path):
        raise ValidationError("not a valid ZIP container")
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
        if bad:
            raise ValidationError(f"corrupt ZIP member: {bad}")
        names = set(archive.namelist())
        details["entries"] = len(names)
        required = ZIP_REQUIRED.get(suffix, ())
        for name in required:
            if name not in names:
                raise ValidationError(f"missing required container entry: {name}")
        if suffix == ".docx":
            document = archive.read("word/document.xml")
            details["document_bytes"] = len(document)
        elif suffix == ".pptx":
            slide_count = sum(1 for name in names
                              if name.startswith("ppt/slides/slide") and name.endswith(".xml"))
            details["slides"] = slide_count
            if slide_count == 0:
                raise ValidationError("PPTX has no slides (ppt/slides/slide*.xml missing)")
        elif suffix == ".ora":
            mimetype = archive.read("mimetype").decode("ascii", "ignore").strip()
            if mimetype != "image/openraster":
                raise ValidationError(f"wrong ORA mimetype: {mimetype!r}")
            details["mimetype"] = mimetype


def _validate_stl(path: Path, details: dict) -> None:
    data = path.read_bytes()
    if len(data) < 84:
        raise ValidationError("STL is shorter than its 84-byte header")
    count = struct.unpack_from("<I", data, 80)[0]
    expected = 84 + count * 50
    if count < 1 or len(data) != expected:
        raise ValidationError(
            f"STL length mismatch: header says {count} triangles "
            f"({expected} bytes), file is {len(data)} bytes"
        )
    details["triangles"] = count


def _validate_dxf(path: Path, details: dict) -> None:
    text = path.read_text(encoding="ascii", errors="ignore")
    if "SECTION" not in text or "ENTITIES" not in text or "EOF" not in text:
        raise ValidationError("DXF is missing SECTION/ENTITIES/EOF markers")
    details["entities"] = text.count("\nLINE\n") + text.count("\nCIRCLE\n") + text.count(
        "\nLWPOLYLINE\n"
    ) + text.count("\nTEXT\n")


def _validate_svg(path: Path, details: dict) -> None:
    try:
        root = ElementTree.fromstring(path.read_text(encoding="utf-8", errors="replace"))
    except ElementTree.ParseError as exc:
        raise ValidationError(f"SVG XML parse error: {exc}") from exc
    tag = root.tag.rsplit("}", 1)[-1].lower()
    if tag != "svg":
        raise ValidationError(f"root element is <{tag}>, not <svg>")
    details["viewBox"] = root.attrib.get("viewBox") or root.attrib.get("width", "")


def _validate_image(path: Path, details: dict) -> None:
    from PIL import Image

    try:
        with Image.open(path) as image:
            image.verify()
        with Image.open(path) as image:
            image.load()
            details.update({"width": image.width, "height": image.height,
                            "mode": image.mode, "format": image.format})
    except Exception as exc:
        raise ValidationError(f"image cannot be decoded: {exc}") from exc


def _validate_wav(path: Path, details: dict) -> None:
    try:
        with wave.open(str(path)) as handle:
            details.update({
                "channels": handle.getnchannels(),
                "rate": handle.getframerate(),
                "frames": handle.getnframes(),
                "duration": round(handle.getnframes() / handle.getframerate(), 3),
            })
    except Exception as exc:
        raise ValidationError(f"WAV cannot be decoded: {exc}") from exc


def _validate_media(path: Path, details: dict) -> None:
    ffprobe = require_tool("ffprobe")
    proc = subprocess.run(
        [ffprobe, "-v", "error", "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, timeout=120,
    )
    if proc.returncode != 0:
        raise ValidationError("ffprobe cannot read this media file")
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise ValidationError("ffprobe returned invalid JSON") from exc
    details["format"] = data.get("format", {}).get("format_name", "")
    details["duration"] = float(data.get("format", {}).get("duration", 0) or 0)


def validate(path: Path) -> dict:
    path = require_file(path)
    size = path.stat().st_size
    if size == 0:
        raise ValidationError("file is empty")
    kind = _detect(path)
    details: dict = {}
    suffix = path.suffix.lower()
    if kind in ("png", "jpeg", "gif", "webp"):
        _validate_image(path, details)
    elif kind == "pdf":
        _validate_pdf(path, details)
    elif kind == "wav":
        _validate_wav(path, details)
    elif kind in ("docx", "pptx", "xlsx", "ora", "zip") or suffix in ZIP_REQUIRED:
        _validate_zip(path, suffix, details)
    elif kind == "stl":
        _validate_stl(path, details)
    elif kind == "dxf":
        _validate_dxf(path, details)
    elif kind == "svg":
        _validate_svg(path, details)
    elif kind == "json":
        try:
            parsed = json.loads(path.read_text(encoding="utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValidationError(f"invalid JSON: {exc}") from exc
        details["type"] = type(parsed).__name__
    elif kind in MEDIA_SUFFIXES.values() or suffix in MEDIA_SUFFIXES:
        _validate_media(path, details)
    else:
        raise ValidationError(
            f"no validator for {suffix or 'extensionless file'}; "
            "supported: images, PDF, WAV, media, DOCX/PPTX/XLSX/ORA, STL, DXF, SVG, JSON"
        )
    return {
        "ok": True,
        "path": str(path),
        "kind": kind,
        "size_bytes": size,
        "size": fmt_bytes(size),
        "details": details,
    }
