"""Shared helpers for the cut-editor round trips (frame EDL <-> Kdenlive, frame EDL <-> Remotion Studio) and the
lip-sync timeline. Not run on its own.

Imported by edl_to_kdenlive.py, kdenlive_to_edl.py, edl_to_remotion.py, remotion_to_edl.py, lipsync_timeline.py
and lipsync_readback.py (all in this folder). Standard library only (ffprobe for source lengths).

Paths in the data are relative to the project root. The root is the folder given with --root on each script, else
the FILM_ROOT environment variable, else the current folder (run the scripts from the project root).

The frame EDL (references/cut-editors.md): fps, masterFrames, width, height, audio, segments. Each segment: shot,
inFrame, outFrame (film frames, half-open), source (root-relative mp4, or null/"" for black), srcIn (seconds into
the source), speed, role, note, and pass-through fields (raw, segment, thumb, ...). Source time at film frame f of
a segment is srcIn + (f - inFrame) * speed / fps, whatever the source's own frame rate.
"""
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path(os.environ.get("FILM_ROOT") or ".").resolve()


def set_root(path):
    """Set the project root every path is relative to (each script calls it with its --root)."""
    global REPO
    if path:
        REPO = Path(path).resolve()
    if not REPO.is_dir():
        raise SystemExit(f"project root {REPO} is not a folder")
    return REPO


def add_root_arg(ap):
    ap.add_argument("--root", help="the project root every path in the data is relative to (default: $FILM_ROOT, "
                                   "else the current folder)")
SRC_TOL = 5e-6  # seconds: a srcIn this close to the base value is the base value


def rel(p):
    p = Path(p).resolve()
    try:
        return str(p.relative_to(REPO))
    except ValueError:
        return str(p)


def load_edl(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def is_black(seg):
    return not seg.get("source")


def tiling_problems(segments, total):
    """Gaps and overlaps of segments (sorted by inFrame) against 0..total."""
    probs = []
    pos = 0
    for i, s in enumerate(sorted(segments, key=lambda s: (s["inFrame"], s["outFrame"]))):
        if s["outFrame"] <= s["inFrame"]:
            probs.append(("empty", s["inFrame"], s["outFrame"], s["shot"]))
        if s["inFrame"] > pos:
            probs.append(("gap", pos, s["inFrame"], s["shot"]))
        elif s["inFrame"] < pos:
            probs.append(("overlap", s["inFrame"], pos, s["shot"]))
        pos = max(pos, s["outFrame"])
    if pos < total:
        probs.append(("gap", pos, total, "(end)"))
    elif pos > total:
        probs.append(("past-end", total, pos, "(end)"))
    return probs


_DUR_CACHE = {}


def source_seconds(src):
    """Length of a repo-relative media file in seconds (ffprobe), None when unreadable."""
    if src in _DUR_CACHE:
        return _DUR_CACHE[src]
    p = REPO / src
    val = None
    if p.exists():
        try:
            out = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=duration,r_frame_rate:format=duration", "-of", "json", str(p)],
                capture_output=True, text=True, check=True).stdout
            j = json.loads(out)
            st = (j.get("streams") or [{}])[0]
            d = st.get("duration") or j.get("format", {}).get("duration")
            num, _, den = (st.get("r_frame_rate") or "30/1").partition("/")
            val = (float(d), float(num) / float(den or 1)) if d else None
        except (OSError, subprocess.CalledProcessError, ValueError, KeyError):   # OSError: no ffprobe on PATH
            val = None
    _DUR_CACHE[src] = val
    return val


def fit_problems(segments, fps):
    """Segments whose source range srcIn .. srcIn + frames*speed/fps runs past the source's end (one source frame
    of tolerance) or starts before 0."""
    probs = []
    for s in segments:
        if is_black(s):
            continue
        info = source_seconds(s["source"])
        if info is None:
            probs.append((s["shot"], s["inFrame"], "source missing or unreadable: " + s["source"]))
            continue
        length, sfps = info
        end = float(s["srcIn"]) + (s["outFrame"] - s["inFrame"]) * float(s["speed"]) / fps
        if float(s["srcIn"]) < -SRC_TOL:
            probs.append((s["shot"], s["inFrame"], f"srcIn {s['srcIn']} < 0"))
        if end > length + 1.0 / sfps + 1e-6:
            probs.append((s["shot"], s["inFrame"],
                          f"needs source to {end:.3f} s, source is {length:.3f} s ({s['source']})"))
    return probs


SEG_FIELDS_TIMING = ("inFrame", "outFrame", "srcIn", "speed")


def segment_diff(a, b):
    """Field names that differ between two segments (numbers compared as numbers)."""
    keys = set(a) | set(b)
    out = []
    for k in sorted(keys):
        va, vb = a.get(k, "<absent>"), b.get(k, "<absent>")
        if isinstance(va, (int, float)) and isinstance(vb, (int, float)) and not isinstance(va, bool):
            if abs(va - vb) > 1e-9:
                out.append(k)
        elif va != vb:
            out.append(k)
    return out


