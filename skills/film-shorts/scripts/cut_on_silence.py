#!/usr/bin/env python3
"""cut_on_silence: candidate cut points in a speech recording, found in the waveform, not in transcript times.

  python3 cut_on_silence.py 14-shorts/media/REC.mp4                      every silence, with padded cut points
  python3 cut_on_silence.py 14-shorts/media/REC.mp4 --words 14-shorts/ID.words.tsv
                                                                         and the words on each side; a cut inside a word fails
  python3 cut_on_silence.py 14-shorts/media/REC.mp4 --from 60 --to 180   only one stretch of the recording (seconds)
  python3 cut_on_silence.py 14-shorts/media/REC.mp4 --json 14-shorts/ID.silences.json
                                                                         also write the table as data (a new file only)

Paths follow film-project's folder standard (references/layout.md): the director's recordings in 14-shorts/media/
(only read), the word file and the table beside the Short's edit file in 14-shorts/.

What it does
  1. Runs ffmpeg's silencedetect on the recording's first audio stream (the file is only read, never changed).
     --noise is the level under which the room counts as silent (default -35 dB; measure the room tone of the
     recording and set it a few dB above), --min the shortest pause that counts (default 0.25 s).
  2. For each silence [s0, s1] it proposes two cut points, rounded to whole frames at --fps:
       out = s0 + --pad-out (default 0.12 s): where a range that ends before this pause should end, so the last
             consonant and its tail are kept;
       in  = s1 - --pad-in (default 0.08 s): where a range that starts after this pause should start.
     A pause shorter than pad-out + pad-in gets one point, its middle.
  3. With --words, it reads word times and prints the last word before and the first word after each pause. A
     cut point that falls inside a word (start < t < end) is marked INSIDE and the exit code is 1. Word files:
       - a words TSV with a header "start end word" (seconds), as written by a whisper-based transcript tool;
       - film-takes word_times.py output ({"lines": [{"words": [{"w", "onset", "end"}]}]});
       - a JSON list of {"word" or "w" or "text", "start" or "onset", "end"}.
     Transcript times are labels: they say which word is where. The cut itself goes on the silence.

It proposes; it does not cut. The editor picks the ranges with the director's chosen hooks, writes them into the
Short's edit file (templates/real-short.json.tmpl, 14-shorts/<id>.edit.json) and listens to every join. Short audio fades (about 10 ms)
are added at render time by punch_in.py, not here. Standard library; needs ffmpeg on PATH.
"""
import argparse, json, os, re, subprocess, sys


