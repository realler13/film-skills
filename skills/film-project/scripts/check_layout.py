#!/usr/bin/env python3
"""Check a film folder against the folder standard (numbered-v1, templates/layout.json).

Every agent runs this before it says its work is finished, and check_gates.py runs it at every gate. It reports:

  outside    a folder or loose file at the root that the standard does not name; a folder directly inside a
             numbered stage folder that its stage does not allow (layout.json "subfolders" plus the stage
             vocabulary: prompts, tasks, reviews, pages, out, media)
  missing    a numbered folder, its README.md, a standard subfolder that is not git-ignored, or a root file
             (AGENTS.md, CLAUDE.md, LAYOUT.md, README.md, HANDOFF.md, DECISIONS.md, project.json, MEDIA.md,
             .gitignore); .gitignore without the **/out/ and **/media/ lines
  misplaced  an image, sound, video or PDF outside out/, media/, public/ or checkpoints/ (layout.json
             "mediaAllowed" names the exceptions, such as 13-final/recipe/img/*.jpg); an .html file outside
             src/ and outside a pages/ folder (layout.json "htmlAllowed"); runnable source (.py, .ts, .js, .sh
             ...) inside a numbered folder (code lives in src/, scripts in tools/)
  naming     a file or folder name with a space or a non-ASCII character (outside out/ and media/, where
             supplier names are kept as downloaded)

Warnings (shown, exit 0 unless --strict): a missing machinery folder (tools/, src/, public/, checkpoints/), a page
in pages/ whose first line does not name its builder, files in a stage folder that the variant does not use
(07, 08 and 09 in a code-only film), project.json without "layout": "numbered-v1".

A film that keeps an older folder lists it in the "Deviations" section of its LAYOUT.md, as a table row whose
first cell is the path in backticks (| `exports/` | 11-cut/out/, 13-final/master/out/ |). A listed path and
everything under it is accepted. The checker never looks inside .git, node_modules, checkpoints, public, out/ or
media/ folders, and never writes anything.

  --json      print the findings as JSON
  --strict    warnings count as violations
  --max N     findings shown per kind (default 40; all with --json)

Exit 0 when there is no violation, 1 when there is at least one, 2 on a usage error. Standard library.

Examples:
  check_layout.py .
  check_layout.py new-film --strict
  check_layout.py . --json > layout-report.json
"""
import argparse
import fnmatch
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import film_layout  # noqa: E402

VOCAB_DIRS = {"prompts", "tasks", "reviews", "pages", "out", "media"}
ROOT_REQUIRED = ["AGENTS.md", "CLAUDE.md", "LAYOUT.md", "README.md", "HANDOFF.md", "DECISIONS.md", "project.json",
                 "MEDIA.md", ".gitignore"]
NEVER_DESCEND = {".git", "node_modules", "checkpoints", "public", ".claude", ".agents", ".codex", ".gemini",
                 ".github", "__pycache__"}   # each agent's own settings folder
KEBAB = re.compile(r"^[a-z0-9]+(?:[-_.][a-z0-9]+)*$")
CODE_ONLY_UNUSED = ("07-sheets", "08-frames", "09-takes")


def deviations(root):
    """Paths listed in the Deviations section of LAYOUT.md (first table cell, in backticks)."""
    f = Path(root) / "LAYOUT.md"
    if not f.is_file():
        return []
    out, inside = [], False
    for line in f.read_text(encoding="utf-8", errors="replace").splitlines():
        if line.startswith("#"):
            inside = "deviation" in line.lower()
            continue
        if not inside or not line.strip().startswith("|"):
            continue
        cell = line.strip().strip("|").split("|")[0].strip()
        m = re.fullmatch(r"`([^`]+)`", cell)
        if m and not m.group(1).startswith("<"):
            out.append(m.group(1).strip().rstrip("/"))
    return out


def under(rel, prefixes):
    return any(rel == p or rel.startswith(p + "/") for p in prefixes)


