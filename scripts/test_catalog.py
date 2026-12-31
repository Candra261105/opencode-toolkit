"""Keep each README table in sync with the public manifest."""
from collections import Counter
from pathlib import Path
import re
import unittest

from test_completion_packages import CREDENTIAL, HOME_PATH, manifest_items


ROOT = Path(__file__).resolve().parents[1]


class CatalogTests(unittest.TestCase):
    def test_catalog_matches_manifest_by_kind(self):
        expected = Counter(
            (item["kind"], item["name"])
            for item in manifest_items() if item["status"] == "published"
        )
        catalog = (ROOT / "README.md").read_text().split("## Complete catalog", 1)[1]
        actual = Counter()
        kinds = {"Skills": "skill", "Agents": "agent", "Commands": "command",
                 "MCP": "mcp", "Plugins": "plugin"}
        for line in catalog.splitlines():
            if line.startswith("### "):
                kind = kinds.get(line.split()[2])
            if line.startswith("| `"):
                match = re.fullmatch(r"\| `([^`]+)` \| ([^|]+) \|", line)
                self.assertIsNotNone(match, line)
                name, description = match.groups()
                self.assertGreater(len(description.strip()), 5, name)
                self.assertNotIn("…", description, name)
                actual[kind, name] += 1
        self.assertEqual(actual, expected)

    def test_refresh_files(self):
        batch = [i for i in manifest_items() if i.get("batch") == "refresh-2026-12-31"]
        self.assertEqual(Counter(i["kind"] for i in batch), {"command": 33, "skill": 32})
        for item in batch:
            name = item["name"]
            if item["kind"] == "skill":
                folder = ROOT / "skills" / item["origin"] / name
                entry = folder / "SKILL.md"
                self.assertIn(f"name: {name}\n", entry.read_text())
                if item["origin"] == "third-party":
                    self.assertIn("MIT License", (folder / "LICENSE").read_text())
                    self.assertIn(item["source"], (folder / "SOURCE.md").read_text())
                files = folder.rglob("*")
            else:
                entry = ROOT / "commands" / (name + ".md")
                files = [entry]
            self.assertIn("description:", entry.read_text().split("---", 2)[1])
            for path in files:
                self.assertFalse(path.is_symlink(), path)
                self.assertNotIn(path.name, {"__pycache__", ".env", ".git", "node_modules"})
                if path.is_file():
                    text = path.read_text()
                    self.assertIsNone(CREDENTIAL.search(text), path)
                    self.assertIsNone(HOME_PATH.search(text), path)
