#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""Glass geometry for the screens pass: the true outline of every set, and the camera's move across the wall.

    python3 fit-glass.py --seed 11.4 20.69     start a moment of the screens plan from the rough pass
                                                            (the sets its plays name, as straight quads, and the plays)
    python3 fit-glass.py --fit 11.4 [--sets L R]
                                                            fit the rounded tube shape of each set (corners, corner
                                                            radius, bow of the edges) to the plate at the moment's
                                                            ref frame and write it back
    python3 fit-glass.py --overlay 11.4       draw every outline over the ref frame, whole and per
                                                            set at 3x, into CACHE/geom/ FOR THE EYE
    python3 fit-glass.py --track 11.4         follow the wall through the segment (features on the
                                                            wall, never on the cast) and write a homography per take
                                                            frame to CACHE/tracks/; sets "camera"

THE FIT. A set's glass is a little lighter than the black bezel round it. The outline (see screenkit.glass_f) is
moved until the picture is as much lighter just inside it than just outside it as it can be, all the way round;
points under the foreground matte (make-mattes.py) do not count, so a set half behind someone is fitted on the
half that shows. Each corner may move at most 14 px from its seed. A set with less than 35 % of its edge showing is
left as it is: place it from its neighbours ("like"/"via" in the plan) and look. Nothing here is trusted until the
overlay has been looked at: a glass that is as dark as its bezel (K050) is set by hand.

THE TRACK. Corner features are found at the ref frame on the wall round the sets (cabinets, brass frames), outside
the dilated matte, and followed to every frame of the segment with pyramidal Lucas-Kanade, checked forward and back;
a RANSAC homography per frame carries the outlines. When no corner of the wall moves 0.4 px over the segment the
camera is "static" and no track is used.

