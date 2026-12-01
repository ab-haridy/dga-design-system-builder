"""Every project built with the skill names the repository (SKILL.md rule 6). Run: python3 -m unittest discover tests"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import attribution  # noqa: E402
import copy_assets  # noqa: E402

REPO = "https://github.com/ab-haridy/dga-design-system-builder"


class RepoIsNamed(unittest.TestCase):
    def test_generator_meta_names_repo(self):
        self.assertIn(REPO, attribution.GENERATOR)
        self.assertIn(f'content="{attribution.GENERATOR}"', "\n".join(attribution.comment_lines("html", "2026-11-30")))

    def test_css_bundles_keep_a_bang_notice(self):
        for name in ("dga.css", "dga-components.css"):
            head = (ROOT / "assets" / "css" / name).read_text(encoding="utf-8")[:300]
            self.assertTrue(head.startswith("/*!"), name)
            self.assertIn(REPO, head, name)

    def test_templates_name_repo(self):
        self.assertIn(REPO, (ROOT / "assets" / "templates" / "DESIGN_SYSTEM.md").read_text(encoding="utf-8"))
        self.assertEqual(json.loads((ROOT / "assets" / "templates" / "dga.config.json").read_text(encoding="utf-8"))["source"], REPO)

    def test_demo_page_names_repo(self):
        self.assertIn(f'<meta name="generator" content="{attribution.GENERATOR}">', copy_assets.demo_page())

    def test_nextjs_metadata_names_repo(self):
        text = attribution.patch_next_metadata('export const metadata = {\n  title: "x",\n};\n')
        self.assertIn(REPO, text)


if __name__ == "__main__":
    unittest.main()
