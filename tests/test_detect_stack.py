"""Tests for scripts/detect_stack.py. Run: python3 -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from detect_stack import detect  # noqa: E402


def project(files):
    """Create a temporary project from {relative path: content} and return its folder."""
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")
    return tmp, root


class DetectStack(unittest.TestCase):
    def check(self, files, **expected):
        tmp, root = project(files)
        with tmp:
            result = detect(root)
        for key, value in expected.items():
            self.assertEqual(result[key], value, f"{key}: {json.dumps(result, ensure_ascii=False)}")
        return result

    def test_empty_folder_is_new(self):
        self.check({}, stack=None, project="new", candidates=[])

    def test_readme_only_is_new(self):
        self.check({"README.md": "# x", ".gitignore": "node_modules"}, project="new")

    def test_plain_html(self):
        self.check({"index.html": "<!doctype html><title>x</title>"}, stack="html", project="existing")

    def test_html_with_bootstrap_link(self):
        r = self.check({"index.html": '<link href="css/bootstrap.min.css" rel="stylesheet">'}, stack="html")
        self.assertEqual(r["css_frameworks"], ["bootstrap"])

    def test_nextjs_app_router_tailwind4(self):
        r = self.check({
            "package.json": {"dependencies": {"next": "15.1.0", "react": "19.0.0"}, "devDependencies": {"tailwindcss": "^4.0.0", "@tailwindcss/postcss": "^4.0.0"}},
            "app/layout.tsx": "export default function L() {}",
            "app/globals.css": '@import "tailwindcss";',
        }, stack="nextjs", variant="app", version="15.1.0")
        self.assertEqual(r["tailwind"]["version"], "4")

    def test_nextjs_pages_router_tailwind3(self):
        r = self.check({
            "package.json": {"dependencies": {"next": "^13.5.0"}, "devDependencies": {"tailwindcss": "^3.4.1"}},
            "pages/index.tsx": "export default function P() {}",
            "tailwind.config.js": "module.exports = {}",
        }, stack="nextjs", variant="pages")
        self.assertEqual(r["tailwind"]["version"], "3")

    def test_angular(self):
        r = self.check({"package.json": {"dependencies": {"@angular/core": "^19.0.0", "@angular/material": "^19.0.0"}}, "angular.json": "{}"},
                       stack="angular", version="^19.0.0")
        self.assertEqual(r["css_frameworks"], ["angular-material"])
        self.assertIsNone(r["tailwind"])

    def test_vue_and_nuxt(self):
        self.check({"package.json": {"dependencies": {"vue": "^3.5.0"}}, "src/App.vue": "<template></template>"}, stack="vue", variant=None)
        self.check({"package.json": {"dependencies": {"nuxt": "^3.13.0", "vue": "^3.5.0"}}}, stack="vue", variant="nuxt")

    def test_wordpress_block_theme_folder(self):
        r = self.check({
            "style.css": "/*\nTheme Name: Agency\nVersion: 1.0\n*/",
            "theme.json": {"version": 3},
            "templates/index.html": "<!-- wp:post-content /-->",
        }, stack="wordpress", variant="block")
        self.assertTrue(r["root"])

    def test_wordpress_classic_theme_inside_site(self):
        r = self.check({
            "wp-config.php": "<?php",
            "wp-content/themes/agency/style.css": "/*\nTheme Name: Agency\n*/",
            "wp-content/themes/agency/functions.php": "<?php",
            "wp-content/themes/agency/header.php": "<?php wp_head(); ?>",
        }, stack="wordpress", variant="classic")
        self.assertTrue(r["root"].endswith("wp-content/themes/agency"))

    def test_drupal_site(self):
        self.check({"composer.json": {"require": {"drupal/core-recommended": "^10.3"}}, "web/core/.keep": ""},
                   stack="drupal", version="^10.3")

    def test_drupal_theme_folder(self):
        self.check({"agency.info.yml": "name: Agency\ntype: theme\ncore_version_requirement: ^10 || ^11\nbase theme: false\n"},
                   stack="drupal", version="^10 || ^11")

    def test_two_stacks_is_ambiguous(self):
        r = self.check({
            "package.json": {"dependencies": {"next": "15.0.0"}},
            "wp-config.php": "<?php",
        }, stack=None, ambiguous=True)
        self.assertEqual(set(r["candidates"]), {"nextjs", "wordpress"})

    def test_previous_install(self):
        r = self.check({"index.html": "<html></html>", "dga.config.json": {"generator": "dga-design-system-builder", "generatorVersion": "1.0.0"}},
                       stack="html")
        self.assertEqual(r["installed"]["generatorVersion"], "1.0.0")

    def test_ignores_node_modules(self):
        self.check({"package.json": {"name": "site"}, "node_modules/x/index.html": "<html></html>", "node_modules/x/tailwind.css": '@import "tailwindcss";'},
                   stack="html", tailwind=None)


if __name__ == "__main__":
    unittest.main()
