#!/usr/bin/env python3
"""Build the lip-sync timeline: every sung take full length on its own Kdenlive track at its measured lag, over the
master WAV and the dry vocal stem (and, optionally, the current cut), for the director to place by eye and ear.

  python3 lipsync_timeline.py TAKES.json --base 11-cut/lipsync-r01.json --project 11-cut/lipsync-r01.kdenlive
  python3 lipsync_timeline.py TAKES.json --base 11-cut/lipsync-r01.json --dry-run

This is the lip-sync checkpoint of film-seedance and film-conform (references/lipsync-timeline.md): it runs right
after the sung takes land, before any cut is built around the singing. Open the project in Kdenlive
(open_lipsync_editor.sh), then read the placement back with lipsync_readback.py. The script screens nothing:
every take in TAKES.json goes on the timeline, full length, at its measured lag as a starting position. So list
only the runnable takes; failed takes stay out and are logged with the reason (references/lipsync-timeline.md).

TAKES.json (paths relative to the project root, see --root):
  {"fps": 30,                         film frame rate (default 30)
   "frames": 5460,                    film length in frames (default: the master's length)
   "width": 1280, "height": 720,      frame size (default 1280x720)
   "master": "01-song/media/<song>.wav",
   "vocal": "<the dry vocal stem>.wav",
   "cut": "11-cut/out/<film>-rough-vNN.mp4",   optional: the current cut on the lowest video track
   "takes": [{"take": "S140-t01",     unique id; it names the take's track
              "shot": "S140", "file": "09-takes/seedance/out/S140-t01.mp4",
              "w0": 41.25,            master seconds where the take's audio window starts (the window it was made from)
              "lag": -0.458,          measured lag in seconds, positive = mouth late (film-takes take_sync.py)
              "start": 1224,          OR the film frame of take frame 0 directly (then w0 and lag are not needed)
              "fps": 24, "frames": 121,   optional; read with ffprobe when absent
              "slot": [1230, 1290]}]}  optional: the shot's place in the shot list, film frames (a guide)

Per take, on the film clock (frame 0 = sample 0 of the master):
  start    film frame where take frame 0 sits: round(fps x (w0 - lag)) + --offset. Moving it slides the take against
           the song; it is the lip-sync number.
  trimIn   first take frame used (take frames, at the take's own rate)
  trimOut  first take frame NOT used (exclusive)
  use      false: the take is hidden and not used
The used part plays at film frames start + ceil(trimIn x fps / takeFps) .. start + ceil(trimOut x fps / takeFps)
(exclusive). This timeline models 1x only. Keep any approved speed variant in the cut data.

--offset FRAMES adds a fixed slide to every start. Use only a measured common correction.
Film 8's +17-frame median mixed two window origins. Check w0 against the submitted recording first.

Writes the base layout (--base, JSON: the numbers the read-back compares against) and the Kdenlive project
(--project; never overwritten, because it may hold the director's placement). Media is referenced by absolute
path, never copied. When `melt` is installed the project is loaded once without the GUI as a check. Standard library
plus ffprobe.
"""
import argparse
import json
import math
import os
import subprocess
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

sys.path.insert(0, str(Path(__file__).resolve().parent))
import edl_roundtrip as er  # noqa: E402
from edl_roundtrip import add_root_arg, rel, set_root, write_new  # noqa: E402

KDENLIVE_VERSION = "26.08.3"
MLT_VERSION = "7.42.0"


def film_in(start, k, take_fps, fps):
    """The film frame where take frame k first shows (take frame k covers take time k/fps .. (k+1)/fps)."""
    return start + math.ceil(k * fps / take_fps - 1e-9)


def probe(path):
    """(fps, frame count) of a video, counted by decoding."""
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                          "stream=r_frame_rate,nb_read_frames", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip().split(",")
    num, _, den = out[0].partition("/")
    return int(num) / int(den or 1), int(out[1])


def seconds_of(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                         capture_output=True, text=True, check=True).stdout.strip()
    return float(out)


