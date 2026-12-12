#!/usr/bin/env python3
"""black_region_scan: find frames where the whole picture, a half or a quadrant is near black.

  python3 black_region_scan.py FILM.mp4 [--allow A:B ...] [--every N] [--level 16] [--min-run 3] [--json OUT.json]

Why: a deliverable can pass every data check and still be half black (a vertical promo with the picture in the
top half; a layer that failed to render; a base that did not load). This reads every Nth frame at 32x32 grey
through ffmpeg and reports runs of at least --min-run sampled frames in which a region's mean level is at or
below --level (0 to 255; 16 is video black) while it is not allowed.

Regions: full, top, bottom, left, right, and the four quadrants tl, tr, bl, br. A fully black frame is reported
once, as "full". A half that is dark while the other half is lit is the fault this exists for.

  --allow A:B   film frames [A, B) that may be dark (a fade, an end screen); repeatable. Name them on purpose.
  --every N     sample every Nth frame (default 1: every frame).

Exit 0 when nothing is found outside the allowed ranges, 1 otherwise, 2 on a usage or decode error.
Needs ffmpeg and ffprobe on PATH; standard library only. Reads one frame at a time.
"""
import argparse, json, subprocess, sys

W = H = 32
REGIONS = {
    "full": (0, 0, W, H), "top": (0, 0, W, H // 2), "bottom": (0, H // 2, W, H), "left": (0, 0, W // 2, H),
    "right": (W // 2, 0, W, H), "tl": (0, 0, W // 2, H // 2), "tr": (W // 2, 0, W, H // 2),
    "bl": (0, H // 2, W // 2, H), "br": (W // 2, H // 2, W, H),
}


def mean(buf, box):
    x0, y0, x1, y1 = box
    s = 0
    for y in range(y0, y1):
        row = y * W
        s += sum(buf[row + x0:row + x1])
    return s / ((x1 - x0) * (y1 - y0))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("film")
    ap.add_argument("--allow", action="append", default=[], metavar="A:B")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--level", type=float, default=16.0)
    ap.add_argument("--min-run", type=int, default=3)
    ap.add_argument("--json")
    a = ap.parse_args()
    try:
        allow = [tuple(int(v) for v in s.split(":")) for s in a.allow]
        assert all(len(r) == 2 and r[0] < r[1] for r in allow) and a.every >= 1
    except Exception:
        print("black_region_scan: --allow takes A:B with A < B; --every is 1 or more", file=sys.stderr)
        return 2
    cmd = ["ffmpeg", "-v", "error", "-i", a.film, "-map", "0:v:0", "-vf", f"scale={W}:{H}:flags=area,format=gray",
           "-fps_mode", "passthrough", "-f", "rawvideo", "-"]
    try:
        p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    except FileNotFoundError:
        print("black_region_scan: ffmpeg not found", file=sys.stderr)
        return 2
    open_runs, runs, n = {}, [], 0

    def close(name, end):
        start, count = open_runs.pop(name)
        if count >= a.min_run:
            runs.append({"region": name, "from": start, "to": end})

    while True:
        buf = p.stdout.read(W * H)
        if len(buf) < W * H:
            break
        if n % a.every == 0 and not any(lo <= n < hi for lo, hi in allow):
            dark = {k for k, box in REGIONS.items() if mean(buf, box) <= a.level}
            if "full" in dark:
                dark = {"full"}
            else:
                for half, quads in (("top", ("tl", "tr")), ("bottom", ("bl", "br")), ("left", ("tl", "bl")),
                                    ("right", ("tr", "br"))):
                    if half in dark:
                        dark -= set(quads)
            for k in list(open_runs):
                if k not in dark:
                    close(k, n)
            for k in dark:
                s, c = open_runs.get(k, (n, 0))
                open_runs[k] = (s, c + 1)
        elif n % a.every == 0:
            for k in list(open_runs):
                close(k, n)
        n += 1
    p.wait()
    for k in list(open_runs):
        close(k, n)
    if p.returncode != 0 or n == 0:
        print(f"black_region_scan: could not decode {a.film}", file=sys.stderr)
        return 2
    runs.sort(key=lambda r: (r["from"], r["region"]))
    for r in runs:
        print(f"DARK {r['region']:<6} film frames [{r['from']}, {r['to']})  ({r['to'] - r['from']} frames)")
    print(f"{a.film}: {n} frames read, every {a.every}; {len(runs)} dark run(s) outside {len(allow)} allowed range(s)")
    if a.json:
        with open(a.json + ".part", "w") as f:
            json.dump({"film": a.film, "frames": n, "level": a.level, "allow": allow, "runs": runs}, f, indent=1)
        import os
        os.replace(a.json + ".part", a.json)
    return 1 if runs else 0


if __name__ == "__main__":
    sys.exit(main())
