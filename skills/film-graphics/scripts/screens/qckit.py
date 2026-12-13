"""Shared pass of the film-wide QC tools (cut v3i): qc-bleed.py and qc-geom.py.

Not run on its own. For one screens moment it walks the segment's frames exactly as the renderer does (the same
comp-screens.py Moment, the same plan, mattes and tracks) and hands each frame to the caller:

    plate   the take frame, float R'G'B' (H, W, 3)
    comp    the composited frame (recomputed), or, with frames_dir, the EXPORT's own frame (fNNNNN.jpg/png)
    recomp  always the recomputed composite (to prove an export is what the plan draws)
    fg      the foreground alpha the composite used
    glass   {set: (box, alpha)} the lit glass of every set at this frame
    move    the wall's homography at this frame (identity for a static camera)

Film frames are 24 fps, zero-based; take frames are the take's own.
"""
import importlib.util
import json
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenkit as sk  # noqa: E402

_spec = importlib.util.spec_from_file_location("comp_screens", Path(__file__).resolve().parent / "comp-screens.py")
cs = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cs)

W, H, FPS = sk.W, sk.H, sk.FPS


def load(plan_path=None, alt_path=None):
    plan = sk.load_plan(plan_path or sk.PLAN)
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    if alt_path:
        alt = json.loads(Path(alt_path).expanduser().read_text(encoding="utf-8"))
        for seg in alt.get("segments", []):
            edit["segments"][seg["n"] - 1] = seg
    return plan, edit


def moments(plan, edit, only=None):
    out = []
    for m in plan["moments"]:
        seg = sk.segment_at(edit, m["at"])
        if seg is None or (only and not any(abs(m["at"] - t) < 1e-6 for t in only)):
            continue
        out.append(m["at"])
    return out


def read_frame(folder, f):
    for ext in ("jpg", "png"):
        p = Path(folder) / f"f{f:05}.{ext}"
        if p.exists():
            img = cv2.imread(str(p), cv2.IMREAD_COLOR)
            return cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
    raise SystemExit(f"{folder}/f{f:05}: no frame")


def walk(plan, edit, at, frames_dir=None):
    """Yield one dict per frame of the moment's segment."""
    m = cs.Moment(plan, edit, at)
    indices = sk.segment_indices(m.seg)
    low, high = min(indices), max(indices)
    decoded = sk.decode_take_yuv(m.src, low, high)
    n = len(indices)
    f0 = sk.frame(m.seg["in"])
    for i, tf in enumerate(indices):
        raw = decoded[tf - low]
        plate = sk.yuv_to_rgb(raw)
        recomp = sk.yuv_to_rgb(m.comp(raw, tf, i, 0, n))
        move = m.track.get(tf, np.eye(3)) if m.track else np.eye(3)
        glass = {}
        for name, play in m.jobs:
            tape = m.tape(play, n, 0)(i)
            g = m.geometry(name, play, move, tape.shape[:2])
            if g is not None:
                glass[name] = (g["box"], g["glass"])
        comp = read_frame(frames_dir, f0 + i) if frames_dir else recomp
        yield dict(i=i, film=f0 + i, take=tf, plate=plate, comp=comp, recomp=recomp, fg=m.last_fg.copy(), glass=glass,
                   move=move, moment=m)


def other_matte(m, tf):
    """A second, independent model's alpha for this take frame (None when it is not in the cache)."""
    own = (m.moment.get("matte") or {}).get("model", "lite")
    for model in ("general", "lite", "portrait", "matting"):
        if model == own:
            continue
        p = sk.CACHE / "mattes" / model / sk.take_key(m.src) / f"t{tf:04}.png"
        if p.is_file():
            return model, cv2.imread(str(p), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    return None, None


def crop3(img, box, pad=24, scale=3):
    x0, y0, x1, y1 = box
    x0, y0, x1, y1 = max(0, x0 - pad), max(0, y0 - pad), min(W, x1 + pad), min(H, y1 + pad)
    c = (np.clip(img[y0:y1, x0:x1], 0, 1) * 255 + 0.5).astype(np.uint8)
    return cv2.resize(cv2.cvtColor(c, cv2.COLOR_RGB2BGR), None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
