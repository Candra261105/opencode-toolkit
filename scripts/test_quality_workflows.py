"""Package and configured-permission contracts for the curated workflows.

These tests evaluate declared V2 rules, not model behavior or runtime isolation.
"""

from pathlib import Path
import re
import unittest

from test_completion_packages import (
    CREDENTIAL,
    HOME_PATH,
    assert_skill_package_complete,
    manifest_items,
)


ROOT = Path(__file__).resolve().parent.parent
SKILLS = {"toolbox-first", "bug-hunter", "secure-build"}
AGENTS = {"tool-operator", "bug-hunter", "bug-fixer", "secure-build-review"}
COMMANDS = {
    "alat": None,
    "olah-batch": None,
    "hemat-token": None,
    "buru-bug": "bug-hunter",
    "perbaiki-bug": "bug-fixer",
    "verifikasi-bug": "bug-hunter",
    "cek-keamanan": "secure-build-review",
    "cek-rilis": "secure-build-review",
}


def matches(pattern, value):
    expression = re.escape(pattern).replace(r"\*", ".*").replace(r"\?", ".")
    return re.fullmatch(expression, value) is not None


def configured_effect(header, action, resource="*"):
    # V2's base policy allows tools; the last matching agent rule overrides it.
    effect = "allow"
    rules = re.findall(
        r"  - action: (.+)\n    resource: (.+)\n    effect: (allow|deny|ask)",
        header,
    )
    for rule_action, rule_resource, rule_effect in rules:
        if matches(rule_action.strip('"'), action) and matches(
            rule_resource.strip('"'), resource
        ):
            effect = rule_effect
    return effect


