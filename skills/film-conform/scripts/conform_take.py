#!/usr/bin/env python3
"""Conform a take (or the takes of whole shots) to a plate of exact length, size and frame rate.

One segment, every value an argument:

  conform_take.py TAKE OUT.mp4 --in 25 --out 64 --frames 37 --size 1280x720 --fps 24 [--crop X,Y,W,H]

Whole shots from a selects file (see templates/selects.json.tmpl), segments joined in order:

  conform_take.py --selects selects.json --takes TAKES_DIR --plates PLATES_DIR [--shot 04 --shot 12]
                  [--shots shots.json] [--name 'shot-{id}.mp4']

In the film folder standard (film-project, references/layout.md): --selects 11-cut/selects.json,
--takes 09-takes/<supplier>/out, --plates 11-cut/out/plates, --shots 06-production/shots.json.

Clock: --in and --out are SOURCE frames of the take, zero-based, --out exclusive. --frames is the length on the
film's timeline, in film frames. Speed is derived, never typed: (source seconds used) / (film seconds filled).

The chain per segment: trim by frame number -> optional crop (same shape as the plate) -> scale with a colour
matrix conversion to BT.709 limited range -> retime if the lengths differ -> cut to exactly --frames -> yuv420p.
Retiming: at 1x with equal frame rates nothing is resampled. A take of another frame rate at 1x is resampled
(24 fps into 30 fps repeats every fifth frame). Slower than 1x repeats frames; slower than --interp-below
(default 0.84) with at least 4 source frames is motion-interpolated instead and may smear. Faster drops frames.
The tool prints which of these happened, because each one is visible in the picture.

It refuses a result of the wrong length and publishes nothing. The plate is written beside its final name and
renamed into place, so other hard-linked names of an old plate keep the old bytes. An existing OUT is refused
unless --replace is given. Standard library, ffmpeg and ffprobe only.

Adapted from the conform script of the music video "Please Approve" (there fixed at 1280x720, 24 fps and its
own project paths); the interpolation threshold is that film's house rule.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction
from pathlib import Path


def die(message):
    raise SystemExit(f"conform_take: {message}")


def rate(text):
    try:
        value = Fraction(str(text))
    except (ValueError, ZeroDivisionError):
        raise argparse.ArgumentTypeError(f"not a frame rate: {text!r} (use 24, 30 or 30000/1001)")
    if value <= 0:
        raise argparse.ArgumentTypeError("the frame rate must be positive")
    return value


def size(text):
    try:
        w, h = (int(n) for n in text.lower().split("x"))
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a size: {text!r} (use 1280x720)")
    if w <= 0 or h <= 0 or w % 2 or h % 2:
        raise argparse.ArgumentTypeError("width and height must be positive and even")
    return w, h


def crop(text):
    try:
        x, y, w, h = (int(n) for n in str(text).split(","))
    except ValueError:
        raise argparse.ArgumentTypeError(f"not a crop: {text!r} (use X,Y,W,H in source pixels)")
    return [x, y, w, h]


def probe(path):
    """Size, frame rate and decoded frame count of the first video stream."""
    run = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
         "stream=width,height,r_frame_rate,nb_read_frames", "-of", "json", str(path)],
        capture_output=True, text=True)
    if run.returncode != 0:
        die(f"ffprobe cannot read {path}: {run.stderr.strip()}")
    streams = json.loads(run.stdout).get("streams")
    if not streams:
        die(f"{path} has no video stream")
    s = streams[0]
    return {"width": int(s["width"]), "height": int(s["height"]),
            "fps": Fraction(s["r_frame_rate"]), "frames": int(s["nb_read_frames"])}


def frac(value):
    return f"{value.numerator}/{value.denominator}"


def segment_chain(part, source, width, height, fps, opts, label):
    """The filter chain for one segment and a one-line description of what it does to motion."""
    first, last, frames = part["inFrame"], part["outFrame"], part["frames"]
    if frames <= 0 or not 0 <= first < last <= source["frames"]:
        die(f"{label}: in {first}, out {last}, frames {frames} do not fit a take of {source['frames']} frames")
    chain = [f"trim=start_frame={first}:end_frame={last}", "setpts=PTS-STARTPTS"]
    if part.get("crop"):
        x, y, w, h = part["crop"]
        if min(x, y) < 0 or min(w, h) <= 0 or x + w > source["width"] or y + h > source["height"]:
            die(f"{label}: crop {part['crop']} is outside the {source['width']}x{source['height']} take")
        if w * height != h * width:
            die(f"{label}: crop {w}x{h} is not the shape of the {width}x{height} plate")
        chain.append(f"crop={w}:{h}:{x}:{y}")
    elif source["width"] * height != source["height"] * width:
        die(f"{label}: the take is {source['width']}x{source['height']}, another shape than the "
            f"{width}x{height} plate: give a crop of the plate's shape (a take is cropped, never stretched)")
    scale = f"scale={width}:{height}:flags=lanczos"
    if opts.in_matrix:
        scale += f":in_color_matrix={opts.in_matrix}"
    chain += [scale + ":out_color_matrix=bt709:out_range=limited", "setsar=1"]

    used = Fraction(last - first) / source["fps"]       # source seconds used
    filled = Fraction(frames) / fps                      # film seconds filled
    speed = used / filled
    same_rate = source["fps"] == fps
    if speed == 1 and same_rate:
        how = "1x, frame for frame"
    else:
        # Extra end frames let the frame-rate filter emit the whole exclusive range.
        chain.append("tpad=stop_mode=clone:stop_duration=0.25")
        interpolate = (not opts.no_interp and speed < opts.interp_below and last - first >= 4)
        if interpolate:
            chain.append(f"minterpolate=fps={frac(fps * 2)}:mi_mode=mci:me=epzs:mb_size=16")
        if speed != 1:
            stretch = filled / used
            chain += [f"settb=1/{fps.numerator * 1000}",
                      f"setpts=PTS*{stretch.numerator}/{stretch.denominator}"]
        chain.append(f"fps={frac(fps)}:round=near")
        shown = Fraction(last - first)
        if interpolate:
            how = f"{float(speed):.3f}x, motion-interpolated (invented in-between frames: look for smear)"
        elif speed == 1:
            how = (f"1x, {frac(source['fps'])} fps into {frac(fps)} fps: "
                   + (f"{frames - int(shown)} of {frames} frames repeat one before" if frames > shown
                      else f"{int(shown) - frames} source frames dropped"))
        elif speed < 1:
            how = f"{float(speed):.3f}x, slowed: {frames - (last - first)} of {frames} frames repeat the one before"
            if not same_rate:
                how = f"{float(speed):.3f}x, slowed and resampled from {frac(source['fps'])} fps (frames repeat)"
        else:
            how = f"{float(speed):.3f}x, sped up by dropping frames"
            if speed > Fraction(3, 2):
                how += " (above 1.5x: obvious on a speaking or singing face)"
            elif speed > Fraction(5, 4):
                how += " (above 1.25x: fast-forward starts to show)"
    chain += [f"trim=end_frame={frames}", f"settb={fps.denominator}/{fps.numerator}", "setpts=N", "format=yuv420p"]
    return ",".join(chain), how


def conform(parts, takes, out_path, width, height, fps, opts, label):
    """Render the segments in order into out_path (a temporary name). Returns the motion notes."""
    inputs, filters, notes = [], [], []
    for i, part in enumerate(parts):
        chain, how = segment_chain(part, takes[part["file"]], width, height, fps, opts,
                                   f"{label} segment {i + 1}")
        inputs += ["-threads", "1", "-i", str(part["path"])]
        filters.append(f"[{i}:v]{chain}[cut{i}]")
        notes.append(f"{label} seg {i + 1}: {Path(part['file']).name} [{part['inFrame']},{part['outFrame']}) "
                     f"-> {part['frames']} frames, {how}")
    pads = "".join(f"[cut{i}]" for i in range(len(parts)))
    filters.append(f"{pads}concat=n={len(parts)}:v=1:a=0[picture]")
    length = sum(p["frames"] for p in parts)
    run = subprocess.run([
        "ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-filter_complex_threads", "1",
        *inputs, "-filter_complex", ";".join(filters), "-map", "[picture]", "-an", "-sn",
        "-c:v", "libx264", "-preset", opts.preset, "-crf", str(opts.crf), "-threads", "2",
        "-r", frac(fps), "-pix_fmt", "yuv420p", "-video_track_timescale", str(fps.numerator * 1000),
        "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709", "-color_range", "tv",
        "-movflags", "+faststart", str(out_path)], capture_output=True, text=True)
    if run.returncode != 0:
        die(f"{label}: ffmpeg failed: {run.stderr.strip()[-800:]}")
    made = probe(out_path)
    if made["frames"] != length:
        die(f"{label}: rendered {made['frames']} frames, the edit needs {length}: nothing published")
    return notes


def load_shot_lengths(path):
    """{id: length in frames} from a shots file: a list of rows or {'shots': [...]}. Only starts are trusted."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    rows = data["shots"] if isinstance(data, dict) else data
    total = data.get("totalFrames") if isinstance(data, dict) else None
    lengths = {}
    for n, row in enumerate(rows):
        ident = str(row.get("id", f"{n + 1:02d}"))
        if n + 1 < len(rows):
            end = rows[n + 1]["startFrame"]
        else:
            end = row.get("endFrame", total)
            if end is None:
                die(f"{path}: the last shot needs an end: give 'totalFrames' at the top or 'endFrame' on the row")
        lengths[ident] = end - row["startFrame"]
    return lengths


