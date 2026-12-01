#!/usr/bin/env python3
"""Add or update the dga-design-system-builder attribution in a project's <head>.

The attribution is an HTML comment between start/end markers plus <meta name="generator">.
Running it again replaces the block instead of adding a second one.

Where it goes (references/attribution.md):
  html       every *.html page given with --files, or all pages found (skips node_modules, dist, build)
  angular    src/index.html
  vue        index.html (Vite); Nuxt: manual, nuxt.config app.head
  nextjs     app router: generator in `export const metadata` of app/layout.(tsx|jsx|ts|js)
             pages router: <meta name="generator"> inside <Head> of pages/_document.(tsx|jsx)
             (React does not render HTML comments, so Next.js gets the meta tag only)
  wordpress  a wp_head action in functions.php
  drupal     templates/html.html.twig of the theme (after <head>)

Usage:
  python3 scripts/attribution.py PROJECT --stack STACK [--date YYYY-MM-DD] [--files a.html b.html] [--apply]
Without --apply nothing is written: it prints what would change (JSON). Exit 1 if something needs manual work.
"""
import argparse
import datetime
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERSION = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
NAME = "dga-design-system-builder"
SOURCE = "https://github.com/ab-haridy/dga-design-system-builder"
START, END = f"{NAME}:start", f"{NAME}:end"
# The generator meta names the repo too: it is the one trace that survives HTML minifiers and React (Next.js).
GENERATOR = f"{NAME} {VERSION} ({SOURCE})"
SKIP = {"node_modules", ".git", "vendor", "dist", "build", ".next", ".nuxt", ".angular", "coverage"}


def comment_lines(stack, date):
    return [
        f"<!-- {START}",
        "  نظام التصميم: مبني وفق معايير هيئة الحكومة الرقمية (DGA)",
        f"  Built with: {NAME} v{VERSION}",
        f"  Source: {SOURCE}",
        f"  Stack: {stack} | Tokens: v{VERSION} | Installed: {date}",
        "  Docs: DESIGN_SYSTEM.md",
        f"{END} -->",
        f'<meta name="generator" content="{GENERATOR}">',
    ]


def html_block(stack, date, indent):
    return "\n".join(indent + line for line in comment_lines(stack, date))


# A previous block: the comment, and the meta line right after it if present.
BLOCK_RE = re.compile(r"[ \t]*<!-- " + re.escape(START) + r".*?" + re.escape(END) + r" -->\n?(?:[ \t]*<meta name=\"generator\" content=\"" + re.escape(NAME) + r"[^\"]*\">\n?)?", re.S)


def patch_html(text, stack, date):
    """Insert the block right after <head ...>, or replace an existing block."""
    if BLOCK_RE.search(text):
        indent = re.match(r"[ \t]*", BLOCK_RE.search(text).group(0)).group(0)
        return BLOCK_RE.sub(lambda _: html_block(stack, date, indent) + "\n", text, count=1)
    # Ignore "<head>" written inside HTML, Twig or JSX comments (template docblocks often mention it).
    comments = [m.span() for m in re.finditer(r"<!--.*?-->|\{#.*?#\}|\{/\*.*?\*/\}", text, re.S)]
    head = next((m for m in re.finditer(r"<head\b[^>]*>[ \t]*\n?", text, re.I)
                 if not any(a <= m.start() < b for a, b in comments)), None)
    if not head:
        return None
    head_close = re.search(r"</head>", text[head.end():], re.I)
    head_body_end = head.end() + head_close.start() if head_close else len(text)
    # Keep <meta charset> first: browsers look for it in the first 1024 bytes. Insert after it when present.
    charset = re.compile(r"<meta\s+charset=[^>]*>[ \t]*\n?", re.I).search(text, head.end(), head_body_end)
    anchor = charset or head
    line_start = text.rfind("\n", 0, anchor.start()) + 1
    indent = re.match(r"[ \t]*", text[line_start:]).group(0) + ("" if charset else "  ")
    newline_before = "" if anchor.group(0).endswith("\n") else "\n"
    return text[:anchor.end()] + newline_before + html_block(stack, date, indent) + "\n" + text[anchor.end():]


def patch_functions_php(text, stack, date):
    body = "\n".join(comment_lines(stack, date))
    block = (
        f"// {START}\n"
        "add_action('wp_head', function () {\n"
        f"    echo <<<'DGA'\n{body}\nDGA;\n"
        "    echo \"\\n\";\n"
        "}, 1);\n"
        f"// {END}\n"
    )
    existing = re.compile(r"// " + re.escape(START) + r".*?// " + re.escape(END) + r"\n?", re.S)
    if existing.search(text):
        return existing.sub(lambda _: block, text, count=1)
    text = text.rstrip("\n")
    if text.endswith("?>"):
        text = text[:-2].rstrip("\n") + "\n\n" + block + "?>\n"
        return text
    return text + "\n\n" + block


