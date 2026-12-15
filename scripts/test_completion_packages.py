"""Completion tests for the accelerated H3-H7 publication."""

from pathlib import Path
import re
import unittest
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parent.parent
HOME_PATH = re.compile(r"/home/[^/\s]+/")
CREDENTIAL = re.compile(
    r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|\bsk-[A-Za-z0-9_-]{10,}|"
    r"Bearer [A-Za-z0-9._-]{10,}|AKIA[0-9A-Z]{12,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
)


def manifest_items():
    items = []
    for line in (ROOT / "manifest.yaml").read_text().splitlines():
        if line.startswith("- name:"):
            items.append({"name": line.split(":", 1)[1].strip()})
        elif line.startswith("  ") and ":" in line and items:
            key, value = line.strip().split(":", 1)
            items[-1][key] = value.strip()
    return items


def items_for(batch, publish_mode=None):
    selected = [item for item in manifest_items() if item.get("batch") == batch]
    if publish_mode is not None:
        selected = [item for item in selected if item.get("publish_mode") == publish_mode]
    return selected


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


def assert_skill_package_complete(case, item):
    folder = ROOT / "skills" / item["origin"] / item["name"]
    document = folder / "SKILL.md"
    case.assertTrue(document.is_file(), str(document.relative_to(ROOT)))
    frontmatter = document.read_text().split("---", 2)[1]
    case.assertRegex(frontmatter, r"(?m)^name:\s*" + re.escape(item["name"]) + r"\s*$")
    case.assertRegex(frontmatter, r"(?m)^description:\s*\S")

    licenses = [
        path for path in folder.iterdir()
        if path.is_file() and path.name.lower().startswith(("license", "copying"))
    ]
    case.assertTrue(licenses, f"missing LICENSE for {item['name']}")
    license_text = "\n".join(path.read_text(errors="ignore") for path in licenses)
    declared = item.get("license", "")
    if declared.startswith("Apache-2.0"):
        case.assertIn("Apache License", license_text)
    elif declared.startswith("MIT"):
        case.assertIn("MIT License", license_text)
    else:
        case.fail(f"unsupported declared license for {item['name']}: {declared}")

    for path in folder.rglob("*"):
        case.assertFalse(path.is_symlink(), str(path.relative_to(ROOT)))
        case.assertNotEqual(path.name, "__pycache__")
        case.assertNotEqual(path.suffix, ".pyc")

    for path in folder.rglob("*.md"):
        content = path.read_text(errors="ignore")
        case.assertIsNone(CREDENTIAL.search(content), str(path.relative_to(ROOT)))
        case.assertIsNone(HOME_PATH.search(content), str(path.relative_to(ROOT)))
        for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", prose(content)):
            target = unquote(target.split("#", 1)[0])
            if not target or "://" in target or target.startswith(("mailto:", "<")):
                continue
            case.assertTrue(
                (path.parent / target).exists(),
                f"{path.relative_to(ROOT)} -> {target}",
            )
        for line in prose(content, keep_inline=True).splitlines():
            targets = re.findall(r"`((?:references?|scripts?)/[A-Za-z0-9_./-]+)`", line)
            if not targets:
                continue
            named_siblings = []
            for token in re.findall(r"`([A-Za-z0-9][A-Za-z0-9_-]*)`", line):
                sibling = folder.parent / token
                if sibling.is_dir() and sibling != folder:
                    named_siblings.append(sibling)
            for target in set(targets):
                candidates = [folder / target] + [sibling / target for sibling in named_siblings]
                case.assertTrue(
                    any(candidate.exists() for candidate in candidates),
                    f"{path.relative_to(ROOT)} -> literal {target}",
                )