def keep_or(base_value, new_value, tol):
    """The base value (its exact type and digits) when the new one equals it within tol."""
    if isinstance(base_value, (int, float)) and abs(float(base_value) - float(new_value)) <= tol:
        return base_value
    return new_value


def make_segment(base_seg, in_frame, out_frame, src_in, speed, source=None, shot=None):
    """A segment carrying every field of base_seg, with new timing. srcIn/speed keep the base's exact values
    when unchanged."""
    seg = dict(base_seg)
    seg["inFrame"] = int(in_frame)
    seg["outFrame"] = int(out_frame)
    if not is_black(base_seg):
        seg["srcIn"] = keep_or(base_seg.get("srcIn", 0), src_in, SRC_TOL)
    seg["speed"] = keep_or(base_seg.get("speed", 1), speed, 1e-6)   # the exporters write 6 decimals
    if source is not None:
        seg["source"] = source
    if shot is not None:
        seg["shot"] = shot
    return seg


def black_segment(in_frame, out_frame):
    return {"shot": "BLACK", "inFrame": in_frame, "outFrame": out_frame, "source": None, "srcIn": 0,
            "speed": 1, "role": "black", "note": "gap filled with black by the import (--fill-black)"}


def fill_gaps(segments, total):
    out, pos = [], 0
    for s in sorted(segments, key=lambda s: s["inFrame"]):
        if s["inFrame"] > pos:
            out.append(black_segment(pos, s["inFrame"]))
        out.append(s)
        pos = max(pos, s["outFrame"])
    if pos < total:
        out.append(black_segment(pos, total))
    return out


def next_edit_name(base_path):
    """11-cut/rough-v18.json -> 11-cut/rough-v18-edit-NN.json, the first NN not taken."""
    base = Path(base_path)
    stem = re.sub(r"-edit-\d+$", "", base.stem)
    for n in range(1, 1000):
        cand = base.with_name(f"{stem}-edit-{n:02d}.json")
        if not cand.exists():
            return cand
    raise SystemExit("no free -edit-NN name")


def write_new(path, text):
    """Write beside, then link into place; refuses to replace an existing file."""
    path = Path(path)
    if path.exists():
        raise SystemExit(f"refusing to overwrite {rel(path)}")
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    try:
        os.link(tmp, path)
    finally:
        tmp.unlink()


def replace_file(path, text):
    """Write beside, then rename into place (for generated, non-media files)."""
    path = Path(path)
    tmp = path.with_name(f".{path.name}.tmp-{os.getpid()}")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


def finish_import(base, base_path, segments, out_path, editor, fill_black, allow_invalid, extra_report):
    """Validate, report, and write the imported EDL. Returns the process exit code."""
    total = int(base["masterFrames"])
    fps = float(base["fps"])
    probs = tiling_problems(segments, total)
    gaps = [p for p in probs if p[0] == "gap"]
    if gaps and fill_black:
        segments = fill_gaps(segments, total)
        print(f"filled {len(gaps)} gap(s) with black")
        probs = tiling_problems(segments, total)
    segments = sorted(segments, key=lambda s: s["inFrame"])
    fits = fit_problems(segments, fps)

    # what changed against the base
    base_segs = base["segments"]
    changed = []
    if len(segments) == len(base_segs):
        for i, (a, b) in enumerate(zip(base_segs, segments)):
            d = segment_diff(a, b)
            if d:
                changed.append((i, a, b, d))
    print(f"segments: {len(segments)} (base {len(base_segs)}); changed: {len(changed)}")
    for i, a, b, d in changed:
        print(f"  #{i + 1:03d} {a['shot']}: " + ", ".join(f"{k} {a.get(k)} -> {b.get(k)}" for k in d))
    for line in extra_report:
        print(line)
    for p in probs:
        print(f"TILING {p[0]}: frames {p[1]}-{p[2]} at {p[3]}")
    base_fits = {(s, f) for s, f, _ in fit_problems(base_segs, fps)}
    for shot, f, msg in fits:
        tag = "(also in base)" if (shot, f) in base_fits else ""
        print(f"FIT {shot} @ {f}: {msg} {tag}")
    end = max((s["outFrame"] for s in segments), default=0)
    if end != total:
        print(f"LENGTH: ends at {end}, master is {total} frames")
    if probs and not allow_invalid:
        print("not written: the segments do not tile 0..%d (use --fill-black for gaps, --allow-invalid to write "
              "anyway)" % total)
        return 1
    out = {k: v for k, v in base.items() if k != "segments"}
    out["editOf"] = rel(base_path)
    out["editedWith"] = editor
    out["segments"] = segments
    if out_path is None:
        out_path = next_edit_name(base_path)
    write_new(out_path, json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("wrote", rel(out_path))
    return 0
