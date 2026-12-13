#!/usr/bin/env python3
"""Check take-review coverage before and after an independent cross-check.

GROUPS is the JSON array in templates/workflow-skeleton.json, filled from the shot list.
REPLIES contains one <name>.json per group, in the review shape of templates/result.schema.json.
--final reads the crossCheck object after missing items have been audited. Exit 1 for an
empty review round, missing or repeated IDs, unexpected items or a failed reviewer. With
--final, a complete cross-check can cover missing replies but not an entirely empty round.
Exit 2 for invalid assignments. This checks coverage, not schema conformance or quality.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def ids(data, field):
    rows = data[field]
    if not isinstance(rows, list) or any(
        not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"].strip()
        for row in rows
    ):
        raise ValueError(f"invalid {field}")
    return [row["id"] for row in rows]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("groups", type=Path)
    parser.add_argument("replies", type=Path)
    parser.add_argument("--final", type=Path)
    args = parser.parse_args()
    planned, groups = [], {}
    try:
        data = read(args.groups)
        if not isinstance(data, list) or not data:
            parser.error("expected a nonempty list of groups")
        for group in data:
            name, items = group["name"], group["items"]
            if not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name in groups:
                parser.error("invalid or duplicate group name")
            if not isinstance(items, list) or not items or not all(isinstance(i, str) and i.strip() for i in items):
                parser.error("each group needs a nonempty list of shot IDs")
            groups[name] = items
            planned.extend(items)
    except (OSError, KeyError, TypeError, ValueError):
        parser.error("cannot read group assignments")
    if len(set(planned)) != len(planned):
        parser.error("a shot was assigned more than once")

    results, failed, unexpected = [], [], []
    for name, items in groups.items():
        try:
            got = ids(read(args.replies / (name + ".json")), "shots")
        except (OSError, KeyError, TypeError, ValueError):
            got = []
        if Counter(got) != Counter(items):
            failed.append(name)
        # A cross-check can recover an absence. Repeated or misfiled IDs need corrected replies.
        unexpected.extend((Counter(got) - Counter(items)).elements())
        results.extend(got)
    expected = set(planned)
    missing = sorted(expected.difference(results))
    print("Groups to check:", ", ".join(failed) or "none")
    print("Unreviewed shots:", ", ".join(missing) or "none")
    if unexpected:
        print("FAIL: repeated or wrongly assigned review IDs:", sorted(unexpected))
        return 1
    if len(missing) == len(planned):
        print("FAIL: no assigned shot was reviewed")
        return 1
    if not args.final:
        return int(bool(failed))
    try:
        final = read(args.final)
        decided = Counter(ids(final, "use") + ids(final, "reroll"))
    except (OSError, KeyError, TypeError, ValueError):
        print("FAIL: unreadable or malformed cross-check")
        return 1
    if decided != Counter(planned):
        print("FAIL: missing, extra or repeated decisions:", sorted(i for i in expected | set(decided)
                                                                   if decided[i] != int(i in expected)))
        return 1
    print(f"Final coverage: {len(decided)} of {len(planned)} shots")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
