"""Package and license contracts for the motion/video batch (Cinetic + OpenMotion)."""

from pathlib import Path
import json
import re
import unittest
from urllib.parse import unquote

from test_completion_packages import (
    CREDENTIAL,
    HOME_PATH,
    assert_skill_package_complete,
    manifest_items,
    prose,
)


ROOT = Path(__file__).resolve().parent.parent
BATCH = "motion-2026-12-21"
CUSTOM_SKILLS = {"motion-video-studio"}
CINETIC_SKILLS = {"cinetic", "cinetic-studio"}
OPENMOTION_SKILLS = {
    "openmotion",
    "openmotion-design",
    "openmotion-director",
    "openmotion-game",
    "openmotion-media",
    "openmotion-production",
    "openmotion-recreate",
    "openmotion-template-to-video",
    "openmotion-video-to-template",
}
AGENTS = {"motion-video-director"}
COMMANDS = {"motion-video"}
PLUGINS = {"motion-tools-local"}
CINETIC_COMMIT = "ba59853731b5c1a8053fcdc979120f62921ce040"
OPENMOTION_COMMIT = "056d8855a794922838407415eeeec470f2392a02"


def batch_items(kind=None):
    selected = [item for item in manifest_items() if item.get("batch") == BATCH]
    return [item for item in selected if kind is None or item.get("kind") == kind]


class MotionManifestTests(unittest.TestCase):
    def test_manifest_publishes_only_the_approved_motion_batch(self):
        items = batch_items()
        expected = (
            {("skill", name) for name in CUSTOM_SKILLS | CINETIC_SKILLS | OPENMOTION_SKILLS}
            | {("agent", name) for name in AGENTS}
            | {("command", name) for name in COMMANDS}
            | {("plugin", name) for name in PLUGINS}
        )
        self.assertEqual({(item["kind"], item["name"]) for item in items}, expected)
        self.assertEqual(len(items), 15)
        for item in items:
            with self.subTest(item=(item["kind"], item["name"])):
                self.assertEqual(item["publish_mode"], "copy")
                self.assertEqual(item["status"], "published")
                if item["name"] in CINETIC_SKILLS | OPENMOTION_SKILLS:
                    self.assertEqual(item["origin"], "third-party")
                    self.assertEqual(
                        item["license"], "MIT" if item["name"] in CINETIC_SKILLS else "Apache-2.0"
                    )
                else:
                    self.assertEqual(item["origin"], "custom")
                    self.assertEqual(item["license"], "MIT")
                if item["name"] in CINETIC_SKILLS:
                    self.assertIn(f"/{CINETIC_COMMIT}/", item["source"])
                if item["name"] in OPENMOTION_SKILLS:
                    self.assertIn(f"/{OPENMOTION_COMMIT}/", item["source"])

    def test_licenses_and_sources_exist_for_every_skill(self):
        for item in batch_items("skill"):
            folder = ROOT / "skills" / item["origin"] / item["name"]
            with self.subTest(skill=item["name"]):
                self.assertTrue(folder.is_dir(), str(folder))
                if item["origin"] == "custom":
                    license_text = (folder / "LICENSE").read_text()
                    self.assertIn("MIT License", license_text)
                    continue
                license_files = [
                    path for path in folder.iterdir()
                    if path.is_file() and path.name.lower().startswith(("license", "copying"))
                ]
                self.assertTrue(license_files, f"missing LICENSE for {item['name']}")
                license_text = "\n".join(path.read_text(errors="ignore") for path in license_files)
                if item["license"] == "MIT":
                    self.assertIn("MIT License", license_text)
                else:
                    self.assertIn("Apache License", license_text)
                source = (folder / "SOURCE.md").read_text()
                expected_commit = CINETIC_COMMIT if item["name"] in CINETIC_SKILLS else OPENMOTION_COMMIT
                self.assertIn(expected_commit, source)
                if item["name"] == "openmotion-game":
                    self.assertIn("MIT License", (folder / "LICENSE-HIGGSFIELD").read_text())
                    self.assertTrue((folder / "PROVENANCE.md").is_file())


