#!/usr/bin/env python3
"""Copy the dga CSS layer into a project.

Copies, under DEST (relative to PROJECT):
  css/dga.css               fonts + tokens + components
  fonts/*.woff2, OFL.txt    IBM Plex Sans Arabic and IBM Plex Sans
  js/dga-header.js          mobile menu for the nav header (optional for the page to work; skipped with --no-js)
  css/dga-tailwind.css      token mapping for Tailwind 4, imported after "tailwindcss"   (with --tailwind)
  dga-demo.html             the component demo page, linked to css/dga.css   (with --demo)

The folder layout keeps dga.css's relative font URLs (../fonts/) working, so copy the folder as a whole.

Usage: python3 scripts/copy_assets.py PROJECT --dest public/dga [--demo] [--tailwind] [--no-js] [--apply]
Without --apply it only lists what it would write. Existing files with the same content are skipped;
different ones are reported as "replace".
"""
import argparse
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"


def demo_page():
    html = (ASSETS / "demo" / "components.html").read_text(encoding="utf-8")
    html = re.sub(r'[ \t]*<link rel="stylesheet" href="\.\./css/[^"]+">\n', "", html)
    html = html.replace("</title>", '</title>\n  <link rel="stylesheet" href="css/dga.css">', 1)
    # The demo page is the skill's own file, so it carries the generator meta (with the repo URL) itself.
    if 'name="generator"' not in html:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from attribution import GENERATOR
        html = html.replace("</title>", f'</title>\n  <meta name="generator" content="{GENERATOR}">', 1)
    return html


def plan(project, dest, with_demo, with_tailwind=False, with_js=True):
    base = project / dest
    items = [(ASSETS / "css" / "dga.css", base / "css" / "dga.css")]
    if with_tailwind:
        items.append((ASSETS / "css" / "dga-tailwind.css", base / "css" / "dga-tailwind.css"))
    items += [(f, base / "fonts" / f.name) for f in sorted((ASSETS / "fonts").iterdir()) if f.suffix in (".woff2", ".txt")]
    if with_js:
        items.append((ASSETS / "js" / "dga-header.js", base / "js" / "dga-header.js"))
    out = []
    for src, dst in items:
        data = src.read_bytes()
        action = "add" if not dst.exists() else ("unchanged" if dst.read_bytes() == data else "replace")
        out.append({"file": str(dst.relative_to(project)), "action": action, "data": data})
    if with_demo:
        data = demo_page().encode("utf-8")
        dst = base / "dga-demo.html"
        action = "add" if not dst.exists() else ("unchanged" if dst.read_bytes() == data else "replace")
        out.append({"file": str(dst.relative_to(project)), "action": action, "data": data})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    ap.add_argument("--dest", required=True, help="folder inside the project, e.g. public/dga, src/assets/dga, assets/dga")
    ap.add_argument("--demo", action="store_true", help="also write dga-demo.html")
    ap.add_argument("--tailwind", action="store_true", help="also write css/dga-tailwind.css (Tailwind 4 projects)")
    ap.add_argument("--no-js", action="store_true", help="skip js/dga-header.js (stacks that render the menu themselves)")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    project = Path(args.project).resolve()
    steps = plan(project, args.dest, args.demo, args.tailwind, not args.no_js)
    if args.apply:
        for s in steps:
            if s["action"] != "unchanged":
                path = project / s["file"]
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(s["data"])
    print(json.dumps({"applied": args.apply, "dest": args.dest,
                      "changes": [{k: v for k, v in s.items() if k != "data"} for s in steps]}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
