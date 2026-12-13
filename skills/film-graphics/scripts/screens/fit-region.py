#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""Cut v3c: each set's glass fitted as a REGION, not as an edge ("screens need to feel whole screen space").

    python3 fit-region.py --fit 90.65 [--sets c2r2 ...] [--frame F] [--dry]
    python3 fit-region.py --report 90.65        the score of every set as it stands, nothing written

The fitters of fit-glass.py look for a brightness step along the outline. On the deep CRT walls that step is
shared by the bright reflection at the top of the glass, the black tube surround and the brass, so outlines leaned,
sheared or sat inside the glass, and the hand-set ones drifted. Here the glass is found as what it is: the one
connected patch of blank glass (grey-green, lighter than the black tube surround round it, or darker where the
moment says "edges": "any") that holds the set's centre, its holes (reflections) filled, the cast (the dilated
foreground matte) left out of the count. The outline of screenkit.glass_f (four corners of the glass's quad, corner
radius, bow) is then moved until it covers that patch best (intersection over union, at 2x, anti-aliased), from two
starts (the set as it stands and the patch's own diagonal extremes) and the better kept. A set whose patch is less
than 40 % visible, or whose patch is not a clean blob (it leaks into a neighbour or the brass), is left alone and
named, to be placed from neighbours or by eye. After the fit, a wall's sets share one corner radius and bow (the
median of the whole ones; "one wall, one look") and their corners are fitted once more with that shape held.

