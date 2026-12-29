"""Batch contracts for the 2026-12-16 local backlog publication."""

from pathlib import Path
import unittest

from test_completion_packages import CREDENTIAL, HOME_PATH, manifest_items


ROOT = Path(__file__).resolve().parent.parent
BATCH = "backlog-2026-12-16"
LICENSED_SKILLS = {'design-taste-frontend': 'MIT', 'ui-styling': 'Apache-2.0', 'ui-ux-pro-max': 'MIT', 'esphome': 'MIT', 'claude-api': 'Apache-2.0', 'hallmark': 'MIT', 'pptx': 'Apache-2.0', 'xlsx': 'Apache-2.0', 'docx': 'Apache-2.0', 'node-red': 'MIT', 'skill-creator': 'Apache-2.0', 'rust-best-practices': 'MIT', 'unsafe-rust-review': 'Apache-2.0', 'rust-architect': 'MIT', 'rust-review': 'MIT', 'design-anatomy': 'MIT', 'idiomatic-rust': 'BSD-3-Clause', 'rust-api-design': 'BSD-3-Clause', 'rust-port': 'MIT', 'setup-rust-skills': 'BSD-3-Clause', 'rust-code-review': 'BSD-3-Clause', 'port-to-rust': 'BSD-3-Clause', 'zero-jank-scroll': 'MIT', 'rust-errors': 'BSD-3-Clause', 'ownership-not-clone': 'BSD-3-Clause', 'type-driven-design': 'BSD-3-Clause', 'rust-testing': 'BSD-3-Clause', 'internal-comms': 'Apache-2.0', 'animate': 'MIT', 'port-from-python': 'BSD-3-Clause', 'rust-supply-chain': 'BSD-3-Clause', 'port-from-typescript': 'BSD-3-Clause', 'setup-rust-ci': 'BSD-3-Clause', 'rust-skills-map': 'BSD-3-Clause', 'port-from-c': 'BSD-3-Clause', 'gsap-core': 'MIT', 'port-from-cpp': 'BSD-3-Clause', 'port-from-java': 'BSD-3-Clause', 'unsafe-rust': 'BSD-3-Clause', 'port-from-go': 'BSD-3-Clause', 'async-rust': 'BSD-3-Clause', 'rust-performance': 'BSD-3-Clause', 'rust-docs': 'BSD-3-Clause', 'rust-macros': 'BSD-3-Clause', 'setup-rust-pre-commit': 'BSD-3-Clause', 'rust-ffi': 'BSD-3-Clause', 'rust-concurrency': 'BSD-3-Clause', 'rust-serde': 'BSD-3-Clause', 'rust-observability': 'BSD-3-Clause', 'find-skills': 'MIT', 'baseline-ui': 'MIT'}
HELD_SKILLS = ['slack-gif-creator', '3dviz-pro-max', 'ai-check', 'airflow-dag-patterns', 'animation', 'animation-vocabulary', 'api-contracts', 'architecture-patterns', 'asset-optimization', 'banner-design', 'blender-director', 'blender-modeler', 'brand', 'caveman', 'claude-code-setup', 'colab-cloud-compute', 'css-tailwind', 'data-quality-frameworks', 'data-storytelling', 'design', 'design-system', 'design-system-patterns', 'docs-readme', 'export-pipeline', 'file-conversion', 'find-animation-opportunities', 'fixing-motion-performance', 'fullstack-router', 'git-workflow', 'go-backend', 'godot-gdscript-patterns', 'gsap-frameworks', 'gsap-performance', 'gsap-plugins', 'gsap-react', 'gsap-scrolltrigger', 'gsap-timeline', 'gsap-utils', 'ha-dashboard-design', 'home-assistant', 'humanize', 'humanize-code', 'improve-animations', 'improve-ui', 'interaction-design', 'java-spring', 'kpi-dashboard-design', 'lighting', 'materials', 'ml-pipeline-workflow', 'mql5-compile-errors', 'mql5-ea', 'mql5-patterns', 'mql5-strategy-intake', 'mt5-backtest-report', 'node-backend', 'php-laravel', 'prompt-engineering-patterns', 'python-fastapi', 'quant-backtest', 'rag-implementation', 'react-nextjs', 'responsive-design', 'review-animations', 'rigging', 'risk-metrics-calculation', 'rust-core', 'slides', 'sql-database', 'testing-playwright', 'trading-risk', 'typescript-strict', 'unity-ecs-patterns', 'uv-package-manager', 'visual-design-foundations', 'wcag-audit-patterns', 'wokwi-simulator']
AGENTS = ['3d-artist', 'accessibility-expert', 'ai-engineer', 'arm-cortex-expert', 'business-analyst', 'cloud-architect', 'data-engineer', 'data-scientist', 'debugger', 'deployment-engineer', 'docs-architect', 'document-specialist', 'ea-builder', 'fintech-engineer', 'frontend-craft-lead', 'frontend-developer', 'fullstack-builder', 'game-developer', 'humanizer', 'iot-engineer', 'legal-advisor', 'mcp-developer', 'mermaid-expert', 'ml-engineer', 'mobile-developer', 'performance-engineer', 'planner', 'quant-analyst', 'research-analyst', 'reviewer', 'risk-manager', 'security-auditor', 'seo-specialist', 'tester', 'ui-designer', 'unity-developer']
COMMANDS = ['ai-check', 'backtest', 'cari-skill', 'caveman', 'commit', 'debug', 'docs', 'handoff', 'humanize', 'humanize-code', 'scaffold', 'testgen']
LICENSE_SNIPPET = {
    "MIT": "MIT License",
    "Apache-2.0": "Apache License",
    "BSD-2-Clause": "Redistribution and use in source and binary forms",
    "BSD-3-Clause": "BSD 3-Clause License",
}


