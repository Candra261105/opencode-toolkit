"""Regression tests for validation of the published repository, not an install."""

from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest


VALIDATOR = Path(__file__).with_name("validate.sh")


class PublishedSkillValidationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(
            prefix="toolkit-validation-", dir="/tmp/opencode"
        )
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        (self.root / "scripts").mkdir()
        shutil.copy2(VALIDATOR, self.root / "scripts/validate.sh")
        (self.root / "LICENSE").write_text("Test fixture license\n")

    def manifest(self, origin="custom", status="published", mode="copy", dest=None):
        destination = dest or "~/.config/opencode/skills/example"
        (self.root / "manifest.yaml").write_text(
            "items:\n"
            "- name: example\n"
            "  kind: skill\n"
            f"  origin: {origin}\n"
            "  license: MIT\n"
            f"  dest: {destination}\n"
            f"  publish_mode: {mode}\n"
            f"  status: {status}\n"
        )

    def package(self, origin="custom"):
        folder = self.root / "skills" / origin / "example"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(
            "---\nname: example\ndescription: Use when testing a package.\n---\n"
        )

    def validate(self):
        return subprocess.run(
            ["bash", str(self.root / "scripts/validate.sh")],
            cwd=self.root,
            capture_output=True,
            text=True,
            check=False,
        )

    def test_packaged_custom_skill_does_not_require_an_installation(self):
        self.manifest()
        self.package()
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_packaged_third_party_skill_does_not_require_an_installation(self):
        self.manifest(origin="third-party")
        self.package(origin="third-party")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_existing_install_destination_cannot_hide_a_missing_package(self):
        installed = self.root / "existing-install"
        installed.mkdir()
        (installed / "SKILL.md").write_text("An installation is not a repo package.\n")
        self.manifest(dest=installed)
        self.assertNotEqual(self.validate().returncode, 0)

    def test_planned_skill_may_be_absent(self):
        self.manifest(status="planned")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_held_skill_may_be_absent(self):
        self.manifest(status="held")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_published_link_only_skill_requires_no_copied_package(self):
        self.manifest(origin="third-party", mode="link-only")
        result = self.validate()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_missing_skill_document_is_rejected(self):
        self.manifest()
        folder = self.root / "skills/custom/example"
        folder.mkdir(parents=True)
        (folder / "README.md").write_text("This is not a skill document.\n")
        self.assertNotEqual(self.validate().returncode, 0)


if __name__ == "__main__":
    unittest.main()
