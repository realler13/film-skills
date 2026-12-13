#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless", "scipy"]
# ///
"""A wall's per-frame track from its RIGID features only (cut v3i; the director on v3h, K055: "the screens jump again").

    python3 track-wall.py --at 81.5 --box 760,0,1280,720 [--smooth 9] [--features brass|all] [--write]

The v3e track aligned the whole wall box to the ref frame by ECC, glass included. The glass carries reflections of
the room, which slide over it as the camera moves, and the cast's matte changes from frame to frame, so each frame's
answer was pulled a little differently: steps of up to 3 px between frames (qc-geom.py, SLIDE). Here:

  1. only what is rigid and in the wall's plane is aligned: the brass frames and the dark surrounds (by default the
     brass by colour on the ref frame, grown 6 px; the glass, where reflections live, is left out);
  2. each frame is aligned to the REF frame directly (no chained drift), started from its neighbour's answer, with the
     cast of THAT frame carried back onto the ref and left out of the comparison;
  3. the four corners of the box are then smoothed through time (Savitzky-Golay, --smooth frames, cubic; 0 turns it
     off): a generated camera move is smooth, the per-frame answers are not.

--refine (what K055 uses): the track that is there is kept and CORRECTED by what the picture must sit on, the sets'
own glass edges. Per frame, every lit set's four sides are measured against the outline as qc-geom.py does
(brightness profiles across the edge, the cast left out); each side's reading, less its own median over the shot, is
how far the wall has slipped along that side's normal on this frame. A robust least-squares shift (x, y) is solved
per frame from all the sides that read, the track is moved by it, and the box's corners are smoothed over --smooth
frames. Two passes. --box gives the corners that are moved and smoothed.

Prints the largest frame-to-frame acceleration of the box's corners before and after. --write saves the track to
CACHE/tracks/ (the old file is kept beside it as before-v3i/). Check the result with
qc-geom.py --only AT: no JITTER or SLIDE flag may remain.
"""
import argparse
import json
import shutil
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

import cv2
import numpy as np
from scipy.signal import savgol_filter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenkit as sk  # noqa: E402

W, H = sk.W, sk.H


