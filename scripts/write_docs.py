#!/usr/bin/env python3
"""Write DESIGN_SYSTEM.md and dga.config.json into a project from assets/templates/.

Both files name the skill's repository (SKILL.md rule 6). On a later run the existing dga.config.json
keeps its installedAt and phasesApplied, and gets the new version and updatedAt.

Usage:
  python3 scripts/write_docs.py PROJECT --stack STACK --mode new|existing --dga-path assets/dga \
      [--name "اسم المشروع"] [--demo-path assets/dga/dga-demo.html] [--component button ...] \
      [--file index.html ...] [--phase foundation ...] [--date YYYY-MM-DD] [--apply]

  PROJECT     the project root (the theme folder for WordPress and Drupal)
  --dga-path  the folder copy_assets.py wrote to, relative to PROJECT
  --file      the project files the skill added or changed (listed in both files)
Dry run unless --apply: prints what it would write.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
TEMPLATES = SKILL / "assets" / "templates"
VERSION = (SKILL / "VERSION").read_text(encoding="utf-8").strip()
NAMES = {"button": "الزر", "card": "البطاقة", "field": "الحقول", "choice": "الاختيار", "tag": "الوسوم",
         "alert": "التنبيهات", "navigation": "التنقل", "content": "الرابط والفاصل والصورة الرمزية والاقتباس",
         "shell": "الترويسة والتذييل ورابط التخطي"}


def build(project, args):
    date = args.date or datetime.date.today().isoformat()
    config_path = project / "dga.config.json"
    previous = {}
    if config_path.exists():
        try:
            previous = json.loads(config_path.read_text(encoding="utf-8"))
        except ValueError:
            previous = {}
    config = json.loads(re.sub(r"\{\{[^}]+\}\}", "", (TEMPLATES / "dga.config.json").read_text(encoding="utf-8")))
    config.update({
        "generatorVersion": VERSION,
        "tokensVersion": VERSION,
        "stack": args.stack,
        "mode": previous.get("mode") or args.mode,
        "installedAt": previous.get("installedAt") or date,
        "updatedAt": date,
        "components": sorted(set(previous.get("components", [])) | set(args.component)),
        "files": sorted(set(previous.get("files", [])) | set(args.file) | {f"{args.dga_path}/"}),
        "phasesApplied": list(dict.fromkeys(previous.get("phasesApplied", []) + args.phase)),
    })
    values = {
        "project_name": args.name or project.name,
        "version": VERSION,
        "date": date,
        "dga_path": args.dga_path,
        "extra_files": "\n".join(f"| `{f}` | ملف المشروع، أضافته المهارة أو عدّلته |" for f in args.file),
        "components": "، ".join(NAMES.get(c, c) for c in config["components"]) or "لا شيء بعد.",
        "demo_path": f"`{args.demo_path}`" if args.demo_path else "لا توجد صفحة عرض في هذا المشروع.",
    }
    doc = re.sub(r"\{\{(\w+)\}\}", lambda m: values[m.group(1)], (TEMPLATES / "DESIGN_SYSTEM.md").read_text(encoding="utf-8"))
    doc = re.sub(r"\n{3,}", "\n\n", doc)
    return {"DESIGN_SYSTEM.md": doc, "dga.config.json": json.dumps(config, ensure_ascii=False, indent=2) + "\n"}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    ap.add_argument("--stack", required=True, choices=["html", "angular", "vue", "nextjs", "wordpress", "drupal"])
    ap.add_argument("--mode", required=True, choices=["new", "existing"])
    ap.add_argument("--dga-path", required=True)
    ap.add_argument("--name")
    ap.add_argument("--demo-path")
    ap.add_argument("--component", action="append", default=[])
    ap.add_argument("--file", action="append", default=[])
    ap.add_argument("--phase", action="append", default=[])
    ap.add_argument("--date")
    ap.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    project = Path(args.project).resolve()
    if not project.is_dir():
        sys.exit(f"not a folder: {project}")
    out = build(project, args)
    report = []
    for name, text in out.items():
        path = project / name
        action = "add" if not path.exists() else ("unchanged" if path.read_text(encoding="utf-8") == text else "update")
        if args.apply and action != "unchanged":
            path.write_text(text, encoding="utf-8")
        report.append({"file": name, "action": action})
    print(json.dumps({"applied": args.apply, "files": report}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