def layout(spec, offset):
    rate = float(spec.get("fps", 30))
    if not rate.is_integer() or rate <= 0:
        sys.exit("this timeline needs a positive whole film fps")
    fps = int(rate)
    for k in ("master", "vocal"):
        if not spec.get(k):
            sys.exit(f"TAKES.json has no {k!r}")
        if not (er.REPO / spec[k]).exists():
            sys.exit(f"{spec[k]} is missing under {er.REPO}")
    total = int(spec.get("frames") or math.floor(seconds_of(er.REPO / spec["master"]) * fps))
    rows, seen, files = [], set(), set()
    for t in spec["takes"]:
        tid = t["take"]
        if tid in seen:
            sys.exit(f"take id {tid} appears twice")
        seen.add(tid)
        path = er.REPO / t["file"]
        if not path.exists():
            sys.exit(f"{t['file']} is missing")
        if path.resolve() in files:
            sys.exit(f"{tid}: duplicate media path. Readback identifies takes by file.")
        files.add(path.resolve())
        if t.get("fps") and t.get("frames"):
            tfps, n = float(t["fps"]), int(t["frames"])
        else:
            tfps, n = probe(path)
        if "start" in t:
            exact = float(t["start"])
            if not exact.is_integer():
                sys.exit(f"{tid}: start must be a whole film frame")
            w0 = lag = None
        else:
            w0, lag = float(t["w0"]), float(t["lag"])
            exact = (w0 - lag) * fps
        start = round(exact) + offset
        rows.append(dict(take=tid, shot=t.get("shot", ""), file=t["file"], fps=tfps, frames=n,
                         slot=t.get("slot"), w0=w0, lag=lag, startExact=round(exact, 3), offset=offset, start=start,
                         trimIn=0, trimOut=n, use=True))
    rows.sort(key=lambda r: ((r["slot"] or [r["start"]])[0], r["take"]))
    for r in rows:
        a, b = r["start"], film_in(r["start"], r["frames"], r["fps"], fps)
        if a < 0 or b > total:
            print(f"WARNING {r['take']}: plays film {a}-{b}, outside 0..{total}; Kdenlive will clip it")
    return {"_about": "Written by lipsync_timeline.py (film-conform); the base the lip-sync placement is read against. "
                      "Film frames at fps, frame 0 = sample 0 of the master; take frames at the take's fps; trimOut "
                      "exclusive; start = film frame of take frame 0 = round(fps x (w0 - lag)) + offset; startExact "
                      "before rounding and offset.",
            "fps": fps, "frames": total, "width": int(spec.get("width", 1280)), "height": int(spec.get("height", 720)),
            "master": spec["master"], "vocal": spec["vocal"], "cut": spec.get("cut"), "takes": rows}


def prop(name, value):
    return f'  <property name="{name}">{escape(str(value))}</property>'


