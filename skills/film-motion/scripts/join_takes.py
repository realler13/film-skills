#!/usr/bin/env python3
"""Join two takes into one source clip with a short dissolve, for a shot whose take stops moving.

  join_takes.py OUT.mp4 --a TAKE_A IN_A OUT_A --b TAKE_B IN_B OUT_B [--dissolve N]

Frames are source frames, zero-based, out points exclusive. The result plays TAKE_A [IN_A, OUT_A), dissolving over
its last N frames into TAKE_B [IN_B, OUT_B): its length is (OUT_A - IN_A) + (OUT_B - IN_B) - N frames.

Use it when take B was generated from a frame of take A (that frame, extracted unchanged, as B's first frame), so
the two pictures meet; the dissolve hides the small colour and grain difference a re-render leaves at the join.

Both takes must have the same size and frame rate (take A's, or the ones given with --size and --fps). The result
keeps take A's colour tags, so a conform converts it exactly as it converts a raw take, and it is encoded nearly
lossless (x264 CRF 4 by default) because it will be encoded again by the conform. OUT is written beside its final
name and renamed into place; an existing OUT is refused. Standard library, ffmpeg and ffprobe.

In the film folder standard (film-project, references/layout.md) the takes are 09-takes/<supplier>/out/<ID>-tNN.mp4
and the joined clip goes beside them under a new name, e.g. 09-takes/flow/out/S029-joined-r01.mp4.

Adapted from the join script of the music video "Please Approve" (there fixed at 1280x720, 24 fps).
"""
import argparse
import json
import shlex
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


def probe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
         "stream=width,height,r_frame_rate,nb_read_frames,color_space,color_transfer,color_primaries,color_range",
         "-of", "json", str(path)], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"{path}: ffprobe cannot read it: {out.stderr.strip()}")
    streams = json.loads(out.stdout).get("streams")
    if not streams:
        raise SystemExit(f"{path}: no video stream")
    return streams[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", help="the joined clip to write (must not exist)")
    ap.add_argument("--a", nargs=3, required=True, metavar=("TAKE", "IN", "OUT"), help="the earlier take and its frames")
    ap.add_argument("--b", nargs=3, required=True, metavar=("TAKE", "IN", "OUT"), help="the continuing take and its frames")
    ap.add_argument("--dissolve", type=int, default=6, metavar="N", help="dissolve length in frames (default 6)")
    ap.add_argument("--size", metavar="WxH", help="require this size (default: take A's)")
    ap.add_argument("--fps", metavar="RATE", help="require this frame rate, e.g. 24 or 30000/1001 (default: take A's)")
    ap.add_argument("--crf", type=int, default=4, help="x264 quality of the joined clip (default 4, nearly lossless)")
    args = ap.parse_args()

    out = Path(args.out)
    if out.exists():
        raise SystemExit(f"{out} exists: choose a new name (takes are never overwritten)")
    (a, a0, a1), (b, b0, b1) = args.a, args.b
    try:
        a0, a1, b0, b1 = int(a0), int(a1), int(b0), int(b1)
    except ValueError:
        raise SystemExit("IN and OUT must be whole frame numbers")
    n = args.dissolve
    ia, ib = probe(a), probe(b)
    if args.size:
        try:
            w, h = (int(v) for v in args.size.lower().split("x"))
        except ValueError:
            raise SystemExit("--size must look like 1280x720")
    else:
        w, h = ia["width"], ia["height"]
    try:
        rate = Fraction(args.fps) if args.fps else Fraction(ia["r_frame_rate"])
    except (ValueError, ZeroDivisionError):
        raise SystemExit("--fps must be a number or a fraction such as 30000/1001")
    for path, info, lo, hi in ((a, ia, a0, a1), (b, ib, b0, b1)):
        got = (info["width"], info["height"], Fraction(info["r_frame_rate"]))
        if got != (w, h, rate):
            raise SystemExit(f"{path}: is {got[0]}x{got[1]} at {got[2]} fps, not {w}x{h} at {rate} fps; "
                             "conform one take to the other's size and rate first")
        if not 0 <= lo < hi <= int(info["nb_read_frames"]):
            raise SystemExit(f"{path}: [{lo}, {hi}) is outside its {info['nb_read_frames']} frames")
    la, lb = a1 - a0, b1 - b0
    if not 0 < n < min(la, lb):
        raise SystemExit("the dissolve must be at least 1 frame and shorter than both pieces")
    tb = f"{rate.denominator}/{rate.numerator}"
    graph = (f"[0:v]trim=start_frame={a0}:end_frame={a1},setpts=PTS-STARTPTS,format=yuv420p,settb={tb}[a];"
             f"[1:v]trim=start_frame={b0}:end_frame={b1},setpts=PTS-STARTPTS,format=yuv420p,settb={tb}[b];"
             f"[a][b]xfade=transition=fade:duration={float(n / rate):.6f}:offset={float((la - n) / rate):.6f},"
             f"format=yuv420p[v]")
    tags = []
    for key, flag in (("color_space", "-colorspace"), ("color_transfer", "-color_trc"),
                      ("color_primaries", "-color_primaries"), ("color_range", "-color_range")):
        if ia.get(key) and ia[key] != "unknown":
            tags += [flag, ia[key]]
    out.parent.mkdir(parents=True, exist_ok=True)
    part = out.with_name(out.stem + ".part" + (out.suffix or ".mp4"))
    run = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", str(a), "-i", str(b), "-filter_complex", graph,
         "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "slow", "-crf", str(args.crf), "-pix_fmt", "yuv420p",
         "-r", f"{rate.numerator}/{rate.denominator}", *tags, "-movflags", "+faststart", str(part)])
    if run.returncode != 0:
        part.unlink(missing_ok=True)
        raise SystemExit("ffmpeg failed; nothing was written")
    frames = int(probe(part)["nb_read_frames"])
    if frames != la + lb - n:
        part.unlink()
        raise SystemExit(f"rendered {frames} frames, expected {la + lb - n}")
    part.replace(out)
    print(f"{out}: {frames} frames = {Path(a).name} [{a0}, {a1}) dissolving over {n} into {Path(b).name} [{b0}, {b1})")
    print(f"the dissolve starts at joined frame {la - n}; take B's own frames begin at joined frame {la}")
    cmd = ["python3", str(Path(__file__).resolve()), str(out), "--a", str(a), str(a0), str(a1),
           "--b", str(b), str(b0), str(b1), "--dissolve", str(n), "--crf", str(args.crf)]
    cmd += (["--size", args.size] if args.size else []) + (["--fps", args.fps] if args.fps else [])
    print("rebuild: " + shlex.join(cmd), file=sys.stderr)


if __name__ == "__main__":
    main()
