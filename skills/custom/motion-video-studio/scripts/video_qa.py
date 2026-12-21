#!/usr/bin/env python3
"""Technical QA for a delivered video using ffprobe/ffmpeg only (stdlib).

Examples:
  video_qa.py out.mp4
  video_qa.py out.mp4 --json
  video_qa.py out.mp4 --loudness --sheet sheet.jpg --accurate
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from pathlib import Path

COLOR_FIELDS = ("color_range", "color_space", "color_transfer", "color_primaries")


def run(cmd: list[str], timeout: int = 120) -> tuple[int, str, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return p.returncode, p.stdout or "", p.stderr or ""
    except FileNotFoundError as exc:
        return 127, "", str(exc)
    except subprocess.TimeoutExpired:
        return 124, "", "timeout"


def parse_rate(value: str | None) -> float | None:
    if not value or value in ("0/0", "N/A"):
        return None
    try:
        return float(Fraction(value))
    except (ValueError, ZeroDivisionError):
        return None


def probe(video: Path, accurate: bool = False) -> tuple[dict | None, str | None]:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        return None, "ffprobe tidak ditemukan"
    cmd = [ffprobe, "-v", "error", "-print_format", "json", "-show_format", "-show_streams"]
    if accurate:
        cmd.insert(1, "-count_frames")
    code, out, err = run(cmd + [str(video)], timeout=180)
    if code != 0:
        return None, (err.strip() or f"ffprobe exit {code}")[:400]
    try:
        return json.loads(out), None
    except json.JSONDecodeError as exc:
        return None, f"output ffprobe tidak valid: {exc}"


def measure_loudness(video: Path) -> dict:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return {"available": False, "reason": "ffmpeg tidak ditemukan"}
    code, _out, err = run(
        [ffmpeg, "-hide_banner", "-nostats", "-i", str(video),
         "-filter_complex", "ebur128=peak=true", "-f", "null", "-"],
        timeout=300,
    )
    if code != 0:
        return {"available": False, "reason": f"ffmpeg exit {code}"}
    tail = err[err.rfind("Summary:"):] if "Summary:" in err else err

    def grab(pattern: str) -> float | None:
        m = re.search(pattern, tail)
        return float(m.group(1)) if m else None

    integrated = grab(r"I:\s*(-?\d+(?:\.\d+)?)\s*LUFS")
    lra = grab(r"LRA:\s*(-?\d+(?:\.\d+)?)\s*LU")
    peak = grab(r"Peak:\s*(-?\d+(?:\.\d+)?)\s*dBFS")
    return {"available": integrated is not None, "integrated_lufs": integrated,
            "lra_lu": lra, "true_peak_dbfs": peak}


def extract_sheet(video: Path, out: Path, frames: int = 12) -> tuple[bool, str]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return False, "ffmpeg tidak ditemukan"
    if out.resolve() == video.resolve():
        return False, "path sheet sama dengan input"
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [ffmpeg, "-v", "error", "-i", str(video), "-f", "null", "-"]
    code, _out, _err = run(cmd, timeout=60)
    if code != 0:
        return False, "ffmpeg tidak dapat membaca video"
    # Derive duration cheaply with ffprobe.
    info, err = probe(video)
    if not info:
        return False, err or "gagal probe"
    duration = float(info.get("format", {}).get("duration") or 0)
    if duration <= 0:
        return False, "durasi tidak diketahui"
    frames = max(1, min(24, frames))
    cols = min(4, frames)
    rows = math.ceil(frames / cols)
    interval = duration / (frames + 1)
    with tempfile.TemporaryDirectory(prefix="video-qa-") as tmp:
        tmpdir = Path(tmp)
        for i in range(frames):
            t = interval * (i + 1)
            target = tmpdir / f"f{i:02d}.jpg"
            code, _out, err = run(
                [ffmpeg, "-v", "error", "-ss", f"{t:.3f}", "-i", str(video),
                 "-frames:v", "1", "-q:v", "3", "-vf", "scale=480:-2", str(target)],
                timeout=60,
            )
            if code != 0 or not target.is_file():
                return False, f"gagal ekstrak frame {i + 1}: {err.strip()[:200]}"
        pattern = str(tmpdir / "f%02d.jpg")
        code, _out, err = run(
            [ffmpeg, "-v", "error", "-y", "-framerate", "1", "-i", pattern,
             "-vf", f"tile={cols}x{rows}:padding=4:margin=4:color=black",
             "-frames:v", "1", "-update", "1", str(out)],
            timeout=120,
        )
        if code != 0 or not out.is_file():
            return False, f"gagal membuat sheet: {err.strip()[:200]}"
    return True, "ok"


def analyze(video: Path, accurate: bool = False, want_loudness: bool = False,
            require_audio: bool = False, expect: str | None = None) -> dict:
    result: dict = {"file": str(video), "exists": video.is_file(), "issues": [], "warnings": []}
    if not video.is_file():
        result["issues"].append("file tidak ditemukan")
        result["ok"] = False
        return result
    try:
        result["size_bytes"] = video.stat().st_size
    except OSError:
        pass
    info, err = probe(video, accurate=accurate)
    if err or not info:
        result["issues"].append(err or "gagal membaca metadata")
        result["ok"] = False
        return result
    fmt = info.get("format") or {}
    streams = info.get("streams") or []
    video_streams = [s for s in streams if s.get("codec_type") == "video"]
    audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
    result["format"] = {k: fmt.get(k) for k in ("format_name", "duration", "size", "bit_rate")}
    result["duration_s"] = float(fmt["duration"]) if fmt.get("duration") else None
    if not video_streams:
        result["issues"].append("tidak ada stream video")
    else:
        v = video_streams[0]
        fps = parse_rate(v.get("avg_frame_rate")) or parse_rate(v.get("r_frame_rate"))
        frames = v.get("nb_frames")
        if accurate and v.get("nb_read_frames") is not None:
            frames = v.get("nb_read_frames")
        frame_count = int(frames) if frames and str(frames).isdigit() else None
        if frame_count is None and fps and result["duration_s"]:
            frame_count = round(fps * result["duration_s"])
        result["video"] = {
            "codec": v.get("codec_name"), "profile": v.get("profile"),
            "width": v.get("width"), "height": v.get("height"),
            "pix_fmt": v.get("pix_fmt"), "fps": round(fps, 4) if fps else None,
            "frame_count": frame_count, "frames_accurate": bool(accurate and v.get("nb_read_frames")),
            "duration_s": float(v["duration"]) if v.get("duration") else None,
            "bit_rate": v.get("bit_rate"),
            **{field: v.get(field) for field in COLOR_FIELDS},
        }
        if (v.get("width") or 0) % 2 or (v.get("height") or 0) % 2:
            result["warnings"].append("dimensi tidak genap; codec yuv420p bisa gagal")
        if expect:
            m = re.fullmatch(r"(\d+)[xX](\d+)", expect.strip())
            if not m:
                result["warnings"].append("format --expect harus WxH")
            elif (v.get("width"), v.get("height")) != (int(m.group(1)), int(m.group(2))):
                result["issues"].append(
                    f"resolusi {v.get('width')}x{v.get('height')} != {m.group(1)}x{m.group(2)}"
                )
        if v.get("codec_name") == "h264" and (fmt.get("format_name") or "").find("mp4") >= 0:
            tags = {f: v.get(f) for f in COLOR_FIELDS}
            tag_text = " ".join(str(x) for x in tags.values())
            if "bt709" not in tag_text:
                result["warnings"].append("tag warna H.264/MP4 belum eksplisit bt709")
    if not audio_streams:
        if require_audio:
            result["issues"].append("tidak ada stream audio")
    else:
        a = audio_streams[0]
        result["audio"] = {
            "codec": a.get("codec_name"), "sample_rate": a.get("sample_rate"),
            "channels": a.get("channels"), "channel_layout": a.get("channel_layout"),
            "duration_s": float(a["duration"]) if a.get("duration") else None,
        }
        if want_loudness:
            result["loudness"] = measure_loudness(video)
    if want_loudness and not audio_streams:
        result["loudness"] = {"available": False, "reason": "tidak ada audio"}
    if result["duration_s"] is not None and result["duration_s"] <= 0:
        result["issues"].append("durasi <= 0")
    result["ok"] = not result["issues"]
    return result


def print_human(result: dict) -> None:
    print(f"Video QA: {result['file']}")
    if result.get("duration_s") is not None:
        print(f"  Durasi: {result['duration_s']:.3f}s | ukuran: {result.get('size_bytes', 0)} byte")
    v = result.get("video")
    if v:
        print(f"  Video: {v.get('codec')} {v.get('width')}x{v.get('height')} @ {v.get('fps')} fps "
              f"| {v.get('frame_count')} frame{' (akurat)' if v.get('frames_accurate') else ''} | {v.get('pix_fmt')}")
        print(f"  Warna: range={v.get('color_range')} space={v.get('color_space')} "
              f"transfer={v.get('color_transfer')} primaries={v.get('color_primaries')}")
    a = result.get("audio")
    if a:
        print(f"  Audio: {a.get('codec')} {a.get('sample_rate')} Hz, {a.get('channels')} ch ({a.get('channel_layout')})")
    else:
        print("  Audio: (tidak ada stream audio)")
    l = result.get("loudness")
    if l:
        if l.get("available"):
            print(f"  Loudness: {l.get('integrated_lufs')} LUFS | LRA {l.get('lra_lu')} LU | true peak {l.get('true_peak_dbfs')} dBFS")
        else:
            print("  Loudness: tidak tersedia -", l.get("reason"))
    for w in result.get("warnings", []):
        print("  PERINGATAN:", w)
    for issue in result.get("issues", []):
        print("  MASALAH:", issue)
    print("  Status:", "OK" if result.get("ok") else "GAGAL")


def main() -> int:
    parser = argparse.ArgumentParser(description="ffprobe/ffmpeg video QA")
    parser.add_argument("video", type=Path)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--accurate", action="store_true", help="hitung frame dengan decode penuh")
    parser.add_argument("--loudness", action="store_true", help="ukur EBU R128 integrated/true peak")
    parser.add_argument("--require-audio", action="store_true")
    parser.add_argument("--expect", help="resolusi yang diharapkan, mis. 1920x1080")
    parser.add_argument("--sheet", type=Path, help="buat contact sheet di path ini")
    parser.add_argument("--frames", type=int, default=12, help="jumlah frame sheet (1-24)")
    args = parser.parse_args()
    result = analyze(
        args.video, accurate=args.accurate, want_loudness=args.loudness,
        require_audio=args.require_audio, expect=args.expect,
    )
    if args.sheet and args.video.is_file():
        ok, msg = extract_sheet(args.video, args.sheet, args.frames)
        result["sheet"] = {"path": str(args.sheet), "ok": ok, "message": msg}
        if not ok:
            result["warnings"].append("contact sheet gagal: " + msg)
        elif not args.json:
            print(f"  Sheet: {args.sheet}")
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_human(result)
    return 0 if result.get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