def publish(temporary, final, replace):
    if final.exists() and not replace:
        die(f"{final} exists: pass --replace to rename the new plate over it, or choose another name")
    os.replace(temporary, final)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("take", nargs="?", help="the source take (single-segment mode)")
    ap.add_argument("out_file", nargs="?", metavar="OUT", help="the plate to write (single-segment mode)")
    ap.add_argument("--in", dest="in_frame", type=int, help="first source frame used (zero-based)")
    ap.add_argument("--out", dest="out_frame", type=int, help="source frame after the last one used (exclusive)")
    ap.add_argument("--frames", type=int, help="length on the film's timeline, in film frames")
    ap.add_argument("--crop", type=crop, help="X,Y,W,H in source pixels; must have the plate's shape")
    ap.add_argument("--size", type=size, help="plate size, e.g. 1280x720 (default: the selects file's, else the take's)")
    ap.add_argument("--fps", type=rate, help="the film's frame rate (default: the selects file's, else the take's)")
    ap.add_argument("--selects", help="a selects file: conform whole shots from it")
    ap.add_argument("--takes", help="folder the selects file's take names are in (default: its 'sources', else its folder)")
    ap.add_argument("--plates", help="folder to publish plates into (selects mode)")
    ap.add_argument("--shot", action="append", help="limit to this shot id (repeatable; selects mode)")
    ap.add_argument("--shots", help="a shots file: refuse a shot whose segments do not add up to its length")
    ap.add_argument("--name", default="shot-{id}.mp4", help="plate file name pattern (default: %(default)s)")
    ap.add_argument("--interp-below", type=float, default=0.84,
                    help="motion-interpolate when slower than this speed (default: %(default)s)")
    ap.add_argument("--no-interp", action="store_true", help="never interpolate: slow shots repeat frames")
    ap.add_argument("--in-matrix", help="the take's colour matrix if it is untagged or mis-tagged, e.g. bt601")
    ap.add_argument("--crf", type=int, default=13, help="x264 quality (default: %(default)s)")
    ap.add_argument("--preset", default="fast", help="x264 preset (default: %(default)s)")
    ap.add_argument("--replace", action="store_true", help="rename the new plate over an existing one")
    ap.add_argument("--jobs", type=int, default=3, help="shots conformed at once (default: %(default)s)")
    ap.add_argument("--dry-run", action="store_true", help="validate, print what each segment would do, write nothing")
    opts = ap.parse_args()

    if opts.selects:
        if opts.take or opts.out_file:
            die("give either TAKE OUT or --selects, not both")
        if not opts.plates:
            die("--selects needs --plates")
        selects_path = Path(opts.selects)
        data = json.loads(selects_path.read_text(encoding="utf-8"))
        fps = opts.fps or (rate(data["fps"]) if "fps" in data else None)
        wh = opts.size or ((data["width"], data["height"]) if "width" in data and "height" in data else None)
        if fps is None or wh is None:
            die("the frame rate and size must be in the selects file (fps, width, height) or given with --fps and --size")
        takes_dir = Path(opts.takes) if opts.takes else (
            selects_path.parent / data["sources"] if "sources" in data else selects_path.parent)
        shots = data["shots"]
        wanted = list(shots)
        if opts.shot:
            unknown = [s for s in opts.shot if s not in shots]
            if unknown:
                die(f"shot ids not in the selects file: {', '.join(unknown)}")
            wanted = opts.shot
        lengths = load_shot_lengths(opts.shots) if opts.shots else None
        jobs = []
        for ident in wanted:
            parts = [dict(p) for p in shots[ident].get("segments", [])]
            if not parts:
                die(f"shot {ident} has no segments")
            for p in parts:
                p["path"] = takes_dir / p["file"]
                if not p["path"].is_file():
                    die(f"shot {ident}: take not found: {p['path']}")
            if lengths is not None:
                if ident not in lengths:
                    die(f"shot {ident} is not in {opts.shots}")
                if sum(p["frames"] for p in parts) != lengths[ident]:
                    die(f"shot {ident}: segments add up to {sum(p['frames'] for p in parts)} frames, "
                        f"the shots file gives {lengths[ident]}")
            jobs.append((ident, parts, Path(opts.plates) / opts.name.format(id=ident)))
    else:
        if not (opts.take and opts.out_file):
            ap.error("give TAKE and OUT, or --selects (see --help)")
        if None in (opts.in_frame, opts.out_frame, opts.frames):
            ap.error("single-segment mode needs --in, --out and --frames")
        part = {"file": opts.take, "path": Path(opts.take), "inFrame": opts.in_frame,
                "outFrame": opts.out_frame, "frames": opts.frames}
        if opts.crop:
            part["crop"] = opts.crop
        if not part["path"].is_file():
            die(f"take not found: {opts.take}")
        fps, wh = opts.fps, opts.size
        jobs = [(Path(opts.out_file).stem, [part], Path(opts.out_file))]

    takes = {}
    for _, parts, _ in jobs:
        for p in parts:
            if p["file"] not in takes:
                takes[p["file"]] = probe(p["path"])
    if not opts.selects:
        only = takes[jobs[0][1][0]["file"]]
        fps = fps or only["fps"]
        wh = wh or (only["width"], only["height"])
    width, height = wh

    for ident, parts, final in jobs:
        if final.exists() and not opts.replace and not opts.dry_run:
            die(f"{final} exists: pass --replace to rename the new plate over it, or choose another name")

    if opts.dry_run:
        for ident, parts, final in jobs:
            for i, p in enumerate(parts):
                _, how = segment_chain(p, takes[p["file"]], width, height, fps, opts, f"{ident} segment {i + 1}")
                print(f"{ident} seg {i + 1}: {Path(p['file']).name} [{p['inFrame']},{p['outFrame']}) "
                      f"-> {p['frames']} frames, {how}")
        print(f"dry run: {len(jobs)} plate(s) would be written at {width}x{height}, {frac(fps)} fps")
        return

    def one(job):
        ident, parts, final = job
        final.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=final.parent, prefix=".conform-") as tmp:
            temporary = Path(tmp) / final.name
            notes = conform(parts, takes, temporary, width, height, fps, opts, ident)
            publish(temporary, final, opts.replace)
        return notes, final

    with ThreadPoolExecutor(max_workers=max(1, opts.jobs)) as pool:
        for notes, final in pool.map(one, jobs):
            for line in notes:
                print(line)
            print(f"wrote {final}")
    print(f"conformed {len(jobs)} plate(s) at {width}x{height}, {frac(fps)} fps")


if __name__ == "__main__":
    try:
        main()
    except KeyError as missing:
        sys.exit(f"conform_take: a required field is missing: {missing}")
