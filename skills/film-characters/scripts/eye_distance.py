#!/usr/bin/env python3
"""Measure how large a face is in a still: the distance between two points you give
(normally the two OUTER eye corners), scaled to the size the video take will be made at,
against a floor.

Why: face size is the main lever for identity in image-to-video. In one film (a worked
example, 16:9 takes at 1280x720) faces whose outer eye corners were about 38 px apart were
redrawn by the video model every time; stills re-framed so the corners were at least 75 px
apart held. 75 px at 1280 wide is the default floor here. It is one project's measurement,
not a law: change --floor when your own takes tell you otherwise.

Standard library only (ffprobe is used only when an image is neither PNG, JPEG, GIF nor WebP
and no --size is given).

Examples
  eye_distance.py 08-frames/out/current/S050-start.png:702,318,801,320
  eye_distance.py --target 1920x1080 08-frames/out/current/S050-start.png:702,318,801,320 \\
      08-frames/out/current/S120-start.png:410,220,455,222
  eye_distance.py --size 1664x936 612,300,712,302          # no file, size given
  eye_distance.py --csv 08-frames/reviews/eyes.csv --json 08-frames/reviews/eyes.json   # file,x1,y1,x2,y2 per line

Paths follow the film-project layout (references/layout.md), run from the film's root: first frames
in 08-frames/out/current/, reports beside the stage's reviews.

Points are pixels in the still as it is on disk (x from the left, y from the top). Read them
from the still at full size, for example on a pixel-grid copy of the frame or in an image
viewer that shows the cursor position; do not estimate them from a thumbnail.

Exit status: 0 when every measurement is at or above the floor, 1 when any is below, 2 on a
usage or file error.
"""
import argparse
import csv
import json
import math
import os
import re
import struct
import subprocess
import sys

ITEM = re.compile(r'^(?:(?P<file>.+):)?(?P<pts>-?\d+(?:\.\d+)?(?:,-?\d+(?:\.\d+)?){3})$')


def image_size(path):
    """(width, height) of a PNG, JPEG, GIF or WebP from its header; ffprobe otherwise."""
    with open(path, 'rb') as f:
        head = f.read(32)
        if head[:8] == b'\x89PNG\r\n\x1a\n':
            return struct.unpack('>II', head[16:24])
        if head[:6] in (b'GIF87a', b'GIF89a'):
            return struct.unpack('<HH', head[6:10])
        if head[:4] == b'RIFF' and head[8:12] == b'WEBP':
            f.seek(0)
            data = f.read(64)
            kind = data[12:16]
            if kind == b'VP8X':
                w = 1 + int.from_bytes(data[24:27], 'little')
                h = 1 + int.from_bytes(data[27:30], 'little')
                return w, h
            if kind == b'VP8 ':
                w, h = struct.unpack('<HH', data[26:30])
                return w & 0x3FFF, h & 0x3FFF
            if kind == b'VP8L':
                bits = int.from_bytes(data[21:25], 'little')
                return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
        if head[:2] == b'\xff\xd8':
            f.seek(2)
            while True:
                b = f.read(1)
                if not b:
                    break
                if b != b'\xff':
                    continue
                m = f.read(1)
                while m == b'\xff':
                    m = f.read(1)
                if not m:
                    break
                code = m[0]
                if code in (0xD8, 0x01) or 0xD0 <= code <= 0xD7:
                    continue
                seg = f.read(2)
                if len(seg) < 2:
                    break
                n = struct.unpack('>H', seg)[0]
                if 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
                    d = f.read(5)
                    h, w = struct.unpack('>HH', d[1:5])
                    return w, h
                f.seek(n - 2, 1)
    try:
        out = subprocess.run(
            ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
             'stream=width,height', '-of', 'csv=p=0:s=x', path],
            capture_output=True, text=True, check=True).stdout.strip()
        w, h = out.split('x')[:2]
        return int(w), int(h)
    except (OSError, subprocess.CalledProcessError, ValueError):
        raise ValueError(f'cannot read the size of {path}. Pass --size WxH')


def wxh(text):
    m = re.fullmatch(r'(\d+)[xX](\d+)', text)
    if not m or min(map(int, m.groups())) < 1:
        raise argparse.ArgumentTypeError('write a positive size as WIDTHxHEIGHT, for example 1280x720')
    return int(m.group(1)), int(m.group(2))


