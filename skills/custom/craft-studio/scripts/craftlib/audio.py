"""WAV synthesis and a minimal Standard MIDI File writer (stdlib only)."""

from __future__ import annotations

import math
import re
import struct
import wave
from pathlib import Path

from .common import CraftError, require_file, require_tool, run

SAMPLE_RATE = 44100
NOTE_BASE = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def note_frequency(token: str) -> float:
    match = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d+)", token.strip())
    if not match:
        raise CraftError(f"invalid note: {token!r}; use names like C4, F#3, Bb5")
    letter, accidental, octave = match.groups()
    semitone = NOTE_BASE[letter.upper()]
    semitone += 1 if accidental == "#" else -1 if accidental == "b" else 0
    midi = 12 * (int(octave) + 1) + semitone
    return 440.0 * (2 ** ((midi - 69) / 12))


def note_midi(token: str) -> int:
    match = re.fullmatch(r"([A-Ga-g])([#b]?)(-?\d+)", token.strip())
    if not match:
        raise CraftError(f"invalid note: {token!r}")
    letter, accidental, octave = match.groups()
    semitone = NOTE_BASE[letter.upper()]
    semitone += 1 if accidental == "#" else -1 if accidental == "b" else 0
    return 12 * (int(octave) + 1) + semitone


def parse_notes(value: str) -> list[tuple[list[str], float]]:
    events: list[tuple[list[str], float]] = []
    for chunk in value.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        if ":" in chunk:
            name, duration_s = chunk.rsplit(":", 1)
            try:
                duration = float(duration_s)
            except ValueError as exc:
                raise CraftError(f"invalid duration in {chunk!r}") from exc
        else:
            name, duration = chunk, 0.5
        if duration <= 0:
            raise CraftError(f"duration must be positive in {chunk!r}")
        if name.strip().upper() in ("R", "REST", "-"):
            events.append(([], duration))
        else:
            voices = [part.strip() for part in name.split("+") if part.strip()]
            if not voices:
                raise CraftError(f"empty chord in {chunk!r}")
            events.append((voices, duration))
    if not events:
        raise CraftError("no notes supplied")
    return events


def _wave_sample(kind: str, phase: float) -> float:
    phase = phase % 1.0
    if kind == "square":
        return 1.0 if phase < 0.5 else -1.0
    if kind == "triangle":
        return 4.0 * abs(phase - 0.5) - 1.0
    if kind == "saw":
        return 2.0 * phase - 1.0
    return math.sin(2 * math.pi * phase)


