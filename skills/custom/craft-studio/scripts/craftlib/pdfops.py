"""PDF operations using pypdf (already present in an existing uv environment)."""

from __future__ import annotations

import os
from pathlib import Path

from .common import (
    CraftError,
    MissingDependency,
    guard_output,
    parse_pages,
    require_file,
)


def _pypdf():
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError as exc:
        raise MissingDependency("pypdf is not available") from exc
    return PdfReader, PdfWriter


def _reader(path: Path, password: str | None = None):
    PdfReader, _ = _pypdf()
    reader = PdfReader(str(path))
    if reader.is_encrypted:
        if password is None:
            try:
                reader.decrypt("")
            except Exception:
                pass
        else:
            if reader.decrypt(password) == 0:
                raise CraftError("wrong password for PDF")
    return reader


def info(path: Path) -> dict:
    require_file(path)
    PdfReader, _ = _pypdf()
    try:
        reader = PdfReader(str(path))
    except Exception as exc:
        raise CraftError(f"could not read PDF: {exc}") from exc
    encrypted = bool(reader.is_encrypted)
    if encrypted:
        try:
            reader.decrypt("")
        except Exception:
            pass
    try:
        pages = len(reader.pages)
        rotation = [int(page.rotation or 0) for page in reader.pages]
        metadata = {str(k): str(v) for k, v in (reader.metadata or {}).items()}
    except Exception:
        # A password-protected PDF is still a valid PDF; report what we can.
        pages = None
        rotation = []
        metadata = {}
    return {
        "path": str(path),
        "pages": pages,
        "encrypted": encrypted,
        "rotation": rotation,
        "metadata": metadata,
        "size_bytes": path.stat().st_size,
    }


def merge(paths: list[Path], out: Path) -> dict:
    if len(paths) < 2:
        raise CraftError("merge needs at least two PDF files")
    _, PdfWriter = _pypdf()
    writer = PdfWriter()
    total = 0
    for path in paths:
        require_file(path)
        reader = _reader(path)
        for page in reader.pages:
            writer.add_page(page)
            total += 1
    with out.open("wb") as handle:
        writer.write(handle)
    return {"out": str(out), "pages": total, "inputs": len(paths)}


def split(path: Path, outdir: Path, pages_spec: str | None = None,
          force: bool = False) -> dict:
    from .common import guard_dir

    require_file(path)
    _, PdfWriter = _pypdf()
    reader = _reader(path)
    selected = parse_pages(pages_spec, len(reader.pages))
    outdir = guard_dir(outdir, force=force, inputs=(path,))
    written = []
    for index in selected:
        writer = PdfWriter()
        writer.add_page(reader.pages[index])
        target = guard_output(
            outdir / f"{path.stem}-p{index + 1}.pdf", inputs=(path,), force=force
        )
        with target.open("wb") as handle:
            writer.write(handle)
        written.append(str(target))
    return {"out_dir": str(outdir), "pages": written, "count": len(written)}


def rotate(path: Path, out: Path, degrees: int,
           pages_spec: str | None = None) -> dict:
    require_file(path)
    if degrees % 90 != 0:
        raise CraftError("rotation must be a multiple of 90 degrees")
    _, PdfWriter = _pypdf()
    reader = _reader(path)
    selected = set(parse_pages(pages_spec, len(reader.pages)))
    writer = PdfWriter()
    for index, page in enumerate(reader.pages):
        if index in selected:
            page.rotate(degrees)
        writer.add_page(page)
    with out.open("wb") as handle:
        writer.write(handle)
    return {"out": str(out), "degrees": degrees, "pages_rotated": len(selected)}


def extract(path: Path, out: Path, pages_spec: str | None = None,
            password: str | None = None) -> dict:
    require_file(path)
    reader = _reader(path, password=password)
    selected = parse_pages(pages_spec, len(reader.pages))
    chunks = []
    for index in selected:
        text = reader.pages[index].extract_text() or ""
        chunks.append(text)
    content = "\n\n".join(chunk.strip() for chunk in chunks).strip() + "\n"
    out.write_text(content, encoding="utf-8")
    return {"out": str(out), "pages": len(selected), "chars": len(content)}


def encrypt(path: Path, out: Path, password: str) -> dict:
    require_file(path)
    if not password:
        raise CraftError("password must not be empty")
    reader = _reader(path)
    _, PdfWriter = _pypdf()
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    try:
        writer.encrypt(password, algorithm="RC4-128")
    except Exception:
        writer.encrypt(password)
    with out.open("wb") as handle:
        writer.write(handle)
    return {"out": str(out), "pages": len(reader.pages), "encrypted": True}


def decrypt(path: Path, out: Path, password: str) -> dict:
    require_file(path)
    reader = _reader(path, password=password)
    _, PdfWriter = _pypdf()
    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    with out.open("wb") as handle:
        writer.write(handle)
    return {"out": str(out), "pages": len(reader.pages), "encrypted": False}
