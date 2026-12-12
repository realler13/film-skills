#!/usr/bin/env python3
"""Check every plate against the shots file: length, size, frame rate, and the timeline itself.

  check_plate.py --shots shots.json --plates PLATES_DIR [--plate-name 'shot-{id}.mp4'] [--shot 04] [--json]

In the film folder standard (film-project, references/layout.md): --shots 06-production/shots.json,
--plates 11-cut/out/plates.

A plate is right when it decodes to exactly the shot's length (the next shot's startFrame minus its own; the
last shot ends at totalFrames or its own endFrame), has the film's size and frame rate, is yuv420p and carries
no sound. Frames are counted by decoding, not read from the container header. The timeline is right when the
first shot starts at 0, starts rise, and any endFrame agrees with the next start.

Prints one line per fault and exits 1 if there is any; exits 0 and prints a one-line summary otherwise.
It reads only. Standard library and ffprobe.
"""
import argparse
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def probe(path):
    run = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-show_entries",
                          "stream=codec_type,width,height,r_frame_rate,nb_read_frames,pix_fmt", "-of", "json", str(path)],
                         capture_output=True, text=True)
    if run.returncode != 0:
        return None
    return json.loads(run.stdout).get("streams", [])


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--shots", required=True, help="the shots file")
    ap.add_argument("--plates", required=True, help="folder of conformed plates")
    ap.add_argument("--plate-name", default="shot-{id}.mp4", help="plate file name pattern (default: %(default)s)")
    ap.add_argument("--shot", action="append", help="check only this shot id (repeatable)")
    ap.add_argument("--fps", help="frame rate, if the shots file has no 'fps'")
    ap.add_argument("--size", help="WxH, if the shots file has no 'width' and 'height'")
    ap.add_argument("--total-frames", type=int, help="film length in frames, if the shots file does not give it")
    ap.add_argument("--allow-missing", action="store_true", help="a shot with no plate is reported but is not a fault")
    ap.add_argument("--json", action="store_true", help="print the full report as JSON")
    args = ap.parse_args()

    data = json.loads(Path(args.shots).read_text(encoding="utf-8"))
    rows = data["shots"] if isinstance(data, dict) else data
    head = data if isinstance(data, dict) else {}
    faults, report = [], []
    fps_text = args.fps or head.get("fps")
    fps = Fraction(str(fps_text)) if fps_text is not None else None
    size = None
    if args.size:
        size = tuple(int(n) for n in args.size.lower().split("x"))
    elif "width" in head and "height" in head:
        size = (head["width"], head["height"])
    if fps is None:
        faults.append("no frame rate: 'fps' in the shots file or --fps")
    if size is None:
        faults.append("no size: 'width' and 'height' in the shots file or --size")
    total = args.total_frames or head.get("totalFrames") or (rows[-1].get("endFrame") if rows else None)
    if total is None:
        faults.append("the last shot has no end: 'totalFrames', its 'endFrame', or --total-frames")
    if rows and rows[0].get("startFrame") != 0:
        faults.append(f"the first shot starts at {rows[0].get('startFrame')}, not 0")
    missing = 0
    for n, row in enumerate(rows):
        ident = str(row.get("id", f"{n + 1:02d}"))
        start = row.get("startFrame")
        end = rows[n + 1].get("startFrame") if n + 1 < len(rows) else total
        if start is None or end is None:
            faults.append(f"shot {ident}: no startFrame, or no end")
            continue
        if end <= start:
            faults.append(f"shot {ident}: starts at {start}, the next start (or the end) is {end}")
            continue
        if "endFrame" in row and row["endFrame"] != end:
            faults.append(f"shot {ident}: endFrame {row['endFrame']} disagrees with the next start {end}")
        if args.shot and ident not in args.shot:
            continue
        length = end - start
        plate = Path(args.plates) / args.plate_name.format(id=ident)
        entry = {"id": ident, "filmIn": start, "filmOut": end, "frames": length, "plate": str(plate), "faults": []}
        report.append(entry)
        if not plate.is_file():
            missing += 1
            entry["faults"].append("no plate")
            if not args.allow_missing:
                faults.append(f"shot {ident}: no plate at {plate}")
            continue
        streams = probe(plate)
        video = [s for s in (streams or []) if s.get("codec_type") == "video"]
        if not video:
            entry["faults"].append("unreadable")
            faults.append(f"shot {ident}: {plate} cannot be read as video")
            continue
        v = video[0]
        got = int(v["nb_read_frames"])
        entry.update(plateFrames=got, plateSize=f"{v['width']}x{v['height']}", plateFps=v["r_frame_rate"])
        mine = []
        if got != length:
            mine.append(f"{got} frames, the edit needs {length}")
        if size and (v["width"], v["height"]) != size:
            mine.append(f"{v['width']}x{v['height']}, the film is {size[0]}x{size[1]}")
        if fps and Fraction(v["r_frame_rate"]) != fps:
            mine.append(f"{v['r_frame_rate']} fps, the film is {fps_text}")
        if v.get("pix_fmt") != "yuv420p":
            mine.append(f"pixel format {v.get('pix_fmt')}, not yuv420p")
        if any(s.get("codec_type") == "audio" for s in streams):
            mine.append("carries a sound track (plates are silent)")
        entry["faults"] = mine
        faults += [f"shot {ident}: {m}" for m in mine]
    if args.shot:
        known = {e["id"] for e in report}
        faults += [f"shot {s}: not in the shots file" for s in args.shot if s not in known]

    if args.json:
        print(json.dumps({"shots": report, "faults": faults, "totalFrames": total}, indent=2))
    else:
        for line in faults:
            print("FAULT " + line)
        note = f", {missing} without a plate" if missing else ""
        print(f"{len(report)} shot(s) checked{note}, {len(faults)} fault(s); film length {total} frames")
    sys.exit(1 if faults else 0)


if __name__ == "__main__":
    main()