CPU only; a fit takes about a second a set, a track about 0.05 s a frame.
"""

import argparse
import json
import os
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenkit as sk  # noqa: E402

ROUGH = sk.ROUGH
GEOM = sk.CACHE / "geom"


def save_plan(plan):
    out = {k: v for k, v in plan.items() if k != "look"}
    if plan.get("lookOverrides"):
        out["look"] = plan["lookOverrides"]
    lines = ["{", ' "note": ' + json.dumps(out.get("note", []), ensure_ascii=False, indent=1).replace("\n", "\n ") + ",",
             ' "tapes": {']
    tapes = list(out.get("tapes", {}).items())
    lines += [f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}{',' if i < len(tapes) - 1 else ''}"
              for i, (k, v) in enumerate(tapes)]
    lines += [" },", ' "moments": [']
    moments = sorted(out.get("moments", []), key=lambda m: m["at"])
    for i, m in enumerate(moments):
        lines.append("  {")
        keys = list(m)
        for j, k in enumerate(keys):
            end = "," if j < len(keys) - 1 else ""
            v = m[k]
            if k in ("sets", "dark") and v:
                lines.append(f'   "{k}": {{')
                names = list(v)
                lines += [f"    {json.dumps(s)}: {json.dumps(v[s], ensure_ascii=False)}{',' if q < len(names) - 1 else ''}"
                          for q, s in enumerate(names)]
                lines.append(f"   }}{end}")
            elif k == "plays" and v:
                lines.append('   "plays": [')
                lines += [f"    {json.dumps(p, ensure_ascii=False)}{',' if q < len(v) - 1 else ''}" for q, p in enumerate(v)]
                lines.append(f"   ]{end}")
            else:
                lines.append(f"   {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}{end}")
        lines.append("  }" + ("," if i < len(moments) - 1 else ""))
    lines += [" ]" + ("," if "look" in out else "")]
    if "look" in out:                    # the plan's look overrides were dropped on every save before 12 Dec 2026
        lines.append(' "look": ' + json.dumps(out["look"], ensure_ascii=False))
    lines += ["}"]
    text = "\n".join(lines) + "\n"
    json.loads(text)
    part = sk.PLAN.with_name(f".{sk.PLAN.name}.{os.getpid()}.part")
    part.write_text(text, encoding="utf-8")
    os.replace(part, sk.PLAN)


def read_plan():
    if sk.PLAN.is_file():
        plan = json.loads(sk.PLAN.read_text(encoding="utf-8"))
        if "look" in plan:
            plan["lookOverrides"] = plan.pop("look")
        return plan
    return {"note": [], "tapes": {}, "moments": []}


def rough_sets(moment):
    sets = dict(moment.get("measured", {}).get("sets", {}))
    sets.update(moment.get("hand", {}).get("sets", {}))
    out = {}
    for name, s in sets.items():
        if s and "like" in s:
            out[name] = [[x + s.get("dx", 0), y + s.get("dy", 0)] for x, y in sets[s["like"]]["c"]]
        elif s:
            out[name] = s["c"]
    return out


def seed(plan, edit, times, every=False):
    rough = json.loads(ROUGH.read_text(encoding="utf-8"))
    for at in times:
        seg = sk.segment_at(edit, at)
        old = next(m for m in rough["moments"] if abs(m["at"] - at) < 1e-6)
        if sk.find_moment(plan, at):
            print(f"{at}: already in the plan, left alone")
            continue
        sets = rough_sets(old)
        used = []
        for play in old.get("plays", []):
            names = sorted(sets) if play["sets"] == "*" else [play["sets"]] if isinstance(play["sets"], str) else play["sets"]
            used += [n for n in names if n not in used]
            plan["tapes"][play["tape"]] = rough["tapes"][play["tape"]]
        if every:       # every measured shape that could be a set (buttons and keys are smaller); the eye sorts them
            for n, c in sets.items():
                w, h = sk.quad_size(c)
                if n not in used and w >= 22 and h >= 16 and 0.7 < w / h < 2.6:
                    used.append(n)
        plan["moments"].append({
            "at": seg["in"], "out": seg["out"], "take": old["take"], "ref": sk.segment_indices(seg)[0], "aspect": 1.3333,
            "camera": "static", "matte": {"model": "lite"},
            "sets": {n: {"c": [[round(x, 1), round(y, 1)] for x, y in sets[n]], "r": 0.22, "b": [0.05, 0.06]} for n in used},
            "plays": [{**p, "sets": [p["sets"]] if isinstance(p["sets"], str) and p["sets"] != "*" else p["sets"]}
                      for p in old.get("plays", [])],
            "dark": {}})
        print(f"{at}: {old['take']}, {len(used)} sets seeded")


def plate(seg, f):
    raw = sk.decode_take_yuv(seg["source"], f, f)[0]
    return sk.yuv_to_rgb(raw)


def luma(rgb):
    return (0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]).astype(np.float32) * 255


def sample(img, pts):
    return cv2.remap(img, pts[:, 0].astype(np.float32).reshape(-1, 1), pts[:, 1].astype(np.float32).reshape(-1, 1),
                     cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=-1).ravel()


SIDES = None


def side_gain(diff, ok, n):
    """A glass that is DARKER than its bezel (the big oblique sets) has an edge too: per side of the outline, how
    consistently the picture steps one way across it, whichever way."""
    global SIDES
    if SIDES is None or len(SIDES[0]) != n:
        ang = (np.arange(n) + 0.5) / n * 360
        SIDES = [((ang >= lo) | (ang < hi)) if lo > hi else ((ang >= lo) & (ang < hi))
                 for lo, hi in ((315, 45), (45, 135), (135, 225), (225, 315))]
    total = 0.0
    for side in SIDES:
        pick = side & ok
        if pick.sum() >= 4:
            total += abs(float(diff[pick].mean())) * pick.sum()
    return total / max(ok.sum(), 1)


def fit_set(lum, grad, fg, s, aspect, reach=14.0, shape=None, rigid=False, anyway=False):
    """Returns (set, score, share of the edge that shows). shape (r, bx, by): held, only the corners move."""
    seed_c = np.asarray(s["c"], float)
    w, h = sk.quad_size(seed_c)
    delta = 2.0 / (0.5 * min(w, h))
    n = 240

    def score(x):
        c = seed_c + x[:8].reshape(4, 2)
        cand = {"r": x[8], "b": [x[9], x[10]]}
        hmat = sk.unit_h(c)
        cont = sk.glass_contour(cand, n, 1.0, aspect)
        pin, pout = sk.apply_h(hmat, cont * (1 - delta)), sk.apply_h(hmat, cont * (1 + delta))
        lin, lout = sample(lum, pin), sample(lum, pout)
        ok = (lin >= 0) & (lout >= 0) & (sample(fg, pin) < 0.1) & (sample(fg, pout) < 0.1)
        if ok.sum() < 0.35 * n:
            return -9.0, ok.mean()
        on = sample(grad, sk.apply_h(hmat, cont))
        diff = np.clip(lin - lout, -30, 30)
        step = side_gain(diff, ok, n) if anyway else diff[ok].mean()
        gain = step / 30 + 0.5 * np.minimum(on[ok], 14).mean() / 14
        over = np.maximum(np.abs(x[:8]) - reach, 0)
        return gain - 0.02 * (over ** 2).sum(), ok.mean()

    x = np.zeros(11)
    x[8], x[9], x[10] = shape if shape else (s.get("r", 0.22), *s.get("b", [0.05, 0.06]))
    best, shown = score(x)
    if best < -8:
        return s, None, shown
    moves = []
    for i in range(8):
        d = np.zeros(11)
        d[i] = 1
        moves.append(d)
    for axis in (0, 1):                       # the whole set, and each edge (two corners together)
        d = np.zeros(11)
        d[axis:8:2] = 1
        moves.append(d)
    for a, b, axis in ((0, 1, 1), (2, 3, 1), (0, 3, 0), (1, 2, 0)):
        d = np.zeros(11)
        d[2 * a + axis] = d[2 * b + axis] = 1
        moves.append(d)
    shape_dirs = []
    for i in (8, 9, 10):
        d = np.zeros(11)
        d[i] = 1
        shape_dirs.append(d)
    shape_moves = [] if shape else shape_dirs
    lim_lo = np.r_[np.full(8, -99.0), 0.10, 0.0, 0.0]
    lim_hi = np.r_[np.full(8, 99.0), 0.45, 0.14, 0.14]
    for step, sstep in ((4, 0.06), (2, 0.03), (1, 0.015), (0.5, 0.008), (0.25, 0.004)):
        for _ in range(6):
            moved = False
            # single corners only move in the fine passes: at coarse steps they chase other edges and skew the set
            for d, size in [(m, step) for m in (moves[8:] if rigid or step > 1 else moves)] + [(m, sstep) for m in shape_moves]:
                for sign in (1, -1):
                    y = np.clip(x + sign * size * d, lim_lo, lim_hi)
                    val, _ = score(y)
                    if val > best + 1e-5:
                        x, best, moved = y, val, True
                        break
            if not moved:
                break
    c = seed_c + x[:8].reshape(4, 2)
    return ({"c": [[round(float(a), 1), round(float(b), 1)] for a, b in c], "r": round(float(x[8]), 3),
             "b": [round(float(x[9]), 3), round(float(x[10]), 3)]}, best, shown)


def square(plan, at):
    """A frontal wall: every seed quad becomes its upright bounding box (the detector's quads lean)."""
    moment = sk.find_moment(plan, at)
    for name, s in moment["sets"].items():
        if "c" in s and not s.get("hand"):
            c = np.asarray(s["c"], float)
            (x0, y0), (x1, y1) = c.min(0), c.max(0)
            s["c"] = [[round(x0, 1), round(y0, 1)], [round(x1, 1), round(y0, 1)], [round(x1, 1), round(y1, 1)], [round(x0, 1), round(y1, 1)]]
    moment["rigid"] = True


def uniform(plan, edit, at, names=None):
    """ONE WALL, ONE GLASS. On a wall seen face on every set has the same glass, so every set (or the ones named)
    takes the median width and height of the sets that verify() passes, about its own centre; fit them again after
    (a rigid fit then only slides each one into place). A set fitted alone can swell to its brass frame; this stops it."""
    moment = sk.find_moment(plan, at)
    bad = set(verify(plan, edit, at, quiet=True))
    good = [s for n, s in moment["sets"].items() if "c" in s and n not in bad and not s.get("free")]
    if len(good) < 2:
        raise SystemExit(f"{at}: fewer than two sets pass the check; set one by hand first")
    w = float(np.median([sk.quad_size(s["c"])[0] for s in good]))
    h = float(np.median([sk.quad_size(s["c"])[1] for s in good]))
    r = round(float(np.median([s.get("r", 0.2) for s in good])), 3)
    b = [round(float(np.median([s.get("b", [0.05, 0.05])[k] for s in good])), 3) for k in (0, 1)]
    for n, s in moment["sets"].items():
        if "c" not in s or s.get("free") or (names and n not in names) or (not names and n not in bad):
            continue
        cx, cy = np.asarray(s["c"], float).mean(0)
        s["c"] = [[round(cx - w / 2, 1), round(cy - h / 2, 1)], [round(cx + w / 2, 1), round(cy - h / 2, 1)],
                  [round(cx + w / 2, 1), round(cy + h / 2, 1)], [round(cx - w / 2, 1), round(cy + h / 2, 1)]]
        s["r"], s["b"] = r, b
        print(f"  {n}: set to the wall's glass, {w:.1f} x {h:.1f}")
    moment["rigid"] = True
    moment["shape"] = [r, b[0], b[1]]


def grid(plan, edit, at):
    """A regular wall: from the sets that are fitted (the anchors), the wall's plane and the pitch of its grid; then
    every cell named in the moment's "grid" that has no set of its own, or one that came from here before, is
    placed where the grid says. "grid": {"cells": {set name: [column, row]}}."""
    moment = sk.find_moment(plan, at)
    cells = moment["grid"]["cells"]
    listed = moment["grid"].get("anchors")
    anchors = {n: cr for n, cr in cells.items() if n in moment["sets"] and "c" in moment["sets"][n]
               and moment["sets"][n].get("from") != "grid" and (not listed or n in listed)}
    if len({c for c, _ in anchors.values()}) < 2 or len({r for _, r in anchors.values()}) < 2:
        raise SystemExit(f"{at}: the grid needs fitted sets in two columns and two rows")

    def solve(px, py):
        src = np.vstack([sk.UNIT + [c * px, r * py] for c, r in anchors.values()]).astype(np.float64)
        dst = np.vstack([moment["sets"][n]["c"] for n in anchors]).astype(np.float64)
        g, _ = cv2.findHomography(src, dst, 0)
        err = np.linalg.norm(sk.apply_h(g, src) - dst, axis=1)
        return g, err

    best = (1e9, None)
    for px in np.arange(2.05, 4.0, 0.05):
        for py in np.arange(2.05, 4.5, 0.05):
            e = float(np.sqrt((solve(px, py)[1] ** 2).mean()))
            if e < best[0]:
                best = (e, (px, py))
    px0, py0 = best[1]
    for px in np.arange(px0 - 0.05, px0 + 0.051, 0.005):
        for py in np.arange(py0 - 0.05, py0 + 0.051, 0.005):
            e = float(np.sqrt((solve(px, py)[1] ** 2).mean()))
            if e < best[0]:
                best = (e, (px, py))
    px, py = best[1]
    g, err = solve(px, py)
    shape = [moment["sets"][n] for n in anchors]
    r = round(float(np.median([s.get("r", 0.2) for s in shape])), 3)
    b = [round(float(np.median([s.get("b", [0.05, 0.05])[k] for s in shape])), 3) for k in (0, 1)]
    print(f"  grid: pitch {px:.3f} x {py:.3f} half-glasses, rms {best[0]:.2f} px, worst anchor corner {err.max():.2f} px")
    for name, (c, row) in cells.items():
        if name in anchors or (name in moment["sets"] and moment["sets"][name].get("from") != "grid" and not listed):
            continue
        corners = sk.apply_h(g, sk.UNIT + [c * px, row * py])
        moment["sets"][name] = {"c": [[round(float(x), 1), round(float(y), 1)] for x, y in corners], "r": r, "b": b, "from": "grid"}
        print(f"  {name}: placed at column {c}, row {row}")


def edge_score(lum, grad, fg, corners, shape, aspect, n=160):
    """How well an outline sits on a glass edge: (score, share of the outline that shows). As in fit_set."""
    c = np.asarray(corners, float)
    w, h = sk.quad_size(c)
    if min(w, h) < 6:
        return 0.0, 0.0
    delta = 2.0 / (0.5 * min(w, h))
    hmat = sk.unit_h(c)
    cont = sk.glass_contour({"r": shape[0], "b": [shape[1], shape[2]]}, n, 1.0, aspect)
    pin, pout = sk.apply_h(hmat, cont * (1 - delta)), sk.apply_h(hmat, cont * (1 + delta))
    lin, lout = sample(lum, pin), sample(lum, pout)
    ok = (lin >= 0) & (lout >= 0) & (sample(fg, pin) < 0.1) & (sample(fg, pout) < 0.1)
    if ok.sum() < 0.12 * n:
        return 0.0, float(ok.mean())
    on = sample(grad, sk.apply_h(hmat, cont))
    gain = np.clip(lin[ok] - lout[ok], -30, 30).mean() / 30 + 0.5 * np.minimum(on[ok], 14).mean() / 14
    return float(gain) * float(ok.mean()) ** 0.5, float(ok.mean())


def gridfit(plan, edit, at):
    """A WALL AS ONE THING. The sets of a regular wall are one glass repeated on a grid in the wall's plane. From the
    sets the moment already has (seeds or fits, the anchors) the grid is started as in grid(); then the wall's four
    corners in the picture, the grid's pitch and the glass's shape are moved together until every outline that
    shows sits on its edge. Every cell of "grid": {"cells": {name: [column, row]}} is then written from the grid,
    hidden ones included. An oblique wall cannot swell one set to its frame or lean one against its neighbour."""
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    cells = moment["grid"]["cells"]
    listed = moment["grid"].get("anchors")
    anchors = {n: cr for n, cr in cells.items() if n in moment["sets"] and "c" in moment["sets"][n] and (not listed or n in listed)}
    rgb = plate(seg, moment["ref"])
    lum = cv2.GaussianBlur(luma(rgb), (0, 0), 1.0)
    grad = cv2.magnitude(cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3) / 4, cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3) / 4)
    fg = cv2.dilate(matte_or_zero(moment, seg["source"], moment["ref"]), np.ones((9, 9), np.uint8))
    aspect = moment.get("aspect", 4 / 3)

    def solve(px, py):
        src = np.vstack([sk.UNIT + [c * px, r * py] for c, r in anchors.values()]).astype(np.float64)
        dst = np.vstack([moment["sets"][n]["c"] for n in anchors]).astype(np.float64)
        g, _ = cv2.findHomography(src, dst, 0)
        return g, float(np.sqrt((np.linalg.norm(sk.apply_h(g, src) - dst, axis=1) ** 2).mean()))

    start = moment["grid"].get("pitch")
    if start:
        px, py = start
    else:
        best = (1e9, None)
        for px in np.arange(2.05, 4.0, 0.05):
            for py in np.arange(2.05, 4.5, 0.05):
                e = solve(px, py)[1]
                if e < best[0]:
                    best = (e, (px, py))
        px, py = best[1]
    g, rms = solve(px, py)
    cols = [c for c, _ in cells.values()]
    rows = [r for _, r in cells.values()]
    c0, c1, r0, r1 = min(cols), max(cols), min(rows), max(rows)

    def wall_unit(px, py):
        return np.float64([[c0 * px - 1, r0 * py - 1], [c1 * px + 1, r0 * py - 1], [c1 * px + 1, r1 * py + 1], [c0 * px - 1, r1 * py + 1]])

    quad = sk.apply_h(g, wall_unit(px, py))
    some = [moment["sets"][n] for n in anchors]
    shape = moment.get("shape") or [float(np.median([s.get("r", 0.2) for s in some])),
                                    float(np.median([s.get("b", [0.05, 0.05])[0] for s in some])),
                                    float(np.median([s.get("b", [0.05, 0.05])[1] for s in some]))]
    x = np.r_[quad.ravel(), px, py, shape]

    def corners_of(x):
        gm = cv2.getPerspectiveTransform(wall_unit(x[8], x[9]).astype(np.float32), x[:8].reshape(4, 2).astype(np.float32)).astype(np.float64)
        return {n: sk.apply_h(gm, sk.UNIT + [c * x[8], r * x[9]]) for n, (c, r) in cells.items()}

    def total(x):
        vals = [edge_score(lum, grad, fg, c, x[10:13], aspect) for c in corners_of(x).values()]
        seen = [v for v, share in vals if share > 0.12]
        return float(np.mean(seen)) if seen else -1.0

    best = total(x)
    lo = np.r_[np.full(8, -1e5), 2.02, 2.02, 0.10, 0.0, 0.0]
    hi = np.r_[np.full(8, 1e5), 4.5, 5.0, 0.45, 0.14, 0.14]
    for step, pstep, sstep in ((6, 0.04, 0.04), (3, 0.02, 0.02), (1.5, 0.01, 0.01), (0.75, 0.005, 0.006), (0.4, 0.003, 0.003)):
        for _ in range(8):
            moved = False
            for i in range(13):
                size = step if i < 8 else pstep if i < 10 else sstep
                for sign in (1, -1):
                    y = x.copy()
                    y[i] = np.clip(y[i] + sign * size, lo[i], hi[i])
                    v = total(y)
                    if v > best + 1e-5:
                        x, best, moved = y, v, True
                        break
            if not moved:
                break
    out = corners_of(x)
    r, b = round(float(x[10]), 3), [round(float(x[11]), 3), round(float(x[12]), 3)]
    for name, c in out.items():
        moment["sets"][name] = {"c": [[round(float(a), 1), round(float(bb), 1)] for a, bb in c], "r": r, "b": b, "from": "gridfit"}
    moment["shape"] = [r, b[0], b[1]]
    moment["grid"]["pitch"] = [round(float(x[8]), 4), round(float(x[9]), 4)]
    print(f"  gridfit {at}: {len(cells)} cells from {len(anchors)} anchors (start rms {rms:.1f} px), pitch {x[8]:.3f} x {x[9]:.3f}, "
          f"shape {r} {b}, score {best:.3f}")


