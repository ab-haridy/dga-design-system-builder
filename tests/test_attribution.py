"""Tests for scripts/attribution.py. Run: python3 -m unittest discover tests"""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import attribution as a  # noqa: E402

DATE = "2026-10-27"
GEN = f'<meta name="generator" content="{a.GENERATOR}">'


def run(files, stack, apply=True, given=None):
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    steps = a.plan(root, stack, DATE, given)
    if apply:
        for s in steps:
            if "new_text" in s:
                (root / s["file"]).write_text(s["new_text"], encoding="utf-8")
    return tmp, root, steps


class Attribution(unittest.TestCase):
    def test_html_insert_after_head_and_idempotent(self):
        page = "<!doctype html>\n<html lang=\"ar\" dir=\"rtl\">\n  <head>\n    <meta charset=\"utf-8\">\n  </head>\n</html>\n"
        tmp, root, steps = run({"index.html": page}, "html")
        with tmp:
            self.assertEqual(steps[0]["action"], "insert")
            once = (root / "index.html").read_text(encoding="utf-8")
            self.assertEqual(once.count(a.START), 1)
            self.assertIn(GEN, once)
            self.assertGreater(once.index(a.START), once.index('<meta charset'), "charset must stay first in <head>")
            self.assertIn("Source: https://github.com/ab-haridy/dga-design-system-builder", once)
            again = a.plan(root, "html", "2027-01-01", None)
            self.assertEqual(again[0]["action"], "update")
            twice = again[0]["new_text"]
            self.assertEqual(twice.count(a.START), 1)
            self.assertEqual(twice.count(GEN), 1)
            self.assertIn("Installed: 2027-01-01", twice)
            self.assertEqual(a.plan(root, "html", DATE, None)[0]["action"], "unchanged")

    def test_dry_run_writes_nothing(self):
        page = "<html><head><title>x</title></head></html>"
        tmp, root, steps = run({"index.html": page}, "html", apply=False)
        with tmp:
            self.assertEqual(steps[0]["action"], "insert")
            self.assertEqual((root / "index.html").read_text(encoding="utf-8"), page)

    def test_angular_index(self):
        tmp, root, steps = run({"src/index.html": "<html>\n<head>\n<base href=\"/\">\n</head>\n</html>\n"}, "angular")
        with tmp:
            self.assertIn(GEN, (root / "src/index.html").read_text(encoding="utf-8"))

    def test_vue_vite_and_nuxt(self):
        tmp, root, _ = run({"index.html": "<html><head></head><body></body></html>"}, "vue")
        with tmp:
            self.assertIn(GEN, (root / "index.html").read_text(encoding="utf-8"))
        tmp, root, steps = run({"nuxt.config.ts": "export default defineNuxtConfig({})"}, "vue")
        with tmp:
            self.assertEqual(steps[0]["action"], "manual")

    def test_next_app_router_existing_metadata(self):
        layout = 'import type { Metadata } from "next";\n\nexport const metadata: Metadata = {\n  title: "x",\n};\n'
        tmp, root, steps = run({"app/layout.tsx": layout}, "nextjs")
        with tmp:
            text = (root / "app/layout.tsx").read_text(encoding="utf-8")
            self.assertIn(f'generator: "{a.GENERATOR}"', text)
            self.assertIn('title: "x"', text)
            self.assertEqual(a.plan(root, "nextjs", DATE, None)[0]["action"], "unchanged")

    def test_next_app_router_without_metadata(self):
        tmp, root, steps = run({"app/layout.tsx": "export default function L({ children }) { return children; }\n"}, "nextjs")
        with tmp:
            self.assertIn("export const metadata = {", (root / "app/layout.tsx").read_text(encoding="utf-8"))

    def test_next_generate_metadata_is_manual(self):
        tmp, root, steps = run({"app/layout.tsx": "export async function generateMetadata() { return {}; }\n"}, "nextjs")
        with tmp:
            self.assertEqual(steps[0]["action"], "manual")

    def test_next_pages_document(self):
        doc = "import { Html, Head, Main, NextScript } from 'next/document';\nexport default function D() {\n  return (\n    <Html>\n      <Head>\n      </Head>\n    </Html>\n  );\n}\n"
        tmp, root, steps = run({"pages/_document.tsx": doc}, "nextjs")
        with tmp:
            text = (root / "pages/_document.tsx").read_text(encoding="utf-8")
            self.assertIn('<meta name="generator"', text)
            self.assertEqual(a.plan(root, "nextjs", DATE, None)[0]["action"], "unchanged")

    def test_wordpress_functions_php(self):
        tmp, root, steps = run({"functions.php": "<?php\nadd_theme_support('title-tag');\n"}, "wordpress")
        with tmp:
            text = (root / "functions.php").read_text(encoding="utf-8")
            self.assertIn("add_action('wp_head'", text)
            self.assertIn(a.START, text)
            self.assertEqual(a.plan(root, "wordpress", DATE, None)[0]["action"], "unchanged")
            self.assertEqual(text.count("add_action('wp_head'"), 1)

    def test_wordpress_closing_php_tag(self):
        tmp, root, _ = run({"functions.php": "<?php\nfoo();\n?>\n"}, "wordpress")
        with tmp:
            text = (root / "functions.php").read_text(encoding="utf-8")
            self.assertTrue(text.rstrip().endswith("?>"))
            self.assertLess(text.index("add_action"), text.rindex("?>"))

    def test_drupal_twig_and_missing(self):
        twig = "<!DOCTYPE html>\n<html{{ html_attributes }}>\n  <head>\n    <head-placeholder token=\"{{ placeholder_token }}\">\n  </head>\n</html>\n"
        tmp, root, _ = run({"templates/html.html.twig": twig}, "drupal")
        with tmp:
            self.assertIn(GEN, (root / "templates/html.html.twig").read_text(encoding="utf-8"))
        tmp, root, steps = run({"agency.info.yml": "type: theme"}, "drupal")
        with tmp:
            self.assertEqual(steps[0]["action"], "manual")

    def test_head_mentioned_in_comments_is_skipped(self):
        twig = ("{#\n * Copied so the attribution can sit in <head>.\n#}\n<!-- not this <head> either -->\n"
                "<!DOCTYPE html>\n<html>\n  <head>\n    <title>x</title>\n  </head>\n</html>\n")
        tmp, root, _ = run({"templates/html.html.twig": twig}, "drupal")
        with tmp:
            text = (root / "templates/html.html.twig").read_text(encoding="utf-8")
            self.assertLess(text.index("  <head>"), text.index(GEN))
            self.assertLess(text.index(GEN), text.index("<title>"))


if __name__ == "__main__":
    unittest.main()