def silences(path, noise, minimum, t0, t1):
    cmd = ["ffmpeg", "-hide_banner", "-nostats", "-v", "info"]
    if t0 is not None:
        cmd += ["-ss", f"{t0}"]
    if t1 is not None:
        cmd += ["-to", f"{t1}"]
    cmd += ["-i", path, "-map", "0:a:0", "-af", f"silencedetect=noise={noise}dB:d={minimum}", "-f", "null", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        sys.exit(f"ffmpeg failed: {r.stderr.strip()[-400:]}")
    base = t0 or 0.0
    out, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: (-?[\d.]+)", line)
        if m:
            start = max(0.0, float(m.group(1))) + base
            continue
        m = re.search(r"silence_end: (-?[\d.]+)", line)
        if m and start is not None:
            out.append((start, float(m.group(1)) + base))
            start = None
    if start is not None:                       # silent to the end of the stretch
        out.append((start, None))
    return out


def load_words(path):
    words = []
    if path.endswith(".tsv"):
        # "start end word" per line, tab- or space-separated; a header line is optional
        with open(path, encoding="utf-8") as f:
            for n, line in enumerate(f, 1):
                parts = line.rstrip("\n").split("\t") if "\t" in line else line.split(None, 2)
                if len(parts) < 3 or not parts[0].strip():
                    continue
                try:
                    s, e = float(parts[0]), float(parts[1])
                except ValueError:
                    if n == 1:
                        continue                # the header
                    sys.exit(f"{path}:{n}: expected 'start end word' in seconds")
                words.append((s, e, parts[2].strip()))
        if not words:
            sys.exit(f"{path}: no words read (expected 'start end word' per line)")
        return sorted(words)
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    items = []
    if isinstance(data, dict) and "lines" in data:
        items = [w for line in data["lines"] for w in line.get("words", [])]
    elif isinstance(data, list):
        items = data
    else:
        sys.exit(f"{path}: not a word list this tool knows")
    for w in items:
        s = w.get("start", w.get("onset"))
        e = w.get("end")
        text = w.get("word", w.get("w", w.get("text", "")))
        if s is None:
            continue
        words.append((float(s), float(e) if e is not None else float(s), str(text).strip()))
    return sorted(words)


def snap(t, fps):
    return round(round(t * fps) / fps, 4)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recording", help="the recording (video or audio), usually in 14-shorts/media/; only read")
    ap.add_argument("--words", help="word times: a .tsv (start end word) or a JSON word list (14-shorts/<id>.words.tsv)")
    ap.add_argument("--noise", type=float, default=-35.0, help="silence threshold in dB (default -35)")
    ap.add_argument("--min", type=float, default=0.25, dest="minimum", help="shortest pause in seconds (default 0.25)")
    ap.add_argument("--pad-out", type=float, default=0.12, help="seconds kept after the last word (default 0.12)")
    ap.add_argument("--pad-in", type=float, default=0.08, help="seconds kept before the next word (default 0.08)")
    ap.add_argument("--fps", type=float, default=30.0, help="frame rate the cut points are rounded to (default 30)")
    ap.add_argument("--from", type=float, dest="t0", help="start of the stretch to scan, seconds")
    ap.add_argument("--to", type=float, dest="t1", help="end of the stretch to scan, seconds")
    ap.add_argument("--json", help="write the table to this new JSON file as well (14-shorts/<id>.silences.json)")
    a = ap.parse_args()

    if not os.path.isfile(a.recording):
        sys.exit(f"{a.recording}: no such file")
    sil = silences(a.recording, a.noise, a.minimum, a.t0, a.t1)
    words = load_words(a.words) if a.words else []

    def inside(t):
        return next((w for w in words if w[0] < t < w[1]), None)

    rows, bad = [], 0
    print(f"{len(sil)} pauses of {a.minimum} s or more under {a.noise} dB"
          f" (pad out {a.pad_out} s, pad in {a.pad_in} s, frames at {a.fps:g} fps)")
    print(f"{'n':>3}  {'silence':>17}  {'len':>5}  {'out':>8}  {'in':>8}  words")
    for i, (s0, s1) in enumerate(sil, 1):
        if s1 is None:
            cut_out, cut_in, length = snap(s0 + a.pad_out, a.fps), None, None
        else:
            length = s1 - s0
            if length >= a.pad_out + a.pad_in:
                cut_out, cut_in = snap(s0 + a.pad_out, a.fps), snap(s1 - a.pad_in, a.fps)
            else:
                cut_out = cut_in = snap((s0 + s1) / 2, a.fps)
        before = [w for w in words if w[0] < s0]                       # the last word that starts before the pause
        after = [w for w in words if s1 is not None and w[1] > s1]     # the first word that ends after it
        note = ""
        if words:
            note = f"'{before[-1][2] if before else '-'}' | '{after[0][2] if after else '-'}'"
        flags = []
        for name, t in (("out", cut_out), ("in", cut_in)):
            w = inside(t) if (t is not None and words) else None
            if w:
                flags.append(f"{name} INSIDE '{w[2]}' {w[0]:.2f}-{w[1]:.2f}")
                bad += 1
        row = {"n": i, "silence": [round(s0, 3), None if s1 is None else round(s1, 3)],
               "seconds": None if length is None else round(length, 3),
               "out": cut_out, "in": cut_in, "before": before[-1][2] if before else None,
               "after": after[0][2] if after else None, "problems": flags}
        rows.append(row)
        sil_txt = f"{s0:8.3f}-{'end' if s1 is None else f'{s1:.3f}':>8}"
        print(f"{i:>3}  {sil_txt}  {'' if length is None else f'{length:5.2f}':>5}  {cut_out:8.3f}  "
              f"{'' if cut_in is None else f'{cut_in:8.3f}':>8}  {note} {' '.join(flags)}".rstrip())
    if a.json:
        if os.path.exists(a.json):
            sys.exit(f"{a.json} exists: choose a new name")
        tmp = a.json + ".part"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump({"recording": os.path.basename(a.recording), "noise": a.noise, "min": a.minimum,
                       "padOut": a.pad_out, "padIn": a.pad_in, "fps": a.fps, "pauses": rows}, f, indent=1)
        os.replace(tmp, a.json)
    if bad:
        print(f"{bad} cut point(s) inside a word: raise --noise or --min, or move the point by hand")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
