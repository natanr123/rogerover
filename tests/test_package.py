"""Run with python -m unittest discover -s tests. Only the tests need PyYAML."""

import json
import re
import struct
import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "rogerover"


def manifest(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


class PackageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plugin = manifest("plugin.json")
        cls.interface = cls.plugin["extensions"]["com.openai"]["interface"]
        cls.agy = manifest(".antigravity-plugin/plugin.json")

    def test_portable_and_native_listings_agree(self):
        self.assertEqual(
            self.plugin["$schema"], "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
        )
        self.assertRegex(self.plugin["version"], r"^\d+\.\d+\.\d+$")
        self.assertEqual(self.plugin["name"], SKILL.name)
        self.assertTrue(self.plugin["keywords"])
        for path in (".claude-plugin", ".codex-plugin", ".antigravity-plugin"):
            native = manifest(f"{path}/plugin.json")
            for key in (
                "name",
                "version",
                "description",
                "author",
                "homepage",
                "repository",
                "license",
                "keywords",
            ):
                with self.subTest(path=path, key=key):
                    self.assertEqual(native[key], self.plugin[key])
        self.assertEqual(manifest(".codex-plugin/plugin.json")["interface"], self.interface)
        self.assertEqual(self.agy["displayName"], self.interface["displayName"])
        prompts = self.interface["defaultPrompt"]
        self.assertEqual(self.agy["suggestedPrompts"], prompts)
        self.assertTrue(1 <= len(prompts) <= 3 and all(p.strip() for p in prompts))

    def test_marketplaces_point_to_this_plugin(self):
        claude = manifest(".claude-plugin/marketplace.json")
        codex = manifest(".agents/plugins/marketplace.json")
        for catalog in (claude, codex):
            self.assertEqual(catalog["name"], SKILL.name)
            self.assertEqual([p["name"] for p in catalog["plugins"]], [SKILL.name])
        entry = claude["plugins"][0]
        self.assertEqual(entry["source"], "./")
        self.assertEqual(entry["version"], self.plugin["version"])
        self.assertEqual(entry["description"], self.plugin["description"])
        self.assertTrue(entry["category"] and entry["tags"])
        self.assertLessEqual(set(entry["tags"]), set(self.plugin["keywords"]))
        entry = codex["plugins"][0]
        self.assertEqual(entry["source"], {"source": "local", "path": "./"})
        self.assertEqual(entry["category"], self.interface["category"])

    def test_standalone_skill(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        header, frontmatter, _ = text.split("---\n", 2)
        self.assertEqual(header, "")
        skill = yaml.safe_load(frontmatter)
        self.assertEqual(skill["name"], SKILL.name)
        self.assertEqual(skill["license"], self.plugin["license"])
        for field in ("version", "repository"):
            self.assertEqual(skill["metadata"][field], self.plugin[field])
        self.assertTrue(0 < len(skill["description"]) <= 1024)
        for client in ("Claude Code", "Codex CLI", "Antigravity", "SSH"):
            self.assertIn(client, skill["description"])
            self.assertIn(client, self.plugin["description"])
        ui = yaml.safe_load((SKILL / "agents/openai.yaml").read_text(encoding="utf-8"))["interface"]
        self.assertEqual(ui["display_name"], self.interface["displayName"])
        self.assertEqual(ui["short_description"], self.interface["shortDescription"])
        self.assertEqual(ui["brand_color"], self.interface["brandColor"])
        self.assertIn(f"${SKILL.name}", ui["default_prompt"])
        for key in ("icon_small", "icon_large"):
            icon = (SKILL / ui[key]).resolve()
            self.assertTrue(icon.is_relative_to(SKILL))
            self.assertEqual(icon.read_bytes(), (ROOT / "assets/icon.svg").read_bytes())

    def test_plugin_icon(self):
        icon = ROOT / self.interface["logo"]
        self.assertEqual(icon, ROOT / self.interface["composerIcon"])
        self.assertEqual(icon, ROOT / self.agy["logo"])
        data = icon.read_bytes()
        self.assertLessEqual(len(data), 50 * 1024)
        self.assertEqual(data[:16], b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
        width, height = struct.unpack(">II", data[16:24])
        self.assertEqual(width, height)
        self.assertTrue(512 <= width <= 2048)

    def test_documentation(self):
        changelog = ROOT / "CHANGELOG.md"
        latest = next(
            line
            for line in changelog.read_text(encoding="utf-8").splitlines()
            if line.startswith("## ")
        )
        self.assertIn(f"/releases/tag/v{self.plugin['version']})", latest)
        for page in [
            ROOT / "README.md",
            changelog,
            SKILL / "SKILL.md",
            *SKILL.glob("references/*.md"),
        ]:
            if page.name == "local-setup.md":
                continue
            text = page.read_text(encoding="utf-8")
            for url in re.findall(r'(?:\]\(|(?:href|src)=")([^\s")]+)', text):
                if url.startswith("https://"):
                    continue
                with self.subTest(page=page.name, link=url):
                    path, _, anchor = url.partition("#")
                    target = page.parent / path if path else page
                    self.assertTrue(target.is_file())
                    if anchor:
                        headings = re.findall(
                            r"^#+ (.+)$", target.read_text(encoding="utf-8"), re.M
                        )
                        self.assertIn(anchor, [h.lower().replace(" ", "-") for h in headings])
