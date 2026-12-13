#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""Cut v3d: a set's glass fitted on its own, its four corners free ("screens need to feel whole screen space").

    python3 fit-free.py AT [--sets s1 s2] [--frame F] [--polarity light|dark] [--reach 1.2]
                                         [--shape keep|free|wall] [--write] [--debug DIR]

fit-region.py --joint puts every set of a wall on lines through the wall's two vanishing points. That is right
for a wall built in true perspective, but a generated plate is not always one: on K030's long wall the tubes face the
camera more than their brass frames do, so the row lines of the joint fit cut a wedge of dark glass off the top of
the far sets (review of v3c, blocker 1). Here each set is fitted by itself: its blank-glass patch is found exactly as
fit-region.py finds it (segment(): lighter or darker than the tube surround, holes and reflections filled, the cast
left out, convex), and the outline of screenkit.glass_f is moved until it covers that patch best (intersection over
union at 1x, then 2x). All eight corner coordinates move, alone, a side at a time and the whole quad at once; the
shape (corner radius and bow) is kept, fitted ("free"), or fitted and then set to the median of the moment's sets
with the corners fitted once more ("wall": one wall, one shape).

The picture is still laid flat by the homography of the fitted quad (comp-screens.py), so a quad whose sides
follow the glass gives a picture whose verticals follow the glass's verticals.

Nothing is written without --write (then "from": "free-v3d" and "iou"). --debug writes, per set, the plate at 3x with
the patch's edge (red), the old outline (magenta) and the new one (green). LOOK at them before writing.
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

_here = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("fitregion", _here / "fit-region.py")
fr = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fr)


def optimise(c0, shape, aspect, grids, shape_free=True):
    x = np.r_[np.asarray(c0, float).ravel(), shape]
    lo = np.r_[np.full(8, -1e5), 0.06, 0.0, 0.0]
    hi = np.r_[np.full(8, 1e5), 0.5, 0.16, 0.16]

    def sc(x, g):
        return fr.iou(x[:8].reshape(4, 2), x[8], x[9:11], aspect, *g)

    e = np.eye(11)
    moves = [e[i] for i in range(8)]
    moves += [e[1] + e[3], e[5] + e[7], e[0] + e[6], e[2] + e[4]]        # top, bottom, left, right side as a whole
    moves += [e[0] + e[2] + e[4] + e[6], e[1] + e[3] + e[5] + e[7]]      # the whole quad
    moves += [e[2] + e[4] - e[0] - e[6], e[5] + e[7] - e[1] - e[3]]      # wider, taller
    smoves = [e[i] for i in (8, 9, 10)] if shape_free else []
    best = None
    for step, sstep in ((4, 0.04), (2, 0.02), (1, 0.01), (0.5, 0.005), (0.25, 0.0025)):
        g = grids[0] if step >= 1 else grids[1]
        best = sc(x, g)
        for _ in range(20):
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
    return x[:8].reshape(4, 2), float(x[8]), [float(x[9]), float(x[10])], best