class H3PackageTests(unittest.TestCase):
    def test_h3_copy_items_are_published(self):
        items = items_for("H3", "copy")
        self.assertEqual(len(items), 9)
        self.assertTrue(all(item["status"] == "published" for item in items))

    def test_h3_copy_items_are_complete(self):
        for item in items_for("H3", "copy"):
            with self.subTest(name=item["name"]):
                assert_skill_package_complete(self, item)

    def test_h3_link_only_items_are_documented_not_copied(self):
        items = items_for("H3", "link-only")
        self.assertEqual(len(items), 6)
        self.assertTrue(all(item["status"] == "published" for item in items))
        attribution = (ROOT / "docs/attribution.md").read_text()
        for item in items:
            with self.subTest(name=item["name"]):
                self.assertIn(item["name"], attribution)
                self.assertFalse((ROOT / "skills/third-party" / item["name"]).exists())


class H4PackageTests(unittest.TestCase):
    def test_h4_copy_skills_are_published(self):
        items = items_for("H4", "copy")
        skills = [item for item in items if item.get("kind") == "skill"]
        self.assertEqual(len(skills), 9)
        self.assertTrue(all(item["status"] == "published" for item in skills))

    def test_h4_copy_skills_are_complete(self):
        for item in items_for("H4", "copy"):
            if item.get("kind") != "skill":
                continue
            with self.subTest(name=item["name"]):
                assert_skill_package_complete(self, item)

    def test_h4_agents_and_commands_are_published(self):
        agents = [item for item in items_for("H4", "copy") if item.get("kind") == "agent"]
        commands = [item for item in items_for("H4", "copy") if item.get("kind") == "command"]
        self.assertEqual(len(agents), 12)
        self.assertEqual(len(commands), 6)
        self.assertTrue(all(item["status"] == "published" for item in agents + commands))
        for kind, folder in (("agent", "agents"), ("command", "commands")):
            expected = {
                f"{item['name']}.md" for item in manifest_items()
                if item.get("kind") == kind
                and item.get("status") == "published"
                and item.get("publish_mode") == "copy"
            }
            self.assertEqual(
                {path.name for path in (ROOT / folder).glob("*.md")}, expected
            )
        for item in agents + commands:
            folder = "agents" if item["kind"] == "agent" else "commands"
            path = ROOT / folder / f"{item['name']}.md"
            with self.subTest(path=str(path.relative_to(ROOT))):
                self.assertTrue(path.is_file())
                self.assertFalse(path.is_symlink())
                content = path.read_text(errors="ignore")
                self.assertIsNone(CREDENTIAL.search(content))
                self.assertIsNone(HOME_PATH.search(content))


import json


class H5TemplateTests(unittest.TestCase):
    def test_h5_items_are_published(self):
        items = items_for("H5")
        self.assertEqual(len(items), 25)
        self.assertTrue(all(item["status"] == "published" for item in items))

    def test_sanitized_mcp_template_is_valid_and_private_path_free(self):
        path = ROOT / "mcp/opencode.mcp.example.json"
        self.assertTrue(path.is_file())
        text = path.read_text()
        data = json.loads(text)
        servers = data["mcp"]["servers"]
        expected = {item["name"] for item in items_for("H5") if item.get("kind") == "mcp"}
        self.assertEqual(set(servers), expected)
        self.assertEqual(len(servers), 18)
        self.assertIn("timeout", data["mcp"])
        self.assertIsNone(CREDENTIAL.search(text))
        self.assertIsNone(HOME_PATH.search(text.replace("${HOME}/", "")))
        self.assertNotIn("ikandi" + "linux", text)

    def test_plugin_docs_list_all_plugins_and_forbid_cache_copying(self):
        items = [item for item in items_for("H5") if item.get("kind") == "plugin"]
        self.assertEqual(len(items), 7)
        docs = (ROOT / "plugins/README.md").read_text()
        for item in items:
            with self.subTest(plugin=item["name"]):
                self.assertIn(item["name"], docs)
        self.assertIn("${HOME}", docs)
        self.assertRegex(docs, r"(?i)do not (copy|install from).*cache|jangan salin.*cache")


