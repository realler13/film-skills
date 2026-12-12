#!/usr/bin/env python3
"""List the shots a book change makes stale, and refuse sheets that must never be attached together.

Reads the project's per-shot data (shot-inputs.json: a list of rows, or {"shots": [...]}) and, optionally, the
catalog (catalog.json). Read-only: it writes nothing.

Stale listing (a report; exit 0 unless --strict):
  --changed ID      a catalog entry whose sheet or text changed. Matches attached files whose name (without
                    extension) is ID, or ID-N/-E/-S/-W (set wall views), plus the entry's own "sheet" and "source"
                    paths from the catalog. --prefix also matches ID-anything (a group id matches its members).
  --sheet PATH      an image that changed; matched against attached files by path ending or by file name.
  --text PHRASE     wording that changed; lists rows with the phrase in any string field (case-insensitive).

Pairs check (exit 1 on any hit):
  --pairs FILE      JSON list of pairs [["07-sheets/out/props/HELMET.png", "07-sheets/out/cast/X02-1.png"], ...]
                    that show one object differently and must never be attached to the same job. A row attaching both is reported.

Paths follow the film-project layout (references/layout.md): the shot data, catalog and pairs live in 06-production/,
the sheets in 07-sheets/out/. Run from the film's root.

Examples:
  python3 book_stale.py --shots 06-production/shot-inputs.json --catalog 06-production/catalog.json --changed SECHALL
  python3 book_stale.py --shots 06-production/shot-inputs.json --text "green negotiator phone"
  python3 book_stale.py --shots 06-production/shot-inputs.json --pairs 06-production/never-together.json
"""

import argparse
import json
import sys
from pathlib import PurePosixPath

WALLS = ("N", "E", "S", "W")


def load_rows(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if isinstance(data, dict):
        for key in ("shots", "rows", "items"):
            if isinstance(data.get(key), list):
                return data[key]
        raise SystemExit(f"{path}: expected a list of rows or an object with a 'shots' list")
    if not isinstance(data, list):
        raise SystemExit(f"{path}: expected a list of rows")
    return data


def load_catalog(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    entries = {}
    for kind, items in data.items():
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and "id" in item:
                    entries[item["id"]] = item
    return entries


def norm(p):
    return str(PurePosixPath(str(p).replace("\\", "/"))).lstrip("./")


def same_file(attached, target):
    a, t = norm(attached), norm(target)
    if a == t or a.endswith("/" + t) or t.endswith("/" + a):
        return True
    return PurePosixPath(a).name == PurePosixPath(t).name and "/" not in t


def stem_matches(attached, entry_id, prefix):
    stem = PurePosixPath(norm(attached)).stem
    if stem == entry_id:
        return True
    if stem.startswith(entry_id + "-"):
        rest = stem[len(entry_id) + 1:]
        return prefix or rest in WALLS
    return False


def strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from strings(v)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shots", required=True, help="the shot data, 06-production/shot-inputs.json")
    ap.add_argument("--catalog", help="06-production/catalog.json, to add each changed entry's sheet path")
    ap.add_argument("--changed", action="append", default=[], metavar="ID", help="changed catalog id (repeatable)")
    ap.add_argument("--sheet", action="append", default=[], metavar="PATH", help="changed image path (repeatable)")
    ap.add_argument("--text", action="append", default=[], metavar="PHRASE", help="changed wording (repeatable)")
    ap.add_argument("--prefix", action="store_true", help="--changed ID also matches ID-anything")
    ap.add_argument("--pairs", help="JSON list of [sheetA, sheetB] pairs never to attach together (06-production/never-together.json)")
    ap.add_argument("--id-key", default="id", help="row id field (default: id)")
    ap.add_argument("--files-key", default="files", help="row attachment list field (default: files)")
    ap.add_argument("--json", action="store_true", help="print the report as JSON")
    ap.add_argument("--strict", action="store_true", help="exit 1 when any row is stale")
    args = ap.parse_args()

    if not (args.changed or args.sheet or args.text or args.pairs):
        ap.error("give at least one of --changed, --sheet, --text or --pairs")

    rows = load_rows(args.shots)
    catalog = load_catalog(args.catalog) if args.catalog else {}

    sheets = list(args.sheet)
    for entry_id in args.changed:
        entry = catalog.get(entry_id)
        if args.catalog and entry is None:
            print(f"warning: {entry_id} is not in the catalog", file=sys.stderr)
        if entry:
            for key in ("sheet",):
                val = entry.get(key)
                if isinstance(val, str):
                    sheets += [s.strip() for s in val.split(",") if s.strip()]

    stale = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        rid = row.get(args.id_key, "?")
        files = row.get(args.files_key) or []
        reasons = []
        for f in files:
            if not isinstance(f, str):
                continue
            for entry_id in args.changed:
                if stem_matches(f, entry_id, args.prefix):
                    reasons.append(f"attaches {f} ({entry_id})")
            for s in sheets:
                if same_file(f, s):
                    reasons.append(f"attaches {f}")
        if args.text:
            blob = "\n".join(strings({k: v for k, v in row.items() if k != args.files_key})).lower()
            for phrase in args.text:
                if phrase.lower() in blob:
                    reasons.append(f"text contains '{phrase}'")
        if reasons:
            stale.append({"id": rid, "reasons": sorted(set(reasons))})

    clashes = []
    if args.pairs:
        with open(args.pairs, encoding="utf-8") as f:
            pairs = json.load(f)
        for row in rows:
            if not isinstance(row, dict):
                continue
            files = [f for f in (row.get(args.files_key) or []) if isinstance(f, str)]
            for pair in pairs:
                if not (isinstance(pair, list) and len(pair) == 2):
                    raise SystemExit(f"{args.pairs}: each pair must be a list of two paths")
                a = [f for f in files if same_file(f, pair[0])]
                b = [f for f in files if same_file(f, pair[1])]
                if a and b:
                    clashes.append({"id": row.get(args.id_key, "?"), "pair": pair})

    if args.json:
        print(json.dumps({"stale": stale, "neverTogether": clashes}, indent=2, ensure_ascii=False))
    else:
        if args.changed or args.sheet or args.text:
            print(f"{len(stale)} of {len(rows)} rows depend on the change; mark them for re-review:")
            for s in stale:
                print(f"  {s['id']}: " + "; ".join(s["reasons"]))
        if args.pairs:
            print(f"{len(clashes)} rows attach two sheets that must never go together:")
            for c in clashes:
                print(f"  {c['id']}: {c['pair'][0]} + {c['pair'][1]}")

    if clashes or (args.strict and stale):
        sys.exit(1)


if __name__ == "__main__":
    main()
