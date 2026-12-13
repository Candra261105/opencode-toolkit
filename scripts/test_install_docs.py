"""Run the documented backup recipe against a disposable HOME."""

import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


INSTALL = Path(__file__).resolve().parent.parent / "INSTALL.md"


class DocumentedBackupTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(
            prefix="toolkit-backup-", dir="/tmp/opencode"
        )
        self.addCleanup(self.temporary.cleanup)
        self.home = Path(self.temporary.name) / "home with spaces"
        self.config = self.home / ".config/opencode"
        self.config.mkdir(parents=True)

    def run_backup(self):
        recipe = re.search(
            r"(?ms)^[ \t]*```bash\n(.*?)^[ \t]*```", INSTALL.read_text()
        ).group(1)
        return subprocess.run(
            ["bash", "-c", recipe],
            cwd=self.home,
            env={**os.environ, "HOME": str(self.home)},
            capture_output=True,
            text=True,
            check=False,
        )

    def test_backup_preserves_touched_categories_without_copying_itself(self):
        originals = {
            "skills/example/SKILL.md": "Original skill\n",
            "agents/example.md": "Original agent\n",
            "commands/example.md": "Original command\n",
            "opencode.json": '{"existing": true}\n',
            "opencode.jsonc": "// Original configuration\n{}\n",
        }
        for relative, content in originals.items():
            path = self.config / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        result = self.run_backup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        backups = list(self.config.glob("backup-toolkit-*"))
        self.assertEqual(len(backups), 1)
        for relative, content in originals.items():
            with self.subTest(path=relative):
                self.assertEqual((backups[0] / relative).read_text(), content)
                self.assertEqual((self.config / relative).read_text(), content)
        self.assertFalse(list(backups[0].rglob("backup-toolkit-*")))

    def test_backup_skips_categories_that_are_not_installed(self):
        (self.config / "opencode.json").write_text("{}\n")
        result = self.run_backup()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        backup, = self.config.glob("backup-toolkit-*")
        self.assertEqual((backup / "opencode.json").read_text(), "{}\n")
        self.assertFalse((backup / "skills").exists())

    def test_backup_rejects_a_symlinked_config_file(self):
        original = Path(self.temporary.name) / "external.json"
        original.write_text('{"original": true}\n')
        (self.config / "opencode.json").symlink_to(original)
        result = self.run_backup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(original.read_text(), '{"original": true}\n')
        self.assertFalse(list(self.config.glob("backup-toolkit-*")))

    def test_backup_rejects_a_symlinked_category(self):
        original = Path(self.temporary.name) / "external-skills"
        original.mkdir()
        (original / "SKILL.md").write_text("Original\n")
        (self.config / "skills").symlink_to(original, target_is_directory=True)
        result = self.run_backup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual((original / "SKILL.md").read_text(), "Original\n")
        self.assertFalse(list(self.config.glob("backup-toolkit-*")))

    def test_backup_rejects_nested_symlinks(self):
        original = Path(self.temporary.name) / "external-skill.md"
        original.write_text("Original\n")
        folder = self.config / "skills/example"
        folder.mkdir(parents=True)
        (folder / "SKILL.md").symlink_to(original)
        result = self.run_backup()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(original.read_text(), "Original\n")
        self.assertFalse(list(self.config.glob("backup-toolkit-*")))

    def test_backup_rejects_a_symlinked_config_root(self):
        original = Path(self.temporary.name) / "external-config"
        original.mkdir()
        self.config.rmdir()
        self.config.symlink_to(original, target_is_directory=True)
        result = self.run_backup()
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(list(original.glob("backup-toolkit-*")))


if __name__ == "__main__":
    unittest.main()
