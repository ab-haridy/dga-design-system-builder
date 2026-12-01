"""Existing projects and upgrades: the fixtures in evals/fixtures/.
Run: python3 -m unittest discover tests"""
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))
import attribution  # noqa: E402
import copy_assets  # noqa: E402
import detect_stack  # noqa: E402
import report  # noqa: E402
import upgrade_check  # noqa: E402

EXISTING = {
    "existing-html": ("html", None),
    "existing-nextjs": ("nextjs", "app"),
    "existing-angular": ("angular", None),
    "existing-vue": ("vue", None),
    "existing-wordpress-classic": ("wordpress", "classic"),
    "existing-drupal": ("drupal", None),
}
SECTIONS = ["الملخص", "الملفات", "تحويل الألوان", "الخطوط وأحجام النص", "المكونات", "التعارضات",
            "الاتجاه وإتاحة الوصول", "المخاطر", "المراحل المقترحة", "ما لن يتغير", "الموافقة"]


def snapshot(folder):
    return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob("*")) if p.is_file()}


class Report(unittest.TestCase):
    def test_every_fixture_detected_and_reported_without_writing(self):
        for name, (stack, variant) in EXISTING.items():
            with self.subTest(name):
                folder = FIXTURES / name
                before = snapshot(folder)
                info = detect_stack.detect(folder)
                self.assertEqual((info["stack"], info["project"]), (stack, "existing"))
                if variant:
                    self.assertEqual(info["variant"], variant)
                text = report.build(folder, date="2026-11-29")
                for section in SECTIONS:
                    self.assertIn(f"## {section}", text)
                self.assertIn("| `#198754` |", text)          # the shared hard-coded brand green
                self.assertIn("--dga-colors-primary-sa-flag-600-primary", text)
                self.assertIn("margin-left", text)
                self.assertEqual(snapshot(folder), before, "report must not write to the project")

    def test_drupal_without_html_twig_is_manual(self):
        text = report.build(FIXTURES / "existing-drupal", date="2026-11-29")
        self.assertIn("| templates/html.html.twig | يدوي |", text)

    def test_jsx_style_objects_are_scanned(self):
        text = report.build(FIXTURES / "existing-nextjs", date="2026-11-29")
        self.assertIn("app/page.tsx:7", text)


class SecondRun(unittest.TestCase):
    """6.5: running the install steps twice adds nothing the second time."""

    def test_copy_and_attribution_are_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "site"
            shutil.copytree(FIXTURES / "existing-html", project)
            for _ in range(2):
                for a in copy_assets.plan(project, "assets/dga", True):
                    if a["action"] != "unchanged":
                        (project / a["file"]).parent.mkdir(parents=True, exist_ok=True)
                        (project / a["file"]).write_bytes(a["data"])
                for s in attribution.plan(project, "html", "2026-11-29", None):
                    if "new_text" in s:
                        (project / s["file"]).write_text(s["new_text"], encoding="utf-8")
            self.assertEqual({a["action"] for a in copy_assets.plan(project, "assets/dga", True)}, {"unchanged"})
            self.assertEqual({s["action"] for s in attribution.plan(project, "html", "2026-11-29", None)}, {"unchanged"})
            for page in ("index.html", "services.html"):
                text = (project / page).read_text(encoding="utf-8")
                self.assertEqual(text.count(attribution.START), 1)
                self.assertEqual(text.count('<meta name="generator" content="dga-design-system-builder'), 1)


class Upgrade(unittest.TestCase):
    """6.4: an older install reports only what changed."""

    def test_fixture_differences(self):
        folder = FIXTURES / "upgrade-html"
        before = snapshot(folder)
        result = upgrade_check.check(folder)
        self.assertEqual(snapshot(folder), before)
        self.assertFalse(result["versions"]["up_to_date"])
        tokens = result["css"][0]["tokens"]
        self.assertEqual([(t["token"], t["from"], t["to"]) for t in tokens["changed"]],
                         [("--dga-colors-primary-sa-flag-700", "#17694a", "#166a45")])
        self.assertEqual([t["token"] for t in tokens["added"]], ["--dga-shadow-3xl"])
        self.assertEqual(tokens["removed"], [])
        # 1.1.0 added the skip link to the component CSS after this fixture was installed.
        components = result["css"][0]["components"]
        self.assertTrue(components["changed"])
        self.assertGreaterEqual(components["rules_added"], 2)
        self.assertEqual(components["rules_removed"], 0)
        self.assertEqual({f["status"] for f in result["files"]}, {"unchanged"})
        self.assertEqual(result["attribution"], [{"file": "index.html", "versions": ["0.9.0"], "outdated": True}])

    def test_current_install_is_up_to_date(self):
        with tempfile.TemporaryDirectory() as tmp:
            project = Path(tmp) / "site"
            shutil.copytree(FIXTURES / "upgrade-html", project)
            for a in copy_assets.plan(project, "assets/dga", False):
                (project / a["file"]).write_bytes(a["data"])
            config = json.loads((project / "dga.config.json").read_text(encoding="utf-8"))
            config["generatorVersion"] = config["tokensVersion"] = upgrade_check.VERSION
            (project / "dga.config.json").write_text(json.dumps(config), encoding="utf-8")
            for s in attribution.plan(project, "html", "2026-11-29", None):
                if "new_text" in s:
                    (project / s["file"]).write_text(s["new_text"], encoding="utf-8")
            result = upgrade_check.check(project)
            self.assertTrue(result["versions"]["up_to_date"])
            self.assertEqual(result["css"][0]["tokens"], {"changed": [], "added": [], "removed": []})
            self.assertEqual([a["outdated"] for a in result["attribution"]], [False])

    def test_not_installed(self):
        r = subprocess.run([sys.executable, str(ROOT / "scripts" / "upgrade_check.py"), str(FIXTURES / "existing-html")],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)


if __name__ == "__main__":
    unittest.main()
