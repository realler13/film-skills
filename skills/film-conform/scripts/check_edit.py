#!/usr/bin/env python3
"""Check a rough cut's edit-decisions JSON, report source reuse, and append the build to iterations.json.

    check_edit.py EDIT.json                          the tiling, the sources, the reasons; exit 1 on any error
    check_edit.py EDIT.json --root PROJECT           also: every file exists, the master's SHA-256 matches
    check_edit.py EDIT.json --grid beats.json        also: every cut lands on a cue, a beat or a half-beat
    check_edit.py EDIT.json --picks PICKS.csv        also: every take segment lies inside a listed window
    check_edit.py EDIT.json --iterations FILE        after the checks pass, append this build to FILE

In the film folder standard (film-project, references/layout.md): EDIT.json is 11-cut/edit-decisions.json,
--grid 03-review/analysis/beats.json, --picks 09-takes/PICKS.csv, --iterations 12-notes/iterations.json.

The edit shape is templates/edit-decisions.json.tmpl (references/rough-cut.md). Times are master seconds; a time
becomes a frame as floor(seconds * fps + 0.5); out points are exclusive. Source kinds: take, freeze, archive, slate,
black, code. A take or archive may carry "rect": [x, y, w, h] (a reframe: that window of the source's own pixels,
cropped and scaled to the frame; it must have the frame's shape within 1%).

--grid reads {"beats": [...], "cues": [...]} in master seconds (half-beats are derived). A cut must sit within
--snap seconds (default 0.021, under one frame at 24 fps) of a grid time; the segment's "cutIn" may name the kind
("cue", "beat", "half-beat") and is then checked. "cutIn": "free" with a reason that says why passes.

--picks reads film-takes' PICKS.csv (clip, take, in, out in take seconds): a take segment's seconds must lie inside
a listed window of that take unless its source says "outsideWindow": "why".

Reuse is reported, never refused: a file used more than 3 times or one moment (overlapping source seconds) used
more than twice is listed as a warning (the rule film 6's review page showed in red). Speeds outside --speeds
(default 0.8 to 1.25) are errors, and a speed other than 1 must be mentioned in the reason.

Standard library only. --reuse-json writes a report. --iterations appends a build to the history using
a temporary file and rename.
"""

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import re
import sys
from pathlib import Path

KINDS = {"take", "freeze", "archive", "slate", "black", "code"}


def frame(seconds, fps):
    return int(math.floor(seconds * fps + 0.5))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def source_id(src):
    kind = src.get("kind")
    if src.get("label"):
        return src["label"]
    if kind in ("take", "freeze"):
        return f"{src.get('clip', Path(src.get('file', '?')).stem)} t{src.get('take', '?')}"
    if kind == "archive":
        return src.get("archive", "?")
    if kind == "code":
        return f"{src.get('piece', '?')} {src.get('version', '')}".strip()
    if kind == "slate":
        return f"SLATE {src.get('open', '?')}"
    return "BLACK"


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def used_window(src, n, fps):
    """Source seconds a segment of n frames uses, or None for kinds without a source window (or a bad number,
    which the checks report)."""
    kind = src.get("kind")
    if kind == "freeze":
        return (src["at"], src["at"]) if is_num(src.get("at")) else None
    if kind in ("take", "archive", "code") and is_num(src.get("in")):
        speed = src.get("speed", 1.0)
        return (src["in"], src["in"] + n * speed / fps) if is_num(speed) else None
    return None