def matte_or_zero(moment, src, f):
    try:
        return sk.load_matte(moment, src, f)
    except SystemExit as error:
        print(f"  (no matte for take frame {f}: {error}; fitting without it)")
        return np.zeros((sk.H, sk.W), np.float32)


def fit(plan, edit, at, names):
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    rigid = bool(moment.get("rigid"))        # frontal walls: edges move, single corners do not
    rgb = plate(seg, moment["ref"])
    lum = cv2.GaussianBlur(luma(rgb), (0, 0), 1.0)
    grad = cv2.magnitude(cv2.Sobel(lum, cv2.CV_32F, 1, 0, ksize=3) / 4, cv2.Sobel(lum, cv2.CV_32F, 0, 1, ksize=3) / 4)
    fg = cv2.dilate(matte_or_zero(moment, seg["source"], moment["ref"]), np.ones((9, 9), np.uint8))
    aspect = moment.get("aspect", 4 / 3)
    # pass one: every set free. The sets whose whole edge shows give the wall's shape (the median); pass two fits
    # the others with that shape held, so half a set behind someone cannot bend it.
    resolved = sk.resolve_sets(moment)
    todo = [n for n, s in moment["sets"].items() if not s.get("hand") and not (names and n not in names)]
    seeds = {n: ({**resolved[n], "seed": moment["sets"][n]} if "like" in moment["sets"][n] else moment["sets"][n]) for n in todo}
    reach = moment.get("reach", 14.0)
    anyway = moment.get("edges") == "any"
    first = {n: fit_set(lum, grad, fg, seeds[n], aspect, reach=reach, rigid=rigid, anyway=anyway) for n in todo}
    whole = [first[n][0] for n in todo if first[n][1] is not None and first[n][2] >= 0.97]
    shape = moment.get("shape")
    if whole and not shape:
        shape = [round(float(np.median([w["r"] for w in whole])), 3), round(float(np.median([w["b"][0] for w in whole])), 3),
                 round(float(np.median([w["b"][1] for w in whole])), 3)]
    print(f"  shape from {len(whole)} whole sets: {shape}")
    if shape and not names:
        moment["shape"] = shape              # the wall's one shape; later fits of single sets hold it
    for name in todo:
        s = seeds[name]
        new, score, shown = first[name]
        if score is not None and shape and (shown < 0.97 or moment.get("shape")) and not s.get("free"):
            new, score, shown = fit_set(lum, grad, fg, s, aspect, reach=reach, shape=tuple(shape), rigid=rigid, anyway=anyway)
        if score is None:
            print(f"  {name}: only {shown:.0%} of its edge shows; left as it is")
            continue
        moment["sets"][name] = {**{k: v for k, v in s.items() if k not in ("c", "r", "b")}, **new}
        print(f"  {name}: score {score:5.2f} over {shown:.0%} of the edge, r {new['r']}, b {new['b']}")
    # a frontal wall: the glass's own aspect, measured
    sets = sk.resolve_sets(moment)
    sizes = [sk.quad_size(s["c"]) for s in sets.values()]
    skew = max(abs(np.linalg.norm(np.subtract(s["c"][1], s["c"][0])) / np.linalg.norm(np.subtract(s["c"][2], s["c"][3])) - 1)
               + abs(np.linalg.norm(np.subtract(s["c"][3], s["c"][0])) / np.linalg.norm(np.subtract(s["c"][2], s["c"][1])) - 1)
               for s in sets.values())
    if skew < 0.08 and not moment.get("aspectByHand"):
        moment["aspect"] = round(float(np.median([w / h for w, h in sizes])), 3)
        print(f"  frontal (skew {skew:.3f}): aspect {moment['aspect']}")
    else:
        print(f"  oblique (skew {skew:.3f}): aspect stays {moment.get('aspect')}")


