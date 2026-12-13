#!/usr/bin/env python3
"""check_cameras: the blockout gate. No still or video take of a shot whose place has a blockout is made before
the director has approved that shot's camera on the review page, the guide render comes from the current scene,
and (with --cards) the shot's card attaches that guide render.

  check_cameras.py [PROJECT]                     every shot in shot-inputs.json and shots.json
  check_cameras.py [PROJECT] --ids S070 S080     only these shots (a batch about to be made)
  check_cameras.py [PROJECT] --cards --ids S070  the card pre-flight: also check the guide is attached
  check_cameras.py [PROJECT] --json

Director, 13 Dec 2026, on the first Omni takes of a film made without them: "check the perspective and scales, seems
that those lack the mockups we used with great success". Every shot in a built set (a set with a blockout), still
or Omni ingredients alike, carries its guide render. A row with "guideWaived": "<the director's words, date>" (on the
row or its take) is skipped and listed as a warning.

For each shot row (06-production/shot-inputs.json, plus any id only in shots.json) it finds the shot's sets (the
row's "set" and every catalog set whose "shots" list names it) and the locations that stand for them (the
"sets" list of each <L##>.json). Then:

  no camera      a set of the shot has a blockout but no cameras.json holds the shot (or a variant of it, such
                 as S070-ALT)
  not approved   none of the shot's cameras has a review
                 with verdict "right" for this angle whose cameraApproved equals the camera now in the file (apply_review.py
                 writes both); a camera edited after approval needs approving again
  open question  the approved camera has a "decision" for the director and the review has neither an answer nor
                 a note (Other needs a note)
  stale render   the approved camera's guide render is missing, or layout.json's sceneHash differs from the scene
                 (bash scripts/blockout.sh render <L##> --shot <ID>)
  shared camera  a shot with "sameCameraAs" whose camera differs from that shot's
  duplicate      a shot id in two cameras.json files
  no guide       (--cards) the card does not attach the guide render: an Omni ingredients take
                 (take.approach "elements" or "ingredients") must list <ID>-guide.png last in take.inputs; a
                 planned still must have a card in 08-frames/prompts/ or 08-frames/tasks/ (a file whose name holds
                 the shot id) that names the guide render
Warnings, which do not fail: a shot whose sets have no blockout (with --require-all they fail), a person whose
cast id is not in the catalog, a catalog set with shots that no location lists.

Exit 0 when nothing blocks, 1 when a shot is blocked (the list says which stills wait and why), 2 on a usage
error. Paths from project.json "paths", else the folder standard's defaults. Standard library; imports
blockout_data.py from its own folder.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_data as B  # noqa: E402


def tag(sid, sh):
    """The camera's id before a reason, only when it differs from the shot's (a variant such as S070-ALT)."""
    return "" if sh["id"] == sid else f"{sh['id']}: "


def card_problem(proj, row, guide_paths):
    """Why the shot's card does not attach its guide render, or "" when it does (--cards)."""
    names = {Path(g).name for g in guide_paths}
    t = row.get("take") if isinstance(row.get("take"), dict) else {}
    inp = t.get("inputs")
    refs = inp.get("references") if isinstance(inp, dict) else inp
    refs = [x for x in refs or [] if isinstance(x, str)]
    approach = str(t.get("approach") or ("elements" if refs else "")).lower()
    if approach in ("elements", "ingredients"):
        if not refs or Path(refs[-1]).name not in names:
            return (f"attach the guide render last in take.inputs ({guide_paths[0]}) with the composition-only "
                    f"sentence (film-flow card guide, section 2)")
        return ""
    if row.get("stillPlanned") is False:
        return ""
    sid = str(row["id"])
    found = False
    for key in ("prompts", "tasks"):
        d = proj.p("frames") / key
        if not d.is_dir():
            continue
        for f in d.rglob("*"):
            if f.is_file() and f.suffix in (".md", ".txt", ".json") and re.search(rf"(?<![A-Za-z0-9]){re.escape(sid)}(?![0-9])", f.name):
                found = True
                if any(n in f.read_text(encoding="utf-8", errors="replace") for n in names):
                    return ""
    if not found:
        return f"no still card names {sid} in 08-frames/prompts/ or tasks/ yet (codex_lines.py . {sid} --write)"
    return f"the still card does not attach the guide render ({guide_paths[0]}; codex-lines.md section 2)"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", nargs="?", help="film project root (default: the folder holding project.json above here)")
    ap.add_argument("--ids", nargs="+", help="only these shot ids")
    ap.add_argument("--blockouts", help="blockouts folder (default: project.json paths.blockouts)")
    ap.add_argument("--require-all", action="store_true", help="a shot whose set has no blockout fails too")
    ap.add_argument("--no-renders", action="store_true", help="skip the render freshness check")
    ap.add_argument("--cards", action="store_true", help="also check that each card attaches the guide render")
    ap.add_argument("--json", action="store_true", help="print the findings as JSON")
    a = ap.parse_args()
    root = Path(a.project) if a.project else B.find_project()
    if not root:
        ap.error("no project.json found: pass PROJECT")
    proj = B.Project(root)
    bdir = Path(a.blockouts) if a.blockouts else proj.p("blockouts")
    locs = B.load_locations(blockouts=bdir)
    rows = B.read_rows(proj.p("shotInputs"))
    have = {r["id"] for r in rows}
    rows += [r for r in B.read_rows(proj.p("shots")) if r["id"] not in have]
    catalog = {}
    if proj.p("catalog").is_file():
        catalog = json.loads(proj.p("catalog").read_text(encoding="utf-8"))
    sets_of = {}
    for st in catalog.get("sets") or []:
        if st.get("retired"):
            continue
        for sid in st.get("shots") or []:
            sets_of.setdefault(sid, []).append(st.get("id"))
    loc_of_set = {}
    for L in locs:
        for s in L.sets():
            loc_of_set.setdefault(s, []).append(L.key)
    cams, where = {}, {}
    problems, warnings = [], []
    for L in locs:
        for sh in L.shots:
            sid = sh.get("id")
            if sid in where:
                problems.append({"shot": sid, "kind": "duplicate", "why": f"in {where[sid].key} and {L.key}"})
            where[sid] = L
            cams.setdefault(B.base_id(sid), []).append((L, sh))
    for L in locs:
        for sh in L.shots:
            other = sh.get("sameCameraAs")
            if other:
                o = next((x for _, x in cams.get(B.base_id(other), []) if x.get("id") == other), None)
                if not o or not B.cam_same(o.get("camera"), sh.get("camera"), pos=1e-6, focal=1e-6, roll=1e-6):
                    problems.append({"shot": sh["id"], "kind": "shared camera",
                                     "why": f"sameCameraAs {other} but the cameras differ" if o else f"sameCameraAs {other}, which has no camera"})
    cast_ids = {c.get("id") for c in catalog.get("cast") or []}
    if cast_ids:
        for L in locs:
            for sh in L.shots:
                for p in sh.get("people") or []:
                    if p.get("id") and p["id"] not in cast_ids:
                        warnings.append({"shot": sh["id"], "kind": "cast", "why": f"person {p['id']} is not in the catalog cast"})
    for st in catalog.get("sets") or []:
        if st.get("shots") and not st.get("retired") and not st.get("noBlockout") and st.get("id") not in loc_of_set:
            warnings.append({"shot": "", "kind": "set", "why": f"catalog set {st.get('id')} has {len(st['shots'])} shots and no location lists it"})

    want = set(a.ids) if a.ids else None
    checked = 0
    layouts, guides = {}, {}
    for r in rows:
        sid = r["id"]
        if want is not None and sid not in want:
            continue
        sets = ([r["set"]] if r.get("set") else []) + [s for s in sets_of.get(sid, []) if s != r.get("set")]
        covered = sorted({k for s in sets for k in loc_of_set.get(s, [])})
        mine = cams.get(sid, [])
        waived = r.get("guideWaived") or ((r.get("take") or {}).get("guideWaived") if isinstance(r.get("take"), dict) else None)
        if isinstance(waived, str) and waived.strip():
            warnings.append({"shot": sid, "kind": "waived", "why": f"guide waived: {waived.strip()[:140]}"})
            continue
        excused = {st.get("id") for st in catalog.get("sets") or [] if st.get("noBlockout")}
        if not covered and not mine and sets and all(x in excused for x in sets):
            continue   # a one-shot insert the catalog excuses ("noBlockout": "<reason>", schema.md)
        if not covered and not mine:
            (problems if a.require_all else warnings).append(
                {"shot": sid, "kind": "no blockout", "why": f"sets {', '.join(sets) or 'unknown'} have no blockout"})
            continue
        checked += 1
        if not mine:
            problems.append({"shot": sid, "kind": "no camera", "why": f"location {', '.join(covered)} has no camera for it"})
            continue
        if not any(sh.get("camera") for _, sh in mine):
            problems.append({"shot": sid, "kind": "no camera", "why": "camera entry has no camera data"})
            continue
        ok = [(L, sh) for L, sh in mine if B.approved(sh, where)]
        if not ok:
            seen = "; ".join(tag(sid, sh) + (
                "verdict " + str((sh.get('review') or {}).get('verdict')) + ", camera changed or another angle selected"
                if (sh.get("review") or {}).get("verdict") == "right" else
                f"verdict {(sh.get('review') or {}).get('verdict') or 'none'}") for _, sh in mine)
            problems.append({"shot": sid, "kind": "not approved", "why": seen})
            continue
        for L, sh in ok:
            if B.open_question(sh):
                problems.append({"shot": sid, "kind": "open question", "why": tag(sid, sh) + sh['decision'][:140]})
            if a.no_renders:
                continue
            out = bdir / "out" / L.key
            if L.key not in layouts:
                lf = out / "layout.json"
                layouts[L.key] = json.loads(lf.read_text(encoding="utf-8")) if lf.is_file() else {}
            got = (layouts[L.key].get(sh["id"]) or {}).get("sceneHash")
            if not (out / f"{sh['id']}-guide.png").is_file():
                problems.append({"shot": sid, "kind": "stale render", "why": f"no guide render for {sh['id']}: bash scripts/blockout.sh render {L.key} --shot {sh['id']}"})
            elif got != B.shot_hash(L.geo, sh):
                problems.append({"shot": sid, "kind": "stale render", "why": f"{sh['id']} guide made from an older scene: bash scripts/blockout.sh render {L.key} --shot {sh['id']}"})
        if ok and not a.no_renders:
            guides[sid] = [proj.relpath(bdir / "out" / L.key / f"{sh['id']}-guide.png") for L, sh in ok]
            if a.cards:
                why = card_problem(proj, r, guides[sid])
                if why:
                    problems.append({"shot": sid, "kind": "no guide", "why": why})
    if want:
        for sid in sorted(want - {r["id"] for r in rows}):
            problems.append({"shot": sid, "kind": "unknown", "why": "not in shot-inputs.json or shots.json"})

    if a.json:
        print(json.dumps({"checked": checked, "problems": problems, "warnings": warnings, "guides": guides}, indent=1, ensure_ascii=False))
    else:
        blocked = sorted({p["shot"] for p in problems if p["shot"]}, key=B.id_key)
        print(f"{len(locs)} locations, {sum(len(L.shots) for L in locs)} cameras; {checked} shots checked; "
              f"{len(blocked)} shots blocked, {len(warnings)} warnings")
        kinds = {}
        for p in problems:
            kinds.setdefault(p["kind"], []).append(p)
        for k, ps in kinds.items():
            print(f"\n{k} ({len(ps)}):")
            for p in ps[:60]:
                print(f"  {p['shot']}: {p['why']}")
            if len(ps) > 60:
                print(f"  ... {len(ps) - 60} more (use --json)")
        if warnings:
            print(f"\nwarnings ({len(warnings)}):")
            for w in warnings[:25]:
                print(f"  {w['shot'] + ': ' if w['shot'] else ''}{w['why']}")
            if len(warnings) > 25:
                print(f"  ... {len(warnings) - 25} more (use --json)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
