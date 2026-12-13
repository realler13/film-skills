#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""Move sides of a set's glass outline onto the plate's own glass, where the misfit is larger than an edge search sees
(cut v3i: K044's top row, whose tubes are seen from below and show 15-20 px more glass above the fitted outline).

    python3 snap-glass.py --at 59.48 --sets s2 s4 s5 --sides top [--reach 45] [--inside] [--write] [--look OUT.jpg]

Per side, at eleven places in its middle 70 %: from 12 px inside the outline outward along the normal, the glass ends
where the plate turns to the dark surround (luma under 45 % of the set's own blank-glass median for three samples) or
to brass (chroma over 0.2). A line through those ends (least squares, the two worst left out) gives the side's new
place; each of the side's two corners slides along its other side (which keeps its line) until this side is carried out by
the line's value there. Places under the cast are left
out. --inside: the outline is too big, look inward for where glass begins instead. Without --write it only prints;
--look writes the plate at 3x with the old outline (red) and the new one (green). The plan's "like" sets cannot be
snapped (they are carried from another set): name the set they are made from, or give them corners first.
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

W, H = sk.W, sk.H
LUMA = np.float32([0.2126, 0.7152, 0.0722])
SIDES = {"top": (0, 1), "right": (1, 2), "bottom": (3, 2), "left": (0, 3)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=sk.PROJECT_HELP)
    ap.add_argument("--at", type=float, required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--sides", nargs="+", default=["top", "right", "bottom", "left"])
    ap.add_argument("--reach", type=float, default=45)
    ap.add_argument("--inside", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--look")
    ap.add_argument("--frame", type=int, help="the take frame to measure on (the moment's ref unless said)")
    a = ap.parse_args()
    raw_plan = json.loads(sk.PLAN.read_text(encoding="utf-8"))
    plan = sk.load_plan()
    m = sk.find_moment(plan, a.at)
    mraw = next(x for x in raw_plan["moments"] if abs(x["at"] - a.at) < 1e-6)
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    seg = sk.segment_at(edit, a.at)
    tf = a.frame if a.frame is not None else m.get("ref", 0)
    if seg["source"]["kind"] == "freeze":
        tf = sk.frame(seg["source"]["at"])
    rgb = sk.yuv_to_rgb(sk.decode_take_yuv(seg["source"], tf, tf)[0])
    lum = cv2.GaussianBlur(rgb @ LUMA, (0, 0), 0.7)
    chroma = rgb.max(axis=2) - rgb.min(axis=2)
    track = sk.load_track(m, seg["source"])
    move = track.get(tf, np.eye(3)) if track else np.eye(3)
    try:
        fg = sk.load_matte(m, seg["source"], tf)
    except SystemExit:
        fg = np.zeros((H, W), np.float32)
    fgd = cv2.dilate((fg > 0.1).astype(np.uint8), np.ones((7, 7), np.uint8)) > 0
    sets = sk.resolve_sets(m)
    look = cv2.resize((np.clip(rgb ** 0.6, 0, 1) * 255).astype(np.uint8)[..., ::-1], None, fx=3, fy=3, interpolation=cv2.INTER_CUBIC) if a.look else None
    for name in a.sets:
        if "c" not in mraw["sets"][name]:
            raise SystemExit(f"{name} is a 'like' set: snap the set it is made from, or give it corners")
        c0 = np.asarray(sets[name]["c"], float)
        c = sk.apply_h(move, c0)                               # at the measured frame
        inner = cv2.fillConvexPoly(np.zeros((H, W), np.uint8), np.round(c * 0.8 + c.mean(0) * 0.2).astype(np.int32), 1) > 0
        ok = inner & ~fgd
        if ok.sum() < 100:
            print(f"{name}: too little clear glass to measure")
            continue
        level = float(np.median(lum[ok]))
        new = c.copy()
        for side in a.sides:
            i, j = SIDES[side]
            p0, p1 = c[i], c[j]
            d = p1 - p0
            nrm = np.array([d[1], -d[0]]) / np.linalg.norm(d)
            if np.dot(nrm, (p0 + p1) / 2 - c.mean(0)) < 0:
                nrm = -nrm
            ts, offs = [], []
            for t in np.linspace(-0.7, 0.7, 11):
                base = p0 + d * (t + 1) / 2
                steps = np.arange(-12, a.reach, 0.5) if not a.inside else np.arange(8, -a.reach, -0.5)
                run, found = 0, None
                for s in steps:
                    x, y = base + nrm * s
                    xi, yi = int(round(x)), int(round(y))
                    if not (0 <= xi < W and 0 <= yi < H):
                        found = s if not a.inside else None
                        break
                    if fgd[yi, xi]:
                        found = None
                        break
                    off_glass = lum[yi, xi] < 0.45 * level or chroma[yi, xi] > 0.2
                    if not a.inside:
                        run = run + 1 if off_glass else 0
                        if run >= 3:
                            found = s - 1.0
                            break
                    else:
                        run = run + 1 if not off_glass else 0
                        if run >= 3:
                            found = min(0.0, s + 1.0)        # inside mode never moves a side outward
                            break
                if found is not None:
                    ts.append(t)
                    offs.append(found)
            if len(ts) < 5:
                print(f"{name}.{side}: only {len(ts)} places measured, left as it is")
                continue
            ts, offs = np.array(ts), np.array(offs)
            k = np.polyfit(ts, offs, 1)
            res = np.abs(offs - np.polyval(k, ts))
            keep = res <= np.sort(res)[-3] if len(ts) >= 7 else np.ones(len(ts), bool)
            k = np.polyfit(ts[keep], offs[keep], 1)
            o0, o1 = float(np.polyval(k, -1)), float(np.polyval(k, 1))
            print(f"{name}.{side}: glass ends {np.round(offs, 1).tolist()} px beyond the outline; moved {o0:+.1f} px at one end, {o1:+.1f} px at the other")
            # each corner slides along its OTHER side (so that side keeps its line), far enough to carry this side out by o
            for corner, o in ((i, o0), (j, o1)):
                other = next(k for k in range(4) if k not in (i, j) and (abs(k - corner) == 1 or abs(k - corner) == 3))
                e = c[corner] - c[other]
                e = e / np.linalg.norm(e)
                new[corner] = new[corner] + e * (o / max(0.3, float(np.dot(e, nrm))))
        back = sk.apply_h(np.linalg.inv(move), new)
        print(f"{name}: {np.round(c0, 1).tolist()} -> {np.round(back, 1).tolist()}")
        if look is not None:
            for cc, col in ((c, (0, 0, 255)), (new, (0, 255, 0))):
                s2 = {**sets[name], "c": cc.tolist()}
                pts = sk.apply_h(sk.unit_h(cc), sk.glass_contour(s2, n=200, aspect=m.get("aspect", 4 / 3)))
                cv2.polylines(look, [np.round(pts * 3 * 8).astype(np.int32)], True, col, 1, cv2.LINE_AA, 3)
        if a.write:
            mraw["sets"][name]["c"] = [[round(float(x), 1), round(float(y), 1)] for x, y in back]
            mraw["sets"][name]["snapped"] = sorted(set(mraw["sets"][name].get("snapped", [])) | set(a.sides))
    if a.look:
        cv2.imwrite(a.look, look, [cv2.IMWRITE_JPEG_QUALITY, 88])
    if a.write:
        sk.PLAN.with_suffix(".json.new").write_text(json.dumps(raw_plan, ensure_ascii=False, indent=1), encoding="utf-8")
        sk.PLAN.with_suffix(".json.new").replace(sk.PLAN)
        print("written to", sk.PLAN)


if __name__ == "__main__":
    main()
