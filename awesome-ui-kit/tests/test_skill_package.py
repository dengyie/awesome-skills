"""Packaging contract for the awesome-ui-kit skill folder."""
import pathlib
import re
import unittest

import yaml


ROOT = pathlib.Path(__file__).resolve().parents[1]
REPO_ROOT = ROOT.parent

FRONTMATTER = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)
FORBIDDEN_PRIVATE_TOKENS = (
    "mango" + "qwq",
    "mango-" + "connect",
    "E:/" + "code",
    "E:\\" + "code",
    "C:\\" + "Users",
    "clash-" + "globe",
    "mc-" + "backdrop",
    "mc-" + "root",
    "mc-" + "glass-stage",
    "te" + "bi",
    "ali-" + "bj",
)


def _read(path: pathlib.Path) -> str:
    return path.read_text(encoding="utf-8")


class AwesomeUiKitPackageTests(unittest.TestCase):
    def test_required_files_exist(self):
        required = [
            ROOT / "SKILL.md",
            ROOT / "agents" / "openai.yaml",
            ROOT / "references" / "component-inventory.md",
            ROOT / "references" / "page-recipes.md",
            REPO_ROOT / "docs" / "usage" / "awesome-ui-kit.md",
            REPO_ROOT / "docs" / "zh" / "awesome-ui-kit.zh-CN.md",
        ]
        missing = [str(p.relative_to(REPO_ROOT)) for p in required if not p.exists()]
        self.assertEqual(missing, [])

    def test_frontmatter_contract(self):
        text = _read(ROOT / "SKILL.md")
        match = FRONTMATTER.match(text)
        self.assertIsNotNone(match, "SKILL.md must open with LF YAML frontmatter")
        data = yaml.safe_load(match.group(1))
        self.assertIsInstance(data, dict)
        self.assertEqual(set(data.keys()), {"name", "description"})
        self.assertEqual(data["name"], "awesome-ui-kit")
        desc = data["description"].strip()
        self.assertLessEqual(len(desc), 1024)
        self.assertNotIn("<", desc)
        self.assertNotIn(">", desc)

    def test_agent_interface_manifest(self):
        raw = _read(ROOT / "agents" / "openai.yaml")
        data = yaml.safe_load(raw)
        self.assertIn("interface", data)
        iface = data["interface"]
        self.assertEqual(iface.get("display_name"), "Awesome UI Kit")
        short_desc = iface.get("short_description", "")
        self.assertTrue(25 <= len(short_desc) <= 64, f"unexpected short_description len={len(short_desc)}")
        self.assertIn("$awesome-ui-kit", iface.get("default_prompt", ""))

    def test_brand_neutral_and_machine_neutral(self):
        checked_paths = [
            ROOT / "SKILL.md",
            ROOT / "agents" / "openai.yaml",
            ROOT / "references" / "component-inventory.md",
            ROOT / "references" / "page-recipes.md",
            REPO_ROOT / "docs" / "usage" / "awesome-ui-kit.md",
            REPO_ROOT / "docs" / "zh" / "awesome-ui-kit.zh-CN.md",
        ]
        for path in checked_paths:
            body = _read(path)
            for token in FORBIDDEN_PRIVATE_TOKENS:
                self.assertNotIn(token, body, f"private/local token {token!r} leaked into {path}")

    def test_skill_preserves_brand_rule_and_v319_playbook(self):
        body = _read(ROOT / "SKILL.md")
        for expected in [
            "v3.19.0",
            "284",
            "项目品牌 Logo 规范（开源通用原则）",
            "query_registry.py",
            "UiIcon",
            "AnimatedCounter",
            "boundingClientRect",
            "SiteAmbientBackdrop",
            "lightMode",
            "manualChunks",
            "private, no-cache",
            "Playwright",
            "references/component-inventory.md",
            "references/page-recipes.md",
        ]:
            self.assertIn(expected, body)

    def test_long_references_have_toc(self):
        for ref_name in ("component-inventory.md", "page-recipes.md"):
            text = _read(ROOT / "references" / ref_name)
            if len(text.splitlines()) > 100:
                self.assertIn("## 目录", text, f"{ref_name} exceeds 100 lines and needs a top TOC")

    def test_usage_guide_has_navigation_and_balanced_fences(self):
        guide = _read(REPO_ROOT / "docs" / "usage" / "awesome-ui-kit.md")
        self.assertIn("skill-matrix.md", guide)
        self.assertIn("quickstart.md", guide)
        fence_count = guide.count("```")
        self.assertEqual(fence_count % 2, 0, "Markdown code fences must be balanced")


class InstalledCopyDriftTests(unittest.TestCase):
    """Installed user-scope skill copies must match the maintenance source."""

    PAYLOAD_FILES = (
        "SKILL.md",
        "agents/openai.yaml",
        "references/component-inventory.md",
        "references/page-recipes.md",
    )

    INSTALL_POINTS = (
        pathlib.Path.home() / ".agents/skills/awesome-ui-kit",
        pathlib.Path.home() / ".claude/skills/awesome-ui-kit",
        pathlib.Path.home() / ".codex/skills/awesome-ui-kit",
        pathlib.Path.home() / ".zcode/skills/awesome-ui-kit",
        pathlib.Path.home() / ".mirasim/skills/awesome-ui-kit",
    )

    def test_installed_copies_match_repo(self):
        stale = []
        for install in self.INSTALL_POINTS:
            if not install.is_dir():
                continue
            for rel in self.PAYLOAD_FILES:
                src = ROOT / rel
                dst = install / rel
                if not dst.is_file() or (
                    dst.read_text(encoding="utf-8") != src.read_text(encoding="utf-8")
                ):
                    stale.append(f"{install.parent.parent.name}/{rel}")
        self.assertEqual(stale, [], f"drifted install copies: {stale}")


if __name__ == "__main__":
    unittest.main()
