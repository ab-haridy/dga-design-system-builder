#!/usr/bin/env python3
"""Copy a template folder from assets/templates/ into a project and fill its {{placeholders}}.

Used for stacks whose starter is a whole folder (the WordPress theme, the Drupal theme).

Usage:
  python3 scripts/write_template.py TEMPLATE DEST --set site_name="اسم الجهة" --set theme_slug=dga_site [--apply]

  TEMPLATE  folder under assets/templates/, e.g. wordpress/theme
  DEST      target folder (created when missing)
  --set     KEY=VALUE for every {{KEY}} in the template; {{year}} defaults to the current year
  --apply   write the files (default: dry run, prints what it would do)

A placeholder may also appear in a file name (for example {{theme_slug}}.info.yml).
Stops with an error when a placeholder has no value, so nothing is written half filled.
Existing files with the same content are reported "unchanged"; different ones "replace".
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "assets" / "templates"
PLACEHOLDER = re.compile(r"\{\{([a-z_]+)\}\}")
TEXT = {".php", ".html", ".css", ".js", ".json", ".yml", ".yaml", ".twig", ".md", ".txt", ".theme", ".svg"}


def fill(text, values, where):
    missing = sorted({m for m in PLACEHOLDER.findall(text) if m not in values})
    if missing:
        sys.exit(f"{where}: no value for {', '.join('{{' + m + '}}' for m in missing)} (pass --set KEY=VALUE)")
    return PLACEHOLDER.sub(lambda m: values[m.group(1)], text)


def plan(template, dest, values):
    src_root = TEMPLATES / template
    if not src_root.is_dir():
        sys.exit(f"no template folder {src_root.relative_to(SKILL)}")
    out = []
    for src in sorted(p for p in src_root.rglob("*") if p.is_file() and p.name != ".DS_Store"):
        rel = fill(str(src.relative_to(src_root)), values, str(src.relative_to(SKILL)))
        dst = dest / rel
        data = src.read_bytes()
        if src.suffix in TEXT:
            data = fill(data.decode("utf-8"), values, str(src.relative_to(SKILL))).encode("utf-8")
        action = "add" if not dst.exists() else ("unchanged" if dst.read_bytes() == data else "replace")
        out.append({"file": str(dst), "action": action, "data": data})
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("template")
    ap.add_argument("dest")
    ap.add_argument("--set", action="append", default=[], metavar="KEY=VALUE")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    values = {"year": str(datetime.date.today().year)}
    for item in args.set:
        key, sep, value = item.partition("=")
        if not sep:
            sys.exit(f"--set needs KEY=VALUE, got {item!r}")
        values[key] = value
    steps = plan(args.template, Path(args.dest).resolve(), values)
    if args.apply:
        for s in steps:
            if s["action"] in ("add", "replace"):
                Path(s["file"]).parent.mkdir(parents=True, exist_ok=True)
                Path(s["file"]).write_bytes(s["data"])
    print(json.dumps({"applied": args.apply, "files": [{k: v for k, v in s.items() if k != "data"} for s in steps]},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
