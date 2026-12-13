#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""QC 1 of cut v3i: the per-frame BLEED check. Tape pixels inside a person or a prop, on every frame of every screens
segment (the director on v3h: "no bleeding shots where hair, legs or other items or props bleed to screens").

    python3 qc-bleed.py OUT_DIR [--plan FILE] [--alt FILE] [--only 56.3 57.64] [--frames DIR] [--jobs 3]

--frames DIR: the EXPORT's own frames (fNNNNN.jpg, film frame numbers): the tape pixels are then read from the export,
not from a recomputed composite, so the check is of what the director plays.

What counts as "in front of the glass" is decided WITHOUT the composite's own matte, by two independent witnesses:

  A  another model's matte (make-mattes.py --model general, or lite where the moment itself uses general):
     alpha > 0.6;
  B  the clean wall: per pixel, the median of the take's frames where neither model sees anything in front (carried
     by the wall's track when the camera moves). A pixel of this frame that is darker than the clean wall by more than
     0.05 (dark hair, black leggings, dark clothing, the remote) or differs from it in colour by more than 0.14 is in
     front. A held frame (a freeze) has no B;
  C  the dark witness: a pixel darker than this frame's own blank glass (its 12th percentile) by more than 0.06 and
     within 14 px of the composite's matte: dark hair, leggings or a remote joined to the cast that the matte leaves
     out, also when the person stands still (where B cannot see). Not on a wall whose blank glass is itself black;
  D  black where glass should be: darker than 60 % of the blank glass's level, anywhere well inside a glass, in a
     patch that survives a 5 px opening (a legging no matte sees, standing over one set for the whole shot).

A BLEED pixel is one that a witness puts in front, that lies inside a lit glass, and where the tape is drawn: the
composite differs from the plate by more than 0.05 and the composite's own matte lets more than half of the tape
through. Reported per frame: the area in pixels for each witness and the box of the largest patch. A frame is FLAGGED
when a witness has a connected patch of MINPATCH px or more after a 3 px opening (a patch, not a hairline). Every flagged frame is written as a 3x crop pair (plate |
film, the bleed outlined) in OUT_DIR/<segment>/ for eyes.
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
MINPATCH = 20
LUMA = np.float32([0.2126, 0.7152, 0.0722])


