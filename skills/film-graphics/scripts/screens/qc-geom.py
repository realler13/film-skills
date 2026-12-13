#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""QC 2 of cut v3i: the per-frame GEOMETRY and TRACK check, set by set, frame by frame.

    python3 qc-geom.py OUT_DIR [--plan FILE] [--alt FILE] [--only 81.5] [--frames DIR] [--jobs 3]

For every frame of every screens segment and every lit set, on each of the glass's four sides: brightness profiles
of the PLATE are read across the picture's edge (the fitted outline, carried by the wall's track), 19 px along the
outward normal at nine places in the side's middle 55 %, the places under the cast left out. The median profile's
steepest step (of the polarity the side has on its first measured frame) is the plate's own glass edge; `off` is where
it lies against the picture's edge, in pixels, positive outward (the picture stops short of the glass edge), negative
inward (the picture runs over the surround).

Flags:
  FIT     a side whose median `off` over the shot is beyond FIT px: the outline is not on the glass edge there
  JITTER  a set whose picture steps against its own glass (x: half the difference of its right and left `off`; y: bottom
          and top) by more than 1 px from one frame to the next, and stays there (a one-frame misreading is not a step)
  DRIFT   a set whose picture wanders against its glass by more than DRIFT px over the shot (5th to 95th percentile)
  (recorded per set in geom.json as "cover", NOT flags: on these walls the tube's lip and surround are often the glass's own
  grey, and the two numbers did not separate a real misfit from a good outline; the absolute check of every outline is
  by eye, on the plate brightened under its outlines)
  UNCOVERED  blank glass left outside the picture: plate pixels of the set's own glass colour, joined to the glass inside
          the outline but lying outside it, more than 5 % of the glass's area (the outline is too small or sits off:
          a misfit of any size, where FIT only sees 6 px)
  OVERRUN the picture over the dark surround: more than 30 % of the outline's inner 8 px band is far darker than the
          glass (the outline is too big or sits off)
  SLIDE   the whole wall: the median over all sets of the picture's shift against the glass (x from the left and right
          sides, y from top and bottom) jumps by more than 0.75 px between two frames, or wanders by more than 1.5 px
  ZOOM    the glass grows or shrinks against the picture by more than 1.5 px a side over the shot (the camera pushes
          in or pulls out and the track does not carry it)
  MISMATCH (with --frames, an export's frames): a set whose pixels in the export are not what the plan draws

OUT_DIR/geom.json holds every number; OUT_DIR/<segment>-outline.jpg is the mid frame at 2x, the outlines drawn on the
plate (left) beside the film frame (right), for eyes.
"""
import argparse
import json
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import qckit as qk  # noqa: E402
import screenkit as sk  # noqa: E402

W, H = qk.W, qk.H
FIT, DRIFT = 2.5, 1.5
UNCOVERED, OVERRUN = 0.05, 0.30
S = np.arange(-9, 9.01, 0.5)
LUMA = np.float32([0.2126, 0.7152, 0.0722])
SIDES = ("top", "right", "bottom", "left")


def side_points(s, aspect):
    pts = sk.glass_contour(s, n=360, aspect=aspect)
    u, v = pts[:, 0], pts[:, 1]
    sel = {"top": (v < 0) & (np.abs(u) < 0.55), "bottom": (v > 0) & (np.abs(u) < 0.55),
           "left": (u < 0) & (np.abs(v) < 0.55), "right": (u > 0) & (np.abs(v) < 0.55)}
    out = {}
    for k, mask in sel.items():
        idx = np.nonzero(mask)[0]
        idx = idx[np.round(np.linspace(0, len(idx) - 1, 9)).astype(int)]
        out[k] = pts[idx]
    return out


def measure(lum, fgd, hmat, unit):
    """One side at one frame: the median profile across the outline, or None."""
    p = sk.apply_h(hmat, unit)
    q = sk.apply_h(hmat, unit * 1.05)
    nrm = q - p
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-6)
    profs = []
    for (x, y), (nx, ny) in zip(p, nrm):
        if not (12 < x < W - 12 and 12 < y < H - 12) or fgd[int(round(y)), int(round(x))]:
            continue
        xs, ys = (x + S * nx).astype(np.float32), (y + S * ny).astype(np.float32)
        profs.append(cv2.remap(lum, xs[None], ys[None], cv2.INTER_LINEAR)[0])
    if len(profs) < 4:
        return None
    return np.median(np.stack(profs), axis=0)


def edge_of(prof, sign, prev=None):
    """The plate's edge on a median profile. Several steps lie near a glass edge (glass to surround, surround to
    brass): on the first frame the significant step NEAREST the outline is taken, and its polarity kept; after that
    the step of that polarity nearest to where it was on the frame before (so the measure cannot hop between steps)."""
    g = np.gradient(prof, S)
    core = np.abs(S) <= 6
    peaks = [k for k in range(1, len(S) - 1) if core[k] and abs(g[k]) >= abs(g[k - 1]) and abs(g[k]) >= abs(g[k + 1])
             and (sign == 0 or g[k] * sign > 0)]
    if not peaks:
        return None, sign
    top = max(abs(g[k]) for k in peaks)
    if top < 0.006:
        return None, sign
    peaks = [k for k in peaks if abs(g[k]) >= 0.45 * top]
    target = 0.0 if prev is None else prev
    k = min(peaks, key=lambda j: abs(S[j] - target))
    if sign == 0:
        sign = 1 if g[k] > 0 else -1
    a, b, c = abs(g[k - 1]), abs(g[k]), abs(g[k + 1])
    d = 0.5 * (a - c) / (a - 2 * b + c) if abs(a - 2 * b + c) > 1e-9 else 0.0
    return float(S[k] + float(np.clip(d, -1, 1)) * 0.5), sign


def one(args):
    plan_path, alt, at, frames_dir, out_dir = args
    done = Path(out_dir) / f"geom-seg-{at:g}.json"   # qc-bleed.py caches in the same folder under its own name
    if done.is_file():
        return tuple(json.loads(done.read_text()))
    plan, edit = qk.load(plan_path, alt)
    signs, last, pts, tag = {}, {}, {}, None
    rows = []
    for fr in qk.walk(plan, edit, at, frames_dir):
        m = fr["moment"]
        if tag is None:
            tag = f"{m.seg['n']:03}-{m.moment['take']}"
            lit = [n for n, _ in m.jobs]
            pts = {n: side_points(m.sets[n], m.aspect) for n in lit}
            total = m.total
        lum = cv2.GaussianBlur(fr["plate"] @ LUMA, (0, 0), 0.8)
        fgd = cv2.dilate((fr["fg"] > 0.1).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        rec = {"film": fr["film"], "take": fr["take"], "off": {}}
        for n in pts:
            hmat = fr["move"] @ sk.unit_h(m.sets[n]["c"])
            for side in SIDES:
                prof = measure(lum, fgd, hmat, pts[n][side])
                if prof is None:
                    continue
                e, sg = edge_of(prof, signs.get((n, side), 0), last.get((n, side)))
                if e is not None:
                    signs.setdefault((n, side), sg)
                    last[(n, side)] = e
                    rec["off"][f"{n}.{side}"] = round(e, 2)
            if frames_dir and n in fr["glass"]:
                (x0, y0, x1, y1), alpha = fr["glass"][n]
                inside = (alpha > 0.8) & (fr["fg"][y0:y1, x0:x1] < 0.1)
                if inside.sum() > 50:
                    d = np.abs(fr["comp"][y0:y1, x0:x1] - fr["recomp"][y0:y1, x0:x1]).max(axis=2)[inside]
                    rec.setdefault("mis", {})[n] = round(float(np.median(d)), 3)
        if fr["i"] % 6 == 0:
            # UNCOVERED and OVERRUN: is there blank glass outside the picture, or picture over the dark surround?
            for n in pts:
                if n not in fr["glass"]:
                    continue
                (x0, y0, x1, y1), alpha = fr["glass"][n]
                pad = 30
                X0, Y0, X1, Y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
                a = np.zeros((Y1 - Y0, X1 - X0), np.float32)
                a[y0 - Y0:y1 - Y0, x0 - X0:x1 - X0] = alpha
                p = fr["plate"][Y0:Y1, X0:X1]
                clear = fr["fg"][Y0:Y1, X0:X1] < 0.03
                core = (cv2.erode((a > 0.9).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0) & clear
                if core.sum() < 150:
                    continue
                med = np.median(p[core], axis=0)
                mad = np.median(np.abs(p[core] - med), axis=0)
                tol = np.maximum(0.04, 3.5 * mad)
                like = (np.abs(p - med) < tol).all(axis=2) & clear
                inside = a > 0.5
                # glass-coloured pixels joined to the inside
                cnt, lab = cv2.connectedComponents((like | inside).astype(np.uint8), connectivity=4)
                keep = np.isin(lab, np.unique(lab[core]))
                grown = cv2.dilate(inside.astype(np.uint8), np.ones((3, 3), np.uint8))
                ring = (grown == 0) & (cv2.dilate(inside.astype(np.uint8), np.ones((49, 49), np.uint8)) > 0)   # within 24 px outside
                sur = p[(cv2.dilate(inside.astype(np.uint8), np.ones((61, 61), np.uint8)) > 0) & (grown == 0) & clear]
                if len(sur) < 50 or float(med @ LUMA) < 0.07 or float(np.mean((np.abs(sur - med) < tol).all(axis=1))) > 0.5:
                    continue                      # the surround is the glass's own colour here: the measure cannot tell them apart
                unc = cv2.morphologyEx((keep & like & ring).astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
                band = inside & (cv2.erode(inside.astype(np.uint8), np.ones((17, 17), np.uint8)) == 0) & clear
                lum = p @ LUMA
                over = band & (lum < 0.45 * float(med @ LUMA)) & (float(med @ LUMA) > 0.08)
                rec.setdefault("cover", {})[n] = [round(float(unc.sum()) / max(1, inside.sum()), 3), round(float(over.sum()) / max(1, band.sum()), 3)]
        rows.append(rec)
        if fr["i"] == total // 2 and out_dir:
            a = (np.clip(fr["plate"], 0, 1) * 255).astype(np.uint8)[..., ::-1].copy()
            a = cv2.resize(a, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            for n in pts:
                hmat = fr["move"] @ sk.unit_h(m.sets[n]["c"])
                c = sk.apply_h(hmat, sk.glass_contour(m.sets[n], n=200, aspect=m.aspect))
                cv2.polylines(a, [np.round(c * 2 * 8).astype(np.int32)], True, (0, 255, 0), 1, cv2.LINE_AA, 3)
                cx, cy = c.mean(axis=0) * 2
                cv2.putText(a, n, (int(cx) - 20, int(cy)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
            b = (np.clip(fr["comp"], 0, 1) * 255).astype(np.uint8)[..., ::-1]
            b = cv2.resize(b, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
            cv2.imwrite(str(Path(out_dir) / f"{tag}-outline.jpg"), np.hstack([a, b]), [cv2.IMWRITE_JPEG_QUALITY, 85])
    # ---- flags
    flags = []
    keys = sorted({k for r in rows for k in r["off"]})
    for k in keys:
        vals = np.array([r["off"][k] for r in rows if k in r["off"]])
        if len(vals) < max(3, len(rows) // 4):
            continue
        med = float(np.median(vals))
        if abs(med) > FIT:
            flags.append({"kind": "FIT", "set": k, "off": round(med, 2)})

    cover, notes = {}, {}
    for r in rows:
        for n, (u, o) in r.get("cover", {}).items():
            cover.setdefault(n, []).append((u, o))
    for n, v in sorted(cover.items()):
        u, o = float(np.median([x[0] for x in v])), float(np.median([x[1] for x in v]))
        notes[n] = [round(u, 3), round(o, 3)]            # recorded, not flagged: see the header

    def steps(series):
        """Steps of a per-frame series [(film, value or None)]: a change of more than 1 px from one frame to the next
        that STAYS (the medians of the three frames before and after differ by more than 0.7 px), so a one-frame
        misreading under a passing arm is not a jump, and a real jump of the picture against its glass is."""
        out = []
        for i in range(1, len(series)):
            (fa, va), (fb, vb) = series[i - 1], series[i]
            if va is None or vb is None or fb - fa != 1 or abs(vb - va) <= 1.0:
                continue
            before = [v for _, v in series[max(0, i - 3):i] if v is not None]
            after = [v for _, v in series[i:i + 3] if v is not None]
            if abs(np.median(after) - np.median(before)) > 0.7:
                out.append((fb, round(vb - va, 2)))
        return out

    # each set's picture against its own glass (x from left and right, y from top and bottom), and the whole wall's
    per_set = {}
    for r in rows:
        o = r["off"]
        for n in pts:
            sx = (o[f"{n}.right"] - o[f"{n}.left"]) / 2 if f"{n}.left" in o and f"{n}.right" in o else None
            sy = (o[f"{n}.bottom"] - o[f"{n}.top"]) / 2 if f"{n}.top" in o and f"{n}.bottom" in o else None
            per_set.setdefault((n, "x"), []).append((r["film"], sx))
            per_set.setdefault((n, "y"), []).append((r["film"], sy))
    # the wall as a whole: each set's reading less its own median over the shot (a set's standing offset is its fit, not
    # motion; without this the wall's median stepped whenever a set came out from behind the cast), then the median
    # over the sets that read on the frame
    base = {k: float(np.median([v for _, v in ser if v is not None])) for k, ser in per_set.items() if any(v is not None for _, v in ser)}
    slide = []
    for i, r in enumerate(rows):
        dx = [per_set[(n, "x")][i][1] - base[(n, "x")] for n in pts if per_set[(n, "x")][i][1] is not None]
        dy = [per_set[(n, "y")][i][1] - base[(n, "y")] for n in pts if per_set[(n, "y")][i][1] is not None]
        slide.append((r["film"], float(np.median(dx)) if len(dx) >= 2 else None, float(np.median(dy)) if len(dy) >= 2 else None))
    for (n, axis), series in sorted(per_set.items()):
        vals = np.array([v for _, v in series if v is not None])
        if len(vals) < max(6, len(rows) // 3):
            continue
        j = steps(series)
        rng = float(np.percentile(vals, 95) - np.percentile(vals, 5))
        if j:
            flags.append({"kind": "JITTER", "set": f"{n}.{axis}", "jumps": j[:12], "count": len(j)})
        if rng > DRIFT:
            flags.append({"kind": "DRIFT", "set": f"{n}.{axis}", "range": round(rng, 2)})
    # ZOOM: the glass growing or shrinking against the picture (a push-in that the track does not carry): the mean of
    # all four sides' readings, the median over the sets, against its own first value
    zoom, zser = [], {}
    for r in rows:
        o = r["off"]
        for n in pts:
            zser.setdefault(n, []).append(sum(o[f"{n}.{sd}"] for sd in SIDES) / 4 if all(f"{n}.{sd}" in o for sd in SIDES) else None)
    zbase = {n: float(np.median([v for v in ser if v is not None])) for n, ser in zser.items() if any(v is not None for v in ser)}
    for i, r in enumerate(rows):
        vals = [zser[n][i] - zbase[n] for n in pts if zser[n][i] is not None]
        zoom.append((r["film"], float(np.median(vals)) if vals else None))
    zv = np.array([v for _, v in zoom if v is not None])
    if len(zv) >= 4 and float(zv.max() - zv.min()) > 1.5:
        flags.append({"kind": "ZOOM", "axis": "size", "range": round(float(zv.max() - zv.min()), 2)})
    for axis, j in (("x", 1), ("y", 2)):
        series = [(s[0], s[j]) for s in slide]
        v = np.array([x for _, x in series if x is not None])
        if len(v) < 4:
            continue
        jumps = [(series[i][0], round(series[i][1] - series[i - 1][1], 2)) for i in range(1, len(series))
                 if series[i][1] is not None and series[i - 1][1] is not None and abs(series[i][1] - series[i - 1][1]) > 0.75]
        rng = float(np.percentile(v, 97) - np.percentile(v, 3))
        if jumps or rng > 1.5:
            flags.append({"kind": "SLIDE", "axis": axis, "range": round(rng, 2), "jumps": jumps[:12], "count": len(jumps)})
    if frames_dir:
        bad = {}
        for r in rows:
            for n, d in r.get("mis", {}).items():
                if d > 0.045:
                    bad.setdefault(n, []).append(r["film"])
        for n, fl in bad.items():
            flags.append({"kind": "MISMATCH", "set": n, "frames": [fl[0], fl[-1]], "count": len(fl)})
    flags.append({"kind": "_cover", "sets": notes}) if False else None
    res = (tag, at, rows, flags, [(s[0], None if s[1] is None else round(s[1], 2), None if s[2] is None else round(s[2], 2)) for s in slide])
    done.write_text(json.dumps(res))
    return res


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=sk.PROJECT_HELP)
    ap.add_argument("out")
    ap.add_argument("--plan")
    ap.add_argument("--alt")
    ap.add_argument("--only", nargs="+", type=float)
    ap.add_argument("--frames")
    ap.add_argument("--jobs", type=int, default=3)
    a = ap.parse_args()
    out = Path(a.out).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    plan, edit = qk.load(a.plan, a.alt)
    ats = qk.moments(plan, edit, a.only)
    report = {}
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for tag, at, rows, flags, slide in pool.map(one, [(a.plan, a.alt, at, a.frames, str(out)) for at in ats]):
            report[tag] = {"at": at, "frames": len(rows), "flags": flags, "slide": slide, "rows": rows}
            kinds = {}
            for f in flags:
                kinds[f["kind"]] = kinds.get(f["kind"], 0) + 1
            print(f"{tag} at {at}: {len(rows)} frames; " + (", ".join(f"{v} {k}" for k, v in sorted(kinds.items())) or "clean"), flush=True)
            for f in flags:
                print("    ", json.dumps(f), flush=True)
    name = "geom.json" if not a.only else "geom-" + "-".join(f"{t:g}" for t in a.only) + ".json"
    (out / name).write_text(json.dumps(report, indent=0))
    print(f"{out / name}: {len(report)} segments, {sum(len(v['flags']) for v in report.values())} flags")


if __name__ == "__main__":
    main()
