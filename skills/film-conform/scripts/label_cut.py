#!/usr/bin/env python3
"""Burn the labels of a rough cut into a copy of it, so the director's notes can cite them.

    label_cut.py CLEAN.mp4 EDIT.json OUT.mp4                      the labelled copy (OUT must not exist)
    label_cut.py CLEAN.mp4 EDIT.json OUT.mp4 --offset-frames 2400 an excerpt that starts at film frame 2400
    label_cut.py --lines EDIT.json                                print each segment's label lines, write nothing

In the film folder standard (film-project, references/layout.md): CLEAN.mp4 is 11-cut/out/<export>.mp4, EDIT.json
is 11-cut/edit-decisions.json and OUT.mp4 is 11-cut/out/<export>-labelled.mp4.

Every frame gets a dark bar at the top with two lines and a clock (film 6's labelled cut, generalised):

    line 1   segment number, source id (clip and take, archive id, code piece and version, SLATE, BLACK, FREEZE),
             source in-out seconds and speed, the section
    line 2   the lyric under way (the segment's "lyric")
    right    the master time (h:mm:ss.mmm) and the film frame number

The edit is the edit-decisions JSON of templates/edit-decisions.json.tmpl (times in master seconds; a time becomes a
frame as floor(seconds * fps + 0.5)). A segment's source may carry "label", which replaces the computed source id.
Text goes through drawtext's textfile with expansion off, so quotes, colons and percent signs need no escaping.

The font is --font, or the first monospace font fc-match names. The copy is H.264 CRF 20 (it is for notes, not for
delivery), tagged BT.709, with the clean film's audio copied unchanged. The frame count of the copy is checked
against the clean film. OUT is built beside its final name and moved there only if OUT still does not exist; an
existing OUT is never replaced (a version name is spent on first write: build to a scratch name first).

Needs ffmpeg and ffprobe with libfreetype (drawtext). Standard library only.
"""

import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def frame(seconds, fps):
    return int(math.floor(seconds * fps + 0.5))


def source_text(src, n_frames, fps):
    kind = src.get("kind", "?")
    speed = src.get("speed", 1.0)
    if src.get("label"):
        name = src["label"]
    elif kind in ("take", "freeze"):
        name = f"{src.get('clip', Path(src.get('file', '?')).stem)} t{src.get('take', '?')}"
    elif kind == "archive":
        name = src.get("archive", "?")
    elif kind == "code":
        name = f"{src.get('piece', Path(src.get('file', '?')).stem)} {src.get('version', '')}".strip()
    elif kind == "slate":
        return f"SLATE {src.get('open', '?')} (to come)"
    elif kind == "black":
        return "BLACK (the motion pass fills it)"
    else:
        name = kind
    if kind == "freeze":
        return f"{name}  FRAME HELD at {src.get('at', 0):.2f}s"
    if "in" in src:
        a = src["in"]
        b = a + n_frames * speed / fps
        text = f"{name}  src {a:.2f}-{b:.2f}s"
        if speed != 1.0:
            text += f" x{speed:.3f}"
        if src.get("rect"):
            text += "  rect " + ",".join(str(v) for v in src["rect"])
        return text
    return name


def label_lines(edit):
    fps = edit["fps"]
    out = []
    for seg in edit["segments"]:
        f0, f1 = frame(seg["in"], fps), frame(seg["out"], fps)
        line1 = f"#{seg['n']:03d}  {source_text(seg['source'], f1 - f0, fps)}"
        if seg.get("section"):
            line1 += f"  [{seg['section']}]"
        out.append((f0, f1, line1, seg.get("lyric", "")))
    return out


def probe_frames(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v:0",
                                   "-show_entries", "stream=nb_read_packets,width,height", "-of", "json", str(path)])
    streams = json.loads(out).get("streams", [])
    if not streams or "nb_read_packets" not in streams[0]:
        sys.exit(f"{path}: no readable video stream")
    s = streams[0]
    return int(s["nb_read_packets"]), int(s["width"]), int(s["height"])


