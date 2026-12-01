#!/usr/bin/env python3
"""Compare a previous install of the dga layer with this version of the skill, read-only.

Reads PROJECT/dga.config.json (written at install time) and the dga files in the project, and reports
only what differs from the current skill:
  versions     installed generator/tokens version vs VERSION
  tokens       --dga-* custom properties added, removed or changed, per context
               (":root", the dark-mode blocks, the tablet/mobile spacing blocks)
  components   whether the component CSS in the installed dga.css differs, and how many rules changed
  files        every other installed asset (fonts, header JS, dga-tailwind.css): unchanged / changed / missing
  attribution  whether the <head> attribution names an older version (attribution.py rewrites it)

Usage: python3 scripts/upgrade_check.py PROJECT
Prints JSON. Never writes to the project. Exit 1 when no dga.config.json is found.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
ASSETS = SKILL / "assets"
VERSION = (SKILL / "VERSION").read_text(encoding="utf-8").strip()
SKIP = {"node_modules", ".git", "dist", "build", ".next", ".nuxt", ".angular", "vendor"}


def blocks(css):
    """Yield (context, body) for every innermost { … } block, context = enclosing preludes joined by ' > '."""
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    stack, start = [], 0
    for i, ch in enumerate(css):
        if ch == "{":
            stack.append((" ".join(css[start:i].split()), i + 1))
            start = i + 1
        elif ch == "}":
            if not stack:
                continue
            prelude, body_start = stack.pop()
            body = css[body_start:i]
            if "{" not in body:
                yield " > ".join([p for p, _ in stack] + [prelude]), body
            start = i + 1


def tokens(css):
    out = {}
    for context, body in blocks(css):
        for name, value in re.findall(r"(--dga-[\w-]+)\s*:\s*([^;]+);", body):
            out[(context, name)] = " ".join(value.split())
    return out


def rules(css):
    """Component rules: every block that sets something other than --dga-* tokens."""
    out = set()
    for context, body in blocks(css):
        decls = [d.strip() for d in body.split(";") if d.strip() and not d.strip().startswith("--dga-")]
        if decls:
            out.add((context, ";".join(" ".join(d.split()) for d in decls)))
    return out


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find(root, name):
    return [p for p in root.rglob(name) if not any(part in SKIP for part in p.relative_to(root).parts)]


def compare_css(installed, current):
    old_t, new_t = tokens(installed), tokens(current)
    changed = [{"context": c, "token": n, "from": old_t[(c, n)], "to": new_t[(c, n)]}
               for (c, n) in sorted(old_t.keys() & new_t.keys()) if old_t[(c, n)] != new_t[(c, n)]]
    added = [{"context": c, "token": n, "value": new_t[(c, n)]} for (c, n) in sorted(new_t.keys() - old_t.keys())]
    removed = [{"context": c, "token": n, "value": old_t[(c, n)]} for (c, n) in sorted(old_t.keys() - new_t.keys())]
    old_r, new_r = rules(installed), rules(current)
    return {"tokens": {"changed": changed, "added": added, "removed": removed},
            "components": {"changed": old_r != new_r, "rules_added": len(new_r - old_r), "rules_removed": len(old_r - new_r)}}


def check(root):
    config_path = root / "dga.config.json"
    if not config_path.exists():
        return None
    config = json.loads(config_path.read_text(encoding="utf-8"))
    report = {
        "versions": {"installed_generator": config.get("generatorVersion"), "installed_tokens": config.get("tokensVersion"),
                     "current": VERSION, "up_to_date": config.get("generatorVersion") == VERSION and config.get("tokensVersion") == VERSION},
        "stack": config.get("stack"),
        "css": [],
        "files": [],
        "attribution": [],
    }
    current_css = (ASSETS / "css" / "dga.css").read_text(encoding="utf-8")
    for css in find(root, "dga.css"):
        entry = {"file": str(css.relative_to(root))}
        entry.update(compare_css(css.read_text(encoding="utf-8"), current_css))
        report["css"].append(entry)
    # Other assets: compare by content with the skill's copy of the same name.
    sources = {p.name: p for p in [*(ASSETS / "fonts").iterdir(), ASSETS / "js" / "dga-header.js", ASSETS / "css" / "dga-tailwind.css"]}
    installed_dirs = {p.parent.parent for p in find(root, "dga.css")}
    for base in sorted(installed_dirs):
        for name, src in sorted(sources.items()):
            hits = [p for p in base.rglob(name)]
            if not hits:
                if name != "dga-tailwind.css" and not (name == "dga-header.js" and config.get("stack") in ("angular", "vue")):
                    report["files"].append({"file": str((base / name).relative_to(root)), "status": "missing"})
                continue
            for p in hits:
                report["files"].append({"file": str(p.relative_to(root)), "status": "unchanged" if sha(p) == sha(src) else "changed"})
    marker = re.compile(r"dga-design-system-builder[ v]+(\d+\.\d+\.\d+)")
    for p in root.rglob("*"):
        if p.is_file() and p.suffix in {".html", ".php", ".twig", ".tsx", ".jsx", ".ts", ".js"} and not any(part in SKIP for part in p.relative_to(root).parts):
            text = p.read_text(encoding="utf-8", errors="ignore")
            versions = sorted(set(marker.findall(text)))
            if versions and "dga-header" not in p.name:
                report["attribution"].append({"file": str(p.relative_to(root)), "versions": versions, "outdated": versions != [VERSION]})
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    root = Path(ap.parse_args().project).resolve()
    report = check(root)
    if report is None:
        print(json.dumps({"error": "no dga.config.json: not installed by this skill"}))
        sys.exit(1)
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
