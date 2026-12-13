"""Shared helpers for the craft-studio CLI."""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path


class CraftError(Exception):
    exit_code = 2


class MissingDependency(CraftError):
    exit_code = 3


class ValidationError(CraftError):
    exit_code = 4


def require_file(value: str | os.PathLike, label: str = "input") -> Path:
    path = Path(value).expanduser()
    if not path.is_file():
        raise CraftError(f"{label} not found: {path}")
    return path


def guard_output(
    value: str | os.PathLike,
    inputs: tuple[str | os.PathLike, ...] = (),
    force: bool = False,
) -> Path:
    """Return a writable output path, refusing to clobber inputs by default."""
    path = Path(value).expanduser()
    real = os.path.realpath(str(path))
    for item in inputs:
        source = Path(item).expanduser()
        if (os.path.realpath(str(source)) == real
                or (path.exists() and source.exists() and os.path.samefile(path, source))):
            raise CraftError(
                f"output is the same file as input: {path}; choose a new path"
            )
    if path.is_symlink():
        if not force:
            raise CraftError(f"output exists (symlink): {path}; use --force")
        path.unlink()
    if path.exists():
        if path.is_dir():
            raise CraftError(f"output is a directory: {path}")
        if not force:
            raise CraftError(f"output exists: {path}; use --force to replace it")
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def guard_dir(
    value: str | os.PathLike,
    force: bool = False,
    inputs: tuple[str | os.PathLike, ...] = (),
) -> Path:
    path = Path(value).expanduser()
    real = os.path.realpath(str(path))
    for item in inputs:
        if os.path.realpath(str(Path(item).expanduser())) == real:
            raise CraftError(f"output directory is the input path: {path}")
    if path.exists():
        if not path.is_dir():
            raise CraftError(f"output exists and is not a directory: {path}")
        if any(path.iterdir()) and not force:
            raise CraftError(
                f"output directory is not empty: {path}; use --force to add files"
            )
    path.mkdir(parents=True, exist_ok=True)
    return path


def run(
    cmd: list[str | os.PathLike],
    timeout: int = 600,
    input_text: str | None = None,
    env: dict[str, str] | None = None,
) -> subprocess.CompletedProcess:
    argv = [str(part) for part in cmd]
    proc = subprocess.run(
        argv,
        capture_output=True,
        text=True,
        timeout=timeout,
        input=input_text,
        env=env,
    )
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "").strip()
        raise CraftError(f"command failed ({Path(argv[0]).name}): {detail[-2000:]}")
    return proc


def tail(text: str, limit: int = 2000) -> str:
    text = (text or "").strip()
    return text[-limit:]


def parse_size(value: str) -> tuple[int, int]:
    match = re.fullmatch(r"\s*(\d+)\s*[xX×]\s*(\d+)\s*", value)
    if not match:
        raise CraftError(f"invalid size: {value!r}; expected WIDTHxHEIGHT")
    width, height = int(match.group(1)), int(match.group(2))
    if width < 1 or height < 1:
        raise CraftError("size must be positive")
    return width, height


def parse_box(value: str) -> tuple[int, int, int, int]:
    parts = [part.strip() for part in value.split(",")]
    if len(parts) != 4:
        raise CraftError("invalid box; expected LEFT,TOP,RIGHT,BOTTOM")
    try:
        left, top, right, bottom = (int(part) for part in parts)
    except ValueError as exc:
        raise CraftError("box values must be integers") from exc
    if right <= left or bottom <= top:
        raise CraftError("box right/bottom must be greater than left/top")
    return left, top, right, bottom


def parse_pages(spec: str | None, total: int) -> list[int]:
    """Parse 1-based ranges like '1-3,5' into 0-based page indexes."""
    if not spec:
        return list(range(total))
    pages: list[int] = []
    for chunk in spec.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if "-" in chunk:
            start_s, end_s = chunk.split("-", 1)
            start, end = int(start_s), int(end_s)
        else:
            start = end = int(chunk)
        if start < 1 or end < start or end > total:
            raise CraftError(f"page range out of bounds: {chunk} (document has {total})")
        pages.extend(range(start - 1, end))
    if not pages:
        raise CraftError("no pages selected")
    return pages


def parse_points(value: str) -> list[tuple[float, float]]:
    points: list[tuple[float, float]] = []
    for chunk in value.split(";"):
        chunk = chunk.strip()
        if not chunk:
            continue
        parts = [part.strip() for part in chunk.split(",")]
        if len(parts) != 2:
            raise CraftError(f"invalid point: {chunk!r}; expected X,Y")
        try:
            points.append((float(parts[0]), float(parts[1])))
        except ValueError as exc:
            raise CraftError(f"invalid point: {chunk!r}") from exc
    if len(points) < 3:
        raise CraftError("polygon needs at least three points")
    return points


def fmt_bytes(size: int) -> str:
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.1f} {unit}" if unit != "B" else f"{int(value)} B"
        value /= 1024
    return f"{size} B"


def slug(value: str, fallback: str = "output") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "-", value.strip()).strip("-._")
    return cleaned or fallback


def print_json(data: object) -> None:
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str))


def tool(name: str) -> str | None:
    return shutil.which(name)


def require_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        raise MissingDependency(
            f"required tool not found in PATH: {name}. Install it or use another command."
        )
    return path