def refine(a):
    import importlib.util
    spec = importlib.util.spec_from_file_location("qc_geom", Path(__file__).resolve().parent / "qc-geom.py")
    qg = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(qg)
    plan = sk.load_plan()
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    m, seg = sk.find_moment(plan, a.at), sk.segment_at(edit, a.at)
    src = seg["source"]
    frames = sorted(set(sk.segment_indices(seg)))
    raws = sk.decode_take_yuv(src, frames[0], frames[-1])
    track = sk.load_track(m, src)
    sets = sk.resolve_sets(m)
    lit = sorted({n for p in m["plays"] for n in (sets if p.get("sets") == "*" else p.get("sets", []))} & set(sets))
    aspect = m.get("aspect", 4 / 3)
    pts = {n: qg.side_points(sets[n], aspect) for n in lit}
    x0, y0, x1, y1 = (int(v) for v in a.box.split(","))
    box = np.float64([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    lum, fgd = {}, {}
    for f in frames:
        rgb = sk.yuv_to_rgb(raws[f - frames[0]])
        lum[f] = cv2.GaussianBlur(rgb @ qg.LUMA, (0, 0), 0.8)
        spec_m = {k: v for k, v in (m.get("matte") or {}).items() if k != "diff"}
        fg = np.zeros((H, W), np.float32) if spec_m.get("none") else sk.load_matte({**m, "matte": spec_m}, src, f)
        fgd[f] = cv2.dilate((fg > 0.1).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0

    def read(tr):
        """{frame: {(set, side): (off, normal)}} with the track tr."""
        signs, last, out = {}, {}, {}
        for f in frames:
            out[f] = {}
            for n in lit:
                hmat = tr.get(f, np.eye(3)) @ sk.unit_h(sets[n]["c"])
                for side in qg.SIDES:
                    unit = pts[n][side]
                    prof = qg.measure(lum[f], fgd[f], hmat, unit)
                    if prof is None:
                        continue
                    e, sg = qg.edge_of(prof, signs.get((n, side), 0), last.get((n, side)))
                    if e is None:
                        continue
                    signs.setdefault((n, side), sg)
                    last[(n, side)] = e
                    p, q = sk.apply_h(hmat, unit), sk.apply_h(hmat, unit * 1.05)
                    nv = (q - p).mean(axis=0)
                    out[f][(n, side)] = (e, nv / np.linalg.norm(nv))
        return out

    def slide(meas):
        keys = {k for f in frames for k in meas[f]}
        base = {k: float(np.median([meas[f][k][0] for f in frames if k in meas[f]])) for k in keys}
        counts = {k: sum(k in meas[f] for f in frames) for k in keys}
        d = {}
        for f in frames:
            rows = [(nv, e - base[k]) for k, (e, nv) in meas[f].items() if counts[k] >= len(frames) // 3]
            if len(rows) < 5:
                continue
            A = np.array([r[0] for r in rows])
            r = np.array([r[1] for r in rows])
            if np.linalg.matrix_rank(A, tol=0.2) < 2:
                continue
            w = np.ones(len(r))
            x = np.zeros(2)
            for _ in range(8):                                   # Huber: a side misread under an arm does not pull the answer
                x = np.linalg.lstsq(A * w[:, None], r * w, rcond=None)[0]
                res = np.abs(A @ x - r)
                w = np.where(res < 0.6, 1.0, 0.6 / np.maximum(res, 1e-6))
            d[f] = x
        return d

    def report(d, tag):
        fs = sorted(d)
        v = np.array([d[f] for f in fs])
        steps = np.abs(np.diff(v, axis=0))
        print(f"{tag}: the wall against the picture on {len(fs)} of {len(frames)} frames: range x {np.ptp(v[:, 0]):.2f}, y {np.ptp(v[:, 1]):.2f} px; "
              f"largest step x {steps[:, 0].max():.2f}, y {steps[:, 1].max():.2f} px")

    cur = dict(track)
    for k in range(a.passes):
        d = slide(read(cur))
        report(d, "before" if k == 0 else f"after pass {k}")
        fs = sorted(d)
        dx = np.interp(frames, fs, [d[f][0] for f in fs])
        dy = np.interp(frames, fs, [d[f][1] for f in fs])
        for i, f in enumerate(frames):
            T = np.array([[1, 0, dx[i]], [0, 1, dy[i]], [0, 0, 1.0]])
            cur[f] = T @ cur.get(f, np.eye(3))
        if a.smooth and len(frames) > a.smooth:
            path = np.array([sk.apply_h(cur[f], box) for f in frames])
            # runs of consecutive take frames are smoothed on their own (a segment may skip frames)
            sm = savgol_filter(path, a.smooth | 1, 2, axis=0, mode="interp")
            for i, f in enumerate(frames):
                cur[f] = cv2.getPerspectiveTransform(box.astype(np.float32), sm[i].astype(np.float32)).astype(np.float64)
    report(slide(read(cur)), "result")
    if a.write:
        p = sk.track_path(m, src)
        if p.is_file():
            bk = p.parent / "before-v3i"
            bk.mkdir(exist_ok=True)
            if not (bk / p.name).exists():
                shutil.copy2(p, bk / p.name)
        dj = json.loads(p.read_text()) if p.is_file() else {"take": sk.take_key(src), "ref": m.get("ref", 0), "frames": {}}
        for f in frames:
            dj["frames"][str(f)] = cur[f].tolist()
        dj["method"] = dj.get("method", "") + f" | v3i: track-wall.py --refine --at {a.at} --smooth {a.smooth} --passes {a.passes} (corrected by the sets' own glass edges, per frame)"
        p.parent.mkdir(parents=True, exist_ok=True)
        part = p.with_name(p.name + ".part")
        part.write_text(json.dumps(dj))
        part.replace(p)
        print("written", p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=sk.PROJECT_HELP)
    ap.add_argument("--at", type=float, required=True)
    ap.add_argument("--box", required=True)
    ap.add_argument("--smooth", type=int, default=9)
    ap.add_argument("--features", default="brass", choices=["brass", "all"])
    ap.add_argument("--frames", help="A,B: these take frames instead of the segment's (to carry a track past its segment)")
    ap.add_argument("--out", help="write the track to this file instead of the cache (with --write)")
    ap.add_argument("--refine", action="store_true", help="keep the track that is there and correct it by the glass edges (see below)")
    ap.add_argument("--passes", type=int, default=2)
    ap.add_argument("--write", action="store_true")
    a = ap.parse_args()
    if a.refine:
        return refine(a)
    plan = sk.load_plan()
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    m, seg = sk.find_moment(plan, a.at), sk.segment_at(edit, a.at)
    src, ref = seg["source"], m.get("ref", 0)
    idx = sorted(set(sk.segment_indices(seg)))
    f0, f1 = min(idx + [ref]), max(idx + [ref])
    if a.frames:
        f0, f1 = (int(v) for v in a.frames.split(","))
        f0, f1 = min(f0, ref), max(f1, ref)
    raws = sk.decode_take_yuv(src, f0, f1)
    x0, y0, x1, y1 = (int(v) for v in a.box.split(","))

    def rgb(f):
        return sk.yuv_to_rgb(raws[f - f0])

    def lum(f):
        return cv2.GaussianBlur(np.frombuffer(raws[f - f0], np.uint8)[:W * H].reshape(H, W).astype(np.float32) / 255, (0, 0), 1.0)

    def cast(f):
        spec = {k: v for k, v in (m.get("matte") or {}).items() if k != "diff"}
        if spec.get("none"):
            return np.zeros((H, W), np.uint8)
        try:
            fg = sk.load_matte({**m, "matte": spec}, src, f)
        except SystemExit:                        # past the segment: the nearest frame that has a matte
            near = min(idx, key=lambda g: abs(g - f))
            fg = sk.load_matte({**m, "matte": spec}, src, near)
        return cv2.dilate((fg > 0.05).astype(np.uint8), np.ones((31, 31), np.uint8))

    r = rgb(ref)
    region = np.zeros((H, W), np.uint8)
    region[y0:y1, x0:x1] = 1
    if a.features == "brass":
        chroma = r.max(axis=2) - r.min(axis=2)
        brass = ((chroma > 0.14) & (r[..., 0] > 0.28) & (r[..., 0] > r[..., 2] + 0.08)).astype(np.uint8)
        brass = cv2.morphologyEx(brass, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
        feat = cv2.dilate(brass, np.ones((13, 13), np.uint8)) & region
    else:
        feat = region
    feat = feat & (1 - cast(ref))
    print(f"ref {ref}: {int(feat.sum())} px of rigid features in the box")
    R = lum(ref)

    def ecc(h0, f):
        F = lum(f)
        back = cv2.warpPerspective(cast(f), np.linalg.inv(h0), (W, H), flags=cv2.INTER_NEAREST)   # this frame's cast, on the ref
        mask = (feat & (1 - back)).astype(np.uint8)
        h = h0.astype(np.float32).copy()
        for s in (0.5, 1.0):
            S = np.diag([s, s, 1]).astype(np.float32)
            Rs = cv2.resize(R, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            Fs = cv2.resize(F, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
            Ms = cv2.resize(mask, None, fx=s, fy=s, interpolation=cv2.INTER_NEAREST)
            hs = S @ h @ np.linalg.inv(S)
            try:
                _, hs = cv2.findTransformECC(Rs, Fs, hs.astype(np.float32), cv2.MOTION_HOMOGRAPHY,
                                             (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), Ms, 5)
            except cv2.error:
                return None
            h = np.linalg.inv(S) @ hs @ S
        return (h / h[2, 2]).astype(np.float64)

    track = {ref: np.eye(3)}
    for direction in (1, -1):
        h, f = np.eye(3), ref + direction
        while f0 <= f <= f1:
            hn = ecc(h, f)
            if hn is None:
                print(f"  frame {f}: ECC did not converge, its neighbour's answer kept")
                hn = h
            track[f] = hn
            h = hn
            f += direction
    frames = sorted(track)
    box = np.float64([[x0, y0], [x1, y0], [x1, y1], [x0, y1]])
    path = np.array([sk.apply_h(track[f], box) for f in frames])           # frames x 4 x 2

    def accel(p):
        return float(np.abs(p[2:] - 2 * p[1:-1] + p[:-2]).max()) if len(p) > 2 else 0.0

    print(f"box corners: largest frame-to-frame acceleration {accel(path):.2f} px as measured; the box's centre travels "
          f"{np.round(path[-1].mean(0) - path[0].mean(0), 2).tolist()} px over frames {frames[0]}-{frames[-1]}, its corners up to "
          f"{np.abs(path[-1] - path[0]).max():.2f} px")
    if a.smooth and len(frames) > a.smooth:
        k = a.smooth | 1
        smooth = savgol_filter(path, k, 3, axis=0, mode="interp")
        print(f"             {accel(smooth):.2f} px smoothed over {k} frames; largest move by the smoothing {np.abs(smooth - path).max():.2f} px")
        path = smooth
        for i, f in enumerate(frames):
            track[f] = cv2.getPerspectiveTransform(box.astype(np.float32), path[i].astype(np.float32)).astype(np.float64)
        track[ref] = track[ref] / track[ref][2, 2]
    if a.write:
        p = Path(a.out).expanduser() if a.out else sk.track_path(m, src)
        if p.is_file() and not a.out:
            bk = p.parent / "before-v3i"
            bk.mkdir(exist_ok=True)
            if not (bk / p.name).exists():
                shutil.copy2(p, bk / p.name)
        d = json.loads(p.read_text()) if p.is_file() else {"take": sk.take_key(src), "ref": ref}
        d["frames"] = {str(f): track[f].tolist() for f in frames}
        d["method"] = (f"v3i: track-wall.py --at {a.at} --box {a.box} --features {a.features} --smooth {a.smooth}: ECC homography of the "
                       "wall's rigid features (brass, surrounds; no glass) to the ref frame, the cast left out, corners smoothed through time")
        p.parent.mkdir(parents=True, exist_ok=True)
        part = p.with_name(p.name + ".part")
        part.write_text(json.dumps(d))
        part.replace(p)
        print("written", p)


if __name__ == "__main__":
    main()
