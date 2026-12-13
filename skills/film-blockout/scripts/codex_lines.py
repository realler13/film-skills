#!/usr/bin/env python3
"""Prepare the geometry and attachment order for a Flow still card. Write text only.

  python3 scripts/codex_lines.py [PROJECT] S070 S080
  python3 scripts/codex_lines.py [PROJECT] --location L01
  python3 scripts/codex_lines.py [PROJECT] --approved
  python3 scripts/codex_lines.py [PROJECT] S070 --write
  python3 scripts/codex_lines.py [PROJECT] S070 --draft

Read camera review, guide, layout, catalog and shot rows. Check the first-frame batch
with film-project before use. --draft previews held shots without writing their blocks.
Shared cameras name the earlier shot to approve first. Verify visible subjects in the
guide because the layout does not compute occlusion. See references/codex-lines.md.
Exit 0 on success, 1 if refused, 2 on bad arguments.
"""
import argparse
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True   # read-only runs leave no __pycache__ in the skill folder
sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_data as B  # noqa: E402


def same_numbers(a, b):
    return B.cam_same(a, b, pos=1e-6, focal=1e-6, roll=1e-6)


def f2(v):
    return f"{v:.2f}"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("args", nargs="*", help="[PROJECT] then shot ids")
    ap.add_argument("--location", help="every shot of this location")
    ap.add_argument("--approved", action="store_true", help="every approved shot")
    ap.add_argument("--draft", action="store_true", help="allow shots that are not approved or not rendered (marked DRAFT)")
    ap.add_argument("--write", action="store_true", help="write 08-frames/prompts/<ID>-blockout.md for each block")
    a = ap.parse_args()
    rest = list(a.args)
    root = None
    if rest and Path(rest[0]).is_dir():
        root = Path(rest.pop(0))
    root = root or B.find_project()
    if not root:
        ap.error("no project.json found: pass PROJECT first")
    proj = B.Project(root)
    locs = B.load_locations(blockouts=proj.p("blockouts"))
    rows = {r["id"]: r for r in B.read_rows(proj.p("shotInputs"))}
    catalog = json.loads(proj.p("catalog").read_text(encoding="utf-8")) if proj.p("catalog").is_file() else {}
    entries = {e.get("id"): e for group in ("cast", "looks", "props", "sets") for e in catalog.get(group) or []}
    shots = []  # (L, sh)
    for L in locs:
        for sh in L.shots:
            shots.append((L, sh))
    by_id = {sh["id"]: (L, sh) for L, sh in shots}
    if len(by_id) != len(shots):
        ap.error("duplicate shot id in camera files, run check_cameras.py")
    if a.location:
        want = [sh["id"] for L, sh in shots if L.key == a.location]
    elif a.approved:
        want = [sh["id"] for L, sh in shots if B.approved(sh, by_id) and rows.get(B.base_id(sh["id"]), {}).get("stillPlanned") is not False]
    else:
        want = rest
    if not want:
        ap.error("name shot ids, --location or --approved")

    # the master of a shared camera: sameCameraAs, else the earliest shot with the same numbers in that location
    def master(L, sh):
        if sh.get("sameCameraAs"):
            return sh["sameCameraAs"]
        twins = [x["id"] for x in L.shots if x is not sh and same_numbers(x.get("camera"), sh.get("camera"))]
        first = min([sh["id"]] + twins, key=B.id_key)
        return None if first == sh["id"] else first

    def resolve(sid):   # the director may have approved a variant (S070-ALT) of this shot: use that camera,
        if sid in by_id and not B.approved(by_id[sid][1], by_id):   # as check_cameras.py accepts
            alts = [v for v in by_id if v != sid and B.base_id(v) == B.base_id(sid) and B.approved(by_id[v][1], by_id)]
            if len(alts) == 1:
                return alts[0]
        return sid

    want = list(dict.fromkeys(resolve(i) for i in want))   # resolved before sorting; base and variant give one block
    order = sorted(want, key=lambda i: (B.id_key(master(*by_id[i]) or i) if i in by_id else ("~", 0, ""), B.id_key(i)))
    layouts, refused, blocks = {}, [], []
    for sid in order:
        if sid not in by_id:
            refused.append(f"{sid}: no camera in any cameras.json")
            continue
        L, sh = by_id[sid]
        out = proj.p("blockouts") / "out" / L.key
        if L.key not in layouts:
            lf = out / "layout.json"
            layouts[L.key] = json.loads(lf.read_text(encoding="utf-8")) if lf.is_file() else {}
        lay = layouts[L.key].get(sid)
        guide = out / f"{sid}-guide.png"
        why = []
        base = B.base_id(sid)
        row = rows.get(base, {})
        if not sh.get("camera"):
            refused.append(f"{sid}: missing camera data")
            continue
        if row.get("stillPlanned") is False:
            why.append("no first frame planned")
        if not B.approved(sh, by_id):
            why.append("camera not approved by the director for this angle")
        if B.open_question(sh):
            why.append("unanswered camera question")
        shared = sh.get("sameCameraAs")
        if shared and (shared not in by_id or not same_numbers(sh["camera"], by_id[shared][1].get("camera"))):
            why.append(f"shared camera {shared} missing or different")
        if not lay or not guide.is_file():
            why.append(f"no guide render (bash scripts/blockout.sh render {L.key} --shot {sid})")
        elif lay.get("sceneHash") != B.shot_hash(L.geo, sh):
            why.append(f"guide render is stale (bash scripts/blockout.sh render {L.key} --shot {sid})")
        if why and not a.draft:
            refused.append(f"{sid}: {'; '.join(why)}")
            continue
        A = B.angles(sh["camera"])
        set_id = row.get("set") or next((s for s in L.sets() if base in (entries.get(s, {}).get("shots") or [])), L.sets()[0])
        side = None if A["top"] else B.compass_side(A["bearing"])
        st = entries.get(set_id, {})
        banned = set(catalog.get("neverAttachFiles") or [])
        if side:
            wall = (st.get("wallViews") or st.get("wallSheets") or {}).get(side) or proj.rel("wallPattern", id=set_id, d=side)
            place_file = wall
            place = f"{wall}  (the {side} wall view of {set_id}: the lens looks {round(A['bearing'])} degrees)"
        else:
            sheet = st.get("sheet") or st.get("source") or proj.rel("sheetPattern", group="sets", id=set_id)   # as attachments.py
            place_file = sheet
            place = f"{sheet}  (straight down: the set sheet, no wall view)"
        if st.get("retired") or st.get("neverAttach") or st.get("replacedBy") or place_file in banned:
            refused.append(f"{sid}: unusable place sheet, check the catalog")
            continue
        lines = [f"## {sid}{'  DRAFT: do not make (' + '; '.join(why) + ')' if why else ''}", "",
                 f"Location {L.key} ({L.geo.get('name', '')}), set {set_id}, setup {sh.get('setup') or '-'}.", ""]
        m = master(L, sh)
        if m:
            lines += [f"Make after: {m} is approved. Same camera: keep its framing exactly.", ""]
        lines += [f"Guide render: `{proj.relpath(guide)}`", "", "Attach, in this order:", f"1. {place}",
                  f"2. `{proj.relpath(guide)}`, with this sentence in the prompt: \"{B.GUIDE_SENTENCE}\""]
        n = 3
        people_in = ([p for p in lay.get("people", []) if p.get("inFrame")] if lay
                     else [p for p in sh.get("people") or [] if p.get("id")])   # --draft before a render: the camera file's people
        seen, skipped = set(), []
        groups = (("cast", [p["id"] for p in people_in]), ("looks", row.get("looks")), ("props", row.get("props")))
        for group, ids in groups:
            for ident in ids or []:
                e = entries.get(ident)
                if not e or e.get("neverAttach") or e.get("retired") or e.get("replacedBy"):
                    skipped.append(ident)   # said aloud below: resolve with film-project's attachments.py
                    continue
                path = e.get("sheet") or e.get("source") or proj.rel("sheetPattern", group=group, id=ident)
                if path in banned:
                    skipped.append(ident)
                    continue
                if path in seen:
                    continue
                seen.add(path)
                lines.append(f"{n}. {path} ({ident}, {group.rstrip('s')})")
                n += 1
        if skipped:
            lines.append("Left out (unknown, retired, replaced or never-attach; resolve with film-project/scripts/attachments.py "
                         "before publishing): " + ", ".join(skipped))
        lines += ["Never attach the card, a measuring sheet or a faulty earlier try.", ""]
        if lay:
            words = lay.get("words") or []
            cam_line = words[:1]
            person_lines = [w for w in words[1:1 + len(lay.get("people", []))]]
            lines += ["Layout (paste into the prompt):", ""] + [f"- {w}" for w in cam_line + person_lines]
            # The notes describe the blockout camera; once the director's camera replaced it they would give the
            # image model a second, contradicting camera, so they are left out.
            if sh.get("notes") and (sh.get("review") or {}).get("camera") != "director":
                lines.append(f"- {sh['notes']}")
            lines.append("")
        over = {}
        su = (L.geo.get("setups") or {}).get(sh.get("setup") or "", {})
        over.update(su.get("props") or {})
        for k, v in (sh.get("props") or {}).items():
            over[k] = {**over.get(k, {}), **v}
        if over:
            objs = {o.get("id"): o for o in L.geo.get("objects") or []}
            for room in L.geo.get("rooms") or []:      # openings (doors, windows, shutters) take overrides too
                for op in room.get("openings") or []:
                    objs.setdefault(op.get("id"), op)
            lines += [f"Props fixed for setup {sh.get('setup') or '-'} (location frame: x east, y north, metres, origin "
                      f"{L.geo.get('originShort') or L.geo.get('origin') or '(0, 0)'}):", ""]
            for k, v in over.items():
                o = {**objs.get(k, {}), **v}
                bits = [o.get("label") or k]
                if o.get("pos"):
                    bits.append(f"at x {f2(o['pos'][0])}, y {f2(o['pos'][1])}" + (f", z {f2(o['pos'][2])}" if len(o["pos"]) > 2 and o["pos"][2] else ""))
                if "yaw" in o:
                    bits.append(f"front facing {round(o['yaw'])} degrees")
                if o.get("hidden"):
                    bits = [o.get("label") or k, "not in this shot"]
                if "open" in v:
                    bits.append(f"open {v['open']} degrees")
                if "shutterBottom" in v:
                    bits.append(f"shutter bottom rail at {f2(v['shutterBottom'])} m")
                lines.append(f"- {k}: " + ", ".join(bits) + ".")
            lines.append("")
        rv = sh.get("review") or {}
        if sh.get("decision"):
            ans = (rv.get("answer") or {}).get("label")
            note = (rv.get("note") or "").strip().rstrip(".")
            lines += [f"Question on the card: {sh['decision']}",
                      f"The director's answer: {ans or 'none'}{'; note: ' + note if note else ''}.", ""]
        elif rv.get("note"):
            lines += [f"The director's note: {rv['note']}", ""]
        lines += ["Occlusion is not computed: a person or prop in the words may be hidden behind furniture; trust the "
                  "guide render for what shows. A still that disagrees with this approved blockout is a REDO.", ""]
        block = "\n".join(lines)
        blocks.append(block)
        if a.write and not why:
            dst = proj.p("blockoutPromptPattern", id=sid)
            dst.parent.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_name(dst.name + ".part")
            tmp.write_text(f"<!-- generated by film-blockout scripts/codex_lines.py from {proj.relpath(L.cam_path or L.geo_path)} "
                           f"and out/{L.key}/layout.json; do not edit -->\n\n" + block, encoding="utf-8")
            tmp.replace(dst)
    print("\n".join(blocks))
    if refused:
        print("Refused (no block):\n  " + "\n  ".join(refused), file=sys.stderr)
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