def patch_next_metadata(text):
    """app router layout: add or update `generator` in `export const metadata = {`."""
    value = f'generator: "{GENERATOR}", // {NAME}'
    tagged = re.compile(r"[ \t]*generator:\s*[\"'][^\"']*[\"'],?\s*//\s*" + re.escape(NAME) + r"[^\n]*")
    if tagged.search(text):
        return tagged.sub(lambda m: re.match(r"[ \t]*", m.group(0)).group(0) + value, text, count=1)
    if re.search(r"\bgenerator\s*:", text) or "generateMetadata" in text:
        return None  # someone else sets it, or metadata is computed: leave it to a person
    m = re.search(r"export\s+const\s+metadata(\s*:\s*Metadata)?\s*=\s*\{[ \t]*\n?", text)
    if m:
        return text[:m.end()] + ("" if m.group(0).endswith("\n") else "\n") + "  " + value + "\n" + text[m.end():]
    return text.rstrip("\n") + f"\n\nexport const metadata = {{\n  {value}\n}};\n"


def patch_next_document(text):
    meta = f'<meta name="generator" content="{GENERATOR}" /> {{/* {NAME} */}}'
    tagged = re.compile(r"[ \t]*<meta name=\"generator\" content=\"" + re.escape(NAME) + r"[^\"]*\" />[^\n]*")
    if tagged.search(text):
        return tagged.sub(lambda m: re.match(r"[ \t]*", m.group(0)).group(0) + meta, text, count=1)
    m = re.search(r"<Head>[ \t]*\n", text)
    if not m:
        return None
    line_start = text.rfind("\n", 0, m.start()) + 1
    indent = re.match(r"[ \t]*", text[line_start:]).group(0) + "  "
    return text[:m.end()] + indent + meta + "\n" + text[m.end():]


def html_pages(root, given):
    if given:
        return [root / f for f in given]
    # Skip the layer the skill copied (assets/dga/dga-demo.html …): copy_assets.py owns those files.
    return [p for p in sorted(root.rglob("*.html"))
            if not any(part in SKIP or part == "dga" for part in p.relative_to(root).parent.parts)]


def plan(root, stack, date, files):
    """Return a list of {file, action, new_text|snippet}."""
    out = []

    def via(path, fn, manual_hint):
        if not path.exists():
            out.append({"file": str(path.relative_to(root)), "action": "manual", "reason": f"{path.name} not found", "snippet": manual_hint})
            return
        text = path.read_text(encoding="utf-8")
        new = fn(text)
        if new is None:
            out.append({"file": str(path.relative_to(root)), "action": "manual", "reason": "no safe place to insert", "snippet": manual_hint})
        elif new == text:
            out.append({"file": str(path.relative_to(root)), "action": "unchanged"})
        else:
            had = NAME in text
            out.append({"file": str(path.relative_to(root)), "action": "update" if had else "insert", "new_text": new})

    html_hint = html_block(stack, date, "")
    if stack in ("html", "angular", "vue"):
        if stack == "angular":
            targets = [root / "src" / "index.html"]
        elif stack == "vue":
            if (root / "nuxt.config.ts").exists() or (root / "nuxt.config.js").exists():
                out.append({"file": "nuxt.config.ts", "action": "manual", "reason": "Nuxt sets <head> in config",
                            "snippet": f"app: {{ head: {{ meta: [{{ name: 'generator', content: '{GENERATOR}' }}] }} }}"})
                return out
            targets = [root / "index.html"]
        else:
            targets = html_pages(root, files)
            if not targets:
                out.append({"file": "*.html", "action": "manual", "reason": "no HTML pages found", "snippet": html_hint})
        for t in targets:
            via(t, lambda s: patch_html(s, stack, date), html_hint)
    elif stack == "nextjs":
        layouts = [root / d / f"layout.{e}" for d in ("app", "src/app") for e in ("tsx", "jsx", "ts", "js")]
        documents = [root / d / f"_document.{e}" for d in ("pages", "src/pages") for e in ("tsx", "jsx", "ts", "js")]
        layout = next((p for p in layouts if p.exists()), None)
        document = next((p for p in documents if p.exists()), None)
        if layout:
            via(layout, patch_next_metadata, f'export const metadata = {{ generator: "{GENERATOR}" }};')
        elif document:
            via(document, patch_next_document, f'<meta name="generator" content="{GENERATOR}" />')
        else:
            out.append({"file": "app/layout.tsx", "action": "manual", "reason": "no app/layout or pages/_document",
                        "snippet": f'export const metadata = {{ generator: "{GENERATOR}" }};'})
    elif stack == "wordpress":
        via(root / "functions.php", lambda s: patch_functions_php(s, stack, date), patch_functions_php("<?php", stack, date))
    elif stack == "drupal":
        twig = root / "templates" / "html.html.twig"
        via(twig, lambda s: patch_html(s, stack, date),
            "Copy core/modules/system/templates/html.html.twig into the theme's templates/ folder, then run again.")
    else:
        sys.exit(f"unknown stack: {stack}")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("project")
    ap.add_argument("--stack", required=True, choices=["html", "angular", "vue", "nextjs", "wordpress", "drupal"])
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--apply", action="store_true", help="write the changes (default: dry run)")
    args = ap.parse_args()
    root = Path(args.project).resolve()
    steps = plan(root, args.stack, args.date, args.files)
    if args.apply:
        for s in steps:
            if "new_text" in s:
                (root / s["file"]).write_text(s["new_text"], encoding="utf-8")
    report = [{k: v for k, v in s.items() if k != "new_text"} for s in steps]
    print(json.dumps({"applied": args.apply, "version": VERSION, "changes": report}, ensure_ascii=False, indent=2))
    sys.exit(1 if any(s["action"] == "manual" for s in steps) else 0)


if __name__ == "__main__":
    main()
