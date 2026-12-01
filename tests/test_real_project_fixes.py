"""Fixes found on a real Next.js 13 + Tailwind 3 + shadcn/ui project (pages router, app/ with CSS only).
Run: python3 -m unittest discover tests"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import detect_stack  # noqa: E402
import report  # noqa: E402
import scan_project  # noqa: E402

COLORS = ["#003752", "#193d58", "#0095a4", "#808080", "#35aff4", "#605cff", "#f5293c", "#868686", "#81919a",
          "#b1b1b1", "#e5e5e5", "#008080", "#ebf7fe", "#fafafa", "#123456", "#654321", "#abcdef", "#fedcba"]


def make_project():
    tmp = tempfile.TemporaryDirectory()
    root = Path(tmp.name)
    files = {
        "package.json": json.dumps({"dependencies": {"next": "13.4.5", "react": "18.2.0", "tailwindcss": "3.3.2"}}),
        "tailwind.config.js": "module.exports = { darkMode: ['class'], theme: { extend: { colors: { primary: 'hsl(var(--primary))' } } } };\n",
        "components.json": json.dumps({"tailwind": {"config": "tailwind.config.js", "css": "app/globals.css"}}),
        "app/globals.css": "@tailwind base;\n:root { --primary: 222.2 47.4% 11.2%; }\n",
        "pages/_app.tsx": "import '../styles/globals.scss';\nexport default function App({ Component, pageProps }: any) { return <Component {...pageProps} />; }\n",
        "pages/_document.tsx": ("import Document, { Html, Head, Main, NextScript } from 'next/document';\n"
                                "export default class D extends Document { render() { return (\n"
                                "<Html dir={this.props.locale === 'ar' ? 'rtl' : 'ltr'} lang={this.props.locale}>\n"
                                "<Head /><body><Main /><NextScript /></body></Html>); } }\n"),
        "pages/index.tsx": ("import { useReactTable } from '@tanstack/react-table';\n"
                            "const t = table.getHeaderGroups().map((g) => g.id);\n"
                            "type E = React.FormEvent;\n"
                            "export default function Home() { return <div className=\"ml-4 text-left pr-2 rounded-l-lg site-base-btn\"><p className={cardClasses}>x</p></div>; }\n"),
        "styles/globals.scss": "".join(f".c{i} {{ color: {c}; }}\n" for i, c in enumerate(COLORS)),
    }
    for rel, content in files.items():
        p = root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return tmp, root


class RealProjectFixes(unittest.TestCase):
    def setUp(self):
        self.tmp, self.root = make_project()

    def tearDown(self):
        self.tmp.cleanup()

    def test_app_folder_without_layout_is_pages_router(self):
        info = detect_stack.detect(self.root)
        self.assertEqual((info["stack"], info["variant"]), ("nextjs", "pages"))
        (self.root / "app" / "layout.tsx").write_text("export default function L({ children }: any) { return children; }\n")
        self.assertEqual(detect_stack.detect(self.root)["variant"], "app")

    def test_js_member_names_are_not_css_classes(self):
        classes = {i["class"] for group in scan_project.scan(self.root)["components"].values() for i in group}
        self.assertNotIn("getHeaderGroups", classes)
        self.assertNotIn("FormEvent", classes)
        self.assertNotIn("cardClasses", classes)  # className={variable}
        self.assertIn("site-base-btn", classes)

    def test_dynamic_lang_dir(self):
        html = scan_project.scan(self.root)["direction"]["html"]
        self.assertEqual({(h["lang"], h["dir"]) for h in html}, {("dynamic", "dynamic")})

    def test_physical_tailwind_utilities(self):
        utils = scan_project.scan(self.root)["direction"]["physical_utilities"]
        self.assertEqual({k: v["logical"] for k, v in utils.items()},
                         {"ml": "ms", "text-left": "text-start", "pr": "pe", "rounded-l": "rounded-s"})

    def test_report(self):
        text = report.build(self.root, date="2026-12-01")
        self.assertIn("Tailwind: 3 ·", text)
        self.assertNotIn("{'version'", text)
        self.assertIn("pages/_app.tsx", text)
        self.assertNotIn("app/layout.tsx", text)
        self.assertIn("shadcn/ui", text)
        self.assertIn("| tailwind.config.js | تعديل |", text)
        self.assertIn("ديناميكي", text)
        self.assertNotIn('lang="ar" dir="rtl"', text.split("## تحويل الألوان")[0])  # no change row for a dynamic dir
        self.assertIn("`ml` → `ms`", text)
        body, _, appendix = text.partition("## ملحق")
        self.assertEqual(body.split("## تحويل الألوان")[1].split("## ")[0].count("\n| `#"), report.TOP_COLORS)
        self.assertEqual(appendix.count("\n| `#"), len(COLORS))


if __name__ == "__main__":
    unittest.main()