def verify(plan, edit, at, quiet=False, snap=False):
    """Each outline against the plate at the ref frame. Along the normal of every point of the outline that shows,
    the place within +-9 px where the picture falls off fastest going outward (glass to bezel) is the plate's own
    edge; the outline's offset from it is reported per set (median, and the share of points more than 2 px off).
    Also counted: gold (the brass frame) lying INSIDE the outline, which is tape over the frame."""
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    rgb = plate(seg, moment["ref"])
    lum = cv2.GaussianBlur(luma(rgb), (0, 0), 1.2)
    fg = cv2.dilate(matte_or_zero(moment, seg["source"], moment["ref"]), np.ones((9, 9), np.uint8))
    track = sk.load_track(moment, seg["source"])
    move = track.get(moment["ref"], np.eye(3)) if track else np.eye(3)
    aspect = moment.get("aspect", 4 / 3)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    gold = ((chroma > 0.22) & (rgb[..., 0] > 0.38) & (rgb[..., 0] > rgb[..., 2] + 0.15)).astype(np.float32)
    bad = []
    for name, s in sk.resolve_sets(moment).items():
        if name in moment.get("dark", {}):
            continue
        hmat = move @ sk.unit_h(s["c"])
        cont = sk.apply_h(hmat, sk.glass_contour(s, 240, 1.0, aspect))
        inner = sk.apply_h(hmat, sk.glass_contour(s, 240, 0.9, aspect))
        nrm = cont - inner
        nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
        offs = np.arange(-9, 9.01, 0.5)
        prof = np.stack([sample(lum, cont + o * nrm) for o in offs], axis=1)          # (points, offsets)
        show = (sample(fg, cont) < 0.1) & (prof.min(axis=1) >= 0)
        d = prof[:, 2:] - prof[:, :-2]                                                # derivative going outward
        if moment.get("edges") == "any":
            d = -np.abs(d)
        strength = -d.min(axis=1)
        # the edge nearest the outline among the strong ones: a ceiling light reflected just inside the glass is a
        # strong fall too, and it is not the edge
        strong = -d >= 0.6 * strength[:, None]
        dist = np.where(strong, np.abs(offs[1:-1])[None, :], 99.0)
        edge = offs[1:-1][dist.argmin(axis=1)]
        sure = show & (strength > 2.0)
        inside = sample(gold, sk.apply_h(hmat, sk.glass_contour(s, 240, 0.94, aspect)))
        gold_in = float((inside[show] > 0.5).mean()) if show.any() else 0.0
        if sure.sum() < 20:
            line = f"  {name}: too little edge to measure ({int(sure.sum())} points); look at it"
            flag = True
        else:
            med = float(np.median(edge[sure]))
            off = float((np.abs(edge[sure]) > 2.0).mean())
            sides = []
            moves = {}
            ang = (np.arange(240) + 0.5) / 240 * 360
            for label, lo, hi in (("right", 315, 45), ("bottom", 45, 135), ("left", 135, 225), ("top", 225, 315)):
                pick = sure & (((ang >= lo) | (ang < hi)) if lo > hi else ((ang >= lo) & (ang < hi)))
                if pick.sum() >= 6:
                    sides.append(f"{label} {np.median(edge[pick]):+.1f}")
                    if pick.sum() >= 14 and (np.abs(edge[pick] - np.median(edge[pick])) <= 1.5).mean() >= 0.5:
                        moves[label] = float(np.median(edge[pick]))
            if snap and moves and "c" in moment["sets"].get(name, {}) and not moment["sets"][name].get("hand"):
                # SNAP: each side whose own edge is measured consistently moves onto it (the two corners of that
                # side, along the side's outward normal in the picture), at most 6 px; then measure again
                c = np.asarray(moment["sets"][name]["c"], float)
                idx = {"top": (0, 1), "right": (1, 2), "bottom": (2, 3), "left": (3, 0)}
                for label, d in moves.items():
                    if abs(d) < 1.0:
                        continue
                    i, j = idx[label]
                    mid = (c[i] + c[j]) / 2
                    centre = c.mean(0)
                    tang = c[j] - c[i]
                    nrm = np.array([tang[1], -tang[0]]) / max(np.linalg.norm(tang), 1e-6)
                    if np.dot(nrm, mid - centre) < 0:
                        nrm = -nrm
                    step = np.clip(d, -6, 6) * nrm
                    c[i] += step
                    c[j] += step
                moment["sets"][name]["c"] = [[round(float(x), 1), round(float(y), 1)] for x, y in c]
                print(f"  {name}: snapped " + ", ".join(f"{k} {v:+.1f}" for k, v in moves.items() if abs(v) >= 1.0))
            flag = abs(med) > 1.5 or off > 0.30 or gold_in > 0.04 or any(abs(float(x.split()[1])) > 2.0 for x in sides)
            line = (f"  {name}: plate edge at {med:+.1f} px (median), {off:.0%} of {int(sure.sum())} points over 2 px; "
                    + ", ".join(sides) + (f"; GOLD inside on {gold_in:.0%}" if gold_in > 0.04 else ""))
        if flag:
            bad.append(name)
        if flag or not quiet:
            print(("FAIL" if flag else " ok ") + line)
    print(f"verify {at} {moment['take']}: {len(bad)} set(s) to look at" + (": " + ", ".join(bad) if bad else ""))
    return bad


