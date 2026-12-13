#!/usr/bin/env python3
"""Produce a panel worksheet or rank the completed ballots. No service calls."""
import argparse
import json
from pathlib import Path

PANELS = {
    "concept": (3, "hook topical legible story characterFit filmable fun"),
    "hook": (2, "hook first30s singAlong fresh characterFit sunoFeasible"),
}
FIELDS = "title oneLine whyCatchy hookIn30s structure lyric sunoStyle sunoExclude voices filmFit risks".split()
# a concept panel proposes angles, not finished requests: no lyric or Suno fields yet
CONCEPT_FIELDS = "title oneLine whyCatchy structure filmFit risks".split()


def rank(rows, axes, judges, fields=FIELDS):
    ranked, missing = [], []
    for key, row in rows.items():
        draft = (row or {}).get("dir") or {}
        if not all(isinstance(draft.get(k), str) and draft[k].strip() for k in fields):
            missing.append(f"{key} writer")
            continue
        if not str(row.get("critic") or "").strip():
            missing.append(f"{key} critic")
        totals = []
        ballots = row.get("scores") or []
        if len(ballots) > judges:
            raise SystemExit(f"hook_panel: {key} has {len(ballots)} ballots, the panel has {judges} judges")
        for i in range(judges):
            ballot = (ballots[i] if i < len(ballots) else None) or {}
            scores = [ballot.get(k) for k in axes]
            if not all(type(n) in (int, float) and 1 <= n <= 10 for n in scores):
                missing.append(f"{key} judge {i + 1}")
                continue
            if not str(ballot.get("note") or "").strip():
                missing.append(f"{key} note {i + 1}")
            totals.append(sum(scores))
        if totals:
            ranked.append(dict(key=key, avg=sum(totals) / len(totals), judges=len(totals), draft=row))
    return {"ranking": sorted(ranked, key=lambda r: -r["avg"]), "missing": missing}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=PANELS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--writers", nargs=5)
    mode.add_argument("--rank", type=Path)
    args = parser.parse_args()
    judges, fields = PANELS[args.panel]
    draft_fields = CONCEPT_FIELDS if args.panel == "concept" else FIELDS
    axes = fields.split()
    if args.writers:
        if len(set(args.writers)) != 5:
            parser.error("give five distinct writer IDs")
        result = {k: {"dir": dict.fromkeys(draft_fields, ""), "critic": "",
                      "scores": [dict(dict.fromkeys(axes), note="") for _ in range(judges)]}
                  for k in args.writers}
    else:
        rows = json.loads(args.rank.read_text(encoding="utf-8"))
        if not isinstance(rows, dict) or len(rows) != 5:
            parser.error("keep all five writer IDs, even for missing results")
        result = rank(rows, axes, judges, draft_fields)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
