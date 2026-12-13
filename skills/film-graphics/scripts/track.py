#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless", "scipy"]
# ///
"""Track one box through a run of film frames, for a label, a tag or any mark that must sit on a moving thing.

    python3 track.py ID --frames DIR --in F0 --out F1 --key F:x,y,w,h [--key F:x,y,w,h ...]
        [--mode flow|lerp] [--smooth 7] [--repeat-threshold 1.0] [--colour vivid|mean]
        [--event NAME=F[,F...]] [--note TEXT] [--outdir DIR] [--debug DIR]

    python3 track.py s07-wheel --frames "$SCRATCH/base-v01-frames" --in 681 --out 739 --key 684:914,408,263,302 \\
        --key 738:640,380,300,330 --outdir src/vfx/data/tracks --debug 11-cut/motion/out/tracks

Paths follow film-project's numbered layout: base frames in disk scratch, tracks in src/vfx/data/tracks/
(tracked), debug sheets in 11-cut/motion/out/ (git-ignored).

DIR holds the delivered picture as fNNNNN.jpg, one file per film frame, zero-based (--pattern changes the name):

    See references/preview.md section 2 for extraction and the frame count check.

F0 is the first film frame and F1 the frame after the last (exclusive). Boxes are x, y, w, h in the pixels of those
frames (read them off grid.sh). Give a key box wherever you know the answer: the track is pinned to every
key, and between two keys it blends a forward track from the earlier key with a backward track from the later one, so
drift cannot build up. Smoothing runs afterwards (--smooth, default 7), so a box can end a fraction of a pixel off its
key; --smooth 0 keeps the keys exact. A point is tracked as a small box around it; use the box's centre.

Repeated frames. Footage shot or generated at one frame rate and conformed to a higher one by repeating frames (24 fps
in a 30 fps film repeats every fifth frame) holds still on the repeats. A frame where nothing anywhere in the picture
moved (--repeat-threshold) is a repeat: it holds the box of the frame it repeats, and smoothing runs over the distinct
frames only, so the box never slides while the picture holds.

Writes OUTDIR/ID.json, beside its final name and renamed into place:
    {id, filmIn, filmOut, space: [W, H], mode, keys, repeats, boxes: [[x, y, w, h] per frame], hex?: [colour per frame],
     events?: {name: [frames]}, note?, plate: "sha256:...", make: "the command that made it"}
`plate` is the SHA-256 of the frame files of the range, in order: check_tracks.mjs --frames recomputes it, so a track
measured on a picture that has since been re-cut is reported as stale. `make` is the command line, so the track can
be made again exactly. Never edit a track by hand: change the keys and run the tool.

With --debug it also writes ID-sheet.jpg (the box drawn on the frames) and ID-crops.jpg (the box contents, frame after
frame: a good track keeps the target still in every crop). Look at both before using the track.

One shot at a time: the tool holds the whole range in memory (about 8 MB a frame at 1920x1080) and a tracked mark must
not span a cut (it warns when it sees one). The run is deterministic for fixed versions of numpy, OpenCV and SciPy;
pin them in the header above if a rebuild must be byte-identical (film 2 pinned numpy 2.5.5, opencv-python-headless
5.1.0.95, scipy 1.18.1 on Python 3.13, November 2026). Adapted from the film-1 pick tracker.
"""
import argparse
import hashlib
import json
import math
import os
import shlex
import sys

import cv2
import numpy as np
from scipy.signal import savgol_filter

W, H = 0, 0  # the picture's size, read from the first frame


def parse_key(text):
    frame, box = text.split(':')
    x, y, w, h = (float(v) for v in box.split(','))
    return int(frame), np.array([x + w / 2, y + h / 2, w, h], dtype=np.float64)  # centre form


