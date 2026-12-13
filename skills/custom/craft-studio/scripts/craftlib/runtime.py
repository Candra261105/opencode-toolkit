"""Runtime discovery and Python re-exec for the craft-studio CLI.

The system Python has Pillow but not pypdf/python-pptx/openpyxl/numpy/matplotlib.
Several existing uv cache environments do. Instead of installing anything, the
CLI re-executes itself inside a cached interpreter that already has the modules
a command needs.
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from .common import MissingDependency

CACHE_DIR = Path(
    os.environ.get("XDG_CACHE_HOME", str(Path.home() / ".cache"))
) / "craft-studio"
CACHE_FILE = CACHE_DIR / "runtimes.json"
CACHE_TTL = 7 * 24 * 3600
PROBE_MODULES = [
    "PIL",
    "markdown",
    "pypdf",
    "pptx",
    "openpyxl",
    "numpy",
    "scipy",
    "matplotlib",
    "soundfile",
    "qrcode",
    "lxml",
]


def _candidate_interpreters() -> list[str]:
    candidates: list[str] = []

    def add(path: str | Path) -> None:
        text = str(path)
        if text and os.path.isfile(text) and os.access(text, os.X_OK):
            candidates.append(text)

    add(sys.executable)
    add("/usr/bin/python3")
    add("/usr/bin/python3.12")
    home = Path.home()
    for base in (
        home / ".cache/uv/archive-v0",
        home / ".cache/uv/environments-v2",
        home / ".local/share/uv/tools",
    ):
        if base.is_dir():
            for path in sorted(base.glob("**/bin/python3")):
                add(path)
            for path in sorted(base.glob("**/bin/python3.12")):
                add(path)
    # Deduplicate by absolute path, not realpath: uv venv interpreters are
    # symlinks to a shared base Python but have different site-packages.
    seen: set[str] = set()
    unique: list[str] = []
    for path in candidates:
        key = os.path.abspath(path)
        if key not in seen:
            seen.add(key)
            unique.append(path)
    return unique


def _probe(python: str, modules: list[str], timeout: int = 25) -> list[str]:
    code = (
        "import importlib.util,json;"
        f"mods={modules!r};"
        "print(json.dumps([m for m in mods if importlib.util.find_spec(m)]))"
    )
    try:
        proc = subprocess.run(
            [python, "-c", code], capture_output=True, text=True, timeout=timeout
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    if proc.returncode != 0:
        return []
    try:
        return list(json.loads(proc.stdout))
    except json.JSONDecodeError:
        return []


def _load_cache() -> dict:
    try:
        data = json.loads(CACHE_FILE.read_text())
        if time.time() - float(data.get("probed_at", 0)) < CACHE_TTL:
            return data
    except (OSError, ValueError):
        pass
    return {"probed_at": 0, "interpreters": {}}


def _save_cache(data: dict) -> None:
    try:
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        CACHE_FILE.write_text(json.dumps(data, indent=2))
    except OSError:
        pass


def python_has(python: str, modules: list[str]) -> bool:
    return all(module in _probe(python, [module]) for module in modules)


def find_python(modules: list[str]) -> str | None:
    wanted = sorted(set(modules))
    cache = _load_cache()
    interpreters: dict[str, list[str]] = cache.get("interpreters", {})
    # Prefer a cached interpreter that satisfies the request.
    for python in _candidate_interpreters():
        if python not in interpreters:
            continue
        if all(module in interpreters[python] for module in wanted):
            return python
    for python in _candidate_interpreters():
        found = interpreters.get(python)
        if found is None:
            found = _probe(python, PROBE_MODULES)
            interpreters[python] = found
        if all(module in found for module in wanted):
            cache["interpreters"] = interpreters
            cache["probed_at"] = time.time()
            _save_cache(cache)
            return python
    cache["interpreters"] = interpreters
    cache["probed_at"] = time.time()
    _save_cache(cache)
    return None


def ensure_modules(modules: list[str]) -> None:
    missing = [m for m in modules if importlib.util.find_spec(m) is None]
    if not missing:
        return
    python = find_python(missing)
    if not python:
        raise MissingDependency(
            "no existing Python environment has: "
            + ", ".join(missing)
            + ". Nothing was installed. Install the package or use another command."
        )
    if os.path.abspath(python) == os.path.abspath(sys.executable):
        raise MissingDependency("interpreter is missing modules: " + ", ".join(missing))
    if os.environ.get("CRAFT_REEXEC") == "1":
        raise MissingDependency(
            "re-executed interpreter still lacks: " + ", ".join(missing)
        )
    script = os.environ.get("CRAFT_SCRIPT") or str(Path(sys.argv[0]).resolve())
    env = os.environ.copy()
    env["CRAFT_REEXEC"] = "1"
    env["CRAFT_SCRIPT"] = script
    os.execve(python, [python, script, *sys.argv[1:]], env)


def find_chrome() -> str | None:
    override = os.environ.get("CRAFT_CHROME")
    if override and Path(override).is_file():
        return override
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    home = Path.home()
    candidates = sorted(
        home.glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome"),
        reverse=True,
    )
    for path in candidates:
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    return None


def find_soffice() -> str | None:
    return shutil.which("soffice") or shutil.which("libreoffice")


def find_ffmpeg() -> str | None:
    return shutil.which("ffmpeg")


def find_ffprobe() -> str | None:
    return shutil.which("ffprobe")


def doctor(json_output: bool = False) -> dict:
    from .common import tool

    binaries = {
        "ffmpeg": tool("ffmpeg"),
        "ffprobe": tool("ffprobe"),
        "soffice": find_soffice(),
        "gs": tool("gs"),
        "pdftoppm": tool("pdftoppm"),
        "pdftotext": tool("pdftotext"),
        "pdfinfo": tool("pdfinfo"),
        "tesseract": tool("tesseract"),
        "dcraw": tool("dcraw"),
        "fc-list": tool("fc-list"),
        "fc-match": tool("fc-match"),
        "chrome": find_chrome(),
        "unzip": tool("unzip"),
    }
    environment: list[dict] = []
    seen: set[str] = set()
    for python in _candidate_interpreters():
        key = os.path.abspath(python)
        if key in seen:
            continue
        seen.add(key)
        found = _probe(python, PROBE_MODULES)
        environment.append({"python": python, "modules": found})
    current_modules = {
        module: importlib.util.find_spec(module) is not None for module in PROBE_MODULES
    }
    report = {
        "ok": True,
        "python": sys.executable,
        "modules": current_modules,
        "tools": binaries,
        "chrome": find_chrome(),
        "environments": environment,
        "cache": str(CACHE_FILE),
    }
    if json_output:
        return report
    print(f"Python: {sys.executable}")
    print("Tools:")
    for name, path in binaries.items():
        print(f"  {'ok ' if path else '-- '} {name}: {path or 'not found'}")
    print("Current modules:")
    for name, present in current_modules.items():
        if present:
            print(f"  ok  {name}")
    print("Other interpreters with extra modules:")
    for item in environment:
        extra = [m for m in item["modules"] if not current_modules.get(m)]
        if extra:
            print(f"  {item['python']}: {', '.join(extra)}")
    return report
