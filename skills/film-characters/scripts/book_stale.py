#!/usr/bin/env python3
"""List the shots a book change makes stale, and refuse sheets that must never be attached together.

Reads the project's per-shot data (shot-inputs.json: a list of rows, or {"shots": [...]}) and, optionally, the
catalog (catalog.json). Read-only: it writes nothing.
For rows with IDs but no files, supply --attachments, the fresh ID-to-path-list export from
film-project/scripts/attachments.py --out. This keeps replacement and wall rules in one place.
Without the export, --changed can still flag directly named IDs. A path or pair check on a row
without an explicit file list requires the export.

Stale listing (a report; exit 0 unless --strict):
  --changed ID      a changed catalog ID in set, cast, looks or props. Matches attached files whose name (without
                    extension) is ID, or ID-N/-E/-S/-W (set wall views), plus sheet, source and wallViews
                    paths from the catalog. --prefix also matches ID-anything (a group id matches its members).
  --sheet PATH      an image that changed; matched against attached files by path ending, or give a bare file name.
  --text PHRASE     wording that changed; lists rows with the phrase in any string field except the attachment list (case-insensitive).

Pairs check (exit 1 on any hit):
  --pairs FILE      JSON list of pairs [["07-sheets/out/props/HELMET.png", "07-sheets/out/cast/X02-1.png"], ...]
                    that show one object differently and must never be attached to the same job. A row attaching both is reported.

Paths follow the film-project layout (references/layout.md): the shot data, catalog and pairs live in 06-production/,
the sheets in 07-sheets/out/. Run from the film's root.

Examples: see references/bibles.md, Find affected shots.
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
    if not isinstance(data, dict):
        raise ValueError(f"{path}: expected a catalog object")
    entries = {}
    for items in data.values():
        if isinstance(items, list):
            for item in items:
                if isinstance(item, dict) and "id" in item:
                    entries[item["id"]] = item
    return entries


def norm(p):
    s = str(PurePosixPath(str(p).replace("\\", "/")))
    while s.startswith("./"):   # strip "./" only: lstrip("./") turned ../foo.png into foo.png
        s = s[2:]
    return s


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
    ap.add_argument("--attachments", help="resolved paths per shot ID from film-project/scripts/attachments.py --out")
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

    resolved = None
    if args.attachments:
        with open(args.attachments, encoding="utf-8") as f:
            resolved = json.load(f)
        if not isinstance(resolved, dict):
            ap.error("--attachments must map shot IDs to path lists")
    pairs = []
    if args.pairs:
        with open(args.pairs, encoding="utf-8") as f:
            pairs = json.load(f)
        if not isinstance(pairs, list) or any(
            not isinstance(pair, list) or len(pair) != 2 or
            not all(isinstance(path, str) and path.strip() for path in pair)
            for pair in pairs
        ):
            ap.error("--pairs must be a JSON list of two-path lists")

    sheets = list(args.sheet)
    for entry_id in args.changed:
        found = [catalog[entry_id]] if entry_id in catalog else []
        if args.prefix:   # a group id also brings in its members' sheets (X01 -> X01-1, X01-2)
            found += [v for k, v in catalog.items() if k.startswith(entry_id + "-")]
        if args.catalog and not found:
            print(f"warning: {entry_id} is not in the catalog", file=sys.stderr)
        for entry in found:
            for key in ("sheet", "source", "wallViews"):
                val = entry.get(key)
                for path in strings(val):
                    sheets.extend(s.strip() for s in path.split(",") if s.strip())

    stale, clashes = [], []
    seen = set()
    for row in rows:
        if not isinstance(row, dict) or not row.get(args.id_key):
            ap.error(f"each row needs a {args.id_key} field")
        rid = row[args.id_key]
        if str(rid) in seen:
            ap.error(f"duplicate shot ID: {rid}")
        seen.add(str(rid))
        files = row.get(args.files_key)
        if resolved is not None:
            if str(rid) not in resolved or resolved[str(rid)] is None:
                ap.error(f"{rid}: missing from --attachments")
            if files is not None and files != resolved[str(rid)]:
                ap.error(f"{rid}: explicit files differ from --attachments, refresh the export")
            files = resolved[str(rid)]
        if files is None:
            if args.sheet or args.pairs or sheets:
                ap.error(f"{rid}: supply --attachments for path checks without {args.files_key}")
            files = []
        if not isinstance(files, list) or not all(isinstance(f, str) and f.strip() for f in files):
            ap.error(f"{rid}: expected a list of attachment paths")
        reasons = []
        for key in ("set", "cast", "looks", "props"):
            for ident in strings(row.get(key)):
                if any(ident == i or (args.prefix and ident.startswith(i + "-")) for i in args.changed):
                    reasons.append(f"{key} names {ident}")
        for f in files:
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

        for pair in pairs:
            if all(any(same_file(f, path) for f in files) for path in pair):
                clashes.append({"id": rid, "pair": pair})

    if resolved is not None and set(resolved) != seen:
        ap.error("--attachments has unexpected shot IDs, refresh the export")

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
    try:
        main()
    except (OSError, ValueError) as exc:
        print(f"cannot read input: {exc}", file=sys.stderr)
        sys.exit(2)
