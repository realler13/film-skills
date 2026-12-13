#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["numpy", "pillow"]
# ///
"""Find where a picture stops moving: per-frame motion of a film's frames, and the still runs per shot.

  python3 motion_scan.py FRAMES_DIR [--shots SHOTS.json] [--out REPORT.json] [options]

FRAMES_DIR holds the film (or one take) as one image per frame, numbered from 0, e.g.
  ffmpeg -i 11-cut/out/<slug>-rough-v03.mp4 -start_number 0 -fps_mode passthrough -q:v 3 FRAMES_DIR/f%05d.jpg
Frames are read one at a time, so memory use stays small however long the film is. FRAMES_DIR is scratch outside
the repository; the report goes in 12-notes/reviews/ (motion-scan-vNN.json), one per cut version, never over an
earlier one (film-project's folder standard, references/layout.md).

Motion is the mean absolute difference between a frame and the one before, in grey levels (0 to 255), after
shrinking to 192 px wide. Per shot the scan reports the median, the mean of the last frames (the tail) and the
"stops": runs of at least --min-run frames whose motion is under max(--floor, --rel x the shot's median). A shot is
flagged when it has a stop, or when it moves (median above --lively) and its tail falls under --tail-ratio of the
median. With --repeat-below it also lists frames that repeat the one before (retimes and end padding).

SHOTS.json is a list of shots, or an object with a "shots" list or id-keyed "shots" object. Each shot needs
"startFrame" and "endFrame" (film frames, end exclusive), or one [start, end] pair named "range" or "film"; "id",
"title" and "roi" are optional. Without --shots the whole folder is one shot.

A region of interest ("roi": [x, y, w, h] on a shot, or --roi for every shot without one) measures motion only
inside that box. Values of 1 or less are fractions of the frame; larger values are pixels of the frames as stored.

LIMIT. Over the whole frame, this only catches a freeze when everything stops. A person who freezes while rain,
lights or the camera keep moving is invisible to it: give the shot a roi round the person or the acting hand. It
also flags stillness that is meant (an object on a table). It produces candidates; someone must look at each one.

Adapted from the motion scan written for the music video "Please Approve" (thresholds are that film's defaults).
"""
import argparse
import json
import sys
from pathlib import Path



def load_shots(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError) as err:
        raise SystemExit(f"{path}: cannot read the shots file: {err}")
    total_frames = data.get("totalFrames") if isinstance(data, dict) else None
    if isinstance(data, dict) and "shots" in data:
        data = data["shots"]
    if isinstance(data, dict):
        data = [{"id": key, **value} for key, value in data.items()]
    shots = []
    for i, s in enumerate(data):
        if not isinstance(s, dict):
            raise SystemExit(f"{path}: shot {i} is not an object")
        pair = s.get("range") or s.get("film")
        if "startFrame" not in s and isinstance(pair, list) and len(pair) == 2:
            s = {**s, "startFrame": pair[0], "endFrame": pair[1]}
        if "startFrame" not in s:
            raise SystemExit(f"{path}: shot {s.get('id', i)} needs startFrame (or a [start, end] pair "
                             "named range or film)")
        shots.append({"id": str(s.get("id", i)), "title": s.get("title"), "start": int(s["startFrame"]),
                      "end": None if s.get("endFrame") is None else int(s["endFrame"]), "roi": s.get("roi")})
    for k, sh in enumerate(shots):   # film-conform's shots.json may leave endFrame to the next shot's start
        if sh["end"] is None:
            nxt = shots[k + 1]["start"] if k + 1 < len(shots) else total_frames
            if nxt is None:
                raise SystemExit(f"{path}: the last shot {sh['id']} needs endFrame (or totalFrames in the file)")
            sh["end"] = nxt
    return shots


def parse_roi(text):
    try:
        roi = [float(v) for v in text.split(",")]
    except ValueError:
        roi = []
    if len(roi) != 4:
        raise SystemExit("--roi must be x,y,w,h")
    return roi


def box(roi, width, height):
    x, y, w, h = roi
    if max(roi) <= 1:
        x, y, w, h = x * width, y * height, w * width, h * height
    left, top = max(0, int(round(x))), max(0, int(round(y)))
    right, bottom = min(width, int(round(x + w))), min(height, int(round(y + h)))
    if right - left < 2 or bottom - top < 2:
        raise SystemExit(f"roi {roi} is empty in a {width}x{height} frame")
    return left, top, right, bottom


def small(img, width):
    height = max(2, round(img.height * width / img.width))
    return np.asarray(img.resize((width, height), Image.BILINEAR), np.float32)


