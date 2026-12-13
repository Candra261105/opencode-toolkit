"""FFmpeg/FFprobe wrappers for video and audio container operations."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .common import CraftError, guard_dir, require_file, require_tool, run


def _ffmpeg() -> str:
    return require_tool("ffmpeg")


def _ffprobe() -> str:
    return require_tool("ffprobe")


def probe(path: Path) -> dict:
    require_file(path)
    proc = run(
        [
            _ffprobe(), "-v", "error", "-show_streams", "-show_format",
            "-of", "json", str(path),
        ],
        timeout=120,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    container = data.get("format", {})
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = container.get("duration") or (video or {}).get("duration") or 0
    fps = 0.0
    if video and video.get("r_frame_rate"):
        try:
            num, den = video["r_frame_rate"].split("/")
            fps = float(num) / float(den or 1)
        except (ValueError, ZeroDivisionError):
            fps = 0.0
    return {
        "path": str(path),
        "duration": round(float(duration), 3),
        "width": int(video.get("width", 0)) if video else 0,
        "height": int(video.get("height", 0)) if video else 0,
        "fps": round(fps, 3),
        "format": container.get("format_name", ""),
        "video_codec": (video or {}).get("codec_name"),
        "audio_codec": (audio or {}).get("codec_name"),
        "has_audio": bool(audio),
        "size_bytes": int(container.get("size", path.stat().st_size)),
    }


def _base() -> list[str]:
    return [_ffmpeg(), "-hide_banner", "-loglevel", "error", "-nostdin", "-n"]


def thumbnail(path: Path, out: Path, time: float = 1.0,
              width: int | None = None) -> dict:
    require_file(path)
    cmd = [*_base(), "-ss", f"{max(0.0, time):.3f}", "-i", str(path)]
    if width:
        cmd += ["-vf", f"scale={width}:-2"]
    cmd += ["-frames:v", "1", "-q:v", "2", str(out)]
    run(cmd, timeout=180)
    if not out.is_file():
        raise CraftError("ffmpeg did not write a thumbnail (seek past end?)")
    return {"out": str(out), "time": time, "width": width}


def trim(path: Path, out: Path, start: float, duration: float,
         copy: bool = False) -> dict:
    require_file(path)
    if duration <= 0:
        raise CraftError("duration must be positive")
    cmd = [*_base(), "-ss", f"{max(0.0, start):.3f}", "-i", str(path),
           "-t", f"{duration:.3f}"]
    if copy:
        cmd += ["-c", "copy", "-avoid_negative_ts", "make_zero"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart"]
    cmd.append(str(out))
    run(cmd, timeout=600)
    return {"out": str(out), "start": start, "duration": duration, "copy": copy}


def extract_audio(path: Path, out: Path) -> dict:
    require_file(path)
    suffix = out.suffix.lower()
    codecs = {
        ".mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
        ".wav": ["-c:a", "pcm_s16le"],
        ".m4a": ["-c:a", "aac", "-b:a", "192k"],
        ".aac": ["-c:a", "aac", "-b:a", "192k"],
        ".flac": ["-c:a", "flac"],
        ".ogg": ["-c:a", "libvorbis", "-q:a", "5"],
        ".opus": ["-c:a", "libopus", "-b:a", "128k"],
    }
    if suffix not in codecs:
        raise CraftError(f"unsupported audio output: {suffix}")
    cmd = [*_base(), "-i", str(path), "-vn", "-sn", "-dn", *codecs[suffix], str(out)]
    run(cmd, timeout=600)
    return {"out": str(out), "codec": codecs[suffix][1], "size_bytes": out.stat().st_size}


def convert(path: Path, out: Path, width: int | None = None,
            crf: int = 20) -> dict:
    require_file(path)
    suffix = out.suffix.lower()
    if suffix in (".mp3", ".wav", ".m4a", ".aac", ".flac", ".ogg", ".opus"):
        return extract_audio(path, out)
    cmd = [*_base(), "-i", str(path)]
    if width:
        cmd += ["-vf", f"scale={width}:-2"]
    if suffix == ".webm":
        cmd += ["-c:v", "libvpx-vp9", "-crf", str(max(0, min(63, crf))),
                "-b:v", "0", "-deadline", "realtime", "-cpu-used", "8",
                "-c:a", "libopus", "-b:a", "128k"]
    else:
        cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf),
                "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                "-pix_fmt", "yuv420p"]
    cmd.append(str(out))
    run(cmd, timeout=900)
    return {"out": str(out), "width": width, "crf": crf,
            "size_bytes": out.stat().st_size}


def frames(path: Path, outdir: Path, fps: float = 1.0,
           width: int | None = None, force: bool = False) -> dict:
    require_file(path)
    if fps <= 0:
        raise CraftError("fps must be positive")
    outdir = guard_dir(outdir, force=force)
    filters = [f"fps={fps:g}"]
    if width:
        filters.append(f"scale={width}:-2")
    run(
        [*_base(), "-i", str(path), "-vf", ",".join(filters),
         "-q:v", "2", str(outdir / "frame-%04d.jpg")],
        timeout=900,
    )
    written = sorted(str(p) for p in outdir.glob("frame-*.jpg"))
    if not written:
        raise CraftError("ffmpeg produced no frames")
    return {"out_dir": str(outdir), "count": len(written), "files": written[:12]}


def gif(path: Path, out: Path, start: float = 0, duration: float = 3,
        fps: int = 12, width: int = 640) -> dict:
    require_file(path)
    if duration <= 0:
        raise CraftError("duration must be positive")
    palette_filter = (
        f"fps={fps},scale={width}:-1:flags=lanczos,split[s0][s1];"
        f"[s0]palettegen=max_colors=192[p];[s1][p]paletteuse=dither=bayer:bayer_scale=4"
    )
    run(
        [*_base(), "-ss", f"{max(0.0, start):.3f}", "-t", f"{duration:.3f}",
         "-i", str(path), "-filter_complex", palette_filter,
         "-loop", "0", str(out)],
        timeout=600,
    )
    return {"out": str(out), "fps": fps, "width": width,
            "duration": duration, "size_bytes": out.stat().st_size}


def contact_sheet(path: Path, out: Path, columns: int = 4, rows: int = 3,
                  width: int = 320) -> dict:
    require_file(path)
    tile = f"fps=1,scale={width}:-1,tile={columns}x{rows}:padding=8:margin=8"
    run(
        [*_base(), "-i", str(path), "-vf", tile, "-frames:v", "1", "-q:v", "2", str(out)],
        timeout=600,
    )
    return {"out": str(out), "columns": columns, "rows": rows}