def one(args):
    plan_path, alt, at, frames_dir, out_dir = args
    done = Path(out_dir) / f"bleed-seg-{at:g}.json"   # qc-geom.py caches in the same folder under its own name
    if done.is_file():
        return tuple(json.loads(done.read_text()))
    plan, edit = qk.load(plan_path, alt)
    frames = []
    u8 = lambda x: (np.clip(x, 0, 1) * 255 + 0.5).astype(np.uint8)       # kept as bytes: a wall of 88 frames must fit the cap
    for fr in qk.walk(plan, edit, at, frames_dir):
        m = fr.pop("moment")
        g = np.zeros((H, W), np.float32)
        for box, alpha in fr["glass"].values():
            x0, y0, x1, y1 = box
            g[y0:y1, x0:x1] = np.maximum(g[y0:y1, x0:x1], alpha)
        model, other = qk.other_matte(m, fr["take"])
        frames.append(dict(film=fr["film"], take=fr["take"], plate=u8(fr["plate"]), comp=u8(fr["comp"]),
                           fg=u8(fr["fg"]), g=u8(g), other=None if other is None else u8(other),
                           move=fr["move"], model=model))

    class F16:                                     # the stored bytes read back as floats, one frame at a time
        def __init__(self, a):
            self.a = a

        def astype(self, _):
            return self.a.astype(np.float32) / 255
    for f in frames:
        for k in ("plate", "comp", "fg", "g", "other"):
            if f[k] is not None:
                f[k] = F16(f[k])
    seg = m.seg
    tag = f"{seg['n']:03}-{m.moment['take']}"
    if not frames:
        return tag, at, []
    # ---- witness B: the clean wall (not for a held frame)
    takes = sorted({f["take"] for f in frames})
    clean = None
    if len(takes) >= 6:
        by_take = {}
        for f in frames:
            by_take.setdefault(f["take"], f)
        stack = []
        for tf in takes:
            f = by_take[tf]
            inv = np.linalg.inv(f["move"])
            seen = np.maximum(f["fg"].astype(np.float32), f["other"].astype(np.float32) if f["other"] is not None else 0)
            near = cv2.dilate((seen > 0.03).astype(np.uint8), np.ones((11, 11), np.uint8))
            lum = (f["plate"].astype(np.float32) @ LUMA)
            rgb = f["plate"].astype(np.float32).copy()
            if not np.allclose(inv, np.eye(3)):
                rgb = cv2.warpPerspective(rgb, inv, (W, H), flags=cv2.INTER_LINEAR, borderValue=(np.nan, np.nan, np.nan))
                near = cv2.warpPerspective(near, inv, (W, H), flags=cv2.INTER_NEAREST, borderValue=1)
            rgb[near > 0] = np.nan
            stack.append(rgb.astype(np.float16))
        stack = np.stack(stack)
        clean = np.empty((H, W, 3), np.float32)
        for r0 in range(0, H, 48):                       # in bands of rows: the median's working copies stay small
            band = stack[:, r0:r0 + 48].astype(np.float32)
            count = np.isfinite(band[..., 0]).sum(axis=0)
            with np.errstate(all="ignore"):
                med = np.nanmedian(band, axis=0)
            med[count < max(3, len(takes) // 6)] = np.nan
            clean[r0:r0 + 48] = med
        del stack
    rows, tiles = [], []
    for f in frames:
        plate, comp = f["plate"].astype(np.float32), f["comp"].astype(np.float32)
        fg, g = f["fg"].astype(np.float32), f["g"].astype(np.float32)
        inside = cv2.erode((g > 0.6).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        drawn = inside & (fg < 0.5) & (np.abs(comp - plate).max(axis=2) > 0.05)
        wit = {}
        if f["other"] is not None:
            wit["A"] = (f["other"].astype(np.float32) > 0.6) & drawn
        if clean is not None:
            c = clean if np.allclose(f["move"], np.eye(3)) else cv2.warpPerspective(clean, f["move"], (W, H), flags=cv2.INTER_LINEAR,
                                                                                    borderValue=(np.nan, np.nan, np.nan))
            ok = np.isfinite(c[..., 0])
            c0 = np.nan_to_num(c)
            darker = (c0 @ LUMA) - (plate @ LUMA) > 0.05
            colour = np.abs(plate - c0).max(axis=2) > 0.14
            wit["B"] = ok & (darker | colour) & drawn
        # witness C: dark things joined to the cast (hair, leggings, a remote) that the composite's matte leaves out:
        # darker than this frame's own blank glass by more than 0.06, within 14 px of the matte
        blank = inside & (fg < 0.03) & (f["other"].astype(np.float32) < 0.1 if f["other"] is not None else True)
        if blank.sum() > 400 and (fg > 0.5).any():
            lum = plate @ LUMA
            level = float(np.percentile(lum[blank], 12))
            near = cv2.dilate((fg > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29))) > 0
            if level > 0.09:
                deep = cv2.erode((g > 0.9).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0   # clear of the tube's dark lip
                wit["C"] = (lum < level - 0.06) & near & drawn & deep
        # witness D: black where glass should be, anywhere (a legging that no matte sees and that never leaves the set, so
        # B has no clean wall there): darker than HALF the frame's blank-glass level, well inside the glass
        if blank.sum() > 400:
            lum = plate @ LUMA
            level = float(np.percentile(lum[blank], 12))
            if level > 0.09:
                deep = cv2.erode((g > 0.9).astype(np.uint8), np.ones((15, 15), np.uint8)) > 0
                d = ((lum < 0.6 * level) & drawn & deep).astype(np.uint8)
                wit["D"] = cv2.morphologyEx(d, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)) > 0
        row = {"film": f["film"], "take": f["take"]}
        worst, flagged = None, False
        row['witnesses'] = sorted(wit)
        for k, mask in wit.items():
            # a patch, not a line: one-pixel strips along a glass edge (the clean wall a fraction of a pixel off) and
            # single strands are opened away; what is left is tape lying ON something
            mask = cv2.morphologyEx(mask.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            cnt, lab, st, _ = cv2.connectedComponentsWithStats(mask, 8)
            big = [(int(st[j, cv2.CC_STAT_AREA]), [int(st[j, 0]), int(st[j, 1]), int(st[j, 0] + st[j, 2]), int(st[j, 1] + st[j, 3])])
                   for j in range(1, cnt) if st[j, cv2.CC_STAT_AREA] >= MINPATCH]
            big.sort(reverse=True)
            row[k] = int(mask.sum())
            row[k + "patches"] = big[:4]
            if big:
                flagged = True
                if worst is None or big[0][0] > worst[0]:
                    worst = (big[0][0], big[0][1], mask)
        row["flag"] = flagged
        rows.append(row)
        if flagged and out_dir:
            x0, y0, x1, y1 = worst[1]
            cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
            hw, hh = max(60, (x1 - x0) // 2 + 30), max(45, (y1 - y0) // 2 + 30)
            box = [cx - hw, cy - hh, cx + hw, cy + hh]
            a, b = qk.crop3(plate, box, 0), qk.crop3(comp, box, 0)
            xx0, yy0 = max(0, box[0]), max(0, box[1])
            mm = cv2.resize(worst[2][yy0:min(H, box[3]), xx0:min(W, box[2])], (b.shape[1], b.shape[0]), interpolation=cv2.INTER_NEAREST)
            cc = b.copy()
            cont, _ = cv2.findContours(mm, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            cv2.drawContours(cc, cont, -1, (0, 0, 255), 1)
            tile = np.hstack([a, b, cc])
            cv2.putText(tile, f"f{f['film']} t{f['take']} A{row.get('A', '-')} B{row.get('B', '-')} C{row.get('C', '-')} D{row.get('D', '-')}", (4, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.45, (0, 255, 255), 1)
            folder = Path(out_dir) / tag
            folder.mkdir(parents=True, exist_ok=True)
            cv2.imwrite(str(folder / f"f{f['film']:05}.jpg"), tile, [cv2.IMWRITE_JPEG_QUALITY, 88])
    done.write_text(json.dumps((tag, at, rows)))
    return tag, at, rows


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
    jobs = [(a.plan, a.alt, at, a.frames, str(out)) for at in ats]
    report = {}
    with ProcessPoolExecutor(max_workers=a.jobs) as pool:
        for tag, at, rows in pool.map(one, jobs):
            flagged = [r for r in rows if r["flag"]]
            report[tag] = {"at": at, "frames": len(rows), "flagged": len(flagged), "rows": rows}
            worst = max((max([p[0] for p in r.get("Apatches", []) + r.get("Bpatches", []) + r.get("Cpatches", []) + r.get("Dpatches", [])] or [0]) for r in rows), default=0)
            print(f"{tag} at {at}: {len(rows)} frames, {len(flagged)} flagged, largest patch {worst} px"
                  + (f", film frames {flagged[0]['film']}-{flagged[-1]['film']}" if flagged else ""), flush=True)
    name = "bleed.json" if not a.only else "bleed-" + "-".join(f"{t:g}" for t in a.only) + ".json"
    (out / name).write_text(json.dumps(report, indent=0))
    total = sum(v["flagged"] for v in report.values())
    print(f"{out / name}: {len(report)} segments, {sum(v['frames'] for v in report.values())} frames, {total} flagged")


if __name__ == "__main__":
    main()
