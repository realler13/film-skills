#!/usr/bin/env python3
"""Read the director's lip-sync placement back from the Kdenlive project into data, and say what he changed.

  python3 lipsync_readback.py 11-cut/lipsync-r01.kdenlive --out 11-cut/lipsync-r01-edit.json
  python3 lipsync_readback.py 11-cut/lipsync-r01.kdenlive --check     # compare only, write nothing; exit 1 on any
                                                                      # difference (the round-trip test)
  options: --base BASE.json (default: the base recorded in the project by lipsync_timeline.py), --root

The project is the one lipsync_timeline.py wrote, after the director placed the takes in Kdenlive. Clips are found
by their FILE on any track (a take may be moved onto another take's track). Its first clip gives position P, in
point I and out point O (film frames, O inclusive):
  start   = P - I                               film frame of take frame 0
  trimIn  = floor(I x takeFps / fps)
  trimOut = floor((O + 1) x takeFps / fps)      exclusive; the base trimOut is kept when it maps to the same O
  use     = false when the take has no clip anywhere, or its clip sits on a track switched off (hide both)
and filmIn, filmOut (exclusive) where the used part plays, at 1x.

Every difference from the base is printed ("start +17": the take plays 17 film frames later, so the mouth moves
later against the song). NOTE lines list: takes with no clip (use = false), takes split into several clips (the
first is read), takes on another take's track, and overlaps between used takes. The summary gives how many takes
are kept, their seconds, and the median and range of their slides. Check the submitted window and repeated
phrases before interpreting these differences. The median alone does not determine an offset.

The output (--out) is the input the cut builder uses for sung shots: placed takes are LOCKED. The builder never
removes, trims or replaces them; a review row on a placed take becomes a note for the director, not a cut.
Standard library only.
"""
import argparse
import json
import math
import re
import statistics
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edl_roundtrip as er  # noqa: E402
from edl_roundtrip import add_root_arg, rel, set_root, write_new  # noqa: E402


def film_in(start, k, take_fps, fps):
    return start + math.ceil(k * fps / take_fps - 1e-9)


def frames_of(v, fps):
    v = (v or "0").strip()
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    m = re.fullmatch(r"(\d+):(\d+):(\d+)[:;](\d+)", v)
    if m:
        h, mi, s, f = map(int, m.groups())
        return (h * 3600 + mi * 60 + s) * fps + f
    m = re.fullmatch(r"(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)", v)
    if m:
        return int(math.floor((int(m.group(1) or 0) * 3600 + int(m.group(2)) * 60 + float(m.group(3))) * fps + 0.5))
    return int(math.floor(float(v) + 0.5))