def draw(canvas, s, hmat, aspect, colour, zoom=1.0, origin=(0, 0)):
    cont = sk.apply_h(hmat, sk.glass_contour(s, 360, 1.0, aspect))
    pts = ((cont - origin) * zoom * 16).round().astype(np.int32)
    cv2.polylines(canvas, [pts], True, colour, 1, cv2.LINE_AA, 4)


def overlay(plan, edit, at, frames=None):
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    GEOM.mkdir(parents=True, exist_ok=True)
    track = sk.load_track(moment, seg["source"])
    aspect = moment.get("aspect", 4 / 3)
    sets = sk.resolve_sets(moment)
    stem = f"{seg['n']:03}-{moment['take']}"
    indices = sk.segment_indices(seg)
    for f in frames or [moment["ref"]]:
        rgb = plate(seg, f)
        img = cv2.cvtColor((rgb * 255).astype(np.uint8), cv2.COLOR_RGB2BGR)
        move = track.get(f, np.eye(3))
        whole = img.copy()
        tiles = []
        for name, s in sets.items():
            hmat = move @ sk.unit_h(s["c"])
            draw(whole, s, hmat, aspect, (0, 255, 0))
            centre = sk.apply_h(hmat, [[0, 0]])[0]
            cv2.putText(whole, name, (int(centre[0]) - 12, int(centre[1]) + 5), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1, cv2.LINE_AA)
            box = sk.apply_h(hmat, sk.UNIT)
            x0, y0 = np.floor(box.min(0) - 14).astype(int)
            x1, y1 = np.ceil(box.max(0) + 14).astype(int)
            x0, y0, x1, y1 = max(0, x0), max(0, y0), min(sk.W, x1), min(sk.H, y1)
            if x1 - x0 < 8 or y1 - y0 < 8:
                continue
            zoom = 3 if max(x1 - x0, y1 - y0) < 260 else 2 if max(x1 - x0, y1 - y0) < 520 else 1
            crop = cv2.resize(img[y0:y1, x0:x1], None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC)
            plain = crop.copy()
            draw(crop, s, hmat, aspect, (0, 255, 0), zoom, (x0, y0))
            cv2.putText(crop, f"{name} x{zoom}", (4, 16), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
            tiles.append(np.hstack([plain, crop]))
        tag = "" if f == moment["ref"] else f"-t{f:04}"
        cv2.imwrite(str(GEOM / f"{stem}{tag}-whole.png"), whole)
        # sheets of tiles no wider than 1900 and no taller than 1500, so each can be read at full size
        page, rows, row, width = 0, [], [], 0

        def flush_rows():
            nonlocal page, rows
            if rows:
                wide = max(r.shape[1] for r in rows)
                sheet = np.vstack([cv2.copyMakeBorder(r, 0, 4, 0, wide - r.shape[1], cv2.BORDER_CONSTANT) for r in rows])
                cv2.imwrite(str(GEOM / f"{stem}{tag}-sets{page}.png"), sheet)
                page, rows = page + 1, []

        def flush_row():
            nonlocal row, width
            if row:
                tall = max(t.shape[0] for t in row)
                rows.append(np.hstack([cv2.copyMakeBorder(t, 0, tall - t.shape[0], 0, 6, cv2.BORDER_CONSTANT) for t in row]))
                row, width = [], 0
                if sum(r.shape[0] for r in rows) > 1100:
                    flush_rows()

        for t in tiles:
            if width + t.shape[1] > 1900:
                flush_row()
            row.append(t)
            width += t.shape[1] + 6
        flush_row()
        flush_rows()
        print(f"{GEOM}/{stem}{tag}-whole.png and {page} sheet(s) of sets")
    return indices


def track(plan, edit, at):
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    src = seg["source"]
    indices = sorted(set(sk.segment_indices(seg)))
    ref = moment["ref"]
    first, last = min(indices + [ref]), max(indices + [ref])
    raws = sk.decode_take_yuv(src, first, last)

    def grey(f):
        return np.frombuffer(raws[f - first], np.uint8)[:sk.W * sk.H].reshape(sk.H, sk.W)

    sets = sk.resolve_sets(moment)
    wall = np.zeros((sk.H, sk.W), np.uint8)
    every = []
    for s in sets.values():
        c = np.asarray(s["c"], float)
        centre = c.mean(0)
        cv2.fillPoly(wall, [np.round(centre + (c - centre) * 1.7).astype(np.int32)], 255)
        every.append(c)
    every = np.vstack(every)
    fg0 = cv2.dilate(matte_or_zero(moment, src, ref), np.ones((25, 25), np.uint8))
    wall[fg0 > 0.05] = 0
    g0 = grey(ref)
    pts = cv2.goodFeaturesToTrack(g0, 900, 0.006, 5, mask=wall, blockSize=5)
    if pts is None or len(pts) < 30:
        raise SystemExit(f"{at}: only {0 if pts is None else len(pts)} features on the wall; track it by hand")
    pts = pts.reshape(-1, 2)
    lk = dict(winSize=(25, 25), maxLevel=4, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 40, 0.01))
    box = np.float32([every.min(0), [every[:, 0].max(), every[:, 1].min()], every.max(0), [every[:, 0].min(), every[:, 1].max()]])
    homs, report = {}, []
    if moment.get("trackChain"):
        # A CHAINED TRACK, for a wall the cast covers more and more (K096): each frame from its neighbour nearer the
        # ref, with features found fresh on the neighbour wherever the wall is clear in both frames.
        wide = np.zeros((sk.H, sk.W), np.uint8)
        c = np.asarray(every, float)
        centre = c.mean(0)
        x0, y0 = np.maximum((centre + (c.min(0) - centre) * 1.25), 0).astype(int)
        x1, y1 = np.minimum((centre + (c.max(0) - centre) * 1.25), [sk.W, sk.H]).astype(int)
        wide[y0:y1, x0:x1] = 255
        homs[ref] = np.eye(3)
        for side in (sorted(f for f in set(indices) if f > ref), sorted((f for f in set(indices) if f < ref), reverse=True)):
            prev = ref
            for f in side:
                ga, gb = grey(prev), grey(f)
                ma = cv2.dilate(matte_or_zero(moment, src, prev), np.ones((15, 15), np.uint8))
                mb = cv2.dilate(matte_or_zero(moment, src, f), np.ones((15, 15), np.uint8))
                mask = wide.copy()
                mask[(ma > 0.05) | (mb > 0.05)] = 0
                pa = cv2.goodFeaturesToTrack(ga, 600, 0.005, 5, mask=mask, blockSize=5)
                if pa is None or len(pa) < 20:
                    homs[f] = homs[prev]
                    report.append((f, 0, -1.0))
                    prev = f
                    continue
                pa = pa.reshape(-1, 2).astype(np.float32)
                pb, st, _ = cv2.calcOpticalFlowPyrLK(ga, gb, pa, None, **lk)
                back, st2, _ = cv2.calcOpticalFlowPyrLK(gb, ga, pb, None, **lk)
                ok = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm(back - pa, axis=1) < 0.5)
                hmat, inl = cv2.findHomography(pa[ok], pb[ok], cv2.RANSAC, 1.0) if ok.sum() >= 12 else (None, None)
                if hmat is None or inl.sum() < 10:
                    homs[f] = homs[prev]
                    report.append((f, int(ok.sum()), -1.0))
                else:
                    homs[f] = hmat @ homs[prev]
                    res = np.linalg.norm(sk.apply_h(hmat, pa[ok][inl.ravel() == 1]) - pb[ok][inl.ravel() == 1], axis=1)
                    report.append((f, int(inl.sum()), float(np.median(res))))
                prev = f
    order = [] if moment.get("trackChain") else sorted(set(indices) | {ref}, key=lambda f: abs(f - ref))     # outward from the ref frame (which may lie outside
    # the segment: a second segment of a take fitted once), each from its neighbour's answer
    for f in order:
        if f == ref:
            homs[f] = np.eye(3)
            continue
        near = min((k for k in homs), key=lambda k: abs(k - f))
        guess = sk.apply_h(homs[near], pts).astype(np.float32)
        g1 = grey(f)
        nxt, st, _ = cv2.calcOpticalFlowPyrLK(g0, g1, pts.astype(np.float32), guess.copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
        back, st2, _ = cv2.calcOpticalFlowPyrLK(g1, g0, nxt, pts.astype(np.float32).copy(), flags=cv2.OPTFLOW_USE_INITIAL_FLOW, **lk)
        fg1 = cv2.dilate(matte_or_zero(moment, src, f), np.ones((25, 25), np.uint8))
        inside = (nxt[:, 0] >= 0) & (nxt[:, 0] < sk.W) & (nxt[:, 1] >= 0) & (nxt[:, 1] < sk.H)
        clear = np.zeros(len(pts), bool)
        clear[inside] = fg1[nxt[inside, 1].astype(int), nxt[inside, 0].astype(int)] < 0.05
        ok = (st.ravel() == 1) & (st2.ravel() == 1) & (np.linalg.norm(back - pts, axis=1) < 0.6) & clear
        if ok.sum() < 16:
            homs[f] = homs[near]
            report.append((f, int(ok.sum()), -1.0))
            continue
        hmat, inl = cv2.findHomography(pts[ok], nxt[ok], cv2.RANSAC, 1.2)
        if hmat is None or inl.sum() < 12:
            homs[f] = homs[near]
            report.append((f, int(ok.sum()), -1.0))
            continue
        res = np.linalg.norm(sk.apply_h(hmat, pts[ok][inl.ravel() == 1]) - nxt[ok][inl.ravel() == 1], axis=1)
        homs[f] = hmat
        report.append((f, int(inl.sum()), float(np.median(res))))
    # a light smoothing of the wall's four corners through time (the takes move smoothly; the track jitters)
    frames = sorted(homs)
    path = np.array([sk.apply_h(homs[f], box) for f in frames])          # (n, 4, 2)
    travel = float(np.abs(path - box[None]).max())
    if len(frames) >= 5:
        kernel = np.array([1, 4, 6, 4, 1], float) / 16
        padded = np.concatenate([path[:1].repeat(2, 0), path, path[-1:].repeat(2, 0)])
        # reflect the ends about the end value so a steady move is not flattened there
        padded[0], padded[1] = 2 * path[0] - path[2], 2 * path[0] - path[1]
        padded[-1], padded[-2] = 2 * path[-1] - path[-3], 2 * path[-1] - path[-2]
        smooth = sum(kernel[k] * padded[k:k + len(path)] for k in range(5))
    else:
        smooth = path
    out = {f: cv2.getPerspectiveTransform(box, smooth[i].astype(np.float32)) for i, f in enumerate(frames)}
    worst = max((r[2] for r in report), default=0)
    lost = [r[0] for r in report if r[2] < 0]
    moment["camera"] = "tracked" if travel >= 0.4 else "static"
    target = sk.track_path(moment, src)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"take": sk.take_key(src), "ref": ref, "features": int(len(pts)), "travel": round(travel, 2),
                                  "frames": {str(f): out[f].tolist() for f in frames}}))
    print(f"{at} {moment['take']}: {len(pts)} wall features, the wall travels {travel:.2f} px: {moment['camera']}; "
          f"median residual at worst {worst:.2f} px; inliers at fewest {min((r[1] for r in report), default=0)}"
          + (f"; LOST at take frames {lost}" if lost else ""))