def load_grid(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    beats = sorted(data.get("beats", []))
    cues = sorted(data.get("cues", []))
    halves = [(a + b) / 2 for a, b in zip(beats, beats[1:])]
    return {"cue": cues, "beat": beats, "half-beat": halves}


def on_grid(t, grid, tol):
    """The kinds whose times lie within tol of t, nearest first, in the order cue, beat, half-beat."""
    hits = []
    for kind in ("cue", "beat", "half-beat"):
        best = min((abs(g - t) for g in grid[kind]), default=None)
        if best is not None and best <= tol:
            hits.append(kind)
    return hits


def load_picks(path):
    windows = {}
    with open(path, encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            key = (row["clip"], str(row["take"]))
            windows.setdefault(key, []).append((float(row["in"]), float(row["out"])))
    return windows


def check(edit, args):
    errors, warnings = [], []
    fps = edit["fps"]
    total = edit["frames"]
    width, height = edit["size"]
    if frame(edit["duration"], fps) != total:
        errors.append(f"duration {edit['duration']} s is {frame(edit['duration'], fps)} frames, the file says {total}")
    for key in ("film", "version", "export", "master"):
        if not edit.get(key):
            errors.append(f"no {key}")
    root = Path(args.root) if args.root else None
    if root and edit.get("master"):   # "no master" is reported above
        master = root / edit["master"]
        if not master.is_file():
            errors.append(f"missing master {edit['master']}")
        elif edit.get("masterSha256") and sha256(master) != edit["masterSha256"]:
            errors.append("the master's SHA-256 differs from masterSha256: the edit was made against another file")
    grid = load_grid(args.grid) if args.grid else None
    picks = load_picks(args.picks) if args.picks else None
    archive = edit.get("archive", {})
    gaps = edit.get("open", {})
    end_s, end_f = 0.0, 0
    uses = {}
    segments = edit["segments"]
    for i, seg in enumerate(segments):
        name = f"segment {seg.get('n')} ({seg.get('in')}-{seg.get('out')})"
        if seg.get("n") != i + 1:
            errors.append(f"{name}: is number {i + 1} in the list")
        if abs(seg["in"] - end_s) > 1e-6:
            errors.append(f"{name}: starts at {seg['in']}, the one before ends at {end_s}")
        f0, f1 = frame(seg["in"], fps), frame(seg["out"], fps)
        n = f1 - f0
        if f0 != end_f or n <= 0:
            errors.append(f"{name}: bad frame range {f0}-{f1}")
        end_s, end_f = seg["out"], f1
        for key in ("reason", "section"):
            if not seg.get(key):
                errors.append(f"{name}: no {key}")
        src = seg.get("source", {})
        kind = src.get("kind")
        if kind not in KINDS:
            errors.append(f"{name}: kind {kind!r} is not one of {sorted(KINDS)}")
            continue
        if grid and i > 0:
            hits = on_grid(seg["in"], grid, args.snap)
            want = seg.get("cutIn")
            if want == "free":
                if "free" not in seg.get("reason", "").lower() and "off the grid" not in seg.get("reason", "").lower():
                    warnings.append(f"{name}: a free cut whose reason does not say why")
            elif not hits:
                errors.append(f"{name}: the cut at {seg['in']} s is on no cue, beat or half-beat (within {args.snap} s)")
            elif want and want not in hits and want != "start":
                errors.append(f"{name}: cutIn says {want}, the grid has {', '.join(hits)} there")
        if kind in ("take", "freeze", "code") and not src.get("file"):
            errors.append(f"{name}: a {kind} source without a file")
        if kind in ("take", "archive", "code") and not is_num(src.get("in")):
            errors.append(f"{name}: a {kind} source without in (the source second it starts at)")
        if kind == "freeze" and not is_num(src.get("at")):
            errors.append(f"{name}: a freeze without at (the source second it holds)")
        if "speed" in src and not (is_num(src["speed"]) and src["speed"] > 0):
            errors.append(f"{name}: speed must be a number above 0")
        if kind == "archive" and src.get("archive") not in archive:
            errors.append(f"{name}: archive id {src.get('archive')!r} is not in the archive table")
        if kind == "archive" and src.get("archive") in archive and not archive[src["archive"]].get("credit"):
            warnings.append(f"{name}: archive {src['archive']} has no credit")
        if kind == "slate" and src.get("open") not in gaps:
            errors.append(f"{name}: open id {src.get('open')!r} is not in the open table")
        speed = src.get("speed", 1.0)
        if is_num(speed) and kind in ("take", "code", "archive") and not args.speeds[0] <= speed <= args.speeds[1]:
            errors.append(f"{name}: speed {speed} is outside {args.speeds[0]}-{args.speeds[1]}")
        if speed != 1.0 and "speed" not in seg.get("reason", "").lower() and not re.search(r"\d(\.\d+)?x\b", seg.get("reason", "")):
            errors.append(f"{name}: a speed change the reason does not mention")
        window = used_window(src, n, fps)
        if kind == "take" and window and "out" in src and abs(window[1] - src["out"]) > 0.06:
            errors.append(f"{name}: source out {src['out']} should be {window[1]:.3f} at speed {speed}")
        rect = src.get("rect")
        if rect:
            x, y, w, h = rect
            if min(rect) < 0 or w <= 0 or h <= 0:
                errors.append(f"{name}: rect {rect} is not a window")
            elif abs((w / h) / (width / height) - 1) > 0.01:
                errors.append(f"{name}: rect {w}x{h} does not have the frame's shape {width}x{height}")
        if root:
            path = None
            if kind in ("take", "freeze", "code"):
                if src.get("file"):   # a missing file is reported above
                    path = root / src["file"]
            elif kind == "archive" and src.get("archive") in archive and archive[src["archive"]].get("file"):
                path = root / archive[src["archive"]]["file"]
            if path is not None and not path.is_file():
                errors.append(f"{name}: missing {path.relative_to(root)}")
        if picks is not None and kind == "take" and window and not src.get("outsideWindow"):
            listed = picks.get((src.get("clip"), str(src.get("take"))))
            if not listed:
                errors.append(f"{name}: {src.get('clip')} take {src.get('take')} is not in PICKS.csv")
            elif not any(a - 1e-6 <= window[0] and window[1] <= b + 1e-6 for a, b in listed):
                errors.append(f"{name}: seconds {window[0]:.2f}-{window[1]:.2f} lie outside the listed windows {listed}")
        key = src.get("file") or (archive.get(src.get("archive"), {}).get("file") if kind == "archive" else None)
        if key and window:
            uses.setdefault(key, []).append((seg["n"], window))
    if end_f != total:
        errors.append(f"the segments end at frame {end_f}, the film has {total}")
    reuse = []
    for key, items in sorted(uses.items()):
        most = 1
        for _, (a, b) in items:
            same = sum(1 for _, (c, d) in items if c < max(b, a + 1e-3) and a < max(d, c + 1e-3))
            most = max(most, same)
        reuse.append({"file": key, "uses": len(items), "maxSameMoment": most, "segments": [s for s, _ in items]})
        if len(items) > 3 or most > 2:
            warnings.append(f"reuse: {key} used {len(items)} times, one moment up to {most} times "
                            f"(segments {', '.join(str(s) for s, _ in items)})")
    return errors, warnings, reuse


def append_iterations(edit, path, edit_path, root):
    fps = edit["fps"]
    rows = []
    for seg in edit["segments"]:
        src = seg["source"]
        row = {"n": seg["n"], "in": seg["in"], "out": seg["out"], "kind": src["kind"], "source": source_id(src)}
        file = src.get("file")
        if src["kind"] == "archive":
            file = edit.get("archive", {}).get(src.get("archive"), {}).get("file")
        if file:
            row["file"] = file
            if root and (root / file).is_file():
                row["fileSha256"] = sha256(root / file)
        for key in ("stillSha256", "codeVersion"):
            if src.get(key):
                row[key] = src[key]
        if src["kind"] == "code" and src.get("version") and "codeVersion" not in row:
            row["codeVersion"] = src["version"]
        rows.append(row)
    block = {"version": edit["version"], "export": edit["export"], "edit": str(edit_path),
             "editSha256": sha256(edit_path), "date": datetime.date.today().isoformat(),
             "fps": fps, "segments": rows}
    target = Path(path)
    data = json.loads(target.read_text(encoding="utf-8")) if target.is_file() else {"builds": []}
    if any(b.get("version") == edit["version"] and b.get("editSha256") == block["editSha256"] for b in data["builds"]):
        print(f"{target}: this version with this edit is already recorded; nothing appended")
        return
    data["builds"].append(block)
    tmp = target.with_name(f".{target.name}.part")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(tmp, target)
    print(f"{target}: appended {edit['version']} ({len(rows)} segments)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("edit", help="the edit-decisions JSON")
    parser.add_argument("--root", help="project folder the edit's paths are relative to (enables file checks)")
    parser.add_argument("--grid", help="beats file: {\"beats\": [...], \"cues\": [...]} in master seconds")
    parser.add_argument("--snap", type=float, default=0.021, help="how far a cut may sit from a grid time (s)")
    parser.add_argument("--picks", help="film-takes' PICKS.csv: clip, take, in, out (take seconds)")
    parser.add_argument("--speeds", type=float, nargs=2, default=(0.8, 1.25), metavar=("LOW", "HIGH"))
    parser.add_argument("--reuse-json", help="write the reuse table to this file (for the cut review page)")
    parser.add_argument("--iterations", help="append this build to this iterations.json after the checks pass")
    args = parser.parse_args()
    edit_path = Path(args.edit)
    edit = json.loads(edit_path.read_text(encoding="utf-8"))
    errors, warnings, reuse = check(edit, args)
    for w in warnings:
        print(f"warning: {w}")
    for e in errors:
        print(f"error: {e}")
    kinds = {}
    for seg in edit["segments"]:
        kinds[seg["source"].get("kind")] = kinds.get(seg["source"].get("kind"), 0) + 1
    if errors:
        sys.exit(f"{len(errors)} errors: nothing written")
    print(f"valid: {edit['export']}: {len(edit['segments'])} segments tile {edit['duration']} s "
          f"({edit['frames']} frames at {edit['fps']} fps, {edit['size'][0]}x{edit['size'][1]}): "
          + ", ".join(f"{v} {k}" for k, v in sorted(kinds.items())))
    if args.reuse_json:
        out = Path(args.reuse_json)
        tmp = out.with_name(f".{out.name}.part")
        tmp.write_text(json.dumps({"export": edit["export"], "reuse": reuse}, indent=1) + "\n", encoding="utf-8")
        os.replace(tmp, out)
    if args.iterations:
        append_iterations(edit, args.iterations, edit_path, Path(args.root) if args.root else None)


if __name__ == "__main__":
    main()