def from_kdenlive(path, base):
    FPS = int(base["fps"])
    root = ET.parse(path).getroot()
    root_dir = root.get("root") or str(er.REPO)
    byid = {el.get("id"): el for el in root if el.get("id")}
    props = lambda el: {p.get("name"): (p.text or "") for p in el.findall("property")}  # noqa: E731
    fps_of = {r["take"]: r["fps"] for r in base["takes"]}
    base_out = {r["take"]: r.get("trimOut") for r in base["takes"]}
    file_of = {r["take"]: (er.REPO / r["file"]).resolve() for r in base["takes"]}
    take_of = {v: k for k, v in file_of.items()}
    if len(take_of) != len(base["takes"]):
        sys.exit("duplicate take id or file in base. Resolve the ambiguity before readback.")
    got, notes, placed = {}, [], {}
    for tr in root.findall("tractor"):
        tname = props(tr).get("kdenlive:track_name")
        if tname is None:
            continue
        hidden = any(t.get("hide") == "both" for t in tr.findall("track"))
        for t in tr.findall("track"):
            pl = byid.get(t.get("producer"))
            pos = 0
            for el in pl if pl is not None else []:
                if el.tag == "blank":
                    pos += frames_of(el.get("length"), FPS)
                elif el.tag == "entry":
                    i, o = frames_of(el.get("in"), FPS), frames_of(el.get("out"), FPS)
                    prod = byid.get(el.get("producer"))
                    res = props(prod).get("resource", "") if prod is not None else ""
                    rp = (Path(res) if Path(res).is_absolute() else Path(root_dir) / res).resolve()
                    name = take_of.get(rp)
                    if name:
                        placed.setdefault(name, []).append((pos, i, o, tname, hidden))
                    elif tname in fps_of:
                        notes.append(f"NOTE track {tname}: holds {res}, not a take of this layout (ignored)")
                    pos += o - i + 1
    for name in fps_of:
        clips = placed.get(name, [])
        if not clips:
            got[name] = None
            notes.append(f"NOTE {name}: no clip anywhere: use = false")
            continue
        live = [c for c in clips if not c[4]] or clips
        if len(live) > 1:
            notes.append(f"NOTE {name}: {len(live)} clips (split?); the first is read: "
                         + ", ".join(f"film {p}-{p + o - i + 1} on {tn}" for p, i, o, tn, _ in sorted(live)))
        pos, i, o, tname, hidden = sorted(live)[0]
        if tname != name:
            notes.append(f"NOTE {name}: sits on track {tname}, film {pos}-{pos + o - i + 1}")
        f = fps_of[name]
        # film out frame o -> take trimOut: keep the base value when it maps to the same o (a 30 fps take in a
        # 24 fps film read back 120 as 119), else the largest take frame count that ends on film frame o
        bo = base_out.get(name)
        trim_out = bo if bo is not None and math.ceil(bo * FPS / f - 1e-9) - 1 == o else math.floor((o + 1) * f / FPS + 1e-9)
        got[name] = dict(start=pos - i, trimIn=math.floor(i * f / FPS + 1e-9), trimOut=trim_out, use=not hidden)
        got[name]["_span"] = (pos, pos + o - i + 1, tname)
    used = sorted((g["_span"][0], g["_span"][1], k) for k, g in got.items() if g and g["use"])
    for a in range(len(used)):
        for b in range(a + 1, len(used)):
            if used[b][0] < used[a][1]:
                notes.append(f"NOTE overlap: {used[a][2]} and {used[b][2]} both play film "
                             f"{used[b][0]}-{min(used[a][1], used[b][1])}")
    for g in got.values():
        if g:
            g.pop("_span")
    return got, notes


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", help="the .kdenlive project, as Kdenlive saved it")
    ap.add_argument("--base", help="the base layout (default: the one recorded in the project)")
    ap.add_argument("--out", help="new placement JSON, never overwritten (default: the project's name with -edit.json)")
    ap.add_argument("--check", action="store_true", help="compare with the base, write nothing; exit 1 on a difference")
    add_root_arg(ap)
    args = ap.parse_args()
    set_root(args.root)
    proj = Path(args.project).resolve()
    base_path = args.base
    if not base_path:
        mb = ET.parse(proj).getroot().find("playlist[@id='main_bin']")
        rec = {p.get("name"): p.text for p in mb.findall("property")} if mb is not None else {}
        if not rec.get("kdenlive:docproperties.lipsync.base"):
            sys.exit("no base recorded in the project; pass --base")
        base_path = er.REPO / rec["kdenlive:docproperties.lipsync.base"]
    base = json.loads(Path(base_path).read_text(encoding="utf-8"))
    FPS = int(base["fps"])
    got, notes = from_kdenlive(proj, base)
    rows, diffs = [], []
    for b in base["takes"]:
        g = got.get(b["take"], "missing")
        if g == "missing":
            sys.exit(f"{b['take']} is not in the edit")
        if g is None:
            g = dict(start=b["start"], trimIn=b["trimIn"], trimOut=b["trimOut"], use=False)
        if b["frames"] < g["trimOut"] <= b["frames"] + math.ceil(b["fps"] / FPS):
            g["trimOut"] = b["frames"]   # the clip's full length read back through the film rate rounds up by a frame
        if not (0 <= g["trimIn"] < g["trimOut"] <= b["frames"]):
            sys.exit(f"{b['take']}: trimIn {g['trimIn']} / trimOut {g['trimOut']} outside 0..{b['frames']}")
        row = dict(take=b["take"], shot=b["shot"], file=b["file"], fps=b["fps"], use=g["use"], start=g["start"],
                   trimIn=g["trimIn"], trimOut=g["trimOut"], filmIn=film_in(g["start"], g["trimIn"], b["fps"], FPS),
                   filmOut=film_in(g["start"], g["trimOut"], b["fps"], FPS), slot=b.get("slot"),
                   slidFrames=g["start"] - b["start"], locked=bool(g["use"]))
        d = [f"{k} {b[k]} -> {g[k]}" + (f" ({g[k] - b[k]:+d})" if k != "use" else "")
             for k in ("start", "trimIn", "trimOut", "use") if g[k] != b[k]]
        if d:
            diffs.append(f"  {b['take']}: " + ", ".join(d))
        rows.append(row)
    for n in notes:
        print(n)
    print(f"read {len(rows)} takes from {rel(proj)}; {len(diffs)} differ from the base {rel(base_path)}")
    for d in diffs:
        print(d)
    kept = [r for r in rows if r["use"]]
    secs = sum((r["filmOut"] - r["filmIn"]) / FPS for r in kept)
    slides = [r["slidFrames"] for r in kept]
    line = f"kept {len(kept)} of {len(rows)} takes, {secs:.1f} s of singing"
    if slides:
        line += (f"; slide of the kept takes: median {statistics.median(slides):+g} frames, "
                 f"range {min(slides):+d} to {max(slides):+d}")
    print(line)
    dropped = [r["take"] for r in rows if not r["use"]]
    if dropped:
        print("not used (hidden or removed by the director): " + ", ".join(dropped))
    if args.check:
        sys.exit(1 if diffs else 0)
    out = Path(args.out) if args.out else proj.with_name(proj.stem + "-edit.json")
    write_new(out, json.dumps({
        "_about": "Written by lipsync_readback.py (film-conform): the director's lip-sync placement. Film frames at "
                  "fps (frame 0 = sample 0 of the master); take frames at the take's fps; out points exclusive; "
                  "start = film frame of take frame 0; the take plays at 1x from filmIn to filmOut. use=false: not "
                  "used. locked=true: placed by the director; the cut builder never removes, trims or replaces it.",
        "fps": FPS, "editedWith": "kdenlive (" + rel(proj) + ")", "base": rel(base_path), "takes": rows},
        indent=1) + "\n")
    print("wrote", rel(out))


if __name__ == "__main__":
    main()