class FinalReleaseTests(unittest.TestCase):
    def test_every_non_held_manifest_item_is_published(self):
        items = manifest_items()
        held = [item for item in items if item.get("status") == "held"]
        self.assertEqual([item["name"] for item in held], ["frontend-design"])
        self.assertTrue(
            all(item["status"] == "published" for item in items if item["name"] != "frontend-design")
        )
        self.assertFalse((ROOT / "skills/third-party/frontend-design").exists())
        self.assertFalse((ROOT / "skills/custom/frontend-design").exists())

    def test_readme_has_no_publication_status_block(self):
        readme = (ROOT / "README.md").read_text()
        self.assertNotIn("sedang diterbitkan bertahap", readme)
        self.assertNotIn("Selesai diterbitkan", readme)
        self.assertNotIn("roadmap-7-days", readme)

    def test_roadmap_file_is_removed(self):
        self.assertFalse((ROOT / "docs/roadmap-7-days.md").exists())


import tarfile


class FinalReviewFixTests(unittest.TestCase):
    def test_shadcn_archive_has_upstream_mit_notice(self):
        folder = ROOT / "skills/third-party/building-web-artifacts"
        notice = folder / "scripts/shadcn-components.LICENSE.txt"
        self.assertTrue(notice.is_file())
        text = notice.read_text()
        self.assertIn("MIT License", text)
        self.assertIn("Copyright (c) 2023 shadcn", text)
        self.assertIn("shadcn", (ROOT / "docs/attribution.md").read_text())
        archive = folder / "scripts/shadcn-components.tar.gz"
        with tarfile.open(archive) as bundle:
            members = [member for member in bundle.getmembers() if member.isfile()]
            self.assertGreater(len(members), 0)
            for member in members:
                handle = bundle.extractfile(member)
                if handle is None:
                    continue
                content = handle.read().decode("utf-8", errors="ignore")
                self.assertIsNone(CREDENTIAL.search(content), member.name)
                self.assertIsNone(HOME_PATH.search(content), member.name)

    def test_every_canvas_font_family_has_ofl(self):
        fonts = ROOT / "skills/third-party/designing-canvas-art/canvas-fonts"
        styles = r"(Regular|Bold|Italic|BoldItalic|Medium|Light|SemiBold|Black|Thin|ExtraLight|ExtraBold)"
        families = {
            re.sub(rf"-{styles}\.ttf$", "", path.name)
            for path in fonts.glob("*.ttf")
        }
        self.assertGreater(len(families), 20)
        for family in families:
            with self.subTest(family=family):
                ofl = fonts / f"{family}-OFL.txt"
                self.assertTrue(ofl.is_file(), f"missing OFL for {family}")
                self.assertIn("SIL OPEN FONT LICENSE", ofl.read_text(errors="ignore"))

    def test_mcp_template_has_no_author_specific_browser_path(self):
        template = ROOT / "mcp/opencode.mcp.example.json"
        text = template.read_text()
        self.assertNotIn("--executable-path", text)
        self.assertNotIn("chromium-1255", text)
        data = json.loads(text)
        command = data["mcp"]["servers"]["playwright"]["command"]
        self.assertEqual(command[:3], ["npx", "-y", "@playwright/mcp@latest"])

    def test_profile_maintenance_no_longer_describes_stats_cards(self):
        guide = (ROOT / "docs/profile-maintenance.md").read_text()
        self.assertNotIn("github-readme-stats", guide)
        self.assertNotIn("kartu statistik", guide)

    def test_install_docs_cover_companion_skills_and_sqlite_db_path(self):
        install = (ROOT / "INSTALL.md").read_text()
        self.assertIn("designing-user-experience", install)
        self.assertIn("commands/craft.md", install)
        self.assertIn("--db-path", install)

    def test_published_plans_do_not_contain_local_username(self):
        plans = ROOT / "docs/superpowers/plans"
        for path in plans.glob("*.md"):
            with self.subTest(path=path.name):
                self.assertNotIn("ikandi" + "linux", path.read_text())

    def test_attribution_pins_osmontero_clone_commit(self):
        attribution = (ROOT / "docs/attribution.md").read_text()
        self.assertIn("3478280631435fcb9e2d85c5f053f8e8e64364b8", attribution)


if __name__ == "__main__":
    unittest.main()
