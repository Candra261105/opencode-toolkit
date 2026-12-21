#!/usr/bin/env python3
"""Read-only environment check for the local motion/video stack.

Stdlib only. Never installs packages or modifies files. Use --json for machines.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

COMMANDS = ("ffmpeg", "ffprobe", "node", "npm", "python3", "git", "uv")
PACKAGES = ("numpy", "cv2", "skia", "uharfbuzz")
SKILLS = Path.home() / ".config/opencode/skills"
CINETIC_STUDIO = SKILLS / "cinetic-studio"
CINETIC_REMOTION = SKILLS / "cinetic"
OPENMOTION = SKILLS / "openmotion"
VENV_PY = Path.home() / ".local/share/opencode-motion/venv/bin/python"

CORE_SCRIPTS = (
    CINETIC_STUDIO / "scripts/stage.py",
    CINETIC_STUDIO / "scripts/sound.py",
    CINETIC_STUDIO / "scripts/review.py",
    CINETIC_REMOTION / "kit/scripts/new-film.mjs",
)


def run(cmd: list[str], timeout: int = 10) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or p.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as exc:
        return 127, str(exc)


def command_version(name: str) -> dict:
    path = shutil.which(name)
    info = {"found": bool(path), "path": path or None, "version": None}
    if not path:
        return info
    flag = "-version" if name in ("ffmpeg", "ffprobe") else "--version"
    code, out = run([path, flag])
    if code == 0 and out:
        info["version"] = out.splitlines()[0][:160]
    return info


def python_packages(python: str) -> dict[str, bool]:
    code = (
        "import importlib.util, json, sys\n"
        "names = " + repr(list(PACKAGES)) + "\n"
        "print(json.dumps({n: importlib.util.find_spec(n) is not None for n in names}))"
    )
    try:
        p = subprocess.run([python, "-c", code], capture_output=True, text=True, timeout=20)
        if p.returncode == 0:
            return json.loads(p.stdout)
    except (OSError, subprocess.TimeoutExpired, json.JSONDecodeError):
        pass
    return {name: False for name in PACKAGES}


def memory_gib() -> float | None:
    try:
        text = Path("/proc/meminfo").read_text(encoding="utf-8")
        for line in text.splitlines():
            if line.startswith("MemAvailable:"):
                return round(int(line.split()[1]) / 1024 / 1024, 2)
    except (OSError, ValueError, IndexError):
        pass
    return None


def node_major(version: str | None) -> int | None:
    if not version:
        return None
    tail = version.split()[-1].lstrip("v")
    try:
        return int(tail.split(".")[0])
    except (ValueError, IndexError):
        return None


def preflight() -> dict:
    commands = {name: command_version(name) for name in COMMANDS}
    venv_exists = VENV_PY.is_file() and os.access(VENV_PY, os.X_OK)
    packages = {
        "system_python3": python_packages(sys.executable),
        "motion_venv": python_packages(str(VENV_PY)) if venv_exists else {name: False for name in PACKAGES},
    }
    cinetic_scripts = {str(p): p.is_file() for p in CORE_SCRIPTS}
    openmotion_skills = sorted(p.name for p in SKILLS.glob("openmotion*") if (p / "SKILL.md").is_file())
    try:
        usage = shutil.disk_usage(Path.home())
        disk_free_gib = round(usage.free / 1024**3, 2)
    except OSError:
        disk_free_gib = None
    warnings = []
    if not commands["ffmpeg"]["found"] or not commands["ffprobe"]["found"]:
        warnings.append("ffmpeg/ffprobe tidak ditemukan; render dan QA video tidak lengkap.")
    if not commands["node"]["found"]:
        warnings.append("Node.js tidak ditemukan; Remotion kit tidak dapat dipakai.")
    elif (major := node_major(commands["node"]["version"])) is not None and major < 22:
        warnings.append(f"Node.js major {major} < 22; Remotion kit butuh Node 22+.")
    if not venv_exists:
        warnings.append("Venv motion belum ada; buat dengan uv atau gunakan python sistem.")
    missing = [name for name, ok in packages["motion_venv"].items() if not ok]
    if venv_exists and missing:
        warnings.append("Paket venv motion kurang: " + ", ".join(missing))
    if not all(cinetic_scripts.values()):
        warnings.append("Sebagian skrip inti Cinetic tidak ditemukan.")
    if not openmotion_skills:
        warnings.append("Skill OpenMotion tidak ditemukan.")
    if disk_free_gib is not None and disk_free_gib < 5:
        warnings.append(f"Ruang disk tersisa {disk_free_gib} GiB (< 5 GiB).")
    if not commands["git"]["found"]:
        warnings.append("git tidak ditemukan (tidak wajib untuk render).")
    return {
        "platform": platform.platform(),
        "python": sys.version.split()[0],
        "cpus": os.cpu_count(),
        "mem_available_gib": memory_gib(),
        "disk_free_gib": disk_free_gib,
        "commands": commands,
        "python_packages": packages,
        "motion_venv": {"path": str(VENV_PY), "available": venv_exists},
        "cinetic_scripts": cinetic_scripts,
        "openmotion_skills": openmotion_skills,
        "warnings": warnings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only preflight for motion/video stack")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()
    data = preflight()
    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return 0
    print("Motion/Video preflight")
    print(f"  Python {data['python']} | CPU {data['cpus']} | RAM tersedia {data['mem_available_gib']} GiB | disk {data['disk_free_gib']} GiB")
    for name in COMMANDS:
        item = data["commands"][name]
        print(f"  {name}: {'OK' if item['found'] else 'MISSING'}" + (f" ({item['version']})" if item["version"] else ""))
    print("  venv motion:", "OK" if data["motion_venv"]["available"] else "MISSING", "| paket:",
          ", ".join(f"{k}={'OK' if v else 'MISSING'}" for k, v in data["python_packages"]["motion_venv"].items()))
    print("  Cinetic scripts:", "OK" if all(data["cinetic_scripts"].values()) else "INCOMPLETE")
    print("  OpenMotion skills:", len(data["openmotion_skills"]), "terdeteksi")
    if data["warnings"]:
        print("  PERINGATAN:")
        for w in data["warnings"]:
            print("   -", w)
    else:
        print("  Tidak ada peringatan.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