def kdenlive(L, base_path, name):
    """One video track per take (named by the take), the cut (if any) on the lowest video track, the master WAV and
    the dry vocal stem on two audio tracks. Clip lengths count film frames."""
    FPS, W, H, TOTAL = L["fps"], L["width"], L["height"], L["frames"]
    seq_uuid = "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, "lipsync:" + rel(base_path))) + "}"
    doc_uuid = "{" + str(uuid.uuid5(uuid.NAMESPACE_URL, "lipsync-doc:" + rel(base_path))) + "}"
    x = ['<?xml version="1.0" encoding="utf-8"?>',
         f"<!-- Generated by lipsync_timeline.py from {rel(base_path)}; read back with lipsync_readback.py -->",
         f'<mlt LC_NUMERIC="C" version="{MLT_VERSION}" root={quoteattr(str(er.REPO))}>',
         f' <profile description="{W}x{H} {FPS} fps" width="{W}" height="{H}" progressive="1" sample_aspect_num="1" '
         f'sample_aspect_den="1" display_aspect_num="{W}" display_aspect_den="{H}" frame_rate_num="{FPS}" '
         'frame_rate_den="1" colorspace="709"/>']
    bins, entries, tracks = [], [], []   # tracks: (xml, kind, tractor id)
    kid = 4

    def chain(pid, path, length, kind, k):
        return [f' <chain id="{pid}" out="{length - 1}">', prop("length", length), prop("eof", "pause"),
                prop("resource", er.REPO / path), prop("mlt_service", "avformat-novalidate"), prop("seekable", 1),
                prop("kdenlive:clipname", Path(path).name), prop("kdenlive:clip_type", kind),
                prop("kdenlive:folderid", -1), prop("kdenlive:id", k), " </chain>"]

    def track(tid, tname, kind, items):
        """items: [(blank frames, producer, in, out, kdenlive id)]"""
        hide = "audio" if kind == "video" else "video"
        aud = [prop("kdenlive:audio_track", 1)] if kind == "audio" else []
        pl = [f' <playlist id="{tid}">'] + aud
        for blank, pid, i, o, k in items:
            if blank:
                pl.append(f'  <blank length="{blank}"/>')
            pl += [f'  <entry producer="{pid}" in="{i}" out="{o}">', f'   <property name="kdenlive:id">{k}</property>',
                   "  </entry>"]
        pl.append(" </playlist>")
        pl += [f' <playlist id="{tid}b">'] + aud + [" </playlist>"]
        tr = [f' <tractor id="tractor_{tid}" in="0" out="{TOTAL - 1}">'] + aud + \
             [prop("kdenlive:trackheight", 46), prop("kdenlive:timeline_active", 1), prop("kdenlive:collapsed", 0),
              prop("kdenlive:track_name", tname), f'  <track hide="{hide}" producer="{tid}"/>',
              f'  <track hide="{hide}" producer="{tid}b"/>', " </tractor>"]
        tracks.append((pl + tr, kind, f"tractor_{tid}"))

    for pid, path, tname in (("vocal_wav", L["vocal"], "dry vocal stem"), ("master_wav", L["master"], "master WAV")):
        bins += chain(pid, path, TOTAL, 1, kid)
        entries.append(f'  <entry producer="{pid}" in="0" out="{TOTAL - 1}"/>')
        bins += chain(f"tl_{pid}", path, TOTAL, 1, kid)
        track(f"a_{pid}", tname, "audio", [(0, f"tl_{pid}", 0, TOTAL - 1, kid)])
        kid += 1
    if L.get("cut"):
        bins += chain("cut", L["cut"], TOTAL, 0, kid)
        entries.append(f'  <entry producer="cut" in="0" out="{TOTAL - 1}"/>')
        bins += chain("tl_cut", L["cut"], TOTAL, 0, kid)
        track("v_cut", "current cut", "video", [(0, "tl_cut", 0, TOTAL - 1, kid)])
        kid += 1
    for j, r in enumerate(reversed(L["takes"])):    # the first take in film order is the top track
        length = math.ceil(r["frames"] * FPS / r["fps"] - 1e-9)
        bins += chain(f"take{j}", r["file"], length, 0, kid)
        entries.append(f'  <entry producer="take{j}" in="0" out="{length - 1}"/>')
        bins += chain(f"tl_take{j}", r["file"], length, 0, kid)
        i = math.ceil(r["trimIn"] * FPS / r["fps"] - 1e-9)
        o = math.ceil(r["trimOut"] * FPS / r["fps"] - 1e-9) - 1
        blank, i0 = r["start"] + i, i
        if blank < 0:                                  # a take that starts before film frame 0: trim its head
            i0, blank = i - blank, 0
        track(f"v_take{j}", r["take"], "video", [(blank, f"tl_take{j}", i0, o, kid)])
        kid += 1
    black = [f' <producer id="black_track" in="0" out="{TOTAL - 1}">', prop("length", 2147483647),
             prop("eof", "continue"), prop("resource", "black"), prop("aspect_ratio", 1), prop("mlt_service", "color"),
             prop("kdenlive:playlistid", "black_track"), prop("mlt_image_format", "rgba"), prop("set.test_audio", 0),
             " </producer>"]
    guides = json.dumps([{"comment": f"{r['shot']} slot", "pos": r["slot"][0], "type": 0}
                         for r in L["takes"] if r.get("slot")])
    seq = [f' <tractor id="{seq_uuid}" in="0" out="{TOTAL - 1}">', prop("kdenlive:uuid", seq_uuid),
           prop("kdenlive:clipname", name), prop("kdenlive:producer_type", 17), prop("kdenlive:id", 3),
           prop("kdenlive:clip_type", 0), prop("kdenlive:folderid", 2), prop("kdenlive:duration", TOTAL),
           prop("kdenlive:maxduration", TOTAL), prop("kdenlive:sequenceproperties.hasAudio", 1),
           prop("kdenlive:sequenceproperties.hasVideo", 1), prop("kdenlive:sequenceproperties.activeTrack", 3),
           prop("kdenlive:sequenceproperties.tracksCount", len(tracks)),
           prop("kdenlive:sequenceproperties.documentuuid", doc_uuid),
           prop("kdenlive:sequenceproperties.guides", guides), prop("kdenlive:sequenceproperties.zoom", 8),
           prop("kdenlive:sequenceproperties.position", 0), '  <track producer="black_track"/>']
    for _, _, tid in tracks:
        seq.append(f'  <track producer="{tid}"/>')
    for n, (_, kind, _) in enumerate(tracks, 1):
        svc = "mix" if kind == "audio" else "qtblend"
        seq += [f'  <transition id="tr{n}">', "   " + prop("a_track", 0).strip(), "   " + prop("b_track", n).strip(),
                "   " + prop("mlt_service", svc).strip(), "   " + prop("always_active", 1).strip()]
        seq += ["   " + prop("sum", 1).strip()] if kind == "audio" else ["   " + prop("compositing", 0).strip()]
        seq += ["   " + prop("internal_added", 237).strip(), "  </transition>"]
    seq.append(" </tractor>")
    main_bin = [' <playlist id="main_bin">', prop("kdenlive:folder.-1.2", "Sequences"),
                prop("kdenlive:sequenceFolder", 2), prop("kdenlive:docproperties.version", "1.1"),
                prop("kdenlive:docproperties.kdenliveversion", KDENLIVE_VERSION),
                prop("kdenlive:docproperties.uuid", doc_uuid), prop("kdenlive:docproperties.activetimeline", seq_uuid),
                prop("kdenlive:docproperties.opensequences", seq_uuid), prop("kdenlive:docproperties.audioChannels", 2),
                prop("kdenlive:docproperties.profile", ""), prop("kdenlive:docproperties.lipsync.base", rel(base_path)),
                prop("xml_retain", 1)] + entries + [f'  <entry producer="{seq_uuid}" in="0" out="{TOTAL - 1}"/>',
                                                    " </playlist>"]
    project = [f' <tractor id="tractor_project" in="0" out="{TOTAL - 1}">', prop("kdenlive:projectTractor", 1),
               f'  <track producer="{seq_uuid}" in="0" out="{TOTAL - 1}"/>', " </tractor>"]
    body = []
    for t, _, _ in tracks:
        body += t
    return "\n".join(x + bins + black + body + seq + main_bin + project + ["</mlt>", ""])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("takes", help="the takes file (shape above)")
    ap.add_argument("--base", required=True, help="base layout JSON (use a fresh name for a changed round)")
    ap.add_argument("--project", help="where the .kdenlive project goes (never overwritten); default: --base with "
                                      ".kdenlive")
    ap.add_argument("--offset", type=int, default=0, help="film frames added to every start (default 0; see above)")
    ap.add_argument("--dry-run", action="store_true", help="print the layout, write nothing")
    add_root_arg(ap)
    args = ap.parse_args()
    set_root(args.root)
    spec = json.loads(Path(args.takes).read_text(encoding="utf-8"))
    L = layout(spec, args.offset)
    base = Path(args.base).resolve()
    proj = Path(args.project).resolve() if args.project else base.with_suffix(".kdenlive")
    print(f"{len(L['takes'])} takes, film {L['frames']} frames at {L['fps']} fps, offset {args.offset:+d}")
    for r in L["takes"]:
        b = film_in(r["start"], r["frames"], r["fps"], L["fps"])
        lag = f"lag {r['lag']:+.3f} s" if r["lag"] is not None else "start given"
        print(f"  {r['take']:<22} film {r['start']:>6}-{b:<6} {r['frames']:>4} take frames @ {r['fps']:g}  {lag}")
    if args.dry_run:
        print("dry run: nothing written")
        return
    # The saved edit and its reference layout must stay paired across reruns.
    if base == proj:
        sys.exit("choose distinct paths for --base and --project")
    if base.exists():
        if json.loads(base.read_text(encoding="utf-8")) != L:
            sys.exit(f"{rel(base)} differs from this layout. Use new base and project names for a new round.")
        print("kept", rel(base))
    elif proj.exists():
        sys.exit(f"{rel(proj)} already exists. Recover its original base or start a new round.")
    else:
        write_new(base, json.dumps(L, indent=1) + "\n")
        print("wrote", rel(base))
    if proj.exists():
        recorded = ET.parse(proj).findtext(
            "./playlist[@id='main_bin']/property[@name='kdenlive:docproperties.lipsync.base']")
        if not recorded or (er.REPO / recorded).resolve() != base:
            sys.exit(f"{rel(proj)} does not reference {rel(base)}. Check the original pair before readback.")
        print("kept", rel(proj), "(existing edit, run lipsync_readback.py --check to compare)")
        return
    write_new(proj, kdenlive(L, base, base.stem))
    print("wrote", rel(proj))
    try:
        # A qtblend transition makes MLT start Qt; with no display (an agent's sandbox, a headless box) Qt aborts
        # (SIGABRT, 12 Dec 2026). The offscreen platform needs no display.
        r = subprocess.run(["melt", "-quiet", str(proj), "-consumer", "xml:/dev/null"], capture_output=True, text=True,
                           env={**os.environ, "QT_QPA_PLATFORM": "offscreen"})
        print("melt load check:", "ok" if r.returncode == 0 else r.stderr[-400:])
    except FileNotFoundError:
        print("melt not installed: open the project in Kdenlive to check it loads")


if __name__ == "__main__":
    main()