def load(frames_dir, pattern, f0, f1):
    """The frames of [f0, f1) in colour and grey, the picture's size, and the SHA-256 of the files in order."""
    global W, H
    colour, grey = [], []
    digest = hashlib.sha256()
    for f in range(f0, f1):
        path = os.path.join(frames_dir, pattern.format(f))
        try:
            with open(path, 'rb') as fh:
                data = fh.read()
        except OSError:
            sys.exit(f'missing frame {path}')
        digest.update(data)
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            sys.exit(f'cannot read {path}')
        if not colour:
            H, W = img.shape[:2]
        elif img.shape[1] != W or img.shape[0] != H:
            sys.exit(f'{path} is {img.shape[1]}x{img.shape[0]}, the first frame was {W}x{H}')
        colour.append(img)
        grey.append(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY))
    return colour, grey, 'sha256:' + digest.hexdigest()


def motion(grey):
    """Per frame: largest block-mean absolute difference from the frame before (16x9 blocks of a 320x180 copy,
    whatever the picture's shape)."""
    small = [cv2.resize(g, (320, 180), interpolation=cv2.INTER_AREA).astype(np.float32) for g in grey]
    out = [99.0]
    for a, b in zip(small, small[1:]):
        d = np.abs(b - a)
        out.append(float(d.reshape(9, 20, 16, 20).mean(axis=(1, 3)).max()))
    return np.array(out)


def find_repeats(move, threshold):
    """A frame repeats its predecessor when nothing anywhere in the picture moved."""
    repeats = move < threshold
    repeats[0] = False
    return repeats


def step(g0, g1, box):
    """Move a centre-form box from frame g0 to g1 by the motion of features inside it. Returns (box, good points)."""
    cx, cy, w, h = box
    x0, y0 = int(max(0, cx - w * 0.5)), int(max(0, cy - h * 0.5))
    x1, y1 = int(min(W, cx + w * 0.5)), int(min(H, cy + h * 0.5))
    if x1 - x0 < 6 or y1 - y0 < 6:
        return box, 0
    mask = np.zeros_like(g0)
    mask[y0:y1, x0:x1] = 255
    pts = cv2.goodFeaturesToTrack(g0, maxCorners=220, qualityLevel=0.004, minDistance=3, blockSize=5, mask=mask)
    if pts is None or len(pts) < 4:
        return box, 0
    lk = dict(winSize=(21, 21), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 30, 0.01))
    nxt, st1, _ = cv2.calcOpticalFlowPyrLK(g0, g1, pts, None, **lk)
    back, st2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, nxt, None, **lk)
    err = np.linalg.norm((pts - back).reshape(-1, 2), axis=1)
    good = (st1.ravel() == 1) & (st2.ravel() == 1) & (err < 0.8)
    a, b = pts.reshape(-1, 2)[good], nxt.reshape(-1, 2)[good]
    if len(a) < 4:
        return box, int(len(a))
    scale, shift = 1.0, np.median(b - a, axis=0)
    if len(a) >= 10:
        m, inliers = cv2.estimateAffinePartial2D(a, b, method=cv2.RANSAC, ransacReprojThreshold=1.5)
        if m is not None and inliers is not None and inliers.sum() >= 8:
            s = math.hypot(m[0, 0], m[1, 0])
            if 0.9 < s < 1.1:
                scale = s
                centre = m @ np.array([cx, cy, 1.0])
                return np.array([centre[0], centre[1], w * scale, h * scale]), int(inliers.sum())
    return np.array([cx + shift[0], cy + shift[1], w, h]), int(len(a))


def propagate(grey, repeats, start, box, stop):
    """Track from index `start` to index `stop` (either direction). Returns {index: box}, {index: points}."""
    direction = 1 if stop >= start else -1
    boxes, points = {start: box}, {start: -1}
    i = start
    while i != stop:
        j = i + direction
        # Going forward, a repeat frame j equals frame i. Going backward, frame j equals frame i when i is the repeat.
        same = repeats[j] if direction == 1 else repeats[i]
        if same:
            boxes[j], points[j] = boxes[i], points[i]
        else:
            boxes[j], points[j] = step(grey[i], grey[j], boxes[i])
        i = j
    return boxes, points


