"""Tests for scripts/scan_project.py. Run: python3 -m unittest discover tests"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import scan_project  # noqa: E402

SCRIPT = ROOT / "scripts" / "scan_project.py"

FILES = {
    "index.html": """<!doctype html>
<html lang="en">
<head><link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;700&amp;family=Open+Sans&display=swap" rel="stylesheet"></head>
<body>
<a href="#add" class="btn btn-primary">Add</a>
<div class="card serviceCard" style="color: #1B8354; border-left: 2px solid red">&#123;</div>
<img src="logo.png">
<nav class="navbar">x</nav>
</body></html>
""",
    "css/site.css": """/* e.g. #fff in a comment does not count */
:root { --brand: #1b8354; --accent: rgb(14, 122, 75); }
body { font-family: "Cairo", sans-serif; font-size: 16px; background: url(white.png) #ffffff; }
button { margin-left: 8px; outline: none; }
.btn-primary { background: #0e7a4b !important; color: hsl(0, 0%, 100%); }
.alert-warning { color: #ff00ff; text-align: left; }
h1 { font-size: 2.25rem; }
@media (max-width: 768px) { .card { left: 0; font-size: 15px; } }
@media (prefers-color-scheme: dark) { body { background: #111927; } }
.dark .card { background: rgba(0,0,0,.5); }
""",
    "tailwind.config.js": "module.exports = { theme: { extend: { colors: { brand: '#1b8354' } } } }\n",
    "src/App.tsx": 'export const A = () => <a href="#fed" className="attendBtn" style={{ color: "#0e7a4b" }}>x</a>\n',
    "node_modules/x/a.css": ".x { color: #123456 }\n",
    "assets/dga/css/dga.css": ".dga { color: #654321 }\n",
    "dga.config.json": '{"color": "#abcdef"}\n',
}


def make_project(files=FILES):
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return tmp, root


def scan(root):
    out = subprocess.run([sys.executable, str(SCRIPT), str(root)], capture_output=True, text=True, check=True)
    return json.loads(out.stdout)


class ColorMath(unittest.TestCase):
    def test_hex_forms(self):
        self.assertEqual(scan_project.hex6("#FFF"), ("#ffffff", 1.0))
        self.assertEqual(scan_project.hex6("#1b835480")[0], "#1b8354")
        self.assertAlmostEqual(scan_project.hex6("#1b835480")[1], 0.502, places=3)

    def test_functions(self):
        self.assertEqual(scan_project.parse_func("rgb", "14, 122, 75"), ("#0e7a4b", 1.0))
        self.assertEqual(scan_project.parse_func("rgba", "0 0 0 / 50%"), ("#000000", 0.5))
        self.assertEqual(scan_project.parse_func("hsl", "0, 0%, 100%"), ("#ffffff", 1.0))
        self.assertIsNone(scan_project.parse_func("rgb", "var(--x)"))

    def test_ciede2000_reference_data(self):
        # Pairs from the Sharma, Wu and Dalal (2005) CIEDE2000 test data, with their published results.
        pairs = [
            ((50, 2.6772, -79.7751), (50, 0, -82.7485), 2.0425),
            ((50, 0, 0), (50, -1, 2), 2.3669),
            ((50, 2.5, 0), (73, 25, -18), 27.1492),
            ((50, 2.5, 0), (50, 3.1736, 0.5854), 1.0),
            ((60.2574, -34.0099, 36.2677), (60.4626, -34.1751, 39.4387), 1.2644),
            ((2.0776, 0.0795, -1.135), (0.9033, -0.0636, -0.5514), 0.9082),
        ]
        for lab1, lab2, expected in pairs:
            self.assertAlmostEqual(scan_project.delta_e_lab(lab1, lab2), expected, places=4, msg=(lab1, lab2))
        self.assertEqual(scan_project.delta_e("#123456", "#123456"), 0)

    def test_matching(self):
        prims, roles = scan_project.load_palette()
        exact = scan_project.match_color("#1b8354", 1.0, prims, roles)
        self.assertEqual((exact["match"], exact["token"]), ("exact", "--dga-colors-primary-sa-flag-600-primary"))
        self.assertIn("--dga-background-primary", exact["roles"])
        self.assertEqual(scan_project.match_color("#0e7a4b", 1.0, prims, roles)["match"], "approximate")
        none = scan_project.match_color("#ff00ff", 1.0, prims, roles)
        self.assertEqual(none["match"], "none")
        self.assertIn("nearest", none)


class Scanning(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp, cls.root = make_project()
        cls.report = scan(cls.root)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def colors(self):
        return {c["value"]: c for c in self.report["colors"]["values"]}

    def test_colors_found_and_counted(self):
        colors = self.colors()
        # style attribute, :root, tailwind config
        self.assertEqual(colors["#1b8354"]["count"], 3)
        # rgb() in :root, hex in .btn-primary, hex in a TSX style object
        self.assertEqual(colors["#0e7a4b"]["count"], 3)
        self.assertIn("#000000 @ 0.5", colors)
        self.assertEqual(colors["#ff0000"]["forms"], ["red"])

    def test_not_colors(self):
        values = set(self.colors())
        # anchors, entities, comments, url(), dependencies and installed dga files
        for value in ("#aadddd", "#ffeedd", "#112233", "#123456", "#654321", "#abcdef"):
            self.assertNotIn(value, values)
        self.assertEqual(self.colors()["#ffffff"]["count"], 2)  # #ffffff and hsl(), not url(white.png) or the comment

    def test_locations_point_at_lines(self):
        self.assertEqual(sorted(self.colors()["#0e7a4b"]["locations"]), ["css/site.css:2", "css/site.css:5", "src/App.tsx:1"])
        self.assertIn("index.html:6", self.colors()["#1b8354"]["locations"])
        selectors = {g["selector"]: g["locations"] for g in self.report["conflicts"]["global_selectors"]}
        self.assertEqual(selectors["button"], ["css/site.css:4"])
        self.assertEqual(selectors["h1"], ["css/site.css:7"])

    def test_fonts_and_sizes(self):
        fonts = self.report["fonts"]
        self.assertEqual(fonts["google_fonts"], ["Cairo", "Open Sans"])
        self.assertEqual(fonts["families"][0]["value"], '"Cairo", sans-serif')
        sizes = {s["value"]: s for s in self.report["font_sizes"]}
        self.assertEqual((sizes["16px"]["style"], sizes["16px"]["match"]), ("text-md", "exact"))
        self.assertEqual((sizes["2.25rem"]["px"], sizes["2.25rem"]["style"]), (36.0, "display-md"))
        self.assertEqual(sizes["15px"]["match"], "approximate")

    def test_direction(self):
        direction = self.report["direction"]
        self.assertEqual(direction["html"], [{"where": "index.html:2", "lang": "en", "dir": None}])
        props = direction["physical_properties"]
        for prop in ("margin-left", "border-left", "text-align: left", "left"):
            self.assertIn(prop, props)

    def test_components_conflicts_accessibility(self):
        comps = {k: [c["class"] for c in v] for k, v in self.report["components"].items()}
        self.assertIn("btn-primary", comps["button"])
        self.assertIn("attendBtn", comps["button"])
        self.assertIn("serviceCard", comps["card"])
        self.assertIn("alert-warning", comps["alert"])
        self.assertIn("navbar", comps["navigation"])
        conflicts = self.report["conflicts"]
        self.assertEqual(conflicts["important"]["count"], 1)
        self.assertEqual(sorted(conflicts["dark_mode"]), ["css/site.css:10", "css/site.css:9"])
        self.assertEqual(self.report["breakpoints"], {"max-width 768px": 1})
        self.assertEqual(self.report["accessibility"],
                         {"outline_removed": ["css/site.css:4"], "img_without_alt": ["index.html:7"]})
        self.assertEqual([v["name"] for v in self.report["css_variables"]["items"]], ["--brand", "--accent"])

    def test_read_only(self):
        def snapshot():
            return {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in self.root.rglob("*") if p.is_file()}
        before = snapshot()
        scan(self.root)
        self.assertEqual(snapshot(), before)

    def test_empty_project(self):
        tmp, root = make_project({})
        with tmp:
            report = scan(root)
        self.assertEqual((report["files_scanned"], report["colors"]["distinct"]), (0, 0))

    def test_angular_inline_template_and_styles(self):
        component = ('import { Component } from "@angular/core";\n'
                     '@Component({\n  selector: "app-x",\n'
                     '  template: `<nav class="navbar"><button class="btn btn-primary">x</button></nav>`,\n'
                     '  styles: [`.card { float: left; color: #198754; }`],\n})\nexport class X {}\n')
        tmp, root = make_project({"src/app/x.ts": component})
        with tmp:
            report = scan(root)
        physical = report["direction"]["physical_properties"]
        self.assertEqual(physical["float: left"]["locations"], ["src/app/x.ts:5"])
        classes = {i["class"]: i["markup"] for group in report["components"].values() for i in group}
        self.assertEqual((classes["navbar"], classes["btn-primary"]), (1, 1))
        self.assertIn("#198754", [c["value"] for c in report["colors"]["values"]])


if __name__ == "__main__":
    unittest.main()
