#!/usr/bin/env python3
"""Rewrite a track with its boxes cut off at a line, through track.py, so the track file stays tool output.

    python3 retrim.py ID --frames DIR [--tracks DIR] [--bottom Y] [--top Y] [--left X] [--right X] [--every 3]

    python3 retrim.py s19-claps --frames 11-cut/out/base-v01-frames --tracks src/vfx/data/tracks --bottom 636

Use it when a box runs under words, a lower third or a band of the layout: the box keeps its motion and loses only
the part past the line. Keys are taken from the existing track every third frame (--every) and joined again by
track.py in --mode lerp with smoothing off, so the result is still a file the tracker wrote, with its own `make`
line and plate hash. The track's colour mode, events and note are carried over. A side is never cut to less than
8 pixels.

Standard library only; it starts `uv run --script track.py` (the file beside this one), which needs uv.
Adapted from the film-1 tool of the same name.
"""
import argparse
import json
import os
import subprocess
import sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id', help='the track to rewrite: TRACKS/ID.json')
    ap.add_argument('--frames', required=True, help='folder of the delivered picture, one image per film frame')
    ap.add_argument('--tracks', default='src/vfx/data/tracks', help='folder holding the track files (default src/vfx/data/tracks)')
    ap.add_argument('--pattern', help='frame file name format, passed to track.py')
    ap.add_argument('--every', type=int, default=3, help='take a key from the old track every N frames (default 3)')
    for side in ('bottom', 'top', 'left', 'right'):
        ap.add_argument('--' + side, type=float, help=f'cut the box off at this {"y" if side in ("bottom", "top") else "x"}')
    a = ap.parse_args()
    if all(getattr(a, s) is None for s in ('bottom', 'top', 'left', 'right')):
        ap.error('give at least one of --bottom, --top, --left, --right')
    path = os.path.join(a.tracks, f'{a.id}.json')
    try:
        with open(path) as fh:
            t = json.load(fh)
    except OSError as e:
        sys.exit(f'retrim.py: {e}')

    def cut(b):
        x, y, w, h = b
        x1, y1 = x + w, y + h
        if a.top is not None: y = max(y, a.top)
        if a.left is not None: x = max(x, a.left)
        if a.bottom is not None: y1 = min(y1, a.bottom)
        if a.right is not None: x1 = min(x1, a.right)
        return x, y, max(8.0, x1 - x), max(8.0, y1 - y)

    n = len(t['boxes'])
    frames = sorted(set(list(range(0, n, max(1, a.every))) + [n - 1]))
    keys = []
    for i in frames:
        x, y, w, h = cut(t['boxes'][i])
        keys += ['--key', f"{t['filmIn'] + i}:{x:.1f},{y:.1f},{w:.1f},{h:.1f}"]
    tracker = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'track.py')
    cmd = ['uv', 'run', '--script', tracker, a.id, '--frames', a.frames, '--in', str(t['filmIn']), '--out', str(t['filmOut']),
           '--mode', 'lerp', '--smooth', '0', '--outdir', a.tracks] + keys
    if a.pattern: cmd += ['--pattern', a.pattern]
    if t.get('colour'): cmd += ['--colour', t['colour']]
    if t.get('note'): cmd += ['--note', t['note']]
    for name, at in (t.get('events') or {}).items():
        cmd += ['--event', f"{name}={','.join(str(f) for f in at)}"]
    sys.exit(subprocess.run(cmd).returncode)


if __name__ == '__main__':
    main()