def find_font(given):
    if given:
        return given
    if shutil.which("fc-match"):
        path = subprocess.run(["fc-match", "-f", "%{file}", "monospace"], capture_output=True, text=True).stdout.strip()
        if path and Path(path).is_file():
            return path
    sys.exit("no font: pass --font with a readable monospace font file")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("paths", nargs="*", help="CLEAN.mp4 EDIT.json OUT.mp4")
    parser.add_argument("--lines", metavar="EDIT", help="print the label lines of this edit and stop")
    parser.add_argument("--offset-frames", type=int, default=0,
                        help="film frame of the clean file's first frame (for an excerpt); labels and clock follow it")
    parser.add_argument("--font", help="a TTF or OTF file (default: fc-match monospace)")
    parser.add_argument("--crf", type=int, default=20)
    parser.add_argument("--preset", default="veryfast")
    args = parser.parse_args()

    if args.lines:
        edit = json.loads(Path(args.lines).read_text(encoding="utf-8"))
        for f0, f1, l1, l2 in label_lines(edit):
            print(f"{f0:6d}-{f1:6d}  {l1}" + (f"\n{'':15}{l2}" if l2 else ""))
        return
    if len(args.paths) != 3:
        parser.error("give CLEAN.mp4 EDIT.json OUT.mp4, or --lines EDIT.json")
    clean, edit_path, out = (Path(p).resolve() for p in args.paths)
    if out.exists():
        sys.exit(f"{out} exists. A labelled copy is never replaced: give the version a new name.")
    edit = json.loads(edit_path.read_text(encoding="utf-8"))
    fps = edit["fps"]
    font = find_font(args.font)
    have, width, height = probe_frames(clean)
    off = args.offset_frames
    # Sizes scale with the picture: 27 px type on a 1080-line frame (film 6), 18 px on 720.
    size = max(12, round(height * 27 / 1080))
    bar = round(size * 2.9)
    work = Path(tempfile.mkdtemp(prefix=".label-", dir=out.parent))
    try:
        parts = [f"drawbox=x=0:y=0:w=iw:h={bar}:color=black@0.80:t=fill"]
        shown = 0
        for i, (f0, f1, l1, l2) in enumerate(label_lines(edit)):
            a, b = f0 - off, f1 - off
            if b <= 0 or a >= have:
                continue
            shown += 1
            for k, text, y, colour in ((1, l1, round(size * 0.3), "white"), (2, l2, round(size * 1.6), "0xffe14d")):
                if not text:
                    continue
                (work / f"s{i:04d}-{k}.txt").write_text(text, encoding="utf-8")
                parts.append(f"drawtext=fontfile='{font}':textfile=s{i:04d}-{k}.txt:expansion=none:fontcolor={colour}:"
                             f"fontsize={size}:x={round(size * 0.5)}:y={y}:enable='between(n,{max(a, 0)},{b - 1})'")
        clock_offset = off / fps
        parts.append(f"drawtext=fontfile='{font}':text='%{{pts\\:hms\\:{clock_offset:.6f}}}  f%{{eif\\:n+{off}\\:d\\:5}}':"
                     f"fontcolor=0x58d6e8:fontsize={round(size * 1.1)}:x=w-text_w-{round(size * 0.6)}:y={round(size * 0.3)}")
        parts.append("format=yuv420p")
        (work / "chain.txt").write_text(",\n".join(parts), encoding="utf-8")
        built = work / "labelled.mp4"
        cmd = ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(clean), "-/filter:v", "chain.txt",
               "-map", "0:v:0", "-map", "0:a?", "-c:v", "libx264", "-preset", args.preset, "-crf", str(args.crf),
               "-pix_fmt", "yuv420p", "-color_range", "tv", "-colorspace", "bt709", "-color_primaries", "bt709",
               "-color_trc", "bt709", "-c:a", "copy", "-movflags", "+faststart", built.name]
        subprocess.run(cmd, cwd=work, check=True)
        got, _, _ = probe_frames(built)
        if got != have:
            sys.exit(f"the labelled copy has {got} frames, the clean film {have}: nothing published")
        os.link(built, out)  # fails if OUT appeared meanwhile: never replaces a file
        print(f"{out}: {got} frames, {shown} segments labelled")
    finally:
        shutil.rmtree(work, ignore_errors=True)


if __name__ == "__main__":
    main()
