#!/usr/bin/env python3
"""codex_lines: per shot, the blockout part of an image prompt for Codex, ready to paste: what to attach and in
which order, the guide render, the fixed guide sentence, the layout in words, the props fixed for the setup, the
director's answer, and which approved shot to make first when cameras are shared.

  codex_lines.py [PROJECT] S070 S080          print the blocks for these shots
  codex_lines.py [PROJECT] --location L01      every shot of a location
  codex_lines.py [PROJECT] --approved          every approved shot
  codex_lines.py [PROJECT] S070 --write        also write 08-frames/prompts/S070-blockout.md
  codex_lines.py [PROJECT] S070 --draft        a block for a shot not yet approved (marked DRAFT: do not make)

It refuses a shot whose camera is not approved (a review with verdict "right" whose cameraApproved equals the
camera in the file, written by apply_review.py), or whose guide render is missing or stale (render.mjs), unless
--draft. Blocks come out in a safe order: a shot whose camera repeats another shot's (the same numbers, or
"sameCameraAs") comes after it, with "Make after: <that shot> is approved".

Per block, from the scene files, out/<L##>/layout.json (render.mjs), catalog.json and shot-inputs.json:
  Attach, in order: (1) the place sheet: the wall view the lens looks at (07-sheets/out/walls/<SET>-<N|E|S|W>.webp,
  from the camera bearing; a catalog set's "wallSheets" map overrides), (2) the guide render with the fixed
  sentence, (3) the cast sheets of the people in frame, (4) the prop sheets of the row's props. Never the card,
  never a measuring sheet (neverAttach), never a faulty earlier try.
  Layout (paste into the prompt): the camera line, one line per person (place, facing, the side the camera sees,
  which picture side the anatomical right hand is on), then the blockout notes (left out once the director's
  camera has replaced the blockout camera, since they describe the old one).
  Props for this setup: every setup or shot override with its position in the location's frame.
  Open question and the director's answer.
Occlusion is not computed: the words list a person or prop even when furniture hides it; the block says so.
Exit 0 when every block was written, 1 when a shot was refused, 2 on a usage error. Standard library; imports
blockout_data.py from its own folder.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blockout_data as B  # noqa: E402


def approved(sh):
    rv = sh.get("review") or {}
    return rv.get("verdict") == "right" and B.cam_same(rv.get("cameraApproved"), sh.get("camera"))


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
    if a.location:
        want = [sh["id"] for L, sh in shots if L.key == a.location]
    elif a.approved:
        want = [sh["id"] for L, sh in shots if approved(sh)]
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
        if not approved(sh):
            why.append("camera not approved by the director")
        if not lay or not guide.is_file():
            why.append(f"no guide render (render.mjs {L.key} --shot {sid})")
        elif lay.get("sceneHash") != B.shot_hash(L.geo, sh):
            why.append(f"guide render is stale (render.mjs {L.key} --shot {sid})")
        if why and not a.draft:
            refused.append(f"{sid}: {'; '.join(why)}")
            continue
        base = B.base_id(sid)
        row = rows.get(base, {})
        A = B.angles(sh["camera"])
        set_id = row.get("set") or next((s for s in L.sets() if base in (entries.get(s, {}).get("shots") or [])), L.sets()[0])
        side = None if A["top"] else B.compass_side(A["bearing"])
        st = entries.get(set_id, {})
        if side:
            wall = (st.get("wallSheets") or {}).get(side) or B.WALL_VIEW.format(set=set_id, side=side)
            place = f"{wall}  (the {side} wall view of {set_id}: the lens looks {round(A['bearing'])} degrees)"
        else:
            sheet = st.get("sheet") or st.get("source") or f"the {set_id} set sheet"
            place = f"{sheet}  (straight down: the set sheet, no wall view)"
        lines = [f"## {sid}{'  DRAFT: do not make (' + '; '.join(why) + ')' if why else ''}", "",
                 f"Location {L.key} ({L.geo.get('name', '')}), set {set_id}, setup {sh.get('setup') or '-'}.", ""]
        m = master(L, sh)
        if m:
            lines += [f"Make after: {m} is approved. Same camera: keep its framing exactly.", ""]
        lines += [f"Guide render: `{proj.relpath(guide)}`", "", "Attach, in this order:", f"1. {place}",
                  f"2. `{proj.relpath(guide)}`, with this sentence in the prompt: \"{B.GUIDE_SENTENCE}\""]
        n = 3
        people_in = [p for p in (lay or {}).get("people", []) if p.get("inFrame")]
        seen = set()
        for p in people_in:
            e = entries.get(p["id"])
            if not e or e.get("neverAttach") or p["id"] in seen:
                continue
            seen.add(p["id"])
            lines.append(f"{n}. {e.get('sheet') or e.get('source') or p['id'] + ' sheet'} ({p['id']}, cast)")
            n += 1
        for pid in row.get("props") or []:
            e = entries.get(pid)
            if e and not e.get("neverAttach"):
                lines.append(f"{n}. {e.get('sheet') or e.get('source') or pid + ' sheet'} ({pid}, prop)")
                n += 1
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
            dst = proj.p("frames") / "prompts" / f"{sid}-blockout.md"
            dst.parent.mkdir(parents=True, exist_ok=True)
            tmp = dst.with_name(dst.name + ".tmp")
            tmp.write_text(f"<!-- generated by film-blockout scripts/codex_lines.py from {proj.relpath(L.cam_path or L.geo_path)} "
                           f"and out/{L.key}/layout.json; do not edit -->\n\n" + block, encoding="utf-8")
            tmp.replace(dst)
    print("\n".join(blocks))
    if refused:
        print("Refused (no block):\n  " + "\n  ".join(refused), file=sys.stderr)
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())
