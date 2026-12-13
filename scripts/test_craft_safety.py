"""Exercise Craft safety fixes with generated fixtures, never user artifacts."""

import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parent.parent
CRAFT = ROOT / "skills/custom/craft-studio/scripts/craft.py"
PIL_AVAILABLE = importlib.util.find_spec("PIL") is not None
CHROME = (
    shutil.which("google-chrome")
    or shutil.which("chromium")
    or shutil.which("chromium-browser")
)
if not CHROME:
    candidates = sorted(
        Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome"),
        reverse=True,
    )
    CHROME = str(candidates[0]) if candidates else None


@unittest.skipUnless(PIL_AVAILABLE, "Requires an already-installed Pillow")
class CraftSafetyTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(
            prefix="toolkit-craft-safety-", dir="/tmp/opencode"
        )
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.home = self.root / "home"
        self.home.mkdir()

    def run_craft(self, *args, env_extra=None):
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "XDG_CACHE_HOME": str(self.root / "cache"),
            "PYTHONDONTWRITEBYTECODE": "1",
        }
        if CHROME:
            env["CRAFT_CHROME"] = CHROME
        env.update(env_extra or {})
        return subprocess.run(
            [sys.executable, str(CRAFT), *map(str, args)],
            env=env,
            capture_output=True,
            text=True,
            timeout=120,
            check=False,
        )

    def make_image(self, path):
        from PIL import Image

        Image.new("RGB", (64, 64), "#d71921").save(path)

    def assert_input_is_protected(self, source, folder):
        before = source.read_bytes()
        existing = {path.name: path.read_bytes() for path in folder.iterdir()}
        result = self.run_craft("image", "icon", source, "--out-dir", folder, "--force")
        self.assertEqual(source.read_bytes(), before, "Icon generation changed its input")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("same file as input", result.stderr)
        self.assertEqual(
            {path.name: path.read_bytes() for path in folder.iterdir()}, existing
        )

    def test_force_never_overwrites_a_png_input(self):
        folder = self.root / "icons"
        folder.mkdir()
        source = folder / "icon-16.png"
        self.make_image(source)
        self.assert_input_is_protected(source, folder)

    def test_force_never_overwrites_an_ico_input(self):
        folder = self.root / "icons"
        folder.mkdir()
        source = folder / "favicon.ico"
        self.make_image(source)
        self.assert_input_is_protected(source, folder)

    def test_force_never_overwrites_a_hardlinked_input(self):
        source = self.root / "source.png"
        self.make_image(source)
        folder = self.root / "icons"
        folder.mkdir()
        (folder / "icon-16.png").hardlink_to(source)
        self.assert_input_is_protected(source, folder)

    def test_force_still_replaces_unrelated_icon_outputs(self):
        source = self.root / "source.png"
        self.make_image(source)
        before = source.read_bytes()
        folder = self.root / "icons"
        folder.mkdir()
        (folder / "icon-16.png").write_bytes(b"An old output")
        result = self.run_craft("image", "icon", source, "--out-dir", folder, "--force")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(source.read_bytes(), before)
        self.assertEqual(len(list(folder.iterdir())), 8)

    def test_renderer_does_not_disable_file_origin_security(self):
        source = self.root / "document.svg"
        source.write_text(
            '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"/>'
        )
        sample = self.root / "browser-output.png"
        self.make_image(sample)
        arguments = self.root / "browser-arguments.json"
        browser = self.root / "browser-probe"
        browser.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, shutil, sys\n"
            "from pathlib import Path\n"
            "args = sys.argv[1:]\n"
            "Path(os.environ['CRAFT_PROBE_ARGS']).write_text(json.dumps(args))\n"
            "out = next(arg.split('=', 1)[1] for arg in args "
            "if arg.startswith('--screenshot='))\n"
            "shutil.copyfile(os.environ['CRAFT_PROBE_PNG'], out)\n"
        )
        browser.chmod(0o755)
        result = self.run_craft(
            "render", source, "--out", self.root / "render.png",
            "--width", "64", "--height", "64",
            env_extra={
                "CRAFT_CHROME": str(browser),
                "CRAFT_PROBE_ARGS": str(arguments),
                "CRAFT_PROBE_PNG": str(sample),
            },
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        emitted = json.loads(arguments.read_text())
        self.assertFalse(
            any(
                arg.startswith(("--allow-file-access-from-files", "--disable-web-security"))
                for arg in emitted
            ),
            "The renderer passed a browser security-bypass flag",
        )

    def check_file_isolation(self, extension):
        from PIL import Image

        assets = self.root / "assets"
        assets.mkdir()
        sentinel = self.root / "outside-assets.txt"
        sentinel.write_text("CRAFT_PRIVATE_TEST_SENTINEL")
        uri = json.dumps(sentinel.as_uri())
        if extension == "svg":
            start = (
                '<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64">'
                '<rect id="state" width="64" height="64" fill="#0000ff"/>'
            )
            paint = 'document.getElementById("state").setAttribute("fill", color)'
            end = "</svg>"
        else:
            start = (
                '<!doctype html><html><body style="margin:0">'
                '<div id="state" style="width:64px;height:64px;background:#0000ff"></div>'
            )
            paint = 'document.getElementById("state").style.backgroundColor = color'
            end = "</body></html>"
        script = (
            "<script>const paint = color => {" + paint + ";};"
            "const request = new XMLHttpRequest();"
            "request.onload = () => paint(request.responseText === "
            "'CRAFT_PRIVATE_TEST_SENTINEL' ? '#ff0000' : '#0000ff');"
            "request.onerror = () => paint('#00ff00');"
            "try {request.open('GET', " + uri + ");request.send();}"
            "catch (error) {paint('#00ff00');}</script>"
        )
        source = assets / ("document." + extension)
        source.write_text(start + script + end)
        output = self.root / "render.png"
        result = self.run_craft(
            "render", source, "--out", output, "--width", "64", "--height", "64"
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with Image.open(output) as image:
            self.assertEqual(
                image.convert("RGB").getpixel((10, 10)),
                (0, 255, 0),
                "The document could read a separate local sentinel file",
            )
        self.assertEqual(sentinel.read_text(), "CRAFT_PRIVATE_TEST_SENTINEL")

    @unittest.skipUnless(CHROME, "Requires an already-installed Chromium")
    def test_svg_cannot_read_an_unrelated_local_file(self):
        self.check_file_isolation("svg")

    @unittest.skipUnless(CHROME, "Requires an already-installed Chromium")
    def test_html_cannot_read_an_unrelated_local_file(self):
        self.check_file_isolation("html")


if __name__ == "__main__":
    unittest.main()