def _write_wav(out: Path, samples: list[float], rate: int = SAMPLE_RATE) -> None:
    peak = max((abs(value) for value in samples), default=0.0)
    scale = 0.86 / peak if peak > 0.86 else 1.0
    frames = bytearray()
    for value in samples:
        clipped = max(-1.0, min(1.0, value * scale))
        frames += struct.pack("<h", round(clipped * 32767))
    with wave.open(str(out), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(rate)
        handle.writeframes(bytes(frames))


def synth(notes: str, out: Path, kind: str = "sine", bpm: float | None = None,
          rate: int = SAMPLE_RATE) -> dict:
    events = parse_notes(notes)
    seconds = [(voices, duration * (60.0 / bpm) if bpm else duration)
               for voices, duration in events]
    total = sum(duration for _, duration in seconds)
    samples = [0.0] * round(total * rate)
    cursor = 0
    attack = max(1, round(0.008 * rate))
    release = max(1, round(0.06 * rate))
    for voices, duration in seconds:
        count = round(duration * rate)
        if count <= 0:
            continue
        release_count = min(release, max(1, count // 4))
        for voice in voices:
            frequency = note_frequency(voice)
            for i in range(count):
                phase = frequency * i / rate
                value = _wave_sample(kind, phase)
                if i < attack:
                    value *= i / attack
                remaining = count - i - 1
                if remaining < release_count:
                    value *= remaining / release_count
                samples[cursor + i] += value / max(1, len(voices))
        cursor += count
    if max(samples, default=0.0) == 0 and min(samples, default=0.0) == 0:
        raise CraftError("the requested notes produced silence")
    _write_wav(out, samples, rate=rate)
    return {"out": str(out), "duration": round(total, 3), "wave": kind,
            "samples": len(samples), "rate": rate}


def tone(freq: float, duration: float, out: Path, kind: str = "sine",
         rate: int = SAMPLE_RATE) -> dict:
    if freq <= 0 or duration <= 0:
        raise CraftError("frequency and duration must be positive")
    count = round(duration * rate)
    fade = max(1, min(round(0.01 * rate), count // 10))
    samples = []
    for i in range(count):
        value = _wave_sample(kind, freq * i / rate)
        if i < fade:
            value *= i / fade
        remaining = count - i - 1
        if remaining < fade:
            value *= remaining / fade
        samples.append(value)
    _write_wav(out, samples, rate=rate)
    return {"out": str(out), "frequency": freq, "duration": duration, "wave": kind}


def _vlq(value: int) -> bytes:
    if value < 0:
        value = 0
    buffer = value & 0x7F
    result = bytearray([buffer])
    value >>= 7
    while value:
        buffer = (value & 0x7F) | 0x80
        result.insert(0, buffer)
        value >>= 7
    return bytes(result)


def midi(notes: str, out: Path, bpm: float = 120.0, division: int = 480) -> dict:
    events = parse_notes(notes)
    ticks_per_beat = division
    track = bytearray()
    track += _vlq(0) + b"\xff\x51\x03" + int(round(60_000_000 / bpm)).to_bytes(3, "big")
    track += _vlq(0) + b"\xff\x58\x04\x04\x02\x18\x08"
    tick = 0
    rendered_events: list[tuple[int, bytes]] = []
    for voices, duration in events:
        beats = duration
        for voice in voices:
            pitch = max(0, min(127, note_midi(voice)))
            rendered_events.append((tick, bytes([0x90, pitch, 100])))
        tick += max(1, round(beats * ticks_per_beat))
        for voice in voices:
            pitch = max(0, min(127, note_midi(voice)))
            rendered_events.append((tick, bytes([0x80, pitch, 64])))
    rendered_events.sort(key=lambda item: (item[0], item[1][0] == 0x90))
    previous = 0
    for at, payload in rendered_events:
        track += _vlq(at - previous) + payload
        previous = at
    track += _vlq(1) + b"\xff\x2f\x00"
    header = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ticks_per_beat)
    chunk = b"MTrk" + struct.pack(">I", len(track)) + bytes(track)
    out.write_bytes(header + chunk)
    return {"out": str(out), "bpm": bpm, "events": len(rendered_events),
            "beats": round(sum(duration for _, duration in events), 3)}


def convert(source: Path, out: Path, loudnorm: bool = False) -> dict:
    require_file(source)
    ffmpeg = require_tool("ffmpeg")
    suffix = out.suffix.lower()
    codecs = {
        ".mp3": ["-c:a", "libmp3lame", "-q:a", "2"],
        ".wav": ["-c:a", "pcm_s16le"],
        ".m4a": ["-c:a", "aac", "-b:a", "192k"],
        ".flac": ["-c:a", "flac"],
        ".ogg": ["-c:a", "libvorbis", "-q:a", "5"],
        ".opus": ["-c:a", "libopus", "-b:a", "128k"],
    }
    if suffix not in codecs:
        raise CraftError(f"unsupported audio output: {suffix}")
    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-nostdin", "-n", "-i", str(source)]
    if loudnorm:
        cmd += ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11"]
    cmd += [*codecs[suffix], str(out)]
    run(cmd, timeout=600)
    return {"out": str(out), "loudnorm": loudnorm, "size_bytes": out.stat().st_size}
