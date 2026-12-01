"""Tests for the WordPress starter: write_template.py, build_theme_json.py and the theme files.
Run: python3 -m unittest discover tests"""
import json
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

THEME = ROOT / "assets" / "templates" / "wordpress" / "theme"
VALUES = {"site_name": "بوابة الخدمات", "theme_slug": "dga-site", "year": "2026"}


def write(dest, values=VALUES):
    for s in wt.plan("wordpress/theme", dest, values):
        Path(s["file"]).parent.mkdir(parents=True, exist_ok=True)
        Path(s["file"]).write_bytes(s["data"])


class WriteTemplate(unittest.TestCase):
    def test_fills_every_placeholder(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "dga-site"
            write(dest)
            leftovers = [str(p) for p in dest.rglob("*") if p.is_file() and "{{" in p.read_text(encoding="utf-8")]
            self.assertEqual(leftovers, [])
            self.assertIn("Theme Name: بوابة الخدمات", (dest / "style.css").read_text(encoding="utf-8"))
            self.assertIn('"slug":"dga-site/hero"', (dest / "templates" / "front-page.html").read_text(encoding="utf-8"))

    def test_missing_value_stops_before_writing(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "t"
            with self.assertRaises(SystemExit) as err:
                wt.plan("wordpress/theme", dest, {"year": "2026"})
            self.assertIn("{{", str(err.exception))
            self.assertFalse(dest.exists())

    def test_dry_run_writes_nothing_and_rerun_is_unchanged(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "t"
            cmd = [sys.executable, str(ROOT / "scripts" / "write_template.py"), "wordpress/theme", str(dest),
                   "--set", "site_name=x", "--set", "theme_slug=x"]
            subprocess.run(cmd, check=True, capture_output=True)
            self.assertFalse(dest.exists())
            subprocess.run(cmd + ["--apply"], check=True, capture_output=True)
            out = json.loads(subprocess.run(cmd, check=True, capture_output=True, text=True).stdout)
            self.assertEqual({f["action"] for f in out["files"]}, {"unchanged"})


class Theme(unittest.TestCase):
    def test_theme_json_is_current(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "build_theme_json.py"), "--check"], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_theme_json_uses_tokens_only(self):
        data = json.loads((THEME / "theme.json").read_text(encoding="utf-8"))
        settings = data["settings"]
        values = [c["color"] for c in settings["color"]["palette"]] + [f["size"] for f in settings["typography"]["fontSizes"]] \
            + [s["size"] for s in settings["spacing"]["spacingSizes"]]
        self.assertTrue(all(v.startswith("var(--dga-") for v in values), values)
        self.assertFalse(settings["color"]["custom"])
        self.assertFalse(settings["color"]["defaultPalette"])

    def test_block_markup_is_balanced(self):
        """Every <!-- wp:x --> has its <!-- /wp:x -->, so the editor can parse the templates."""
        problems = []
        for path in [*THEME.glob("templates/*.html"), *THEME.glob("parts/*.html"), *THEME.glob("patterns/*.php")]:
            stack = []
            for closing, name, selfclose in re.findall(r"<!-- (/?)wp:([a-z0-9/-]+)(?: \{.*?\})? ?(/?)-->", path.read_text(encoding="utf-8")):
                if selfclose:
                    continue
                if not closing:
                    stack.append(name)
                elif not stack or stack.pop() != name:
                    problems.append(f"{path.name}: unexpected /wp:{name}")
            problems += [f"{path.name}: wp:{n} not closed" for n in stack]
        self.assertEqual(problems, [])

    def test_detected_as_block_theme_and_attribution_once(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "dga-site"
            write(dest)
            info = detect_stack.detect(dest)
            self.assertEqual((info["stack"], info["variant"]), ("wordpress", "block"))
            steps = attribution.plan(dest, "wordpress", "2026-11-29", None)
            self.assertEqual([s["action"] for s in steps], ["insert"])
            (dest / "functions.php").write_text(steps[0]["new_text"], encoding="utf-8")
            again = attribution.plan(dest, "wordpress", "2026-11-29", None)
            self.assertEqual([s["action"] for s in again], ["unchanged"])
            self.assertEqual((dest / "functions.php").read_text(encoding="utf-8").count(attribution.START), 2)  # PHP marker + HTML marker

    def test_php_syntax(self):
        php = subprocess.run(["which", "php"], capture_output=True, text=True).stdout.strip()
        if not php:
            self.skipTest("php not installed")
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "dga-site"
            write(dest)
            for f in [dest / "functions.php", *dest.glob("patterns/*.php")]:
                r = subprocess.run([php, "-l", str(f)], capture_output=True, text=True)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


if __name__ == "__main__":
    unittest.main()
