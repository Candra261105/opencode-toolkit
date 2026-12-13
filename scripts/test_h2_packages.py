"""Check that the H2 release can be installed as complete, attributed packages."""

from pathlib import Path
import re
import unittest
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parent.parent


def h2_items():
    items = []
    for line in (ROOT / "manifest.yaml").read_text().splitlines():
        if line.startswith("- name:"):
            items.append({"name": line.split(":", 1)[1].strip()})
        elif line.startswith("  ") and ":" in line and items:
            key, value = line.strip().split(":", 1)
            items[-1][key] = value.strip()
    return [item for item in items if item.get("batch") == "H2"]


def prose(text, keep_inline=False):
    lines = []
    fence = None
    for line in text.splitlines():
        stripped = line.lstrip()
        if stripped.startswith(("```", "~~~")):
            marker = stripped[:3]
            if fence is None:
                fence = marker
            elif fence == marker:
                fence = None
        elif fence is None:
            lines.append(line)
    text = "\n".join(lines)
    return text if keep_inline else re.sub(r"(`+)(.*?)\1", "", text)


class H2PackageTests(unittest.TestCase):
    def test_all_ten_h2_items_are_published(self):
        items = h2_items()
        self.assertEqual(len(items), 10)
        self.assertTrue(all(item["status"] == "published" for item in items))

    def test_each_h2_item_has_a_complete_skill_document(self):
        for item in h2_items():
            with self.subTest(name=item["name"]):
                document = ROOT / "skills" / item["origin"] / item["name"] / "SKILL.md"
                self.assertTrue(document.is_file(), str(document.relative_to(ROOT)))
                frontmatter = document.read_text().split("---", 2)[1]
                self.assertRegex(frontmatter, r"(?m)^name:\s*" + re.escape(item["name"]) + r"\s*$")
                self.assertRegex(frontmatter, r"(?m)^description:\s*\S")

    def test_h2_reference_links_point_to_packaged_files(self):
        for item in h2_items():
            folder = ROOT / "skills" / item["origin"] / item["name"]
            for document in folder.rglob("*.md"):
                for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", prose(document.read_text())):
                    target = unquote(target.split("#", 1)[0])
                    if not target or "://" in target or target.startswith(("mailto:", "<")):
                        continue
                    with self.subTest(document=str(document.relative_to(ROOT)), target=target):
                        self.assertTrue((document.parent / target).exists())

    def test_h2_contains_no_symlinks_or_python_caches(self):
        for item in h2_items():
            folder = ROOT / "skills" / item["origin"] / item["name"]
            for path in folder.rglob("*"):
                with self.subTest(path=str(path.relative_to(ROOT))):
                    self.assertFalse(path.is_symlink())
                    self.assertNotEqual(path.name, "__pycache__")
                    self.assertNotEqual(path.suffix, ".pyc")

    def test_literal_reference_paths_are_packaged_too(self):
        for item in h2_items():
            folder = ROOT / "skills" / item["origin"] / item["name"]
            for document in folder.rglob("*.md"):
                references = re.findall(
                    r"`(references?/[A-Za-z0-9_./-]+\.md)`",
                    prose(document.read_text(), keep_inline=True),
                )
                for target in set(references):
                    with self.subTest(document=str(document.relative_to(ROOT)), target=target):
                        self.assertTrue((folder / target).is_file())

    def test_upstream_skills_retain_apache_license_and_provenance(self):
        expected = {"impeccable", "playwright-cli", "playwright-trace"}
        items = {item["name"]: item for item in h2_items()}
        for name in expected:
            with self.subTest(name=name):
                self.assertEqual(items[name]["origin"], "third-party")
                self.assertEqual(items[name]["license"], "Apache-2.0")
                folder = ROOT / "skills/third-party" / name
                self.assertIn("Apache License", (folder / "LICENSE").read_text())
                self.assertTrue((folder / "UPSTREAM.md").is_file())
                if name.startswith("playwright-"):
                    self.assertTrue((folder / "NOTICE").is_file())


if __name__ == "__main__":
    unittest.main()