def batch_items(kind=None):
    selected = [i for i in manifest_items() if i.get("batch") == BATCH]
    return [i for i in selected if kind is None or i.get("kind") == kind]


class BacklogManifestTests(unittest.TestCase):
    def test_licensed_skills_and_amv_are_published(self):
        skills = {i["name"]: i for i in batch_items("skill") if i["status"] == "published"}
        self.assertEqual(set(skills), set(LICENSED_SKILLS) | {"amv-gmv-editor"})
        for name, item in skills.items():
            with self.subTest(skill=name):
                self.assertEqual(item["publish_mode"], "copy")
                if name == "amv-gmv-editor":
                    self.assertEqual(item["origin"], "custom")
                    self.assertEqual(item["license"], "MIT")
                else:
                    self.assertEqual(item["origin"], "third-party")
                    self.assertEqual(item["license"], LICENSED_SKILLS[name])

    def test_agents_and_commands_are_custom_published_except_motion_director(self):
        agents = {i["name"]: i for i in batch_items("agent")}
        commands = {i["name"]: i for i in batch_items("command")}
        self.assertEqual({n for n, i in agents.items() if i["status"] == "published"}, set(AGENTS))
        self.assertEqual(set(commands), set(COMMANDS))
        for item in list(agents.values()) + list(commands.values()):
            if item["status"] == "published":
                with self.subTest(item=item["name"]):
                    self.assertEqual(item["origin"], "custom")
                    self.assertEqual(item["license"], "MIT")
                    self.assertEqual(item["publish_mode"], "copy")
        self.assertEqual(agents["motion-director"]["status"], "held")
        self.assertFalse((ROOT / "agents/motion-director.md").exists())

    def test_unlicensed_skills_are_held_not_copied(self):
        held = {i["name"] for i in manifest_items() if i.get("status") == "held"}
        self.assertEqual(held, set(HELD_SKILLS) | {"frontend-design", "motion-director"})
        for name in HELD_SKILLS:
            with self.subTest(held=name):
                self.assertFalse((ROOT / "skills/third-party" / name).exists())
                self.assertFalse((ROOT / "skills/custom" / name).exists())


