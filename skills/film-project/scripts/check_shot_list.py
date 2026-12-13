#!/usr/bin/env python3
"""Check 06-production/SHOT-LIST.md against the master's clock and the film's own rules.

Reads the shot table back from the Markdown (the table under the "## 2. Shot list" heading, or any "##" heading
that contains "Shot list"), the setups table (under a "##" heading that contains "Assets and setups"), and the
sung-line table of 03-review/analysis/CUES.md (the table whose header has an "Onset frame" column). Checks:

  1. contiguous coverage from frame 0 to the exclusive end, no gaps, no overlaps, no empty shot;
  2. Dur equals OUT - IN (when the table has a Dur column);
  3. TC IN equals IN at the project frame rate (HH:MM:SS:FF);
  4. shot IDs unique and ascending (IDs off the steps of ten are listed as inserts, not failures);
  5. every lyric onset frame from CUES.md falls inside a shot;
  6. every setup in the shot table is listed in the setups table, and no retired setup is used;
  7. the film's own rules from a rules JSON (forbid, require, not-before, order, min-count; see the template
     shot-list-rules.json.tmpl).

The end frame comes from --end, else project.json "frames". Without either, the last OUT is taken and a warning
printed. Prints a Markdown report (paste it into the shot list's verification section) and exits 1 if any check
fails, 2 on a file or parse error. Reads files only. Standard library.

Examples:
  check_shot_list.py .                                  # project root: paths from project.json (folder standard)
  check_shot_list.py . --end 5364 --fps 30
  check_shot_list.py . --rules 03-review/analysis/shot-list-rules.json --shot-list 06-production/SHOT-LIST.md
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import film_layout  # noqa: E402


class ParseError(Exception):
    pass


def tables(text):
    """Yield (heading, header_cells, rows) for every Markdown table, with the nearest heading above it."""
    heading, buf = "", []
    lines = text.splitlines() + [""]
    for line in lines:
        s = line.strip()
        if s.startswith("|"):
            buf.append(s)
            continue
        if buf:
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in buf
                     if not re.match(r"^\|\s*:?-{2,}", r)]
            if cells:
                yield heading, cells[0], cells[1:]
            buf = []
        if s.startswith("#"):
            heading = s


def find_table(text, heading_pat=None, column=None):
    for heading, head, rows in tables(text):
        if heading_pat and not re.search(heading_pat, heading, re.I):
            continue
        if column and column not in head:
            continue
        return head, rows
    return None, None


def tc(frame, fps):
    s, ff = divmod(frame, fps)
    m, s = divmod(s, 60)
    h, m = divmod(m, 60)
    return f"{h:02d}:{m:02d}:{s:02d}:{ff:02d}"


def id_number(i):
    """Sort key: the number, then a split clip's letter (S120 < S120a < S120b < S130)."""
    m = re.search(r"(\d+)([a-z]?)", i)
    return (int(m.group(1)), m.group(2)) if m else None


def read_shots(text):
    head, rows = find_table(text, r"^##\s.*shot list", "ID")
    if head is None:
        raise ParseError("no shot table under a '## ... Shot list' heading with an ID column")
    need = ["ID", "IN", "OUT"]
    missing = [c for c in need if c not in head]
    if missing:
        raise ParseError(f"shot table lacks columns {missing}")
    col = {h: k for k, h in enumerate(head)}
    shots = []
    for r in rows:
        if len(r) < len(head):
            r = r + [""] * (len(head) - len(r))
        try:
            i, o = int(r[col["IN"]]), int(r[col["OUT"]])
        except ValueError:
            raise ParseError(f"row {r[col['ID']]!r}: IN and OUT must be whole frames, got {r[col['IN']]!r}, {r[col['OUT']]!r}")
        row = {"id": r[col["ID"]], "in": i, "out": o, "cells": {h: r[k] for h, k in col.items()}}
        shots.append(row)
    if not shots:
        raise ParseError("the shot table has no rows")
    return head, shots


