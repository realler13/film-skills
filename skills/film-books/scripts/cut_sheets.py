#!/usr/bin/env python3
"""Contact sheets of a cut for its review page: one frame per segment, and the whole film at one frame per second.

    python3 cut_sheets.py 11-cut/out/film-rough-v4b.mp4 11-cut/edit-decisions.json 11-cut/out/v4b
    python3 cut_sheets.py FILM EDIT OUTDIR --only persec --cols 5 --rows 4 --width 384

Writes OUTDIR/contact-NN.jpg (the middle frame of every segment, labelled "#n source  m:ss.ss") and
OUTDIR/persec-NN.jpg (a frame at every second + --at, labelled with its time and the segment under it).
Segments come from film-conform's edit-decisions JSON (n, in, out in master seconds, source). Film 6 ("Six
Inches") put both kinds on every cut review page; a reviewer reads the cut in one scroll before opening the
player. Tiles are for overview: faces, hands and lettering are judged on single frames at full size.

Each sheet is written to a .part file and renamed; existing sheets of the same name are replaced (the folder
belongs to one cut version: give each version its own OUTDIR, 11-cut/out/<version> in the film folder standard). Standard library only; needs ffmpeg on PATH
(fc-match is used to find a monospace font when present).
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def clean(text):
    """Labels go into ffmpeg's drawtext: keep a safe character set."""
    return re.sub(r"[^A-Za-z0-9 ._#+-]", "", text)[:40]


def source_label(src):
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


def font():
    if not shutil.which("fc-match"):
        return ""
    f = subprocess.run(["fc-match", "-f", "%{file}", "monospace:bold"], capture_output=True, text=True).stdout.strip()
    return f"fontfile='{f}':" if f and Path(f).is_file() else ""


def run_sheet(film, times, labels, outdir, prefix, cols, rows, width, fontarg):
    """Grab one frame at each time, label it, tile cols x rows per sheet. Returns the sheet names."""
    with tempfile.TemporaryDirectory() as td:
        for i, (t, lab) in enumerate(zip(times, labels)):
            vf = (f"scale={width}:-2,drawtext={fontarg}text='{lab}':x=3:y=3:fontsize={max(12, width // 30)}:"
                  f"fontcolor=yellow:box=1:boxcolor=black@0.8")
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.4f}", "-i", str(film), "-frames:v", "1",
                                "-vf", vf, "-q:v", "3", f"{td}/{i:05d}.jpg"])
            if r.returncode or not Path(f"{td}/{i:05d}.jpg").exists():
                sys.exit(f"cut_sheets: ffmpeg could not read a frame at {t:.3f} s")
        per = cols * rows
        names = []
        for k in range(0, len(times), per):
            n = min(per, len(times) - k)
            r_used = (n + cols - 1) // cols
            out = outdir / f"{prefix}-{k // per + 1:02d}.jpg"
            tmp = out.with_name(out.stem + ".part.jpg")
            r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-start_number", str(k), "-i", f"{td}/%05d.jpg",
                                "-frames:v", str(n), "-vf", f"tile={cols}x{r_used}:padding=2:color=0x101010",
                                "-q:v", "3", "-update", "1", str(tmp)])
            if r.returncode or not tmp.exists():
                tmp.unlink(missing_ok=True)
                sys.exit(f"cut_sheets: ffmpeg could not tile {out.name}")
            tmp.replace(out)
            names.append(out.name)
        return names


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film", help="the cut (clean or labelled), 11-cut/out/<slug>-rough-vNN.mp4")
    ap.add_argument("edit", help="film-conform's edit-decisions JSON, 11-cut/edit-decisions.json")
    ap.add_argument("outdir", help="folder for this version's sheets, 11-cut/out/<version> (git-ignored media)")
    ap.add_argument("--only", choices=["contact", "persec"], help="make one kind only")
    ap.add_argument("--cols", type=int, default=5)
    ap.add_argument("--rows", type=int, default=4)
    ap.add_argument("--width", type=int, default=384, help="tile width in pixels (default 384)")
    ap.add_argument("--at", type=float, default=0.5, help="offset into each second for the per-second sheet (default 0.5)")
    a = ap.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("cut_sheets: ffmpeg is not on PATH")
    film = Path(a.film)
    if not film.is_file():
        sys.exit(f"cut_sheets: {film} not found")
    edit = json.loads(Path(a.edit).read_text(encoding="utf-8"))
    segs = edit.get("segments") or []
    if not segs:
        sys.exit("cut_sheets: the edit has no segments")
    outdir = Path(a.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    fontarg = font()
    made = []
    if a.only != "persec":
        times = [(s["in"] + s["out"]) / 2 for s in segs]
        labels = [clean(f"#{s['n']} {source_label(s['source'])}  {int(s['in'] // 60)}.{s['in'] % 60:05.2f}") for s in segs]
        made += run_sheet(film, times, labels, outdir, "contact", a.cols, a.rows, a.width, fontarg)
    if a.only != "contact":
        end = edit.get("duration") or max(s["out"] for s in segs)
        times, labels = [], []
        sec = 0
        while sec + a.at < end:
            t = sec + a.at
            s = next((x for x in segs if x["in"] <= t < x["out"]), segs[-1])
            times.append(t)
            labels.append(clean(f"{sec // 60}.{sec % 60:02d}  #{s['n']} {source_label(s['source'])}"))
            sec += 1
        made += run_sheet(film, times, labels, outdir, "persec", a.cols, a.rows, a.width, fontarg)
    print(json.dumps(made))


if __name__ == "__main__":
    main()