def anchor(plan, edit, at, key):
    """A TRACK THAT DRIFTS, corrected: the wall is fitted again as one grid at take frame KEY (gridfit, from the
    tracked outlines there as anchors); the difference between the tracked and the fitted outlines at KEY is spread
    linearly over the frames between the ref and KEY (and held beyond), corner by corner of the wall's box."""
    import copy
    moment, seg = sk.find_moment(plan, at), sk.segment_at(edit, at)
    src = seg["source"]
    track = sk.load_track(moment, src)
    if not track or key not in track:
        raise SystemExit(f"{at}: track it first (--track); frame {key} is not in the track")
    ref = moment["ref"]
    probe = copy.deepcopy(moment)
    probe["ref"] = key
    probe["camera"] = "static"
    for name, st in probe["sets"].items():
        if "c" in st:
            st["c"] = [[float(x), float(y)] for x, y in sk.apply_h(track[key], np.asarray(st["c"], float))]
    temp = {**plan, "moments": [probe if m is moment else m for m in plan["moments"]]}
    gridfit(temp, edit, at)
    path = sk.track_path(moment, src)
    data = json.loads(path.read_text())
    names = [n for n in moment["grid"]["cells"] if "c" in moment["sets"].get(n, {})]
    refc = np.vstack([np.asarray(moment["sets"][n]["c"], float) for n in names])
    fitc = np.vstack([np.asarray(probe["sets"][n]["c"], float) for n in names])
    corr, _ = cv2.findHomography(sk.apply_h(track[key], refc), fitc, 0)
    for fs, h in data["frames"].items():
        f = int(fs)
        t = float(np.clip((f - ref) / (key - ref), 0, 1)) if key != ref else 1.0
        h = np.asarray(h, float)
        pts = sk.apply_h(h, refc)
        moved = pts + t * (sk.apply_h(corr, pts) - pts)
        hh, _ = cv2.findHomography(refc, moved, 0)
        data["frames"][fs] = hh.tolist()
    path.write_text(json.dumps(data))
    err = np.linalg.norm(sk.apply_h(np.asarray(data["frames"][str(key)]), refc) - fitc, axis=1).max()
    print(f"{at}: track anchored at take frame {key} (worst corner after {err:.2f} px)")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=sk.PROJECT_HELP)
    parser.add_argument("--seed", nargs="+", type=float)
    parser.add_argument("--all", action="store_true", help="with --seed: every measured shape of set size, played or not")
    parser.add_argument("--verify", nargs="+", type=float, help="measure every outline against the plate's own glass "
                        "edge (ref frame); prints the sets that are more than 2 px off")
    parser.add_argument("--snap", nargs="+", type=float, help="each fitted (not hand) outline's sides moved onto the "
                        "plate's own glass edge where --verify measures it consistently (at most 6 px a side), then verified")
    parser.add_argument("--anchor", nargs="+", type=float, help="AT FRAME ...: refit the wall's grid at that take frame "
                        "and spread the tracked drift linearly between the ref and it")
    parser.add_argument("--fit", nargs="+", type=float)
    parser.add_argument("--sets", nargs="*")
    parser.add_argument("--overlay", nargs="+", type=float)
    parser.add_argument("--frames", nargs="*", type=int, help="with --overlay: these take frames instead of the ref")
    parser.add_argument("--square", nargs="+", type=float, help="a frontal wall: seeds to upright boxes, rigid fit")
    parser.add_argument("--track", nargs="+", type=float)
    parser.add_argument("--uniform", nargs="+", type=float, help="a frontal wall: the sets that fail --verify (or --sets) "
                        "take the median glass size of those that pass; fit again after")
    parser.add_argument("--gridfit", nargs="+", type=float, help="a regular wall fitted as one grid in perspective "
                        "(\"grid\": {\"cells\": {set: [column, row]}} in the moment); every cell is written from it")
    parser.add_argument("--grid", nargs="+", type=float, help="place the hidden sets of a regular wall from the fitted ones")
    args = parser.parse_args()
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    plan = read_plan()
    if args.seed:
        seed(plan, edit, args.seed, args.all)
        save_plan(plan)
    for at in args.square or []:
        square(plan, at)
        save_plan(plan)
    for at in args.uniform or []:
        uniform(plan, edit, at, args.sets)
        save_plan(plan)
    for at in args.fit or []:
        print(f"fit {at}")
        fit(plan, edit, at, args.sets)
        save_plan(plan)
    for at in args.gridfit or []:
        gridfit(plan, edit, at)
        save_plan(plan)
    for at in args.grid or []:
        print(f"grid {at}")
        grid(plan, edit, at)
        save_plan(plan)
    for at in args.track or []:
        track(plan, edit, at)
        save_plan(plan)
    for at in args.snap or []:
        verify(plan, edit, at, quiet=True, snap=True)
        save_plan(plan)
        verify(plan, edit, at, quiet=True)
    for at, key in zip(*(iter(args.anchor or []),) * 2):
        anchor(plan, edit, at, int(key))
    for at in args.verify or []:
        verify(plan, edit, at)
    for at in args.overlay or []:
        overlay(plan, edit, at, args.frames)


if __name__ == "__main__":
    main()