class BacklogPackageTests(unittest.TestCase):
    def test_copied_skills_have_license_and_clean_text(self):
        for item in batch_items("skill"):
            if item["status"] != "published":
                continue
            folder = ROOT / "skills" / item["origin"] / item["name"]
            with self.subTest(skill=item["name"]):
                document = folder / "SKILL.md"
                self.assertTrue(document.is_file(), str(document))
                self.assertRegex(document.read_text(errors="ignore"), r"(?m)^name:\s*" + item["name"] + r"\s*$")
                licenses = [p for p in folder.iterdir() if p.is_file() and p.name.lower().startswith(("license", "copying"))]
                self.assertTrue(licenses, f"missing LICENSE for {item['name']}")
                text = "\n".join(p.read_text(errors="ignore") for p in licenses)
                family = "MIT" if item["license"].startswith("MIT") else item["license"]
                self.assertIn(LICENSE_SNIPPET[family], text)
                for path in folder.rglob("*"):
                    self.assertFalse(path.is_symlink(), str(path))
                    self.assertNotEqual(path.name, "__pycache__")
                    self.assertNotEqual(path.suffix, ".pyc")
                    if path.is_file() and path.suffix.lower() == ".md":
                        content = path.read_text(errors="ignore")
                        self.assertIsNone(CREDENTIAL.search(content), str(path))
                        self.assertIsNone(HOME_PATH.search(content), str(path))

    def test_amv_editor_paths_are_generalized(self):
        text = (ROOT / "skills/custom/amv-gmv-editor/SKILL.md").read_text()
        self.assertIn("~/amv-toolkit", text)
        self.assertNotIn("/home/", text)
        self.assertIn("tidak disertakan", text)

    def test_find_skills_pin_and_cari_skill_command(self):
        folder = ROOT / "skills/third-party/find-skills"
        self.assertIn("48f4d097ff5bf9692d28d728c345356aecf85c25", (folder / "SOURCE.md").read_text())
        command = (ROOT / "commands/cari-skill.md").read_text()
        self.assertIn("find-skills", command)

    def test_agents_commands_clean_and_readme_inventory(self):
        for item in batch_items("agent") + batch_items("command"):
            if item["status"] != "published":
                continue
            folder = "agents" if item["kind"] == "agent" else "commands"
            path = ROOT / folder / (item["name"] + ".md")
            with self.subTest(path=str(path)):
                self.assertTrue(path.is_file())
                content = path.read_text(errors="ignore")
                self.assertIsNone(CREDENTIAL.search(content))
                self.assertIsNone(HOME_PATH.search(content))
        items = manifest_items()
        published = [i for i in items if i.get("status") == "published"]
        self.assertEqual(sum(i.get("kind") == "skill" and i.get("origin") == "custom" and i.get("publish_mode") == "copy" for i in items), 12)
        self.assertEqual(sum(i.get("kind") == "skill" and i.get("origin") == "third-party" and i.get("publish_mode") == "copy" for i in items), 84)
        self.assertEqual(sum(i.get("kind") == "agent" for i in published), 54)
        self.assertEqual(sum(i.get("kind") == "command" for i in published), 29)
        readme = (ROOT / "README.md").read_text()
        self.assertIn("`skills/custom/` | 12 local skills", readme)
        self.assertIn("84 complete third-party skills", readme)
        self.assertIn("**Agents (54), commands (29), MCP historical template (18), plugin docs (7),", readme)

    def test_readonly_agents_carry_deny_by_default_permissions(self):
        from test_quality_workflows import configured_effect

        for name in ("reviewer", "security-auditor"):
            with self.subTest(agent=name):
                text = (ROOT / "agents" / (name + ".md")).read_text()
                header = text.split("---", 2)[1]
                for action in ("edit", "shell", "execute", "subagent", "webfetch"):
                    self.assertEqual(configured_effect(header, action), "deny", action)
                self.assertEqual(configured_effect(header, "read", "src/main.py"), "allow")
                for action in ("read", "grep"):
                    self.assertEqual(configured_effect(header, action, ".env"), "deny", action)

    def test_ui_styling_fonts_carry_all_ofl_texts(self):
        fonts = ROOT / "skills/third-party/ui-styling/canvas-fonts"
        for filename in ("IBMPlexSerif-OFL.txt", "InstrumentSerif-OFL.txt", "Outfit-OFL.txt"):
            with self.subTest(font=filename):
                self.assertTrue((fonts / filename).is_file(), filename)


if __name__ == "__main__":
    unittest.main()