def run(root=".", shot_list=None, cues=None, rules=None, fps=None, end=None):
    """Return (failures, report_lines). Raises ParseError or OSError on unreadable input."""
    root = Path(root)
    pj = {}
    if (root / "project.json").is_file():
        pj = json.loads((root / "project.json").read_text(encoding="utf-8"))
    fps = int(fps or pj.get("fps") or 30)
    end = end or pj.get("frames")
    lp = film_layout.Paths(root)
    sl = Path(shot_list) if shot_list else lp.p("shotList")
    cu = Path(cues) if cues else lp.p("cues")
    ru = Path(rules) if rules else lp.p("shotListRules")
    text = sl.read_text(encoding="utf-8")
    head, shots = read_shots(text)
    out, fails = [], 0

    def check(name, ok, detail):
        nonlocal fails
        fails += 0 if ok else 1
        out.append(f"- **{'PASS' if ok else 'FAIL'}** {name}: {detail}")

    if not end:
        end = shots[-1]["out"]
        out.append(f"- WARN no end frame in project.json or --end; using the last OUT, {end}")
    end = int(end)

    # 1 coverage
    gaps = [f"{a['id']} OUT {a['out']} / {b['id']} IN {b['in']}" for a, b in zip(shots, shots[1:]) if a["out"] != b["in"]]
    empty = [s["id"] for s in shots if s["out"] <= s["in"]]
    ok = shots[0]["in"] == 0 and shots[-1]["out"] == end and not gaps and not empty
    check("Contiguous coverage", ok,
          f"{len(shots)} shots, first IN {shots[0]['in']}, last OUT {shots[-1]['out']} (exclusive; end {end}); "
          f"gaps or overlaps: {'; '.join(gaps) or 'none'}; empty shots: {', '.join(empty) or 'none'}")

    # 2 durations
    if "Dur" in head:
        bad = []
        for s in shots:
            m = re.match(r"\s*(\d+)", s["cells"]["Dur"])
            if not m or int(m.group(1)) != s["out"] - s["in"]:
                bad.append(s["id"])
        check("Durations", not bad, f"Dur equals OUT - IN ({', '.join(bad) or 'every row'})")

    # 3 timecodes
    if "TC IN" in head:
        bad = [s["id"] for s in shots if s["cells"]["TC IN"] != tc(s["in"], fps)]
        check("Timecodes", not bad, f"TC IN matches IN at {fps} fps ({', '.join(bad) or 'every row'})")

    # 4 ids
    ids = [s["id"] for s in shots]
    dup = sorted({i for i in ids if ids.count(i) > 1})
    nums = [id_number(i) for i in ids]
    desc = [f"{ids[k]} after {ids[k - 1]}" for k in range(1, len(ids))
            if nums[k] is None or nums[k - 1] is None or nums[k] <= nums[k - 1]]
    check("Shot IDs", not dup and not desc,
          f"unique ({', '.join(dup) or 'no duplicates'}), ascending ({'; '.join(desc) or 'in order'})")
    inserts = [i for i, n in zip(ids, nums) if n is not None and (n[0] % 10 or n[1])]
    out.append(f"- INFO inserts between the steps of ten: {', '.join(inserts) or 'none'}")

    # 5 lyric onsets
    if cu.is_file():
        chead, crow = find_table(cu.read_text(encoding="utf-8"), None, "Onset frame")
        if chead is None:
            check("Lyric onsets", False, f"{cu.name} has no table with an 'Onset frame' column")
        else:
            k = chead.index("Onset frame")
            lk = chead.index("Lyric") if "Lyric" in chead else 0
            onsets = [(r[lk], int(r[k])) for r in crow if len(r) > k and r[k].strip().isdigit()]
            outside = [f"{l!r}@{f}" for l, f in onsets if not any(s["in"] <= f < s["out"] for s in shots)]
            check("Lyric onsets", bool(onsets) and not outside,
                  f"{len(onsets)} onsets from {cu.name}; outside every shot: {', '.join(outside) or 'none'}")
    else:
        check("Lyric onsets", False, f"{cu} not found")

    # 6 setups
    if "Setup" in head:
        shead, srows = find_table(text, r"^##\s.*assets and setups", "Setup")
        if shead is None:
            check("Setups listed", False, "no setups table under a '## ... Assets and setups' heading")
        else:
            known, retired = set(), set()
            for r in srows:
                sid = r[0].split()[0] if r and r[0] else ""
                known.add(sid)
                if re.search(r"\bretired\b", " ".join(r), re.I):
                    retired.add(sid)
            used = {}
            for s in shots:
                sid = (s["cells"]["Setup"].split() or [""])[0]
                used.setdefault(sid, []).append(s["id"])
            missing = [f"{k} ({', '.join(v)})" for k, v in used.items() if k not in known]
            dead = [f"{k} ({', '.join(v)})" for k, v in used.items() if k in retired]
            check("Setups listed", not missing and not dead,
                  f"{len(used)} setups used, {len(known)} listed; not listed: {', '.join(missing) or 'none'}; "
                  f"retired but used: {', '.join(dead) or 'none'}")

    # 7 film rules
    if ru.is_file():
        spec = json.loads(ru.read_text(encoding="utf-8"))
        default_cols = [c for c in head if c.startswith("Action") or c.startswith("Framing")] or head
        for rule in spec.get("rules", []):
            cols = rule.get("columns") or default_cols

            def hay(s):
                return " ".join(s["cells"].get(c, "") for c in cols)
            typ, name = rule.get("type"), rule.get("name", rule.get("type"))
            try:
                if typ == "order":
                    pats = [re.compile(p, re.I) for p in rule["patterns"]]
                    firsts = [next((k for k, s in enumerate(shots) if p.search(hay(s))), None) for p in pats]
                    ok = None not in firsts and firsts == sorted(firsts)
                    check(name, ok, ", ".join(f"{p.pattern!r} {shots[f]['id'] if f is not None else 'missing'}"
                                              for p, f in zip(pats, firsts)))
                    continue
                pat = re.compile(rule["pattern"], re.I)
                hits = [s for s in shots if pat.search(hay(s))]
                if typ == "forbid":
                    check(name, not hits, f"matches: {', '.join(s['id'] for s in hits) or 'none'}")
                elif typ == "require":
                    check(name, bool(hits), f"found in {', '.join(s['id'] for s in hits) or 'no shot'}")
                elif typ == "min-count":
                    n = int(rule.get("count", 1))
                    check(name, len(hits) >= n, f"{len(hits)} of at least {n}: {', '.join(s['id'] for s in hits)}")
                elif typ == "not-before":
                    f = int(rule["frame"])
                    early = [s["id"] for s in hits if s["out"] <= f]
                    check(name, not early, f"no match ending at or before frame {f} ({', '.join(early) or 'none'})")
                else:
                    check(name, False, f"unknown rule type {typ!r}")
            except (KeyError, re.error) as e:
                check(name, False, f"rule is malformed: {e}")
    else:
        out.append(f"- INFO no rules file at {ru}; only the generic checks ran")

    out.append("")
    out.append(f"Result: {'all checks pass' if not fails else str(fails) + ' check(s) failed'}.")
    return fails, out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", default=".", help="project root (default: .)")
    ap.add_argument("--shot-list", help="shot list file (default: 06-production/SHOT-LIST.md, paths.shotList)")
    ap.add_argument("--cues", help="cue file (default: 03-review/analysis/CUES.md, paths.cues)")
    ap.add_argument("--rules", help="rules JSON (default: 03-review/analysis/shot-list-rules.json, paths.shotListRules)")
    ap.add_argument("--fps", type=int, help="frame rate (default: project.json fps, else 30)")
    ap.add_argument("--end", type=int, help="exclusive end frame (default: project.json frames)")
    a = ap.parse_args()
    try:
        fails, lines = run(a.project, a.shot_list, a.cues, a.rules, a.fps, a.end)
    except (ParseError, OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    print("\n".join(lines))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