Every result is LOOKED AT afterwards (fit-glass.py --overlay AT draws the outline on the plate at
3x and the four corners at 4x). Written sets carry "from": "region" and "iou".
"""

import argparse
import importlib.util
import json
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenkit as sk  # noqa: E402

_spec = importlib.util.spec_from_file_location("fitglass", Path(__file__).resolve().parent / "fit-glass.py")
fg_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fg_mod)


CHROMA = 0.13        # glass is grey-green; the brass and the warm reflections of it are more coloured
REACH = 1.10          # how far past the earlier outline (as a scale of it) a glass patch may reach
VPMIN = 40.0         # the shortest segment that votes for a vanishing point
FRAC = 0.30          # where between the surround and the glass the edge is put (the glass darkens toward its rim)


def model_alpha(c, r, b, aspect, gx, gy):
    hm = sk.unit_h(c)
    inv = np.linalg.inv(hm)
    den = inv[2, 0] * gx + inv[2, 1] * gy + inv[2, 2]
    den = np.where(np.abs(den) < 1e-9, 1e-9, den)
    u = (inv[0, 0] * gx + inv[0, 1] * gy + inv[0, 2]) / den
    v = (inv[1, 0] * gx + inv[1, 1] * gy + inv[1, 2]) / den
    f, _, _ = sk.glass_f(u, v, r, b[0], b[1], aspect)
    w, h = sk.quad_size(c)
    soft = 0.5 * min(w, h) * 2      # f is about 1/(half size) per pixel; one pixel of soft edge at 2x is half a px
    return np.clip((1 - f) * soft + 0.5, 0, 1) * (den > 0)


def segment(rgb, fgm, s, aspect, polarity="light"):
    """The blank glass patch of one set: (mask, weight, box) at 1x over the box round the set, or None."""
    c = np.asarray(s["c"], float)
    w, h = sk.quad_size(c)
    pad = 0.22 * max(w, h) + 8
    x0, y0 = np.floor(c.min(0) - pad).astype(int)
    x1, y1 = np.ceil(c.max(0) + pad).astype(int)
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(sk.W, x1), min(sk.H, y1)
    crop = rgb[y0:y1, x0:x1]
    lum = cv2.GaussianBlur((0.2126 * crop[..., 0] + 0.7152 * crop[..., 1] + 0.0722 * crop[..., 2]).astype(np.float32), (0, 0), 0.8)
    chroma = crop.max(axis=2) - crop.min(axis=2)
    hm = sk.unit_h(c - [x0, y0])
    inner = sk.apply_h(hm, sk.glass_contour(s, 120, 0.55, aspect)).astype(np.int32)
    inmask = np.zeros(lum.shape, np.uint8)
    cv2.fillPoly(inmask, [inner], 1)
    ring_out = sk.apply_h(hm, sk.glass_contour(s, 120, 1.18, aspect)).astype(np.int32)
    ring_in = sk.apply_h(hm, sk.glass_contour(s, 120, 1.02, aspect)).astype(np.int32)
    ring = np.zeros(lum.shape, np.uint8)
    cv2.fillPoly(ring, [ring_out], 1)
    cv2.fillPoly(ring, [ring_in], 0)
    fgc = fgm[y0:y1, x0:x1]
    clear_in = (inmask > 0) & (fgc < 0.1)
    clear_ring = (ring > 0) & (fgc < 0.1) & (chroma < 0.15)
    if clear_in.sum() < 30 or clear_ring.sum() < 30:
        return None
    g = float(np.percentile(lum[clear_in], 25))
    sur = float(np.percentile(lum[clear_ring], 20))
    if polarity == "light":
        if g - sur < 0.015:
            return None
        t = sur + FRAC * (g - sur)
        mask = (lum > t) & (chroma < CHROMA)                          # the brass is never glass
    else:
        if sur - g < 0.015:
            return None
        t = g + (1 - FRAC) * (sur - g)
        mask = (lum < t) & (chroma < CHROMA)
    mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    count, lab, st, _ = cv2.connectedComponentsWithStats(mask, 4)
    if count < 2:
        return None
    best = max(range(1, count), key=lambda k: ((lab == k) & (inmask > 0)).sum())
    blob = (lab == best).astype(np.uint8)
    # fill holes (the reflections are glass): whatever the outside cannot reach from the crop's border
    padded = cv2.copyMakeBorder(1 - blob, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=1)
    ff = np.zeros((padded.shape[0] + 2, padded.shape[1] + 2), np.uint8)
    cv2.floodFill(padded, ff, (0, 0), 0)
    blob = np.maximum(blob, padded[1:-1, 1:-1])
    blob = cv2.morphologyEx(blob, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    # the tube face is convex in any view: spurs (the tube's side catching light) are opened off, and the notches a
    # warm reflection cuts into the edge are filled by the hull
    k = max(5, int(0.12 * min(w, h)) | 1)
    core = cv2.morphologyEx(blob, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
    cnts, _ = cv2.findContours(core, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    if cnts:
        hull = cv2.convexHull(max(cnts, key=cv2.contourArea))
        blob = np.zeros_like(blob)
        cv2.fillPoly(blob, [hull], 1)
    # the glass never reaches far past where the set was drawn before (every earlier outline was within a few pixels
    # of its glass): what leaks further, into the tube's side or a vent, is cut off, so the fit is pushed back
    allowed = np.zeros_like(blob)
    cv2.fillPoly(allowed, [sk.apply_h(hm, sk.glass_contour(s, 160, REACH, aspect)).astype(np.int32)], 1)
    blob = blob * allowed
    weight = (cv2.dilate((fgc > 0.08).astype(np.uint8), np.ones((7, 7), np.uint8)) == 0).astype(np.float32)
    return blob.astype(np.float32), weight, (x0, y0, x1, y1), (g, sur)


def iou(c, r, b, aspect, target, weight, gx, gy):
    a = model_alpha(c, r, b, aspect, gx, gy)
    num = (weight * np.minimum(a, target)).sum()
    den = (weight * np.maximum(a, target)).sum()
    return float(num / max(den, 1e-6))


# ------------------------------------------------------------------------------------------ the wall's perspective

def vanishing_points(rgb, fgm, boxes, hand=None, glass=None):
    """THE SET'S OWN PERSPECTIVE. The brass frames and the cabinets' edges are long straight lines in the wall's
    plane: the near-vertical ones meet at the wall's vertical vanishing point, the near-horizontal ones at its
    horizontal one (either may be at infinity: homogeneous coordinates). Every glass quad is then bounded by two
    lines through each, so its verticals are parallel to the bezel's verticals and its corners are right angles in
    the wall's plane: no shear, no lean. Segments from LSD, inside the boxes round the sets, off the cast, at least
    30 px long; each family is solved by a weighted SVD with outliers (more than 1.5 degrees off) dropped."""
    if hand:
        return np.asarray(hand["v"], float), np.asarray(hand["h"], float), {"hand": True}
    grey = (np.clip(0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2], 0, 1) * 255).astype(np.uint8)
    region = np.zeros(grey.shape, np.uint8)
    for x0, y0, x1, y1 in boxes:
        region[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)] = 1
    lines = cv2.createLineSegmentDetector().detect(grey)[0]
    lines = np.zeros((0, 4)) if lines is None else lines.reshape(-1, 4).astype(float)
    cast = cv2.dilate((fgm > 0.1).astype(np.uint8), np.ones((9, 9), np.uint8))
    if glass is not None:                  # the tube faces are curved: their edges say nothing about the wall's lines
        cast = np.maximum(cast, glass)
    fams = {"v": [], "h": []}
    for x1, y1, x2, y2 in lines:
        dx, dy = x2 - x1, y2 - y1
        length = np.hypot(dx, dy)
        if length < VPMIN:
            continue
        ok = True
        for t in (0.1, 0.5, 0.9):
            px, py = int(x1 + t * dx), int(y1 + t * dy)
            if not (0 <= px < sk.W and 0 <= py < sk.H) or not region[py, px] or cast[py, px]:
                ok = False
        if not ok:
            continue
        if abs(dx) < np.tan(np.radians(25)) * abs(dy):
            fams["v"].append((x1, y1, x2, y2, length))
        elif abs(dy) < np.tan(np.radians(35)) * abs(dx):
            fams["h"].append((x1, y1, x2, y2, length))
    out = {}
    info = {}
    rng = np.random.default_rng(7)

    def residual(vp, a):
        mid = (a[:, :2] + a[:, 2:4]) / 2
        dirs = a[:, 2:4] - a[:, :2]
        to = vp[:2][None, :] - mid * vp[2]
        cosang = np.abs((dirs * to).sum(1)) / (np.linalg.norm(dirs, axis=1) * np.linalg.norm(to, axis=1) + 1e-12)
        return np.degrees(np.arccos(np.clip(cosang, 0, 1)))

    for k, segs in fams.items():
        if len(segs) < 3:
            out[k] = np.array([0.0, 1.0, 0.0]) if k == "v" else np.array([1.0, 0.0, 0.0])
            info[k] = (len(segs), None)
            continue
        a = np.array(segs)
        L = np.cross(np.c_[a[:, :2], np.ones(len(a))], np.c_[a[:, 2:4], np.ones(len(a))])
        L /= np.linalg.norm(L[:, :2], axis=1, keepdims=True)
        # RANSAC: two segments give a candidate; the one most length agrees with (within 0.8 degree) wins
        best, keep = -1.0, None
        prob = a[:, 4] / a[:, 4].sum()
        for _ in range(600):
            i, j = rng.choice(len(a), 2, replace=False, p=prob)
            vp = np.cross(L[i], L[j])
            if not np.isfinite(vp).all() or np.linalg.norm(vp) < 1e-12:
                continue
            vp = vp / np.linalg.norm(vp)
            inl = residual(vp, a) < 0.8
            score = a[inl, 4].sum()
            if score > best:
                best, keep = score, inl
        for _ in range(3):
            _, _, vt = np.linalg.svd(L[keep] * np.sqrt(a[keep, 4])[:, None])
            vp = vt[-1]
            new = residual(vp, a) < 0.8
            if new.sum() < 3:
                break
            keep = new
        out[k] = vp / np.linalg.norm(vp)
        info[k] = (int(keep.sum()), len(a), round(float(a[keep, 4].sum() / a[:, 4].sum()), 2))
    return out["v"], out["h"], info


REF = (640.0, 360.0)   # every set's four lines are named by where they cross x = 640 or y = 360: column- and row-mates share them


def corners_from(p, vv, vh, centre=REF):
    xl, xr, yt, yb = p[:4]
    xc, yc = centre
    left, right = np.cross(vv, [xl, yc, 1.0]), np.cross(vv, [xr, yc, 1.0])
    top, bottom = np.cross(vh, [xc, yt, 1.0]), np.cross(vh, [xc, yb, 1.0])
    pts = [np.cross(left, top), np.cross(right, top), np.cross(right, bottom), np.cross(left, bottom)]
    return np.array([q[:2] / q[2] for q in pts])


def intercepts(c, vv, vh, centre=REF):
    c = np.asarray(c, float)
    xc, yc = centre
    out = []
    for i, j, vp, axis in ((3, 0, vv, 0), (1, 2, vv, 0), (0, 1, vh, 1), (2, 3, vh, 1)):
        m = np.r_[(c[i] + c[j]) / 2, 1.0]
        line = np.cross(vp, m)
        cut = np.cross(line, [0.0, 1.0, -yc] if axis == 0 else [1.0, 0.0, -xc])
        out.append(cut[axis] / cut[2])
    return np.array([out[0], out[1], out[2], out[3]])


def optimise(p0, shape, vv, vh, centre, aspect, grids, shape_free=True):
    """grids: [(target, weight, gx, gy) at 1x, the same at 2x]; coarse steps are scored at 1x, fine ones at 2x."""
    x = np.r_[p0, shape]
    lo = np.r_[np.full(4, -1e5), 0.06, 0.0, 0.0]
    hi = np.r_[np.full(4, 1e5), 0.5, 0.16, 0.16]

    def sc(x, g):
        c = corners_from(x, vv, vh, centre)
        if not np.isfinite(c).all():
            return -1.0
        return iou(c, x[4], x[5:7], aspect, *g)

    moves = [np.eye(7)[i] for i in range(4)] + [np.r_[1, 1, 0, 0, 0, 0, 0], np.r_[0, 0, 1, 1, 0, 0, 0],
                                                 np.r_[-1, 1, 0, 0, 0, 0, 0], np.r_[0, 0, -1, 1, 0, 0, 0]]
    smoves = [np.eye(7)[i] for i in (4, 5, 6)] if shape_free else []
    best = None
    for step, sstep in ((4, 0.04), (2, 0.02), (1, 0.01), (0.5, 0.005), (0.25, 0.0025)):
        g = grids[0] if step >= 1 else grids[1]
        best = sc(x, g)
        for _ in range(12):
            moved = False
            for d, size in [(m, step) for m in moves] + [(m, sstep) for m in smoves]:
                for sign in (1, -1):
                    y = np.clip(x + sign * size * d, lo, hi)
                    v = sc(y, g)
                    if v > best + 1e-6:
                        x, best, moved = y, v, True
                        break
            if not moved:
                break
    return x[:4], float(x[4]), [float(x[5]), float(x[6])], best


def prepare(rgb, fgm, s, aspect, pol):
    seg_ = segment(rgb, fgm, s, aspect, pol)
    if seg_ is None and pol == "light":
        seg_ = segment(rgb, fgm, s, aspect, "dark")
    if seg_ is None:
        return None
    blob, weight, box, gs = seg_
    x0, y0, x1, y1 = box
    grids = []
    for z in (1, 2):
        gx, gy = np.meshgrid(x0 + (np.arange((x1 - x0) * z) + 0.5) / z, y0 + (np.arange((y1 - y0) * z) + 0.5) / z)
        target = cv2.resize(blob, (gx.shape[1], gx.shape[0]), interpolation=cv2.INTER_LINEAR)
        wt = cv2.resize(weight, (gx.shape[1], gx.shape[0]), interpolation=cv2.INTER_NEAREST)
        grids.append((target, wt, gx, gy))
    vis = float((blob * weight).sum() / max(blob.sum(), 1))
    return blob, box, grids, vis, gs


def fit_moment(plan, edit, at, names=None, frame=None, dry=False, report=False):
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    f = moment["ref"] if frame is None else frame
    rgb = fg_mod.plate(seg, f)
    fgm = fg_mod.matte_or_zero(moment, seg["source"], f)
    track = sk.load_track(moment, seg["source"])
    move = track.get(f, np.eye(3)) if track else np.eye(3)
    back = np.linalg.inv(move)
    aspect = moment.get("aspect", 4 / 3)
    pol = "dark" if moment.get("edges") == "any" else "light"
    resolved = sk.resolve_sets(moment)
    now_c = {n: sk.apply_h(move, s0["c"]) for n, s0 in resolved.items()}
    # one or more planes: "planes": {"name": {"sets": [...], "vp": {"v": [..], "h": [..]}, "skip": [...]}}; default one
    planes = moment.get("planes") or {"wall": {"sets": list(resolved)}}
    skip = set(moment.get("regionSkip", []))
    results, placed = {}, {}
    for pname, pl in planes.items():
        members = [n for n in pl["sets"] if n in resolved and n not in skip]
        boxes = []
        for n in members:
            c = now_c[n]
            w, h = sk.quad_size(c)
            boxes.append((*(c.min(0) - 0.3 * max(w, h)), *(c.max(0) + 0.3 * max(w, h))))
        glass = np.zeros((sk.H, sk.W), np.uint8)
        for n in members:
            cv2.fillPoly(glass, [sk.apply_h(sk.unit_h(now_c[n]), sk.glass_contour(resolved[n], 120, 0.92, aspect)).astype(np.int32)], 1)
        vv, vh, info = vanishing_points(rgb, fgm, boxes, pl.get("vp"), glass)
        print(f"  plane {pname}: vertical VP {np.round(vv / (vv[2] if abs(vv[2]) > 1e-9 else 1), 1).tolist()}, "
              f"horizontal VP {np.round(vh / (vh[2] if abs(vh[2]) > 1e-9 else 1), 1).tolist()} {info}")
        mine = {}
        for name in members:
            s0 = resolved[name]
            s = {"c": now_c[name].tolist(), "r": s0["r"], "b": s0["b"]}
            prep = prepare(rgb, fgm, s, aspect, pol)
            if prep is None:
                print(f"  {name}: no clear glass patch")
                continue
            blob, box, grids, vis, (g, sur) = prep
            now = iou(np.asarray(s["c"]), s["r"], s["b"], aspect, *grids[1])
            if report:
                print(f"  {name}: iou {now:.3f} as it stands (visible {vis:.0%}, glass {g:.3f} surround {sur:.3f})")
                continue
            if vis < 0.40 or (names and name not in names):
                print(f"  {name}: {'only %d%% of its glass shows' % (100 * vis) if vis < 0.4 else 'not asked'} (iou {now:.3f})")
                continue
            p_now = intercepts(now_c[name], vv, vh)
            ys, xs = np.nonzero(blob)
            bx0, by0 = box[0], box[1]
            ctr = np.r_[xs.mean() + bx0, ys.mean() + by0]
            q = np.array([[xs.min() + bx0 - 1, ys.min() + by0 - 1], [xs.max() + bx0 + 2, ys.min() + by0 - 1],
                          [xs.max() + bx0 + 2, ys.max() + by0 + 2], [xs.min() + bx0 - 1, ys.max() + by0 + 2]], float)
            p_blob = intercepts(q, vv, vh)
            cands = [optimise(p_now, [s["r"], *s["b"]], vv, vh, REF, aspect, grids),
                     optimise(p_blob, [0.25, 0.04, 0.04], vv, vh, REF, aspect, grids)]
            size0 = float(blob.sum())
            cands = [t for t in cands if 0.75 < np.prod(sk.quad_size(corners_from(t[0], vv, vh))) * 0.85 / max(size0, 1) / max(vis, 0.4) ** 0 < 1.9]
            if not cands:
                print(f"  {name}: the fit ran away from its glass patch (left for the grid; look at it)")
                continue
            pp, r, b, sc = max(cands, key=lambda t: t[3])
            mine[name] = dict(p=pp, r=r, b=b, sc=sc, now=now, vis=vis, grids=grids, ctr=ctr)
            print(f"  {name}: iou {now:.3f} -> {sc:.3f} (visible {vis:.0%}), r {r:.3f}, b [{b[0]:.3f}, {b[1]:.3f}]")
        if report:
            continue
        # one wall, one shape
        whole = [v for v in mine.values() if v["vis"] > 0.9 and v["sc"] > 0.90]
        if whole and not pl.get("shapeFree"):
            r = float(np.median([v["r"] for v in whole]))
            b = [float(np.median([v["b"][0] for v in whole])), float(np.median([v["b"][1] for v in whole]))]
            print(f"  plane {pname}: the wall's shape r {r:.3f}, b [{b[0]:.3f}, {b[1]:.3f}] from {len(whole)} sets")
            for n, v in mine.items():
                p2, _, _, sc2 = optimise(v["p"], [r, *b], vv, vh, REF, aspect, v["grids"], shape_free=False)
                print(f"    {n}: with the wall's shape {sc2:.3f} (own {v['sc']:.3f})")
                v.update(p=p2, r=r, b=b, sc=sc2)
        else:
            r, b = (float(np.median([v["r"] for v in mine.values()])), [float(np.median([v["b"][k] for v in mine.values()])) for k in (0, 1)]) if mine else (0.25, [0.1, 0.1])
        # THE GRID: a set that could not be fitted (behind the cast, or too little of it shows) takes its two vertical
        # lines from a fitted set of the same column and its two horizontal lines from one of the same row (the
        # lines through the vanishing points are shared along a column or row); with no mate, its own quad is only
        # squared to the wall's perspective
        for name in members:
            if name in mine or (names and name not in names):
                continue
            p_own = intercepts(now_c[name], vv, vh)
            w_own = p_own[1] - p_own[0]
            h_own = p_own[3] - p_own[2]
            pc = p_own.copy()
            col = [v["p"] for v in mine.values() if abs((v["p"][0] + v["p"][1]) / 2 - (p_own[0] + p_own[1]) / 2) < 0.35 * w_own]
            row = [v["p"] for v in mine.values() if abs((v["p"][2] + v["p"][3]) / 2 - (p_own[2] + p_own[3]) / 2) < 0.35 * h_own]
            if col:
                pc[0], pc[1] = np.median([c_[0] for c_ in col]), np.median([c_[1] for c_ in col])
            if row:
                pc[2], pc[3] = np.median([r_[2] for r_ in row]), np.median([r_[3] for r_ in row])
            placed[name] = dict(p=pc, r=r, b=b, how=f"column from {len(col)}, row from {len(row)}")
            print(f"  {name}: placed on the grid ({placed[name]['how']})")
        for n, v in mine.items():
            results[n] = v
        for n in placed:
            placed[n].update(vv=vv, vh=vh)
        for n in mine:
            results[n].update(vv=vv, vh=vh)
    if report or dry:
        return results
    for name, v in list(results.items()) + list(placed.items()):
        if "sc" in v and v["sc"] < v["now"] - 0.005:
            print(f"  {name}: kept as it was ({v['now']:.3f} > {v['sc']:.3f})")
            continue
        c = corners_from(v["p"], v["vv"], v["vh"])
        c_ref = sk.apply_h(back, c)
        old = moment["sets"].get(name, {})
        keep = {k: val for k, val in old.items() if k not in ("c", "r", "b", "like", "via", "steps", "d", "from", "iou", "hand")}
        moment["sets"][name] = {**keep, "c": [[round(float(a), 1), round(float(bb), 1)] for a, bb in c_ref],
                                "r": round(v["r"], 3), "b": [round(v["b"][0], 3), round(v["b"][1], 3)],
                                "from": "region" if "sc" in v else "region-grid"}
        if "sc" in v:
            moment["sets"][name]["iou"] = round(v["sc"], 3)
    return results



def cluster(values, gap):
    order = np.argsort(values)
    groups, cur = [], [order[0]]
    for i, j in zip(order, order[1:]):
        if values[j] - values[i] > gap:
            groups.append(cur)
            cur = []
        cur.append(j)
    groups.append(cur)
    lab = np.zeros(len(values), int)
    for g, idx in enumerate(groups):
        lab[idx] = g
    return lab


def fit_joint(plan, edit, at, frame=None, dry=False, members=None, start=None, vp=None, regular_flag=False, no_snap=False):
    """THE WALL AS ONE THING (v3c). Every set of the wall is bounded by lines through the wall's two vanishing points,
    and the sets of one column share their two vertical lines, the sets of one row their two horizontal ones; the
    glass shape (corner radius, bow) is one for the wall. All of it is moved together until the outlines cover the
    visible glass patches best (one intersection over union summed over every set), so a set half hidden behind
    the cast is held by its column and row, and no set can lean, shear or swell on its own. Columns and rows are
    found from the sets' present quads ("start": another plan to start from)."""
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    f = moment["ref"] if frame is None else frame
    rgb = fg_mod.plate(seg, f)
    fgm = fg_mod.matte_or_zero(moment, seg["source"], f)
    track = sk.load_track(moment, seg["source"])
    move = track.get(f, np.eye(3)) if track else np.eye(3)
    back = np.linalg.inv(move)
    aspect = moment.get("aspect", 4 / 3)
    pol = "dark" if moment.get("edges") == "any" else "light"
    base = start or moment
    resolved = sk.resolve_sets(base)
    names = [n for n in (members or resolved) if n in resolved]
    now_c = {n: sk.apply_h(move, resolved[n]["c"]) for n in names}
    boxes, glass = [], np.zeros((sk.H, sk.W), np.uint8)
    for n in names:
        c = now_c[n]
        w, h = sk.quad_size(c)
        boxes.append((*(c.min(0) - 0.3 * max(w, h)), *(c.max(0) + 0.3 * max(w, h))))
        cv2.fillPoly(glass, [sk.apply_h(sk.unit_h(c), sk.glass_contour(resolved[n], 120, 0.92, aspect)).astype(np.int32)], 1)
    vv, vh, info = vanishing_points(rgb, fgm, boxes, vp, glass)
    print(f"  joint {at}: vertical VP {np.round(vv / (vv[2] if abs(vv[2]) > 1e-9 else 1), 1).tolist()}, "
          f"horizontal VP {np.round(vh / (vh[2] if abs(vh[2]) > 1e-9 else 1), 1).tolist()} {info}")
    P = {n: intercepts(now_c[n], vv, vh) for n in names}
    widths = np.array([P[n][1] - P[n][0] for n in names])
    heights = np.array([P[n][3] - P[n][2] for n in names])
    import re
    cells = {}
    for n in names:
        m1, m2 = re.fullmatch(r"c(m?\d)r(\d)", n), re.fullmatch(r"r(\d)c(m?\d)", n)
        if m1:
            cells[n] = (m1.group(1), m1.group(2))
        elif m2:
            cells[n] = (m2.group(2), m2.group(1))
    if len(cells) == len(names):           # the names say the cell (cm is the column left of c0)
        ci = {k: i for i, k in enumerate(sorted({c for c, _ in cells.values()}, key=lambda v: -1 if v.startswith("m") else int(v)))}
        ri = {k: i for i, k in enumerate(sorted({r for _, r in cells.values()}, key=int))}
        col = np.array([ci[cells[n][0]] for n in names])
        row = np.array([ri[cells[n][1]] for n in names])
    else:
        col = cluster(np.array([(P[n][0] + P[n][1]) / 2 for n in names]), 0.5 * np.median(np.abs(widths)))
        row = cluster(np.array([(P[n][2] + P[n][3]) / 2 for n in names]), 0.5 * np.median(np.abs(heights)))
    tbl = moment.get("cells") or base.get("cells")
    if tbl:                                # a hand table wins: {"set": [column, row]}
        col = np.array([tbl[n][0] for n in names])
        row = np.array([tbl[n][1] for n in names])
        col, row = col - col.min(), row - row.min()
    ncol, nrow = col.max() + 1, row.max() + 1
    x = []
    for k in range(ncol):
        idx = [i for i in range(len(names)) if col[i] == k]
        x += [np.median([P[names[i]][0] for i in idx]), np.median([P[names[i]][1] for i in idx])]
    for k in range(nrow):
        idx = [i for i in range(len(names)) if row[i] == k]
        x += [np.median([P[names[i]][2] for i in idx]), np.median([P[names[i]][3] for i in idx])]
    shape = [float(np.median([resolved[n]["r"] for n in names])), float(np.median([resolved[n]["b"][0] for n in names])),
             float(np.median([resolved[n]["b"][1] for n in names]))]
    x = np.r_[x, shape]
    nlines = 2 * ncol + 2 * nrow
    print(f"  joint {at}: {len(names)} sets in {ncol} columns and {nrow} rows: "
          + ", ".join(f"{n} c{col[i]}r{row[i]}" for i, n in enumerate(names)))
    preps = {}
    for i, n in enumerate(names):
        pr = prepare(rgb, fgm, {"c": now_c[n].tolist(), "r": resolved[n]["r"], "b": resolved[n]["b"]}, aspect, pol)
        if pr is not None and pr[3] > 0.15:
            preps[n] = pr
    print(f"  joint {at}: glass patches for {len(preps)} of {len(names)} sets: {sorted(set(names) - set(preps))} have none")

    regular = bool(regular_flag)
    if regular:
        # A REGULAR, NEAR-FRONTAL WALL: every column the same width at the same pitch, every row the same height at
        # the same pitch (six numbers for the whole wall), so the rows the cast hides follow the ones that show
        L = x[:nlines]
        k = np.arange(ncol)
        pa = np.polyfit(k, L[0:2 * ncol:2], 1) if ncol > 1 else [0.0, L[0]]
        pw = np.median(L[1:2 * ncol:2] - L[0:2 * ncol:2])
        kr = np.arange(nrow)
        pb = np.polyfit(kr, L[2 * ncol::2], 1) if nrow > 1 else [0.0, L[2 * ncol]]
        ph = np.median(L[2 * ncol + 1::2] - L[2 * ncol::2])
        x = np.r_[pa[1], pa[0], pw, pb[1], pb[0], ph, x[nlines:]]
        nlines_full, nlines = nlines, 6

    def lines_of(x):
        if not regular:
            return x
        a, pc, w, b, pr, h = x[:6]
        out = []
        for k_ in range(ncol):
            out += [a + k_ * pc, a + k_ * pc + w]
        for k_ in range(nrow):
            out += [b + k_ * pr, b + k_ * pr + h]
        return np.r_[out, x[6:]]

    def quad(x, i):
        x = lines_of(x)
        p = np.r_[x[2 * col[i]], x[2 * col[i] + 1], x[2 * ncol + 2 * row[i]], x[2 * ncol + 2 * row[i] + 1]]
        return corners_from(p, vv, vh)

    def parts(x, i, z):
        n = names[i]
        target, wt, gx, gy = preps[n][2][z]
        c = quad(x, i)
        if not np.isfinite(c).all():
            return 0.0, 1e9
        a = model_alpha(c, x[-3], x[-2:], aspect, gx, gy)
        return float((wt * np.minimum(a, target)).sum()), float((wt * np.maximum(a, target)).sum())

    def total(x, z, cache=None, only=None):
        num = den = 0.0
        out = {}
        for i, n in enumerate(names):
            if n not in preps:
                continue
            if cache is not None and only is not None and i not in only:
                a, b_ = cache[i]
            else:
                a, b_ = parts(x, i, z)
            out[i] = (a, b_)
            # every set counts alike, whatever its size on the picture
            num += a / max(preps[n][2][z][1].sum(), 1)
            den += b_ / max(preps[n][2][z][1].sum(), 1)
        return num / max(den, 1e-9), out

    def users(j):
        if regular or j >= nlines:
            return set(range(len(names)))
        if j < 2 * ncol:
            return {i for i in range(len(names)) if col[i] == j // 2}
        return {i for i in range(len(names)) if row[i] == (j - 2 * ncol) // 2}

    lo = np.r_[np.full(nlines, -1e5), 0.06, 0.0, 0.0]
    hi = np.r_[np.full(nlines, 1e5), 0.5, 0.16, 0.16]
    # A LINE THAT NOTHING SHOWS IS NOT MOVED: where the cast hides a side in every set that uses it, the fit has
    # nothing to hold it and it would swell under the matte; it stays where the sets were before
    cast = cv2.dilate((fgm > 0.1).astype(np.uint8), np.ones((7, 7), np.uint8))
    frozen = []
    side_of = {0: (3, 0), 1: (1, 2), 2: (0, 1), 3: (2, 3)}      # left, right, top, bottom: corner pairs
    for j in ([] if regular else range(nlines)):
        seen = tot = 0
        k = 0 if j < 2 * ncol and j % 2 == 0 else 1 if j < 2 * ncol else 2 if j % 2 == 0 else 3
        for i in users(j):
            if names[i] not in preps:
                continue
            c = quad(x, i)
            a_, b2 = side_of[k]
            for t in np.linspace(0.15, 0.85, 15):
                q = c[a_] + t * (c[b2] - c[a_])
                xi, yi = int(round(q[0])), int(round(q[1]))
                tot += 1
                if 0 <= xi < sk.W and 0 <= yi < sk.H and not cast[yi, xi]:
                    seen += 1
        if tot == 0 or seen / tot < 0.5:
            frozen.append(j)
    if frozen:
        print(f"  joint {at}: {len(frozen)} of {nlines} lines held (hidden): {frozen}")
    before = None
    for step, sstep in ((4, 0.04), (2, 0.02), (1, 0.01), (0.5, 0.005), (0.25, 0.0025)):
        z = 0 if step >= 1 else 1
        best, cache = total(x, z)
        if before is None:
            before = best
        for _ in range(15):
            moved = False
            for j in range(len(x)):
                if j in frozen:
                    continue
                size = step if j < nlines else sstep
                for sign in (1, -1):
                    y = x.copy()
                    y[j] = np.clip(y[j] + sign * size, lo[j], hi[j])
                    v, c2 = total(y, z, cache, users(j))
                    if v > best + 1e-7:
                        x, best, cache, moved = y, v, c2, True
                        break
            if not moved:
                break
    print(f"  joint {at}: score {before:.3f} -> {best:.3f}, shape r {x[-3]:.3f} b [{x[-2]:.3f}, {x[-1]:.3f}]")
    # THE EDGE HAS THE LAST WORD. The patch can leak a few pixels into a grey vent or the tube's side; so each line
    # is then moved (at most 4 px: further, a reflection inside the glass wins) to where the plate steps down hardest from glass to surround along the straight
    # middle of the sides it bounds (the bow is nil there), on the parts of them that show
    if not regular and not no_snap:
        lum = cv2.GaussianBlur((0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]).astype(np.float32), (0, 0), 1.0)
        dark_glass = pol == "dark"
        side_of = {0: (3, 0), 1: (1, 2), 2: (0, 1), 3: (2, 3)}
        moved = []
        for j in range(nlines):
            if j in frozen:
                continue
            k = 0 if j < 2 * ncol and j % 2 == 0 else 1 if j < 2 * ncol else 2 if j % 2 == 0 else 3
            best_d, best_v = 0.0, None
            for d in np.arange(-4, 4.01, 0.5):
                y = x.copy()
                y[j] += d
                vals = []
                for i in users(j):
                    if names[i] not in preps:
                        continue
                    c = quad(y, i)
                    a_, b2 = side_of[k]
                    ctr = c.mean(0)
                    for t in np.linspace(0.3, 0.7, 13):
                        q = c[a_] + t * (c[b2] - c[a_])
                        nrm = q - ctr
                        tang = c[b2] - c[a_]
                        nn = np.array([tang[1], -tang[0]]) / max(np.linalg.norm(tang), 1e-6)
                        if np.dot(nn, nrm) < 0:
                            nn = -nn
                        pin, pout = q - 2.0 * nn, q + 2.0 * nn
                        ok = all(0 <= v[0] < sk.W - 1 and 0 <= v[1] < sk.H - 1 and not cast[int(v[1]), int(v[0])] for v in (pin, pout))
                        if ok:
                            step = lum[int(pin[1]), int(pin[0])] - lum[int(pout[1]), int(pout[0])]
                            vals.append(-step if dark_glass else step)
                if len(vals) < 4:
                    best_v = None
                    break
                v = float(np.mean(vals)) - 0.0015 * abs(d)
                if best_v is None or v > best_v:
                    best_d, best_v = d, v
            if best_v is not None and best_d != 0:
                x[j] += best_d
                moved.append(f"{j}:{best_d:+.1f}")
        if moved:
            print(f"  joint {at}: lines snapped to the plate's edge: " + ", ".join(moved))
    per = {}
    for i, n in enumerate(names):
        if n in preps:
            a, b_ = parts(x, i, 1)
            per[n] = a / max(b_, 1e-9)
    print("  joint per set: " + ", ".join(f"{n} {v:.3f}" for n, v in per.items()))
    if dry:
        return x
    for i, n in enumerate(names):
        c_ref = sk.apply_h(back, quad(x, i))
        old = moment["sets"].get(n, {})
        keep = {k: v for k, v in old.items() if k not in ("c", "r", "b", "like", "via", "steps", "d", "from", "iou", "hand")}
        moment["sets"][n] = {**keep, "c": [[round(float(a), 1), round(float(b_), 1)] for a, b_ in c_ref],
                             "r": round(float(x[-3]), 3), "b": [round(float(x[-2]), 3), round(float(x[-1]), 3)],
                             "from": "joint", "cell": [int(col[i]), int(row[i])]}
        if n in per:
            moment["sets"][n]["iou"] = round(per[n], 3)
    moment["shape"] = [round(float(x[-3]), 3), round(float(x[-2]), 3), round(float(x[-1]), 3)]
    return x


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=sk.PROJECT_HELP)
    ap.add_argument("--fit", nargs="+", type=float)
    ap.add_argument("--report", nargs="+", type=float)
    ap.add_argument("--sets", nargs="*")
    ap.add_argument("--frame", type=int)
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--joint", nargs="+", type=float, help="fit each wall as one thing (columns and rows share lines)")
    ap.add_argument("--members", nargs="*", help="with --joint: only these sets are the wall")
    ap.add_argument("--regular", action="store_true", help="with --joint: a regular near-frontal wall (equal pitch and size)")
    ap.add_argument("--from-old", help="with --joint: start from this plan's quads (the checkpoint)")
    ap.add_argument("--save-to", help="write each fitted moment's sets to DIR/<at>.json instead of the plan (parallel runs)")
    ap.add_argument("--apply", help="merge DIR/<at>.json files (from --save-to) into the plan")
    a = ap.parse_args()
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    plan = fg_mod.read_plan()
    for at in a.report or []:
        print(f"report {at}")
        fit_moment(plan, edit, at, a.sets, a.frame, report=True)
    for at in a.fit or []:
        print(f"fit {at}", flush=True)
        fit_moment(plan, edit, at, a.sets, a.frame, dry=a.dry)
        if a.save_to:
            out = Path(a.save_to)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{at}.json").write_text(json.dumps(sk.find_moment(plan, at)["sets"], indent=1))
        elif not a.dry:
            fg_mod.save_plan(plan)
    for at in a.joint or []:
        print(f"joint {at}", flush=True)
        start = sk.find_moment(json.loads(Path(a.from_old).read_text()), at) if a.from_old else None
        m = sk.find_moment(plan, at)
        fit_joint(plan, edit, at, a.frame, a.dry, a.members, start, (m.get("planes") or {}).get("wall", {}).get("vp"),
                  a.regular or bool(m.get("regular")))
        if a.save_to:
            out = Path(a.save_to)
            out.mkdir(parents=True, exist_ok=True)
            (out / f"{at}.json").write_text(json.dumps(m["sets"], indent=1))
        elif not a.dry:
            fg_mod.save_plan(plan)
    if a.apply:
        for path in sorted(Path(a.apply).glob("*.json")):
            at = float(path.stem)
            sk.find_moment(plan, at)["sets"] = json.loads(path.read_text())
            print(f"applied {at}")
        fg_mod.save_plan(plan)


if __name__ == "__main__":
    main()