def matches(rel, patterns):
    return any(fnmatch.fnmatch(rel, pat) for pat in patterns)


def check(root):
    root = Path(root)
    std = film_layout.standard()
    pj = film_layout.project_json(root)
    variant = pj.get("variant", "generated")
    numbered = list(std["subfolders"])
    machinery = list(std["machinery"])
    root_files = set()
    for item in std["rootFiles"]:
        for name in item["file"].split(","):
            root_files.add(name.strip())
    story = pj.get("storyFile") or "PROJECT-STORY.md"
    root_files.add(story)
    root_globs = list(std.get("rootAllowed") or [])
    media_ext = set(std["mediaExtensions"])
    code_ext = set(std["codeExtensions"])
    dev = deviations(root)
    found = []  # (level, kind, path, message)

    def add(level, kind, path, msg):
        found.append({"level": level, "kind": kind, "path": path, "message": msg})

    if not (root / "project.json").is_file():
        add("violation", "missing", "project.json", "no project.json: is this a film root? (init_project.py)")
    elif pj.get("layout") != std["layout"]:
        add("warning", "layout", "project.json",
            f"\"layout\" is {pj.get('layout')!r}, this check applies {std['layout']!r}")

    # root entries
    for entry in sorted(root.iterdir(), key=lambda p: p.name):
        name = entry.name
        if under(name, dev):
            continue
        if entry.is_dir():
            if name in numbered or name in machinery or name in NEVER_DESCEND or matches(name, root_globs):
                continue
            add("violation", "outside", name + "/",
                "folder outside the standard: work goes in its stage folder (LAYOUT.md); never invent a top-level folder")
        else:
            if name in root_files or matches(name, root_globs):
                continue
            add("violation", "outside", name, "loose file at the root: move it to its stage folder (LAYOUT.md)")

    for name in ROOT_REQUIRED:
        if not (root / name).exists() and not under(name, dev):
            add("violation", "missing", name, "root file required by the standard")
    gi = root / ".gitignore"
    if gi.is_file():
        lines = {l.strip() for l in gi.read_text(encoding="utf-8", errors="replace").splitlines()}
        for need in ("**/out/", "**/media/"):
            if need not in lines:
                add("violation", "missing", ".gitignore", f"no line {need} (media must never be committed)")

    # numbered folders, their README, their standard subfolders
    for top in numbered:
        d = root / top
        if not d.is_dir():
            add("violation", "missing", top + "/", "numbered stage folder required by the standard")
            continue
        if not (d / "README.md").is_file():
            add("violation", "missing", top + "/README.md", "every stage folder has a README saying what goes there")
    for f in std["folders"]:
        rel = f["path"]
        top = rel.split("/")[0]
        if "/" not in rel or "*" in rel or f.get("ignored") or top not in numbered:
            continue
        if variant == "code-only" and top in CODE_ONLY_UNUSED:
            continue
        if under(rel, dev) or not (root / top).is_dir():
            continue
        if not (root / rel).is_dir():
            add("violation", "missing", rel + "/", "standard subfolder (init_project.py --fill restores it)")
    for m in machinery:
        if m == "node_modules":
            continue
        if not (root / m).is_dir() and not under(m, dev):
            add("warning", "missing", m + "/", "machinery folder not present")

    # depth-1 folders inside each numbered folder
    for top in numbered:
        d = root / top
        if not d.is_dir():
            continue
        allowed = set(std["subfolders"][top]) | VOCAB_DIRS
        wild = "*" in allowed
        for sub in sorted(p for p in d.iterdir() if p.is_dir()):
            rel = f"{top}/{sub.name}"
            if sub.name in allowed or under(rel, dev):
                continue
            if wild and KEBAB.match(sub.name):
                continue
            add("violation", "outside", rel + "/",
                f"not a folder of {top} (allowed: {', '.join(sorted(allowed - {'*'}))}"
                + (", or one lower-case kebab name per source, supplier or piece" if wild else "") + ")")
        if variant == "code-only" and top in CODE_ONLY_UNUSED:
            extra = [p.name for p in d.iterdir() if p.name != "README.md"]
            if extra:
                add("warning", "variant", top + "/", f"a code-only film does not use {top}; it holds {', '.join(sorted(extra))}")

    # walk for file types and names
    for dirpath, dirnames, filenames in os.walk(root):
        here = Path(dirpath)
        relhere = "" if here == root else here.relative_to(root).as_posix()
        keep = []
        for dn in sorted(dirnames):
            rel = f"{relhere}/{dn}" if relhere else dn
            if (not relhere and dn in NEVER_DESCEND) or dn in ("out", "media") or under(rel, dev):
                continue
            if rel == "04-archive/consent":
                continue
            if " " in dn or not dn.isascii():
                add("violation", "naming", rel + "/", "space or non-ASCII character in a folder name")
            keep.append(dn)
        dirnames[:] = keep
        for fn in sorted(filenames):
            rel = f"{relhere}/{fn}" if relhere else fn
            if under(rel, dev):
                continue
            top = rel.split("/")[0]
            ext = os.path.splitext(fn)[1].lower()
            if " " in fn or not fn.isascii():
                add("violation", "naming", rel, "space or non-ASCII character in a file name")
            if ext in media_ext and not matches(rel, std["mediaAllowed"]):
                add("violation", "misplaced", rel, "media outside out/ or media/ (git would see it; MEDIA.md lists where media lives)")
            elif ext == ".html" and top != "src":
                if not matches(rel, std["htmlAllowed"]):
                    add("violation", "misplaced", rel, "an .html page lives in a pages/ folder and is generated")
                elif "/pages/" in "/" + rel:
                    try:
                        with open(here / fn, encoding="utf-8", errors="replace") as fh:
                            head = fh.read(400).lower()
                    except OSError:
                        head = ""
                    if "generated by" not in head:
                        add("warning", "page", rel, "first line does not say 'generated by <tool> from <inputs>; do not edit'")
            elif ext in code_ext and top in numbered:
                add("violation", "misplaced", rel, "runnable source in a stage folder: code lives in src/, scripts in tools/")
    return found


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".", help="film root (default: .)")
    ap.add_argument("--json", action="store_true", help="print JSON")
    ap.add_argument("--strict", action="store_true", help="warnings count as violations")
    ap.add_argument("--max", type=int, default=40, help="findings shown per kind (default: 40)")
    a = ap.parse_args()
    root = Path(a.project).expanduser()
    if not root.is_dir():
        print(f"error: {root} is not a folder", file=sys.stderr)
        return 2
    try:
        found = check(root)
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    if a.strict:
        for f in found:
            f["level"] = "violation"
    nv = sum(1 for f in found if f["level"] == "violation")
    nw = len(found) - nv
    std = film_layout.standard()["layout"]
    if a.json:
        print(json.dumps({"layout": std, "violations": nv, "warnings": nw, "findings": found}, indent=2,
                         ensure_ascii=False))
    else:
        print(f"layout check ({std}): {root}")
        for level in ("violation", "warning"):
            kinds = {}
            for f in found:
                if f["level"] == level:
                    kinds.setdefault(f["kind"], []).append(f)
            for kind, items in kinds.items():
                print(f"\n{level.upper()}S, {kind} ({len(items)})")
                for f in items[:a.max]:
                    print(f"  {f['path']}: {f['message']}")
                if len(items) > a.max:
                    print(f"  ... {len(items) - a.max} more (--max)")
        print()
        if nv:
            print(f"FAIL: {nv} violation(s), {nw} warning(s). Fix them, or list a kept older folder under "
                  "'Deviations' in LAYOUT.md.")
        else:
            print(f"PASS: no violation, {nw} warning(s).")
    return 1 if nv else 0


if __name__ == "__main__":
    sys.exit(main())
