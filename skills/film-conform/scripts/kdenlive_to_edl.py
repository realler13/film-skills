#!/usr/bin/env python3
"""Read a Kdenlive project written by edl_to_kdenlive.py (and edited in Kdenlive) back into an EDL JSON.
Needs python3 and ffprobe on PATH (source lengths).

  python3 kdenlive_to_edl.py 11-cut/rough-v18.kdenlive
      -> 11-cut/rough-v18-edit-NN.json (the first free NN; never overwrites)
  options: --base EDL (default: the project's kdenlive:docproperties.edl.base), --out PATH, --fill-black,
           --allow-invalid

The picture is the one video track with clips (Kdenlive keeps each track as a tractor of two playlists; both are
read). Walking its playlist gives each clip's film position (blanks are gaps); a clip's producer gives the source
(chain/producer resource, or the timewarp producer's warp_resource) and speed (warp_speed, 1 without timewarp);
black colour clips are black segments. Clips are matched to base segments in order, by source and speed; each
matched segment keeps every base field and gets new timing:
  inFrame, outFrame = the clip's position, position + length
  srcIn             = base srcIn + (in - round(base srcIn * fps / speed)) * speed / fps
                      (the base value, digit for digit, when the in point is unchanged)
Checks as in remotion_to_edl.py (tiling 0..masterFrames, source fit, master length), plus: the master WAV
still starts at frame 0 at its in point 0.
"""
import argparse
import math
import re
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
import xml.etree.ElementTree as ET
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edl_roundtrip as er  # noqa: E402
from edl_roundtrip import finish_import, is_black, load_edl, make_segment, rel, add_root_arg, set_root  # noqa: E402


def rnd(x):
    return int(math.floor(x + 0.5))


def frames_of(v, fps):
    """MLT time: frames, or clock 'HH:MM:SS.mmm', or SMPTE 'HH:MM:SS:FF' / 'HH:MM:SS;FF'."""
    v = (v or "0").strip()
    if re.fullmatch(r"-?\d+", v):
        return int(v)
    m = re.fullmatch(r"(\d+):(\d+):(\d+)[:;](\d+)", v)
    if m:
        h, mi, s, f = map(int, m.groups())
        return (h * 3600 + mi * 60 + s) * fps + f
    m = re.fullmatch(r"(?:(\d+):)?(\d+):(\d+(?:\.\d+)?)", v)
    if m:
        h, mi, s = int(m.group(1) or 0), int(m.group(2)), float(m.group(3))
        return rnd((h * 3600 + mi * 60 + s) * fps)
    return rnd(float(v))


def props(el):
    return {p.get("name"): (p.text or "") for p in el.findall("property")}


