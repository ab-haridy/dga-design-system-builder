"""Tests for the Drupal starter theme. Run: python3 -m unittest discover tests"""
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import attribution  # noqa: E402
import detect_stack  # noqa: E402
import write_template as wt  # noqa: E402

THEME = ROOT / "assets" / "templates" / "drupal" / "theme"
VALUES = {"site_name": "بوابة الخدمات", "theme_slug": "dga_site", "year": "2026"}


def write(dest):
    for s in wt.plan("drupal/theme", dest, VALUES):
        Path(s["file"]).parent.mkdir(parents=True, exist_ok=True)
        Path(s["file"]).write_bytes(s["data"])


class DrupalTheme(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dest = Path(self.tmp.name) / "dga_site"
        write(self.dest)

    def tearDown(self):
        self.tmp.cleanup()

    def test_file_names_and_placeholders(self):
        for name in ("dga_site.info.yml", "dga_site.libraries.yml", "dga_site.theme",
                     "config/optional/block.block.dga_site_main_menu.yml"):
            self.assertTrue((self.dest / name).exists(), name)
        leftovers = [str(p) for p in self.dest.rglob("*") if p.is_file() and re.search(r"\{\{[a-z_]+\}\}", p.read_text(encoding="utf-8"))]
        self.assertEqual(leftovers, [])
        self.assertIn("include('dga_site:button'", (self.dest / "templates/page--front.html.twig").read_text(encoding="utf-8"))

    def test_twig_variables_survive(self):
        """Twig's {{ var }} (with spaces) is not a template placeholder and must stay."""
        page = (self.dest / "templates/page.html.twig").read_text(encoding="utf-8")
        self.assertIn("{{ site_name }}", page)
        self.assertIn("{{ page.primary_menu }}", page)

    def test_every_component_has_metadata_and_template(self):
        for comp in (THEME / "components").iterdir():
            self.assertTrue((comp / f"{comp.name}.component.yml").exists(), comp.name)
            self.assertTrue((comp / f"{comp.name}.twig").exists(), comp.name)

    def test_block_config_points_at_declared_regions(self):
        info = (self.dest / "dga_site.info.yml").read_text(encoding="utf-8")
        regions = set(re.findall(r"^  (\w+): '", info, re.M))
        self.assertEqual(info.split("regions:\n", 1)[1].split(":")[0].strip(), "content")  # default region
        for f in (self.dest / "config" / "optional").glob("*.yml"):
            region = re.search(r"^region: (\w+)$", f.read_text(encoding="utf-8"), re.M).group(1)
            self.assertIn(region, regions, f.name)

    def test_detect_and_attribution_after_real_head(self):
        info = detect_stack.detect(self.dest)
        self.assertEqual(info["stack"], "drupal")
        steps = attribution.plan(self.dest, "drupal", "2026-11-29", None)
        self.assertEqual([s["action"] for s in steps], ["insert"])
        text = steps[0]["new_text"]
        self.assertLess(text.index("  <head>"), text.index(attribution.START))
        self.assertLess(text.index(attribution.START), text.index("<head-placeholder"))

    def test_php_syntax(self):
        php = subprocess.run(["which", "php"], capture_output=True, text=True).stdout.strip()
        if not php:
            self.skipTest("php not installed")
        r = subprocess.run([php, "-l", str(self.dest / "dga_site.theme")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