class MotionPackageTests(unittest.TestCase):
    def test_custom_skill_is_complete(self):
        item = next(item for item in manifest_items() if item.get("name") == "motion-video-studio")
        assert_skill_package_complete(self, item)
        folder = ROOT / "skills/custom/motion-video-studio"
        for name in ("motion_preflight.py", "video_qa.py", "test_motion_tools.py"):
            self.assertTrue((folder / "scripts" / name).is_file(), name)
        self.assertIn("motion_preflight", (folder / "SKILL.md").read_text())

    def test_upstream_skill_packages_are_complete_and_pinned(self):
        for item in batch_items("skill"):
            if item["origin"] != "third-party":
                continue
            folder = ROOT / "skills/third-party" / item["name"]
            with self.subTest(skill=item["name"]):
                document = folder / "SKILL.md"
                text = document.read_text(errors="ignore")
                self.assertTrue(text.startswith("---\n"))
                frontmatter = text.split("---", 2)[1]
                self.assertRegex(frontmatter, r"(?m)^name:\s*" + re.escape(item["name"]) + r"\s*$")
                self.assertRegex(frontmatter, r"(?m)^description:\s*\S")
                for path in folder.rglob("*"):
                    self.assertFalse(path.is_symlink(), str(path.relative_to(ROOT)))
                    self.assertNotEqual(path.name, "__pycache__")
                    self.assertNotEqual(path.suffix, ".pyc")
                for path in folder.rglob("*.md"):
                    content = path.read_text(errors="ignore")
                    self.assertIsNone(CREDENTIAL.search(content), str(path.relative_to(ROOT)))
                    self.assertIsNone(HOME_PATH.search(content), str(path.relative_to(ROOT)))
                    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", prose(content)):
                        target = unquote(target.split("#", 1)[0])
                        if not target or "://" in target or target.startswith(("mailto:", "<")):
                            continue
                        if target.endswith("docs/transcripts.md"):
                            # Upstream repo-level doc not included in the skills-only snapshot.
                            continue
                        self.assertTrue(
                            (path.parent / target).exists(),
                            f"{path.relative_to(ROOT)} -> {target}",
                        )

    def test_agent_command_and_plugin_are_packaged(self):
        for kind, path in (
            ("agent", ROOT / "agents/motion-video-director.md"),
            ("command", ROOT / "commands/motion-video.md"),
        ):
            with self.subTest(kind=kind):
                self.assertTrue(path.is_file())
                self.assertFalse(path.is_symlink())
                text = path.read_text()
                self.assertRegex(text.split("---", 2)[1], r"(?m)^description:\s*\S")
                self.assertIsNone(CREDENTIAL.search(text))
                self.assertIsNone(HOME_PATH.search(text))
                self.assertIn("motion-video-studio", text)
        plugin = ROOT / "plugins/motion-tools-local"
        for name in ("index.js", "package.json", "README.md", "LICENSE", "tests/plugin.test.mjs"):
            self.assertTrue((plugin / name).is_file(), name)
        package = json.loads((plugin / "package.json").read_text())
        self.assertEqual(package["name"], "opencode-motion-tools-local")
        readme = (plugin / "README.md").read_text()
        for needle in ("motion_preflight", "video_qa", "node --test"):
            self.assertIn(needle, readme)
        self.assertIn("MIT License", (plugin / "LICENSE").read_text())
        self.assertFalse((plugin / "node_modules").exists())
        for path in plugin.rglob("*"):
            self.assertFalse(path.is_symlink())
            self.assertIsNone(CREDENTIAL.search(path.read_text(errors="ignore")) if path.is_file() else None)
            self.assertIsNone(HOME_PATH.search(path.read_text(errors="ignore")) if path.is_file() else None)

    def test_docs_and_demand_profile_reference_motion_batch(self):
        readme = (ROOT / "README.md").read_text()
        for needle in (
            "docs/motion-video.md",
            "motion-video-studio",
            "cinetic-studio",
            "openmotion",
            "motion-tools-local",
            "### 🧠 Skills (128)",
            "### 🤖 Agents (54)",
            "### ⌨️ Commands / Tools (62)",
            "### 🧩 Plugins (10)",
        ):
            self.assertIn(needle, readme)
        guide = (ROOT / "docs/motion-video.md").read_text()
        for needle in (CINETIC_COMMIT, OPENMOTION_COMMIT, "disabled: true", "OAuth 2.1", "wajib"):
            self.assertIn(needle, guide)
        attribution = (ROOT / "docs/attribution.md").read_text()
        for needle in (CINETIC_COMMIT, OPENMOTION_COMMIT, "Higgsfield", "motion-video-studio"):
            self.assertIn(needle, attribution)
        profiles = (ROOT / "plugins/demand-loader/profiles.js").read_text()
        self.assertRegex(profiles, r"(?s)  motion: \{\s+mcp: \[\],")
        self.assertIn("motion-video-studio", profiles)
        loader_docs = (ROOT / "plugins/demand-loader/README.md").read_text()
        self.assertIn("motion", loader_docs)
        self.assertIn("openmotion", loader_docs)


if __name__ == "__main__":
    unittest.main()
