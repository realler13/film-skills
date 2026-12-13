#!/usr/bin/env python3
"""diff_exports: say what changed between two exports of one film.

  python3 diff_exports.py OLD.mp4 NEW.mp4 [--tolerance 2.0] [--expect A:B ...] [--json OUT.json]

Verifies a fix "by what changed": it decodes both films in step at 64x36 grey, lists the film-frame ranges whose
mean absolute difference is above --tolerance (levels, 0 to 255), and compares hashes of decoded 16-bit
PCM. Inspect the audio result separately. A reduced grey comparison can miss fine or colour-only changes.

  --expect A:B   film frames [A, B) that are meant to differ; repeatable. With it, the exit code is 1 when any
                 differing frame falls outside the expected ranges, or when the frame counts differ.

Exit 0: same frame count and (with --expect) every difference inside the expected ranges. Exit 1 otherwise.
Exit 2 on a usage or decode error. Needs ffmpeg on PATH; standard library only; one frame of each film in memory.
"""
import argparse, hashlib, json, os, subprocess, sys

W, H = 64, 36


def video(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-map", "0:v:0", "-vf",
                             f"scale={W}:{H}:flags=area,format=gray", "-fps_mode", "passthrough", "-f", "rawvideo", "-"],
                            stdout=subprocess.PIPE)


def audio_hash(path):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", path, "-map", "0:a:0?", "-f", "s16le", "-"],
                         stdout=subprocess.PIPE)
    h, n = hashlib.sha256(), 0
    for chunk in iter(lambda: p.stdout.read(1 << 20), b""):
        h.update(chunk)
        n += len(chunk)
    p.wait()
    return (h.hexdigest() if n else None), n


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--tolerance", type=float, default=2.0)
    ap.add_argument("--expect", action="append", default=[], metavar="A:B")
    ap.add_argument("--json")
    a = ap.parse_args()
    try:
        expect = [tuple(int(v) for v in s.split(":")) for s in a.expect]
        assert all(len(r) == 2 and r[0] < r[1] for r in expect)
    except Exception:
        print("diff_exports: --expect takes A:B with A < B", file=sys.stderr)
        return 2
    try:
        pa, pb = video(a.old), video(a.new)
    except FileNotFoundError:
        print("diff_exports: ffmpeg not found", file=sys.stderr)
        return 2
    size, n, ranges, start, na, nb = W * H, 0, [], None, 0, 0
    while True:
        fa, fb = pa.stdout.read(size), pb.stdout.read(size)
        ga, gb = len(fa) == size, len(fb) == size
        na += ga
        nb += gb
        if not (ga and gb):
            # count what is left of the longer film
            for p, name in ((pa, "a"), (pb, "b")):
                while len(p.stdout.read(size)) == size:
                    if name == "a":
                        na += 1
                    else:
                        nb += 1
            break
        d = sum(abs(x - y) for x, y in zip(fa, fb)) / size
        if d > a.tolerance:
            start = n if start is None else start
        elif start is not None:
            ranges.append((start, n))
            start = None
        n += 1
    if start is not None:
        ranges.append((start, n))
    pa.wait()
    pb.wait()
    if n == 0:
        print("diff_exports: could not decode both films", file=sys.stderr)
        return 2
    ha, la = audio_hash(a.old)
    hb, lb = audio_hash(a.new)
    same_sound = ha == hb
    merged = []                      # adjacent or overlapping --expect ranges count as one
    for lo, hi in sorted(expect or []):
        if merged and lo <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], hi)
        else:
            merged.append([lo, hi])
    outside = [r for r in ranges if not any(lo <= r[0] and r[1] <= hi for lo, hi in merged)] if expect else []
    print(f"frames: old {na}, new {nb}" + ("" if na == nb else "  DIFFERENT COUNT"))
    if ranges:
        for lo, hi in ranges:
            mark = "  OUTSIDE --expect" if (lo, hi) in outside else ""
            print(f"differ: film frames [{lo}, {hi})  ({hi - lo} frames){mark}")
    else:
        print("differ: no frame above the tolerance")
    print("sound: " + ("no audio in either" if ha is None and hb is None else
                       f"same decoded samples (sha256 {ha[:16]}...)" if same_sound else
                       f"DIFFERENT (old {la} bytes, new {lb} bytes of PCM)"))
    if a.json:
        with open(a.json + ".part", "w") as f:
            json.dump({"old": a.old, "new": a.new, "frames": [na, nb], "differ": ranges, "outsideExpected": outside,
                       "sameSound": same_sound, "soundSha256": [ha, hb], "tolerance": a.tolerance}, f, indent=1)
        os.replace(a.json + ".part", a.json)
    return 1 if (na != nb or outside) else 0


if __name__ == "__main__":
    sys.exit(main())