def main():
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('items', nargs='*', metavar='[FILE:]x1,y1,x2,y2',
                    help='two points in the still, optionally with the still they belong to')
    ap.add_argument('--csv', metavar='FILE',
                    help='read measurements from a CSV: file,x1,y1,x2,y2 (a first header line and # lines are skipped)')
    ap.add_argument('--size', type=wxh, metavar='WxH',
                    help='size of the still the points were read in; needed when an item names no file')
    ap.add_argument('--target', type=wxh, default=(1280, 720), metavar='WxH',
                    help='size the video take will be made at (default 1280x720)')
    ap.add_argument('--floor', type=float, default=75.0, metavar='PX',
                    help='smallest acceptable distance at --floor-width (default 75)')
    ap.add_argument('--floor-width', type=int, default=1280, metavar='PX',
                    help='frame width the floor was measured at (default 1280); the floor scales with the target width')
    ap.add_argument('--json', metavar='FILE', help='also write the results as JSON ("-" for standard output)')
    a = ap.parse_args()
    if a.floor_width <= 0 or not math.isfinite(a.floor) or a.floor <= 0:
        ap.error('--floor and --floor-width must be positive and finite')

    rows = []
    for it in a.items:
        m = ITEM.match(it)
        if not m:
            ap.error(f'cannot read {it!r}: write [FILE:]x1,y1,x2,y2')
        rows.append((m.group('file'), [float(v) for v in m.group('pts').split(',')]))
    if a.csv:
        with open(a.csv, newline='') as f:
            first = True
            for r in csv.reader(f):
                if not r or r[0].lstrip().startswith('#'):
                    continue
                try:
                    pts = [float(v) for v in r[1:5]]
                except ValueError:
                    if first and [v.strip().lower() for v in r[1:5]] == ['x1', 'y1', 'x2', 'y2']:
                        first = False
                        continue  # header line
                    ap.error(f'{a.csv}: cannot read the numbers in {r}')
                first = False
                if len(pts) != 4:
                    ap.error(f'{a.csv}: need file,x1,y1,x2,y2, got {r}')
                rows.append((r[0].strip() or None, pts))
    if not rows:
        ap.error('nothing to measure: give [FILE:]x1,y1,x2,y2 or --csv FILE')

    tw, th = a.target
    floor = a.floor * tw / a.floor_width
    results, low = [], 0
    for file, (x1, y1, x2, y2) in rows:
        if a.size:
            w, h = a.size
        elif file:
            if not os.path.isfile(file):
                print(f'error: no such file: {file}', file=sys.stderr)
                return 2
            w, h = image_size(file)
        else:
            ap.error('an item without a file needs --size WxH')
        if w < 1 or h < 1 or (x1, y1) == (x2, y2):
            ap.error('use a nonempty image and two distinct points')
        for x, y in ((x1, y1), (x2, y2)):
            if not (0 <= x < w and 0 <= y < h):
                print(f'error: point {x:g},{y:g} is outside the {w}x{h} still'
                      f'{" " + file if file else ""}', file=sys.stderr)
                return 2
        d = math.hypot(x2 - x1, y2 - y1)
        scale = tw / w
        dt = d * scale
        ok = dt >= floor
        low += not ok
        tilt = math.degrees(math.atan2(y2 - y1, x2 - x1))
        if abs(tilt) > 90:
            tilt = tilt - 180 if tilt > 0 else tilt + 180
        note = ''
        if abs(w / h - tw / th) > 0.01:
            note = f'aspect {w}x{h} differs from the target; scaled by width, re-measure after the crop'
        results.append({
            'file': file, 'still': [w, h], 'points': [[x1, y1], [x2, y2]],
            'distance_px': round(d, 1), 'target': [tw, th], 'distance_at_target_px': round(dt, 1),
            'floor_px': round(floor, 1), 'ok': ok, 'line_tilt_deg': round(tilt, 1), 'note': note,
            'needed_scale': None if ok else round(floor / dt, 2)})

    for r in results:
        name = r['file'] or '(points)'
        verdict = 'ok   ' if r['ok'] else 'SMALL'
        line = (f"{verdict} {name}: {r['distance_px']:g} px in {r['still'][0]}x{r['still'][1]}"
                f" = {r['distance_at_target_px']:g} px at {tw}x{th} (floor {r['floor_px']:g})")
        if not r['ok']:
            line += f"; frame the face {r['needed_scale']:g}x larger"
        if abs(r['line_tilt_deg']) >= 8:
            line += f"; the line between the points tilts {r['line_tilt_deg']:g} deg (head tilted, or points misread)"
        if r['note']:
            line += f"; {r['note']}"
        print(line, file=sys.stderr if a.json == '-' else sys.stdout)
    if a.json:
        text = json.dumps(results, indent=1)
        if a.json == '-':
            print(text)
        else:
            with open(a.json, 'w') as f:
                f.write(text + '\n')
    return 1 if low else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError, csv.Error, struct.error) as exc:
        print(f'error: {exc}', file=sys.stderr)
        sys.exit(2)