class QualityWorkflowTests(unittest.TestCase):
    def document(self, relative):
        path = ROOT / relative
        self.assertTrue(path.is_file(), f"missing published package: {relative}")
        self.assertFalse(path.is_symlink(), relative)
        text = path.read_text()
        self.assertTrue(text.startswith("---\n"), relative)
        parts = text.split("---", 2)
        self.assertEqual(len(parts), 3, relative)
        self.assertRegex(parts[1], r"(?m)^description:\s*\S", relative)
        return text, parts[1]

    def test_manifest_publishes_only_the_approved_workflows(self):
        items = [
            item for item in manifest_items()
            if item.get("batch") == "quality-workflows-2026-12-15"
        ]
        expected = (
            {("skill", name) for name in SKILLS}
            | {("agent", name) for name in AGENTS}
            | {("command", name) for name in COMMANDS}
        )
        self.assertEqual({(item["kind"], item["name"]) for item in items}, expected)
        self.assertEqual(len(items), 15)
        for item in items:
            with self.subTest(item=(item["kind"], item["name"])):
                self.assertEqual(item["origin"], "custom")
                self.assertEqual(item["license"], "MIT")
                self.assertEqual(item["publish_mode"], "copy")
                self.assertEqual(item["status"], "published")

    def test_skills_are_complete_licensed_packages(self):
        indexed = {
            item["name"]: item for item in manifest_items()
            if item.get("kind") == "skill"
        }
        for name in SKILLS:
            with self.subTest(skill=name):
                self.assertTrue(name in indexed, f"missing manifest skill: {name}")
                assert_skill_package_complete(self, indexed[name])

    def test_commands_resolve_to_packaged_agents_and_safe_mode(self):
        for name, agent in COMMANDS.items():
            with self.subTest(command=name):
                _, header = self.document(f"commands/{name}.md")
                if agent is not None:
                    self.assertRegex(header, rf"(?m)^agent: {re.escape(agent)}$")
                    self.document(f"agents/{agent}.md")
                if name in {"buru-bug", "verifikasi-bug", "cek-keamanan", "cek-rilis"}:
                    self.assertRegex(header, r"(?m)^subagent: true$")
                elif name == "perbaiki-bug":
                    self.assertRegex(header, r"(?m)^subagent: false$")

    def test_reviewers_deny_execution_mutation_and_secret_reads(self):
        for name, scanner in (
            ("bug-hunter", "bughunter_bughunter_scan"),
            ("secure-build-review", "appsec_appsec_check"),
        ):
            with self.subTest(agent=name):
                _, header = self.document(f"agents/{name}.md")
                for action in (
                    "edit", "shell", "execute", "subagent", "webfetch",
                    "external_directory", "automation_create",
                ):
                    self.assertEqual(configured_effect(header, action), "deny", action)
                self.assertEqual(configured_effect(header, scanner), "allow")
                self.assertEqual(configured_effect(header, "read", "src/main.py"), "allow")
                for path in (".env", "nested/.env.local", "server.pem", "private.key"):
                    for action in ("read", "grep"):
                        self.assertEqual(
                            configured_effect(header, action, path), "deny", path
                        )

    def test_bug_fixer_requires_shell_approval_and_cannot_edit_secrets(self):
        _, header = self.document("agents/bug-fixer.md")
        self.assertRegex(header, r"(?m)^mode: all$")
        self.assertEqual(configured_effect(header, "edit", "src/main.py"), "allow")
        self.assertEqual(configured_effect(header, "shell"), "ask")
        self.assertEqual(configured_effect(header, "external_directory"), "ask")
        for action in ("execute", "subagent", "webfetch", "automation_create"):
            self.assertEqual(configured_effect(header, action), "deny")
        for path in (".env", "nested/.env.local", "server.pem", "private.key"):
            for action in ("read", "edit", "grep"):
                self.assertEqual(configured_effect(header, action, path), "deny", path)

    def test_tool_operator_gates_execute_and_documents_code_mode_limitation(self):
        _, header = self.document("agents/tool-operator.md")
        self.assertEqual(configured_effect(header, "execute"), "ask")
        self.assertEqual(configured_effect(header, "toolbox_toolbox_run"), "allow")
        self.assertEqual(configured_effect(header, "read", "input.csv"), "ask")
        self.assertEqual(configured_effect(header, "external_directory"), "ask")
        for action in (
            "shell", "edit", "subagent", "webfetch", "appsec_appsec_check",
            "bughunter_bughunter_scan", "automation_create",
        ):
            self.assertEqual(configured_effect(header, action), "deny", action)
        guide = (ROOT / "docs/quality-workflows.md").read_text()
        self.assertIn("tidak dapat dibatasi per namespace", guide)
        self.assertIn("parent/input tepercaya", guide)
        install = (ROOT / "INSTALL.md").read_text()
        self.assertIn("not namespace-scoped", install)
        self.assertIn("trusted parents and inputs", install)

    def test_public_inventory_and_prerequisite_docs_match_manifest(self):
        items = manifest_items()
        published = [item for item in items if item.get("status") == "published"]
        inventory = {
            "custom_skills": sum(
                item.get("kind") == "skill"
                and item.get("origin") == "custom"
                and item.get("publish_mode") == "copy"
                for item in items
            ),
            "third_party_copied": sum(
                item.get("kind") == "skill"
                and item.get("origin") == "third-party"
                and item.get("publish_mode") == "copy"
                for item in items
            ),
            "agents": sum(item.get("kind") == "agent" for item in published),
            "commands": sum(item.get("kind") == "command" for item in published),
            "mcp": sum(item.get("kind") == "mcp" for item in published),
            "plugins": sum(item.get("kind") == "plugin" for item in published),
            "link_only": sum(item.get("publish_mode") == "link-only" for item in items),
            "held": sum(item.get("status") == "held" for item in items),
        }
        self.assertEqual(
            inventory,
            {
                "custom_skills": 12,
                "third_party_copied": 84,
                "agents": 54,
                "commands": 29,
                "mcp": 18,
                "plugins": 10,
                "link_only": 6,
                "held": 79,
            },
        )

        readme = (ROOT / "README.md").read_text()
        self.assertIn("`skills/custom/` | 12 local skills", readme)
        self.assertIn("**Custom skills (12):**", readme)
        self.assertIn(
            "**Agents (54), commands (29), MCP historical template (18), plugin docs (7),",
            readme,
        )
        self.assertIn("[`docs/quality-workflows.md`](docs/quality-workflows.md)", readme)

        guide = ROOT / "docs/quality-workflows.md"
        self.assertTrue(guide.is_file(), "missing quality-workflows guide")
        guide_text = guide.read_text()
        for required in (
            "tidak disertakan",
            "Toolbox MCP",
            "Bug Hunter",
            "AppSec",
            "Superpowers",
            "jangan melanjutkan",
            "bukan bukti",
        ):
            with self.subTest(required=required):
                self.assertIn(required, guide_text)

        install = (ROOT / "INSTALL.md").read_text()
        self.assertIn("## Quality workflows (instructions only)", install)
        self.assertIn("[`docs/quality-workflows.md`](docs/quality-workflows.md)", install)

        attribution = (ROOT / "docs/attribution.md").read_text()
        for name in sorted(SKILLS | AGENTS | set(COMMANDS)):
            with self.subTest(attribution=name):
                self.assertIn(name, attribution)
        self.assertIn("tidak disertakan", attribution)

    def test_package_text_has_no_secrets_private_paths_or_shell_expansion(self):
        paths = (
            [f"skills/custom/{name}/SKILL.md" for name in SKILLS]
            + [f"agents/{name}.md" for name in AGENTS]
            + [f"commands/{name}.md" for name in COMMANDS]
        )
        for relative in paths:
            with self.subTest(path=relative):
                text, _ = self.document(relative)
                self.assertIsNone(CREDENTIAL.search(text))
                self.assertIsNone(HOME_PATH.search(text))
                if relative.startswith("commands/"):
                    self.assertNotRegex(text, r"!\s*`")


if __name__ == "__main__":
    unittest.main()