def repo_path(resource, root):
    p = Path(resource)
    if not p.is_absolute():
        p = Path(root) / p
    try:
        return str(p.resolve().relative_to(er.REPO))
    except ValueError:
        return str(p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("project", help="the .kdenlive file")
    ap.add_argument("--base")
    ap.add_argument("--out")
    ap.add_argument("--fill-black", action="store_true")
    ap.add_argument("--allow-invalid", action="store_true")
    add_root_arg(ap)
    args = ap.parse_args()
    set_root(args.root)
    tree = ET.parse(args.project)
    mlt = tree.getroot()
    root_dir = mlt.get("root") or str(Path(args.project).resolve().parent)
    prof = mlt.find("profile")
    ids = {el.get("id"): el for el in mlt if el.get("id")}
    main_bin = props(ids["main_bin"]) if "main_bin" in ids else {}
    base_path = args.base or (er.REPO / main_bin["kdenlive:docproperties.edl.base"]
                              if main_bin.get("kdenlive:docproperties.edl.base") else None)
    if not base_path:
        sys.exit("no base EDL recorded in the project; pass --base")
    base = load_edl(base_path)
    fps = int(base["fps"])
    if prof is not None and prof.get("frame_rate_num"):
        pfps = int(prof.get("frame_rate_num")) / int(prof.get("frame_rate_den") or 1)
        if abs(pfps - fps) > 1e-6:
            sys.exit(f"project runs at {pfps} fps, the EDL at {fps}")

    # the sequence: the active timeline, else the tractor that holds black_track
    seq_id = main_bin.get("kdenlive:docproperties.activetimeline")
    seq = ids.get(seq_id)
    if seq is None:
        seq = next((el for el in mlt.findall("tractor")
                    if any(t.get("producer") == "black_track" for t in el.findall("track"))), None)
    if seq is None:
        sys.exit("no timeline tractor found")

    def source_of(pid):
        el = ids[pid]
        pr = props(el)
        svc = pr.get("mlt_service", "")
        if svc == "color":
            return None, 1.0
        if svc == "timewarp":
            res = pr.get("warp_resource") or pr.get("resource", "").split(":", 1)[1]
            return repo_path(res, root_dir), float(pr.get("warp_speed") or pr["resource"].split(":", 1)[0])
        if any(l.get("mlt_service") == "timeremap" for l in el.findall("link")) or \
                any(props(l).get("mlt_service") == "timeremap" for l in el.findall("link")):
            sys.exit(f"producer {pid} uses time remapping; only constant speed (timewarp) is read")
        return repo_path(pr.get("resource", ""), root_dir), 1.0

    video, audio = [], []
    for t in seq.findall("track"):
        tr = ids.get(t.get("producer"))
        if tr is None or tr.tag != "tractor":
            continue
        is_audio = props(tr).get("kdenlive:audio_track") == "1"
        for sub in tr.findall("track"):
            pl = ids.get(sub.get("producer"))
            if pl is None or pl.tag != "playlist":
                continue
            items, pos = [], 0
            for it in pl:
                if it.tag == "blank":
                    pos += frames_of(it.get("length"), fps)
                elif it.tag == "entry":
                    i, o = frames_of(it.get("in"), fps), frames_of(it.get("out"), fps)
                    items.append((pos, o - i + 1, i, it.get("producer")))
                    pos += o - i + 1
            if items:
                (audio if is_audio else video).append((pl.get("id"), items))
    if len(video) != 1:
        sys.exit(f"expected clips on exactly one video playlist, found {[v[0] for v in video]}")

    report = []
    wav = base["audio"]
    wav_items = [x for _, items in audio for x in items if source_of(x[3])[0] == wav]
    if not wav_items:
        report.append("WARNING: the master WAV is not on any audio track")
    for pos, n, i, _ in wav_items:
        if pos != 0 or i != 0:
            report.append(f"WARNING: the master WAV was moved or trimmed (position {pos}, in {i}); the EDL keeps "
                          "frame 0 = sample 0 regardless")

    segs, j = [], 0
    bsegs = base["segments"]
    for pos, n, i, pid in video[0][1]:
        src, sp = source_of(pid)
        # speeds are written with 6 decimals (edl_to_kdenlive num()), so match them at that precision
        key = (src or None, round(float(sp), 6) if src else None)

        def bkey(b):
            return (b["source"] or None, round(float(b.get("speed") or 1), 6) if b["source"] else None)
        k = next((k for k in range(j, len(bsegs)) if bkey(bsegs[k]) == key), None)
        if k is None:
            near = next((b for b in bsegs if bkey(b) == key), None)
            report.append(f"NOTE clip at {pos} ({src or 'black'} x{sp:g}) matches no remaining base segment: added"
                          + (" with the fields of " + near["shot"] if near else ""))
            b = near or {"shot": "NEW", "source": src, "srcIn": 0, "speed": sp, "role": "own", "note": ""}
        else:
            for skipped in bsegs[j:k]:
                report.append(f"NOTE base segment {skipped['shot']} @ {skipped['inFrame']} has no clip: deleted")
            b = bsegs[k]
            j = k + 1
        if is_black(b):
            segs.append(make_segment(b, pos, pos + n, 0, b.get("speed", 1)))
        else:
            in0 = rnd(float(b["srcIn"]) * fps / sp)
            segs.append(make_segment(b, pos, pos + n, float(b["srcIn"]) + (i - in0) * sp / fps, sp,
                                     source=src if b.get("source") != src else None))
    for skipped in bsegs[j:]:
        report.append(f"NOTE base segment {skipped['shot']} @ {skipped['inFrame']} has no clip: deleted")
    sys.exit(finish_import(base, base_path, segs, args.out, "kdenlive (" + Path(args.project).name + ")",
                           args.fill_black, args.allow_invalid, report))


if __name__ == "__main__":
    main()