def smooth(values, window):
    n = len(values)
    window = min(window, n if n % 2 else n - 1)
    if window < 5:
        return values
    return savgol_filter(values, window, 2, mode='interp')


def vivid_colour(img, box, share=0.15):
    cx, cy, w, h = box
    x0, y0 = int(max(0, cx - w * 0.5)), int(max(0, cy - h * 0.5))
    x1, y1 = int(min(W, cx + w * 0.5)), int(min(H, cy + h * 0.5))
    patch = img[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    if len(patch) == 0:
        return np.zeros(3)
    hsv = cv2.cvtColor(patch.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV).reshape(-1, 3).astype(np.float32)
    score = hsv[:, 1] * hsv[:, 2]
    keep = score >= np.quantile(score, 1 - share)
    return patch[keep].mean(axis=0)


def mean_colour(img, box, inner=0.5):
    cx, cy, w, h = box
    x0, y0 = int(max(0, cx - w * inner / 2)), int(max(0, cy - h * inner / 2))
    x1, y1 = int(min(W, cx + w * inner / 2)), int(min(H, cy + h * inner / 2))
    patch = img[y0:y1, x0:x1].reshape(-1, 3).astype(np.float32)
    return patch.mean(axis=0) if len(patch) else np.zeros(3)


def tile(images, cols):
    rows = []
    for i in range(0, len(images), cols):
        row = images[i:i + cols]
        row += [np.zeros_like(images[0])] * (cols - len(row))
        rows.append(np.hstack(row))
    return np.vstack(rows)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('id', help='the track\'s name: the file is OUTDIR/ID.json')
    ap.add_argument('--frames', required=True, help='folder of the delivered picture, one image per film frame')
    ap.add_argument('--pattern', default='f{:05d}.jpg', help='file name of a frame, as a Python format (default f{:05d}.jpg)')
    ap.add_argument('--in', dest='f0', type=int, required=True, help='first film frame')
    ap.add_argument('--out', dest='f1', type=int, required=True, help='the frame after the last (exclusive)')
    ap.add_argument('--key', action='append', required=True, help='F:x,y,w,h, a box you know on frame F; repeat for more')
    ap.add_argument('--mode', choices=['flow', 'lerp'], default='flow', help='flow tracks features; lerp only joins the keys')
    ap.add_argument('--smooth', type=int, default=7, help='smoothing window for position, in distinct frames (odd; 0 = off)')
    ap.add_argument('--repeat-threshold', type=float, default=1.0,
                    help='a frame differing from the one before by less than this everywhere is a repeat (default 1.0)')
    ap.add_argument('--colour', choices=['vivid', 'mean'], help='also read the colour inside the box on each frame (hex)')
    ap.add_argument('--event', action='append', default=[], help='NAME=F[,F...]: gesture frames read off the picture, kept in the track')
    ap.add_argument('--note', help='what the box is, in words; kept in the track')
    ap.add_argument('--outdir', default='src/vfx/data/tracks', help='where ID.json goes (default src/vfx/data/tracks)')
    ap.add_argument('--debug', help='folder for ID-sheet.jpg and ID-crops.jpg (for example 11-cut/motion/out/tracks)')
    args = ap.parse_args()

    f0, f1 = args.f0, args.f1
    n = f1 - f0
    try:
        keys = sorted((parse_key(k) for k in args.key), key=lambda k: k[0])
    except ValueError:
        sys.exit('--key wants F:x,y,w,h')
    for f, _ in keys:
        if not f0 <= f < f1:
            sys.exit(f'key frame {f} is outside [{f0}, {f1})')
    if n < 1:
        sys.exit('--out must be after --in')
    events = {}
    for text in args.event:
        name, _, frames_text = text.partition('=')
        try:
            events[name] = [int(v) for v in frames_text.split(',')]
        except ValueError:
            sys.exit(f'--event {text}: want NAME=F[,F...]')
        if not name or any(not f0 <= f < f1 for f in events[name]):
            sys.exit(f'--event {text}: frames must be inside [{f0}, {f1})')
    colour, grey, plate = load(args.frames, args.pattern, f0, f1)
    move = motion(grey)
    repeats = find_repeats(move, args.repeat_threshold)
    distinct = np.flatnonzero(~repeats)
    cuts = [f0 + i for i in range(1, n) if move[i] > 60 and move[i] > 6 * np.median(move[1:][~repeats[1:]] if (~repeats[1:]).any() else move[1:])]

    est = np.zeros((n, 4))
    pts_used = np.full(n, -1)
    disagreement = 0.0
    if args.mode == 'lerp' or n == 1:
        # Interpolate over distinct frames only, so repeats hold.
        order = {int(i): k for k, i in enumerate(distinct)}
        pos = np.array([order[max(d for d in distinct if d <= i)] for i in range(n)], dtype=np.float64)
        kpos = [pos[f - f0] for f, _ in keys]
        for c in range(4):
            est[:, c] = np.interp(pos, kpos, [b[c] for _, b in keys])
    else:
        idx = [f - f0 for f, _ in keys]
        first, _ = propagate(grey, repeats, idx[0], keys[0][1], 0)
        last, _ = propagate(grey, repeats, idx[-1], keys[-1][1], n - 1)
        for i in range(0, idx[0] + 1):
            est[i] = first[i]
        for i in range(idx[-1], n):
            est[i] = last[i]
        for (ia, (_, ba)), (ib, (_, bb)) in zip(zip(idx, keys), zip(idx[1:], keys[1:])):
            fwd, pf = propagate(grey, repeats, ia, ba, ib)
            bwd, _ = propagate(grey, repeats, ib, bb, ia)
            for i in range(ia, ib + 1):
                t = (i - ia) / max(1, ib - ia)
                est[i] = (1 - t) * fwd[i] + t * bwd[i]
                pts_used[i] = pf[i]
                gap = float(np.hypot(*(fwd[i][:2] - bwd[i][:2]))) / max(8.0, float(min(fwd[i][2], fwd[i][3])))
                disagreement = max(disagreement, gap)

    # Smooth over the distinct frames, then let each repeat copy the frame it repeats.
    d = est[distinct].copy()
    if args.smooth and len(distinct) >= 5:
        for c in (0, 1):
            d[:, c] = smooth(d[:, c], args.smooth)
        for c in (2, 3):
            d[:, c] = smooth(d[:, c], args.smooth + 4)
    out = np.zeros((n, 4))
    k = -1
    for i in range(n):
        if not repeats[i]:
            k += 1
        out[i] = d[max(k, 0)]

    boxes = [[round(float(b[0] - b[2] / 2), 1), round(float(b[1] - b[3] / 2), 1), round(float(b[2]), 1), round(float(b[3]), 1)] for b in out]
    result = {
        'id': args.id, 'filmIn': f0, 'filmOut': f1, 'space': [W, H], 'mode': args.mode,
        'keys': [{'f': f, 'box': [round(float(b[0] - b[2] / 2), 1), round(float(b[1] - b[3] / 2), 1), round(float(b[2]), 1), round(float(b[3]), 1)]} for f, b in keys],
        'repeats': int(repeats.sum()), 'boxes': boxes,
    }
    if args.colour:
        pick = vivid_colour if args.colour == 'vivid' else mean_colour
        raw = np.array([pick(colour[i], out[i]) for i in range(n)])
        cd = raw[distinct].copy()
        if len(distinct) >= 5:
            for c in range(3):
                cd[:, c] = smooth(cd[:, c], 5)
        hexes, k = [], -1
        for i in range(n):
            if not repeats[i]:
                k += 1
            b, g, r = (int(max(0, min(255, round(v)))) for v in cd[max(k, 0)])
            hexes.append(f'#{r:02x}{g:02x}{b:02x}')
        result['hex'] = hexes
        result['colour'] = args.colour

    if events:
        result['events'] = events
    if args.note:
        result['note'] = args.note
    result['plate'] = plate
    result['make'] = 'python3 "$GRAPHICS/scripts/track.py" ' + shlex.join(sys.argv[1:])

    os.makedirs(args.outdir, exist_ok=True)
    path = os.path.join(args.outdir, f'{args.id}.json')
    tmp = path + '.tmp'
    with open(tmp, 'w') as fh:
        json.dump(result, fh, separators=(',', ':'))
        fh.write('\n')
    os.replace(tmp, path)

    speed = np.hypot(np.diff(out[:, 0]), np.diff(out[:, 1])) if n > 1 else np.zeros(1)
    tracked = pts_used[pts_used >= 0]
    print(f'{path}: {n} frames [{f0}, {f1}), {int(repeats.sum())} repeats, {len(keys)} keys, mode {args.mode}')
    print(f'  travel {float(np.hypot(out[-1, 0] - out[0, 0], out[-1, 1] - out[0, 1])):.1f} px, fastest step {float(speed.max()):.1f} px, '
          f'size {out[0, 2]:.0f}x{out[0, 3]:.0f} -> {out[-1, 2]:.0f}x{out[-1, 3]:.0f}')
    if args.mode == 'flow' and len(keys) > 1:
        print(f'  forward/backward disagreement between keys: {disagreement:.2f} of the box size (under 0.15 is solid; over 0.4 add a key)')
    if len(tracked):
        print(f'  feature points per step: median {int(np.median(tracked))}, fewest {int(tracked.min())} (under 8 means the box held or slid by the median)')
    if cuts:
        print(f'  WARNING possible cut inside the range at film frame(s) {cuts}: a tracked mark must not span a cut')
    off = [f0 + i for i in range(n) if out[i, 0] - out[i, 2] / 2 < -2 or out[i, 1] - out[i, 3] / 2 < -2 or out[i, 0] + out[i, 2] / 2 > W + 2 or out[i, 1] + out[i, 3] / 2 > H + 2]
    if off:
        print(f'  note: box leaves the picture on {len(off)} frame(s), first {off[0]}')

    if args.debug:
        os.makedirs(args.debug, exist_ok=True)
        stepn = max(1, math.ceil(n / 24))
        tiles = []
        for i in range(0, n, stepn):
            img = colour[i].copy()
            cx, cy, w, h = out[i]
            cv2.rectangle(img, (int(cx - w / 2), int(cy - h / 2)), (int(cx + w / 2), int(cy + h / 2)), (0, 255, 255), 2)
            cv2.putText(img, f'{f0 + i}{" R" if repeats[i] else ""}', (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 0), 6)
            cv2.putText(img, f'{f0 + i}{" R" if repeats[i] else ""}', (12, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)
            tiles.append(cv2.resize(img, (426, max(2, round(426 * H / W))), interpolation=cv2.INTER_AREA))
        cv2.imwrite(os.path.join(args.debug, f'{args.id}-sheet.jpg'), tile(tiles, 6), [cv2.IMWRITE_JPEG_QUALITY, 88])
        stepc = max(1, math.ceil(n / 48))
        ch = 150
        cw = int(max(40, min(300, ch * float(np.median(out[:, 2] / out[:, 3])))))
        crops = []
        for i in range(0, n, stepc):
            cx, cy, w, h = out[i]
            m = np.float32([[cw / (w * 1.3), 0, cw / 2 - cx * cw / (w * 1.3)], [0, ch / (h * 1.3), ch / 2 - cy * ch / (h * 1.3)]])
            crop = cv2.warpAffine(colour[i], m, (cw, ch), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
            cv2.putText(crop, str(f0 + i), (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (0, 0, 0), 3)
            cv2.putText(crop, str(f0 + i), (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            crops.append(crop)
        cv2.imwrite(os.path.join(args.debug, f'{args.id}-crops.jpg'), tile(crops, 12), [cv2.IMWRITE_JPEG_QUALITY, 90])
        print(f'  debug: {args.debug}/{args.id}-sheet.jpg (every {stepn} frames), {args.debug}/{args.id}-crops.jpg (every {stepc} frames, box plus 30% air)')


if __name__ == '__main__':
    main()
