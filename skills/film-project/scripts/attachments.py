#!/usr/bin/env python3
"""Resolve every shot's image attachments from 06-production/shot-inputs.json and 06-production/catalog.json,
in the fixed order: place, character sheet, look sheet, props. Refuse what must never be attached.

For a row without an explicit "files" list, the list is built from the row's fields:
  place      the set's wall view for "wall" (N, E, S or W: the direction the lens looks), else the set sheet
  cast       each id in "cast" (a superseded entry routes to its "replacedBy"; a never-attach measuring sheet
             routes to the ids in its "resolvesTo", else it is refused)
  looks      each id in "looks"
  props      each id in "props"
For a row with an explicit "files" list (film 7 kept one), the list is checked instead: each file is matched to a
catalog sheet or wall view, and the kinds must not go backwards (place, cast, look, props). A file that is not in
the catalog (an earlier try attached for an edit) is allowed and reported as INFO. A path is written from the
project root. Default sheet and wall paths come from the folder standard (film_layout.py).

Refused, in every row: a retired entry; a never-attach entry (a measuring sheet: its ruler and numbers come back as
lettering); an id that is not in the catalog; any file whose name contains "-pick2." or "-post-proof"; any file in
the catalog's "neverAttachFiles" list. Also refused: a prompt (any string under "prompt", "first", "firstPrompt" or
the "take" object) that names a cast or look entry by its story name ("name"), or that names a never-attach id.
Entries with "nameInPrompts": true are exempt from the name check.

--require-files also fails a row whose attachment is missing on disk (use from the sheets gate, G5, on).
--out FILE writes {"S010": [paths, ...], ...} beside the target and renames it into place. Without --out the lists
are printed. Exit 1 on any refusal, 2 on an unreadable input. Standard library.

Examples:
  attachments.py . --check                     # report refusals only
  attachments.py . --out 06-production/attachments.json
  attachments.py . --check --require-files
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import film_layout  # noqa: E402

RANK = {"place": 0, "cast": 1, "look": 2, "props": 3}
GROUP_KIND = {"sets": "place", "cast": "cast", "looks": "look", "props": "props"}
PROMPT_KEYS = ("prompt", "first", "firstPrompt", "flow", "alternateFlow", "insertPrompt")


def load(root, catalog_rel, inputs_rel):
    catalog = json.loads((root / catalog_rel).read_text(encoding="utf-8"))
    rows = json.loads((root / inputs_rel).read_text(encoding="utf-8"))
    if isinstance(rows, dict):
        rows = rows.get("shots", [])
    return catalog, rows


def index(catalog, root=None):
    m = film_layout.paths(root)
    DEFAULT_SHEET, DEFAULT_WALL = m["sheetPattern"], m["wallPattern"]
    by_id, by_path = {}, {}
    for group, kind in GROUP_KIND.items():
        for item in catalog.get(group) or []:
            by_id[item["id"]] = (group, item)
            sheet = item.get("sheet") or DEFAULT_SHEET.format(group=group, id=item["id"])
            by_path[sheet] = (kind, item)
            if group == "sets":
                for d in dict.fromkeys([*"NESW", *(item.get("wallViews") or {})]):   # a fifth registered angle too
                    wp = (item.get("wallViews") or {}).get(d) or DEFAULT_WALL.format(id=item["id"], d=d)
                    by_path[wp] = ("place", item)
    return by_id, by_path


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from strings(v)


def resolve_all(root, catalog_rel=None, inputs_rel=None, require_files=False):
    """Return (lists, errors, infos). lists maps shot id to its ordered attachment paths."""
    root = Path(root)
    m = film_layout.paths(root)
    DEFAULT_SHEET, DEFAULT_WALL = m["sheetPattern"], m["wallPattern"]
    catalog, rows = load(root, catalog_rel or m["catalog"], inputs_rel or m["shotInputs"])
    by_id, by_path = index(catalog, root)
    banned_files = set(catalog.get("neverAttachFiles") or [])
    never_ids = [i for i, (_, it) in by_id.items() if it.get("neverAttach")]
    names = []
    for group in ("cast", "looks"):
        for it in catalog.get(group) or []:
            n = (it.get("name") or "").strip()
            if n and not it.get("nameInPrompts") and not n.startswith("<"):
                names.append((n, it["id"]))
    lists, errors, infos = {}, [], []

    def entry_paths(sid, ident, want_group, depth=0):
        if ident not in by_id:
            errors.append(f"{sid}: {ident} is not in the catalog")
            return []
        group, item = by_id[ident]
        if want_group and group != want_group:
            errors.append(f"{sid}: {ident} is a {group} entry, listed under {want_group}")
        if item.get("retired"):
            errors.append(f"{sid}: {ident} is retired")
            return []
        if item.get("replacedBy"):
            if depth < 5:
                return entry_paths(sid, item["replacedBy"], None, depth + 1)
            errors.append(f"{sid}: {ident} ends a replacedBy chain longer than five or a loop")   # never the old sheet
            return []
        if item.get("neverAttach"):
            if item.get("resolvesTo") and depth < 5:
                out = []
                for other in item["resolvesTo"]:
                    out += entry_paths(sid, other, None, depth + 1)
                infos.append(f"{sid}: measuring sheet {ident} resolved to {', '.join(item['resolvesTo'])}")
                return out
            errors.append(f"{sid}: {ident} is a never-attach measuring sheet")
            return []
        return [item.get("sheet") or DEFAULT_SHEET.format(group=group, id=ident)]

    for row in rows:
        sid = row.get("id", "?")
        if "_template" in row:
            errors.append(f"{sid}: still the template row (it has a _template key)")
            continue
        if "files" in row:
            paths = list(row["files"])
            last = -1
            for p in paths:
                kind = by_path.get(p, (None, None))[0]
                item = by_path.get(p, (None, None))[1]
                if kind is None:
                    infos.append(f"{sid}: {p} is not a catalog sheet (allowed, e.g. an earlier try for an edit)")
                    continue
                if item.get("retired"):
                    errors.append(f"{sid}: {p} belongs to retired entry {item['id']}")
                if item.get("neverAttach"):
                    errors.append(f"{sid}: {p} is the never-attach measuring sheet {item['id']}")
                if item.get("replacedBy"):
                    errors.append(f"{sid}: {p} is superseded by {item['replacedBy']}")
                if RANK[kind] < last:
                    errors.append(f"{sid}: {p} ({kind}) comes after a later kind; order is place, cast, look, props")
                last = max(last, RANK[kind])
        else:
            paths = []
            if row.get("set"):
                if row["set"] not in by_id or by_id[row["set"]][0] != "sets":
                    errors.append(f"{sid}: set {row['set']} is not a set in the catalog")
                else:
                    item = by_id[row["set"]][1]
                    d = row.get("wall")
                    if item.get("retired"):
                        errors.append(f"{sid}: set {row['set']} is retired")
                    elif item.get("neverAttach"):
                        errors.append(f"{sid}: set {row['set']} is a never-attach entry")
                    elif item.get("replacedBy"):
                        errors.append(f"{sid}: set {row['set']} is superseded by {item['replacedBy']}")
                    elif d:
                        paths.append((item.get("wallViews") or {}).get(d) or DEFAULT_WALL.format(id=item["id"], d=d))
                    else:
                        paths.append(item.get("sheet") or DEFAULT_SHEET.format(group="sets", id=item["id"]))
            for field, group in (("cast", "cast"), ("looks", "looks"), ("props", "props")):
                for ident in row.get(field) or []:
                    for p in entry_paths(sid, ident, group):
                        if p not in paths:
                            paths.append(p)
        for p in paths:
            name = Path(p).name
            if "-pick2." in name or "-post-proof" in name:
                errors.append(f"{sid}: {p} is an archived duplicate or a post proof")
            if p in banned_files:
                errors.append(f"{sid}: {p} is on the catalog's never-attach list")
            if require_files and not (root / p).is_file():
                errors.append(f"{sid}: {p} is missing on disk")
        text = " ".join(s for k in PROMPT_KEYS if k in row for s in strings(row[k]))
        text += " " + " ".join(strings(row.get("take") or {}))
        pf = (row.get("take") or {}).get("promptFile")
        if isinstance(pf, str) and (root / pf).is_file():   # the video prompt as sent, not only its metadata
            text += " " + (root / pf).read_text(encoding="utf-8", errors="replace")
        for n, ident in names:
            if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", text, re.I):
                errors.append(f"{sid}: a prompt names {ident} by its story name {n!r}; describe by look")
        for ident in never_ids:
            if re.search(r"(?<![\w-])" + re.escape(ident) + r"(?![\w-])", text):
                errors.append(f"{sid}: a prompt names the never-attach sheet {ident}")
        lists[sid] = paths
    return lists, errors, infos


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".", help="project root (default: .)")
    ap.add_argument("--catalog", help="catalog, relative to the project root (default: paths.catalog)")
    ap.add_argument("--inputs", help="shot inputs, relative to the project root (default: paths.shotInputs)")
    ap.add_argument("--check", action="store_true", help="print refusals only")
    ap.add_argument("--require-files", action="store_true", help="also fail on attachments missing on disk")
    ap.add_argument("--out", help="write the lists as JSON to this file (relative to the project root)")
    a = ap.parse_args()
    root = Path(a.project)
    try:
        lists, errors, infos = resolve_all(root, a.catalog, a.inputs, a.require_files)
    except (OSError, ValueError, KeyError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    if not a.check and not a.out:
        for sid, paths in lists.items():
            print(f"{sid}: " + (", ".join(paths) or "(no attachments)"))
    for i in infos:
        print(f"INFO {i}")
    for e in errors:
        print(f"REFUSED {e}")
    if a.out and not errors:
        out = root / a.out
        tmp = out.with_name(f".{out.name}.part")
        tmp.write_text(json.dumps(lists, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, out)
        print(f"wrote {a.out}: {len(lists)} shots")
    elif a.out:
        print(f"not written: {a.out} (fix the refusals first)")
    print(f"{len(lists)} shots, {sum(len(v) for v in lists.values())} attachments, {len(errors)} refused")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