def main():
    global np, Image
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("frames", help="folder with one image per frame")
    ap.add_argument("--shots", help="shots file (see above); default: the whole folder as one shot")
    ap.add_argument("--out", help="write the full report here as JSON, e.g. 12-notes/reviews/motion-scan-vNN.json "
                                  "(must not exist unless --force)")
    ap.add_argument("--force", action="store_true", help="replace an existing --out")
    ap.add_argument("--pattern", default="f%05d.jpg", help="frame file name, printf style (default f%%05d.jpg)")
    ap.add_argument("--roi", help="x,y,w,h: measure only this box in shots that have no roi of their own")
    ap.add_argument("--width", type=int, default=192, help="width the picture is shrunk to before comparing (default 192)")
    ap.add_argument("--min-run", type=int, default=5, help="shortest still run that counts as a stop, in frames (default 5)")
    ap.add_argument("--floor", type=float, default=0.35, help="motion under this is still, in grey levels (default 0.35)")
    ap.add_argument("--rel", type=float, default=0.2, help="... or under this fraction of the shot's median (default 0.2)")
    ap.add_argument("--tail", type=int, default=12, help="frames at the end of a shot averaged as its tail (default 12)")
    ap.add_argument("--lively", type=float, default=1.5, help="a shot with a median above this is expected to keep moving (default 1.5)")
    ap.add_argument("--tail-ratio", type=float, default=0.25, help="flag a lively shot whose tail is under this fraction of its median (default 0.25)")
    ap.add_argument("--repeat-below", type=float, default=None, metavar="LEVELS",
                    help="also list frames whose motion is under LEVELS as repeats of the frame before (try 0.02; off by default)")
    ap.add_argument("--all", action="store_true", help="print every shot, not only the flagged ones")
    args = ap.parse_args()
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        ap.error("install numpy and Pillow in the python3 environment")

    folder = Path(args.frames)
    if not folder.is_dir():
        raise SystemExit(f"{folder}: not a folder")
    count = 0
    while (folder / (args.pattern % count)).exists():
        count += 1
    if count < 2:
        raise SystemExit(f"{folder}: no frames named like {args.pattern % 0}, {args.pattern % 1} (see --pattern)")
    out = Path(args.out) if args.out else None
    if out and out.exists() and not args.force:
        raise SystemExit(f"{out} exists: choose a new name or pass --force")

    default_roi = parse_roi(args.roi) if args.roi else None
    shots = load_shots(args.shots) if args.shots else [{"id": "all", "title": None, "start": 0, "end": count, "roi": None}]
    for s in shots:
        s["roi"] = s["roi"] or default_roi
        if not 0 <= s["start"] < s["end"]:
            raise SystemExit(f"shot {s['id']}: bad range [{s['start']}, {s['end']})")
        if s["end"] > count:
            print(f"shot {s['id']}: [{s['start']}, {s['end']}) runs past the {count} frames found; it is cut short",
                  file=sys.stderr)
            s["end"] = count

    # One pass, one frame in memory at a time (plus the small previous pictures).
    owners = {}
    for index, s in enumerate(shots):
        if s["roi"]:
            for f in range(s["start"], s["end"]):
                owners.setdefault(f, []).append(index)
    whole = [0.0] * count
    inside = [dict() for _ in shots]          # per shot with a roi: frame -> motion inside the box
    prev_whole, prev_roi = None, {}
    for f in range(count):
        with Image.open(folder / (args.pattern % f)) as im:
            grey = im.convert("L")
        cur = small(grey, args.width)
        if prev_whole is not None and prev_whole.shape == cur.shape:
            whole[f] = float(np.abs(cur - prev_whole).mean())
        prev_whole = cur
        live = owners.get(f, [])
        for index in live:
            crop = small(grey.crop(box(shots[index]["roi"], grey.width, grey.height)), args.width)
            if index in prev_roi and prev_roi[index].shape == crop.shape:
                inside[index][f] = float(np.abs(crop - prev_roi[index]).mean())
            prev_roi[index] = crop
        for index in [k for k in prev_roi if k not in live]:
            del prev_roi[index]

    report = {"frames": count, "width": args.width,
              "thresholds": {"minRun": args.min_run, "floor": args.floor, "rel": args.rel, "tail": args.tail,
                             "lively": args.lively, "tailRatio": args.tail_ratio, "repeatBelow": args.repeat_below},
              "diff": [round(d, 3) for d in whole], "shots": []}
    flagged = 0
    for index, s in enumerate(shots):
        a, b = s["start"], s["end"]
        if s["roi"]:
            d = np.array([inside[index].get(f, 0.0) for f in range(a + 1, b)])
        else:
            d = np.array(whole[a + 1:b])                      # the cut frame itself is left out
        if len(d) < 4:
            continue
        med = float(np.median(d))
        thr = max(args.floor, args.rel * med)
        runs, i = [], 0
        while i < len(d):
            if d[i] < thr:
                j = i
                while j < len(d) and d[j] < thr:
                    j += 1
                if j - i >= args.min_run:
                    runs.append([a + 1 + i, a + 1 + j, round(float(d[i:j].mean()), 3)])
                i = j
            else:
                i += 1
        tail = float(d[-args.tail:].mean()) if len(d) >= args.tail else float(d.mean())
        flag = bool(runs) or (med > args.lively and tail < args.tail_ratio * med)
        row = {"id": s["id"], "title": s["title"], "range": [a, b], "roi": s["roi"], "median": round(med, 3),
               "tail": round(tail, 3), "stops": runs, "flag": flag}
        if args.repeat_below is not None:
            row["repeats"] = [a + 1 + k for k in range(len(d)) if d[k] < args.repeat_below]
        report["shots"].append(row)
        flagged += flag
        if flag or args.all:
            extra = f" repeats {len(row['repeats'])}" if "repeats" in row else ""
            print(f"{'FLAG' if flag else '    '} {s['id']:>6} {str(s['title'] or '')[:28]:<28} [{a},{b}) "
                  f"{'roi ' if s['roi'] else ''}median {med:5.2f} tail {tail:5.2f} stops {runs}{extra}")
    print(f"{flagged} of {len(report['shots'])} shots flagged; stops are [first frame, end frame (exclusive), mean motion]. "
          "These are candidates: look at each one.", file=sys.stderr)
    if out:
        out.parent.mkdir(parents=True, exist_ok=True)
        part = out.with_name(out.name + ".part")
        part.write_text(json.dumps(report, indent=1), encoding="utf-8")
        part.replace(out)


if __name__ == "__main__":
    main()
