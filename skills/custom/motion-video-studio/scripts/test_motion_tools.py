#!/usr/bin/env python3
"""Tests for motion_preflight.py and video_qa.py. Run with python3 -B."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable


def run_script(name: str, *args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        [PY, "-B", str(HERE / name), *args],
        capture_output=True, text=True, timeout=180,
    )


class PreflightTests(unittest.TestCase):
    def test_json_shape(self):
        p = run_script("motion_preflight.py", "--json")
        self.assertEqual(p.returncode, 0, p.stderr)
        data = json.loads(p.stdout)
        for key in ("commands", "python_packages", "motion_venv", "cinetic_scripts", "openmotion_skills", "warnings"):
            self.assertIn(key, data)
        self.assertIn("ffmpeg", data["commands"])
        self.assertIn("motion_venv", data["python_packages"])


@unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg/ffprobe not installed")
class VideoQaTests(unittest.TestCase):
    def make_video(self, folder: Path, name: str = "sample.mp4") -> Path:
        out = folder / name
        p = subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "testsrc=size=320x180:rate=24:duration=1.5",
             "-f", "lavfi", "-i", "sine=frequency=440:duration=1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-c:a", "aac", "-shortest", str(out)],
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(p.returncode, 0, p.stderr)
        return out

    def test_qa_metadata_sheet_and_loudness(self):
        with tempfile.TemporaryDirectory(prefix="motion-qa-test-") as tmp:
            folder = Path(tmp)
            video = self.make_video(folder)
            sheet = folder / "sheet.jpg"
            p = run_script("video_qa.py", str(video), "--json", "--loudness", "--sheet", str(sheet), "--accurate")
            self.assertEqual(p.returncode, 0, p.stderr)
            data = json.loads(p.stdout)
            self.assertTrue(data["ok"])
            self.assertEqual(data["video"]["width"], 320)
            self.assertEqual(data["video"]["height"], 180)
            self.assertAlmostEqual(data["video"]["fps"], 24.0, places=2)
            self.assertGreaterEqual(data["video"]["frame_count"], 35)
            self.assertTrue(data["video"]["frames_accurate"])
            self.assertTrue(data["audio"]["channels"] == 1)
            self.assertTrue(data["loudness"]["available"])
            self.assertTrue(sheet.is_file())
            self.assertGreater(sheet.stat().st_size, 1000)

    def test_missing_file_and_expect_mismatch(self):
        with tempfile.TemporaryDirectory(prefix="motion-qa-test-") as tmp:
            folder = Path(tmp)
            missing = run_script("video_qa.py", str(folder / "missing.mp4"), "--json")
            self.assertEqual(missing.returncode, 2)
            self.assertFalse(json.loads(missing.stdout)["ok"])
            video = self.make_video(folder)
            mismatch = run_script("video_qa.py", str(video), "--json", "--expect", "1920x1080")
            self.assertEqual(mismatch.returncode, 2)
            self.assertIn("resolusi", json.loads(mismatch.stdout)["issues"][0])

    def test_sheet_never_overwrites_input(self):
        with tempfile.TemporaryDirectory(prefix="motion-qa-test-") as tmp:
            video = self.make_video(Path(tmp))
            p = run_script("video_qa.py", str(video), "--json", "--sheet", str(video))
            self.assertEqual(p.returncode, 0)
            data = json.loads(p.stdout)
            self.assertFalse(data["sheet"]["ok"])
            self.assertIn("sama dengan input", data["sheet"]["message"])


if __name__ == "__main__":
    unittest.main()