def debug_sheet(rgb, blob, box, old, new, aspect, path):
    x0, y0, x1, y1 = box
    z = 3 if max(x1 - x0, y1 - y0) * 3 < 1500 else 2
    img = cv2.cvtColor((rgb[y0:y1, x0:x1] * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)
    img = cv2.resize(img, None, fx=z, fy=z, interpolation=cv2.INTER_LANCZOS4)
    plain = img.copy()
    cnts, _ = cv2.findContours((cv2.resize(blob, None, fx=z, fy=z) > 0.5).astype(np.uint8), cv2.RETR_EXTERNAL,
                               cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(img, cnts, -1, (0, 0, 255), 1)
    for s, col in ((old, (255, 0, 255)), (new, (0, 255, 0))):
        c = sk.apply_h(sk.unit_h(s["c"]), sk.glass_contour(s, 480, 1.0, aspect))
        cv2.polylines(img, [((c - [x0, y0]) * z * 16).round().astype(np.int32)], True, col, 1, cv2.LINE_AA, 4)
    cv2.imwrite(str(path), np.hstack([plain, np.zeros((plain.shape[0], 4, 3), np.uint8), img]))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=sk.PROJECT_HELP)
    ap.add_argument("at", type=float)
    ap.add_argument("--sets", nargs="*")
    ap.add_argument("--frame", type=int)
    ap.add_argument("--polarity", choices=["light", "dark"])
    ap.add_argument("--reach", type=float, default=1.2, help="how far past the old outline the patch may reach")
    ap.add_argument("--shape", choices=["keep", "free", "wall"], default="wall")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--debug")
    a = ap.parse_args()
    fr.REACH = a.reach
    plan = fr.fg_mod.read_plan()      # keeps the look overrides that save_plan writes back (load_plan merges defaults)
    edit = json.loads(sk.EDIT.read_text())
    moment, seg = sk.find_moment(plan, a.at), sk.segment_at(edit, a.at)
    f = moment["ref"] if a.frame is None else a.frame
    rgb = fr.fg_mod.plate(seg, f)
    fgm = fr.fg_mod.matte_or_zero(moment, seg["source"], f)
    track = sk.load_track(moment, seg["source"])
    move = track.get(f, np.eye(3)) if track else np.eye(3)
    back = np.linalg.inv(move)
    aspect = moment.get("aspect", 4 / 3)
    pol = a.polarity or ("dark" if moment.get("edges") == "any" else "light")
    resolved = sk.resolve_sets(moment)
    names = [n for n in resolved if not a.sets or n in a.sets]
    fits = {}
    for n in names:
        s0 = resolved[n]
        s = {"c": sk.apply_h(move, s0["c"]).tolist(), "r": s0["r"], "b": s0["b"]}
        prep = fr.prepare(rgb, fgm, s, aspect, pol)
        if prep is None:
            print(f"  {n}: no clear glass patch")
            continue
        blob, box, grids, vis, (g, sur) = prep
        now = fr.iou(np.asarray(s["c"]), s["r"], s["b"], aspect, *grids[1])
        c, r, b, sc = optimise(s["c"], [s["r"], *s["b"]], aspect, grids, shape_free=a.shape != "keep")
        fits[n] = dict(c=c, r=r, b=b, sc=sc, now=now, vis=vis, grids=grids, blob=blob, box=box, old=s)
        shift = np.abs(c - np.asarray(s["c"])).max()
        print(f"  {n}: iou {now:.3f} -> {sc:.3f} (visible {vis:.0%}, glass {g:.3f} surround {sur:.3f}), r {r:.3f}, "
              f"b [{b[0]:.3f}, {b[1]:.3f}], largest corner move {shift:.1f} px")
    if a.shape == "wall" and fits:
        whole = [v for v in fits.values() if v["vis"] > 0.85] or list(fits.values())
        r = float(np.median([v["r"] for v in whole]))
        b = [float(np.median([v["b"][k] for v in whole])) for k in (0, 1)]
        print(f"  the wall's shape: r {r:.3f}, b [{b[0]:.3f}, {b[1]:.3f}] from {len(whole)} sets")
        for n, v in fits.items():
            c, _, _, sc = optimise(v["c"], [r, *b], aspect, v["grids"], shape_free=False)
            print(f"    {n}: {sc:.3f} with the wall's shape (own {v['sc']:.3f}, before {v['now']:.3f})")
            v.update(c=c, r=r, b=b, sc=sc)
    if a.debug:
        d = Path(a.debug)
        d.mkdir(parents=True, exist_ok=True)
        for n, v in fits.items():
            debug_sheet(rgb, v["blob"], v["box"], v["old"], {"c": v["c"], "r": v["r"], "b": v["b"]}, aspect,
                        d / f"{moment['take']}-{a.at}-t{f:04}-{n}-free.png")
    if a.write:
        for n, v in fits.items():
            if v["sc"] < v["now"] - 0.005:
                print(f"  {n}: kept as it was ({v['now']:.3f} > {v['sc']:.3f})")
                continue
            c_ref = sk.apply_h(back, v["c"])
            old = moment["sets"].get(n, {})
            keep = {k: val for k, val in old.items() if k not in ("c", "r", "b", "like", "via", "steps", "d", "from",
                                                                  "iou", "hand", "cell")}
            moment["sets"][n] = {**keep, "c": [[round(float(x), 1), round(float(y), 1)] for x, y in c_ref],
                                 "r": round(v["r"], 3), "b": [round(v["b"][0], 3), round(v["b"][1], 3)],
                                 "from": "free-v3d", "iou": round(v["sc"], 3)}
        fr.fg_mod.save_plan(plan)
        print(f"  written to {sk.PLAN}")


if __name__ == "__main__":
    main()
