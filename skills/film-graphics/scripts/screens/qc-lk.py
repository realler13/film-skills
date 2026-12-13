#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""A second witness for a wall's track (cut v3i): features of the plate followed by optical flow against what the
track predicts.

    python3 qc-lk.py AT F0 F1 [--x0 760] [--track FILE ...]

Corners in the wall (x >= --x0, outside the cast) are picked on take frame F0 and followed frame to frame to F1
(Lucas-Kanade, forward-backward checked; a feature that the cast reaches is dropped). For the moment's own track (or
each --track file; "identity" is a locked-off camera) the track's prediction of every feature is compared with where
it went: per third frame, the median error in x and y and the spread. A track that is right shows errors under a pixel
that grow slowly (the flow's own drift) and no step; a broken one steps. Features on things in front of the wall (a
head, a bench) make the reading useless: keep --x0 on the wall.
"""
import argparse
import json
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenkit as sk  # noqa: E402

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                             epilog=sk.PROJECT_HELP)
ap.add_argument("at", type=float, help="the moment's first song second")
ap.add_argument("f0", type=int, help="first take frame")
ap.add_argument("f1", type=int, help="last take frame")
ap.add_argument("--x0", type=int, default=0, help="features only right of this x (keep them on the wall)")
ap.add_argument("--track", action="append", default=[], help="a track file to test (repeatable); 'identity' is a "
                "locked-off camera; default: the moment's own track")
args = ap.parse_args()
at, f0, f1, x0 = args.at, args.f0, args.f1, args.x0
plan = sk.load_plan()
edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
m, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
src = seg["source"]
files = args.track or [str(sk.track_path(m, src))]
raws = sk.decode_take_yuv(src, f0, f1)
grey = lambda f: np.frombuffer(raws[f - f0], np.uint8)[:sk.W * sk.H].reshape(sk.H, sk.W)


def cast(f):
    try:
        fg = sk.load_matte({**m, "matte": {k: v for k, v in (m.get("matte") or {}).items() if k != "diff"}}, src, f)
    except SystemExit:
        return np.zeros((sk.H, sk.W), np.uint8)
    return cv2.dilate((fg > 0.05).astype(np.uint8), np.ones((41, 41), np.uint8))


mask = np.zeros((sk.H, sk.W), np.uint8)
mask[:, x0:] = 255
mask[cast(f0) > 0] = 0
p0 = cv2.goodFeaturesToTrack(grey(f0), 300, 0.02, 12, mask=mask, blockSize=7)
pts, alive, cur = {f0: p0.reshape(-1, 2)}, np.ones(len(p0), bool), p0
for f in range(f0 + 1, f1 + 1):
    nxt, st, _ = cv2.calcOpticalFlowPyrLK(grey(f - 1), grey(f), cur, None, winSize=(21, 21), maxLevel=3)
    bk, st2, _ = cv2.calcOpticalFlowPyrLK(grey(f), grey(f - 1), nxt, None, winSize=(21, 21), maxLevel=3)
    ok = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm((bk - cur).reshape(-1, 2), axis=1) < 0.5)
    q = nxt.reshape(-1, 2)
    inb = (q[:, 0] > 2) & (q[:, 0] < sk.W - 2) & (q[:, 1] > 2) & (q[:, 1] < sk.H - 2)
    ok &= inb
    c = cast(f)
    ok[inb] &= c[q[inb, 1].astype(int), q[inb, 0].astype(int)] == 0
    alive &= ok
    pts[f] = q
    cur = nxt
print(f"features alive to the end: {int(alive.sum())} of {len(alive)}")
for fn in files:
    if fn == "identity":
        T = {f: np.eye(3) for f in range(f0, f1 + 1)}
    else:
        T = {int(k): np.array(v) for k, v in json.loads(Path(fn).expanduser().read_text())["frames"].items()}
    out = []
    for f in range(f0, f1 + 1, 3):
        if f not in T or f0 not in T:
            continue
        h = T[f] @ np.linalg.inv(T[f0])
        p = np.c_[pts[f0][alive], np.ones(int(alive.sum()))] @ h.T
        d = p[:, :2] / p[:, 2:3] - pts[f][alive]
        med = np.median(d, axis=0)
        out.append((f, round(float(med[0]), 2), round(float(med[1]), 2), round(float(np.median(np.linalg.norm(d - med, axis=1))), 2)))
    print(Path(fn).name, "(frame, dx, dy, spread):", out)
