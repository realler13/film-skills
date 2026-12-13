"""Shared code of the screens pass: the glass shape, the wall track, the one look, the composite, and the project
settings every tool of this folder reads (below the imports).

Imported by the tools beside it (Python scripts with numpy and OpenCV); it is not run on its own. Written for film 4's
cut v3 (version names such as v3e in the comments are that film's history of each rule). The plan it reads is the
screens plan (--screens, default 11-cut/motion/screens-plan.json):

    look      overrides of LOOK below (none are needed; one look for every set in the film)
    tapes     name -> file (relative to the project), credit; "crop": [x0, y0, x1, y1] as parts of the frame, the
              piece of the tape that is picture (a border or a station's lower third left out; black bars are found
              and left out without it); "focus"/"zoom": the default framing of this tape on any set (THE RULE FOR
              BURNED-IN LETTERING: the cover-crop keeps a caption whole or leaves it out, never cuts through it);
              "fit": "contain" (v3i) shows the whole picture inside the glass, black above and below
    moments   one per take segment, by its first song second ("at"):
        take     the take's file stem
        ref      the TAKE frame the sets were fitted on
        aspect   width over height of the real glass (4/3 unless the fit measured a frontal wall)
        sets     name -> {"c": four corners (top left, top right, bottom right, bottom left) of the glass's bounding
                 quad at the ref frame, "r": corner radius as a part of the half height, "b": [bx, by] how far the
                 side and top edges bow in toward the corners} or {"like": set, "via": [a, b]}: the set "like"
                 carried by the plane move that takes set a to set b (the next one along a row or column, in true
                 perspective), with optional "d": [dx, dy] and its own "r" and "b"
        camera   "static", or "tracked": fit-glass.py --track (or track-wall.py) wrote a homography per take frame
                 to CACHE/tracks/
        matte    {"model": a model of make-mattes.py, "levels": [lo, hi], "grow": px and "soft": sigma (THE RULE FOR
                 AN OUT-OF-FOCUS EDGE: the alpha is widened by "grow" and blurred by "soft", so the tape fades out
                 under the soft edge instead of stopping at a hard line inside it), "drop": polygons that are never
                 foreground, "add": polygons that always are (each a list of points, or {"keys": {take frame:
                 points}} interpolated), "none": true for a shot nothing crosses, "pink": true adds the bench's pink leather
                 (never glass) where the model's matte lets a cushion through, "diff": the difference key against the
                 clean wall, for a static camera: {"from": [a, b] take frames for the clean plate, "polys": where it
                 applies, "lo", "hi", "frames"} (see diff_matte), "override": [{"frames": [a, b], "model": ...}] another
                 model's matte for those take frames (where the moment's own model loses someone), "dark": the dark-hair
                 key (v3e, see dark_matte): {"polys", "near", "glass", "lo", "hi", "frames"}, "light": the same for fair strands
                 over dark glass (v3k, see light_matte), "close": the solid key
                 (v3i, comp-screens.py): {"polys", "px", "frames"} closes the alpha's notches inside the polygons, "trim": the
                 halo trim (v3j, comp-screens.py): {"lo", "hi", "sigma"} keeps the band that "grow"/"soft" add only
                 where the plate differs from the glass beside it, so a moving hand gets no dark outline}
        plays    [{"sets": [...] or "*", "tape": name, "in": seconds at the segment's first frame, "freeze": bool,
                  "zoom": >= 1 a closer piece of the tape, "focus": [x, y] the centre of that piece (0..1), "extend": true lets the
                  piece run past the tape's edge, mirrored (more of the same floor)}]
                 or wall mode {"wall": [[row of set names], ...], "tape": ...}: one picture across all of them,
                 split by the real bezels
        blur     sigma in px: the wall is out of focus in this shot, so the pictures (and the glass edges) are blurred
                 by as much as the sets themselves are (focus is the lens's, not the look's)
        edges    "any": this wall's glass is darker than its bezel (the big oblique sets); the fit and the check then
                 take an edge of either polarity
        lens     a magnifier: {"set": the set it enlarges, or "sets": [...] or ["*"] (v3e: every set it crosses),
                 "shape": "ellipse", "keys": {take frame: [cx, cy, a, b, angle]}, "inner", "mag", "look", "shine"}
        dark     {set: the treatment or bible line that says it is dark at this beat}
        settle   {set: {side: {take frame: px}}} (v3k): sides moved onto the plate's glass edge per frame, from
                 qc-geom.py's readings (see settle_sets)
        paint    [{"box": [x0, y0, x1, y1], "from": [xa, xb]}]: a thing painted out of the plate before anything else:
                 every row of the box takes the mean of the plate's columns xa..xb on that row (plain ground beside
                 it), with a soft edge; the box follows the camera's track

Colour: everything is composited in R'G'B' (gamma) floats, 0..1, from and to limited-range BT.709 4:2:0.
"""

import json
import os
import subprocess
from pathlib import Path

import cv2
import numpy as np

# ------------------------------------------------------------------------------------------- the project settings
#
# Every tool of this folder takes the same project options, on its command line or from the environment. They are
# read here, once, when the tool imports this module, and taken off the command line so the tool's own parser never
# sees them (argument first, then the environment variable, then the default):
#
#   --project DIR   SCREENS_PROJECT   the film's root; take and tape "file" paths resolve against it   (default: .)
#   --edit FILE     SCREENS_EDIT      the edit-decisions file          (default: 11-cut/edit-decisions.json)
#   --screens FILE  SCREENS_PLAN      the screens plan (schema above and in references/screens.md)
#                                                                      (default: 11-cut/motion/screens-plan.json)
#   --rough FILE    SCREENS_ROUGH     the rough pass that fit-glass.py --seed starts from
#                                                                      (default: 11-cut/motion/screens-rough.json)
#   --cache DIR     SCREENS_CACHE     mattes, tracks, clean plates, overlays (default: 11-cut/out/screens-cache)
#   --fps N         SCREENS_FPS       the cut's frame rate               (default: the edit's "fps", else 24)
#   --size WxH      SCREENS_SIZE      the cut's frame size; takes are scaled to it
#                                                                (default: the edit's "size", else 1280x720)
#   SCREENS_TRACKS (environment only) a folder of an earlier cut's tracks; a track file there wins (a QC baseline)
#
# Relative paths are taken from the project root. Paths in the plan and the edit are relative to the project root.

import sys as _sys
_sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder

PROJECT_OPTIONS = {"--project": "SCREENS_PROJECT", "--edit": "SCREENS_EDIT", "--screens": "SCREENS_PLAN",
                   "--rough": "SCREENS_ROUGH", "--cache": "SCREENS_CACHE", "--fps": "SCREENS_FPS",
                   "--size": "SCREENS_SIZE"}


def _take_project_options(argv):
    found, rest, i = {}, [argv[0]] if argv else [], 1
    while i < len(argv):
        a = argv[i]
        key = a.split("=", 1)[0]
        if key in PROJECT_OPTIONS:
            if "=" in a:
                found[key] = a.split("=", 1)[1]
            elif i + 1 < len(argv):
                found[key] = argv[i + 1]
                i += 1
            else:
                raise SystemExit(f"{a} needs a value")
        else:
            rest.append(a)
        i += 1
    return found, rest


_found, _sys.argv[:] = _take_project_options(list(_sys.argv))


def _setting(flag, default):
    return _found.get(flag) or os.environ.get(PROJECT_OPTIONS[flag]) or default


ROOT = Path(_setting("--project", ".")).expanduser().resolve()


def _path(flag, default):
    p = Path(_setting(flag, default)).expanduser()
    return p if p.is_absolute() else ROOT / p


EDIT = _path("--edit", "11-cut/edit-decisions.json")
PLAN = _path("--screens", "11-cut/motion/screens-plan.json")
ROUGH = _path("--rough", "11-cut/motion/screens-rough.json")
CACHE = _path("--cache", "11-cut/out/screens-cache")
try:                                   # the edit's own "fps" and "size" are the defaults when it has them
    _edit_head = json.loads(EDIT.read_text(encoding="utf-8")) if EDIT.is_file() else {}
except ValueError:
    _edit_head = {}
_size = _edit_head.get("size")
FPS = float(_setting("--fps", str(_edit_head.get("fps", 24))))
FPS = int(FPS) if FPS == int(FPS) else FPS
W, H = (int(v) for v in _setting("--size", f"{_size[0]}x{_size[1]}" if _size else "1280x720").lower().split("x"))
del _edit_head, _size
PROJECT_HELP = ("project options (any tool): --project DIR, --edit FILE, --screens FILE, --rough FILE, --cache DIR, "
                "--fps N, --size WxH, or the SCREENS_* environment variables; see screenkit.py")

# THE ONE LOOK. Every set in the film is drawn with these numbers; a moment cannot change them.
LOOK = {
    "lines": 100,          # scanlines per glass height, on every set (they fade out where a line is under ~1.3 px)
    "lineDepth": 0.20,     # how dark a scanline's trough is when fully resolved
    "black": 0.035,        # the tape's 2nd percentile lands here
    "white": 0.90,         # and its 98th here (gains kept inside "gain")
    "gain": [0.75, 1.6],
    "mid": 0.40,           # the tape's median is pulled toward this with a gamma kept inside "gamma"
    "gamma": [0.8, 1.25],
    "saturation": 1.10,
    "bloom": 0.18,         # screen-blended blur of the picture, sigma = bloomSigma x glass height
    "bloomSigma": 0.022,
    "vignette": 0.06,      # darkening toward the glass edge (v3c: 0.22 read as a dark rim inside the bezel)
    "reflect": 0.65,       # the plate's own blank glass (its grey and its reflections) laid over the tape (screen)
    "halo": 0.0,           # the picture's light on the bezel just outside the glass (v3c: nothing over the bezel)
    "haloSigma": 0.045,
    "edge": 1.4,           # softness of the glass edge in picture pixels
    "overscan": 1.02,      # the picture runs a little past the glass's quad (it is clipped by the outline)
}


def frame(seconds):
    return int(seconds * FPS + 0.5)


def take_key(src):
    name = Path(src["file"]).stem
    if src.get("rect"):
        name += "-rect" + "x".join(str(int(v)) for v in src["rect"])
    if src.get("zoom"):
        name += f"-zoom{src['zoom']}"
    return name


def take_chain(src, first, last):
    chain = [f"trim=start_frame={first}:end_frame={last + 1}", "setpts=PTS-STARTPTS"]
    if src.get("rect"):
        x, y, w, h = src["rect"]
        chain.append(f"crop={w}:{h}:{x}:{y}")
    if src.get("zoom"):
        z = src["zoom"]
        chain.append(f"crop=trunc(iw/{z}/2)*2:trunc(ih/{z}/2)*2")
    chain.append(f"scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=limited,setsar=1,format=yuv420p")
    return chain


def decode_take_yuv(src, first, last):
    """Take frames first..last as the renderer decodes them: a list of raw yuv420p frames (bytes)."""
    size = W * H * 3 // 2
    data = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(ROOT / src["file"]), "-an",
                                    "-vf", ",".join(take_chain(src, first, last)), "-fps_mode", "passthrough",
                                    "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"])
    count = last - first + 1
    if len(data) != count * size:
        raise RuntimeError(f"{src['file']}: asked for {count} frames, got {len(data) / size:g}")
    return [data[i * size:(i + 1) * size] for i in range(count)]


def yuv_to_rgb(raw):
    """One raw limited-range BT.709 yuv420p frame to float R'G'B' (H, W, 3), 0..1."""
    a = np.frombuffer(raw, np.uint8)
    y = a[:W * H].reshape(H, W).astype(np.float32)
    u = a[W * H:W * H * 5 // 4].reshape(H // 2, W // 2).astype(np.float32)
    v = a[W * H * 5 // 4:].reshape(H // 2, W // 2).astype(np.float32)
    u = cv2.resize(u, (W, H), interpolation=cv2.INTER_LINEAR)
    v = cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR)
    yy = (y - 16) / 219
    cb, cr = (u - 128) / 224, (v - 128) / 224
    r = yy + 1.5748 * cr
    g = yy - 0.1873 * cb - 0.4681 * cr
    b = yy + 1.8556 * cb
    return np.clip(np.dstack([r, g, b]), 0, 1)


def rgb_to_yuv_planes(rgb):
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    yy = 0.2126 * r + 0.7152 * g + 0.0722 * b
    y = 16 + 219 * yy
    u = 128 + 224 * (b - yy) / 1.8556
    v = 128 + 224 * (r - yy) / 1.5748
    return y, u, v


def write_back(raw, rgb, boxes):
    """The frame's bytes with the boxes (x0, y0, x1, y1) taken from rgb; everything else is the plate, untouched."""
    out = np.frombuffer(raw, np.uint8).copy()
    yp = out[:W * H].reshape(H, W)
    up = out[W * H:W * H * 5 // 4].reshape(H // 2, W // 2)
    vp = out[W * H * 5 // 4:].reshape(H // 2, W // 2)
    for x0, y0, x1, y1 in boxes:
        x0, y0 = max(0, x0 // 2 * 2), max(0, y0 // 2 * 2)
        x1, y1 = min(W, (x1 + 1) // 2 * 2), min(H, (y1 + 1) // 2 * 2)
        if x1 <= x0 or y1 <= y0:
            continue
        y, u, v = rgb_to_yuv_planes(rgb[y0:y1, x0:x1])
        yp[y0:y1, x0:x1] = np.clip(y + 0.5, 16, 235).astype(np.uint8)
        hw = ((x1 - x0) // 2, (y1 - y0) // 2)
        up[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = np.clip(cv2.resize(u, hw, interpolation=cv2.INTER_AREA) + 0.5, 16, 240)
        vp[y0 // 2:y1 // 2, x0 // 2:x1 // 2] = np.clip(cv2.resize(v, hw, interpolation=cv2.INTER_AREA) + 0.5, 16, 240)
    return out.tobytes()


# ---------------------------------------------------------------------------------------------------- the glass

UNIT = np.float32([[-1, -1], [1, -1], [1, 1], [-1, 1]])


def unit_h(corners):
    """The homography that carries the unit square (-1..1) to the four corners."""
    return cv2.getPerspectiveTransform(UNIT, np.float32(corners)).astype(np.float64)


def apply_h(h, pts):
    pts = np.asarray(pts, np.float64)
    p = np.c_[pts, np.ones(len(pts))] @ h.T
    return p[:, :2] / p[:, 2:3]


def quad_size(corners):
    c = np.asarray(corners, float)
    w = (np.linalg.norm(c[1] - c[0]) + np.linalg.norm(c[2] - c[3])) / 2
    h = (np.linalg.norm(c[3] - c[0]) + np.linalg.norm(c[2] - c[1])) / 2
    return w, h


def glass_f(u, v, r, bx, by, aspect):
    """The tube face in unit coordinates: f < 1 inside, f = 1 on the edge. Also the bowed coordinates (u', v'), in
    which the picture is laid so that its edges follow the glass's."""
    au, av = np.abs(u), np.abs(v)
    up = au / np.maximum(1 - bx * np.minimum(av, 1.5) ** 2, 0.2)
    vp = av / np.maximum(1 - by * np.minimum(au, 1.5) ** 2, 0.2)
    ry = max(r, 1e-3)
    rx = min(max(r / aspect, 1e-3), 0.95)
    qx = np.maximum(up - (1 - rx), 0) / rx
    qy = np.maximum(vp - (1 - ry), 0) / ry
    rr = min(rx, ry)
    corner = (1 - rr) + rr * np.hypot(qx, qy)
    f = np.maximum(np.maximum(up, vp), np.where((qx > 0) & (qy > 0), corner, 0))
    return f, np.sign(u) * up, np.sign(v) * vp


def glass_contour(s, n=240, scale=1.0, aspect=4 / 3):
    """n points round the glass edge in unit coordinates (scale 1), or just inside or outside it."""
    r, (bx, by) = s.get("r", 0.2), s.get("b", [0.05, 0.05])
    t = (np.arange(n) + 0.5) / n * 2 * np.pi
    du, dv = np.cos(t), np.sin(t)
    lo, hi = np.zeros(n), np.full(n, 2.0)
    for _ in range(26):
        mid = (lo + hi) / 2
        f, _, _ = glass_f(mid * du, mid * dv, r, bx, by, aspect)
        inside = f < 1
        lo, hi = np.where(inside, mid, lo), np.where(inside, hi, mid)
    return np.c_[lo * du, lo * dv] * scale


def resolve_sets(moment):
    """Every set of a moment with corners: the "like" sets carried along their row or column in perspective."""
    sets, out = moment.get("sets", {}), {}

    def get(name, depth=0):
        if name in out:
            return out[name]
        s = sets[name]
        if "like" in s:
            if depth > 8:
                raise ValueError(f"sets refer to each other in a circle at {name}")
            base = get(s["like"], depth + 1)
            a, b = (get(k, depth + 1) for k in s["via"])
            move = unit_h(b["c"]) @ np.linalg.inv(unit_h(a["c"]))
            steps = s.get("steps", 1)
            if steps < 0:
                move, steps = np.linalg.inv(move), -steps
            c = np.asarray(base["c"], float)
            for _ in range(steps):
                c = apply_h(move, c)
            c = c + np.asarray(s.get("d", [0, 0]), float)
            new = {"c": c.tolist(), "r": s.get("r", base.get("r", 0.2)), "b": s.get("b", base.get("b", [0.05, 0.05]))}
        else:
            new = {"c": s["c"], "r": s.get("r", 0.2), "b": s.get("b", [0.05, 0.05])}
        out[name] = new
        return new

    for name in sets:
        get(name)
    return out


SIDE_CORNERS = {"top": (0, 1), "right": (1, 2), "bottom": (3, 2), "left": (0, 3)}


def settle_sets(moment, sets, f):
    """THE SIDE SETTLE ("settle", v3k): a set's sides moved onto the plate's own glass edge, frame by frame. The geometry
    check (qc-geom.py) measures, per frame and per side, how far the plate's glass edge lies from the picture's
    edge (positive outward). Where a fitted side sits off its glass, or a set's picture drifts or steps against its glass
    while the wall's track does not, the measured (and smoothed) offsets are written here, {set: {side: {take frame:
    px}}}, and each side's two corners are moved by that many pixels along the side's outward normal (frames between
    keys interpolated, held outside them). The plate is not touched; only the picture follows its glass. Written by
    the v3k settle tool from qc-geom's readings, never by hand."""
    spec = moment.get("settle")
    if not spec:
        return sets
    out = dict(sets)
    for name, sides in spec.items():
        if name not in sets:
            continue
        c = np.asarray(sets[name]["c"], float).copy()
        centre = c.mean(axis=0)
        for side, keys in sides.items():
            ks = sorted((int(k), float(v)) for k, v in keys.items())
            d = float(np.interp(f, [k for k, _ in ks], [v for _, v in ks]))
            if abs(d) < 1e-3:
                continue
            a, b = SIDE_CORNERS[side]
            t = c[b] - c[a]
            nrm = np.array([t[1], -t[0]]) / max(np.linalg.norm(t), 1e-6)
            if np.dot((c[a] + c[b]) / 2 - centre, nrm) < 0:
                nrm = -nrm
            c[a] = c[a] + d * nrm
            c[b] = c[b] + d * nrm
        out[name] = {**sets[name], "c": c.tolist()}
    return out


# ---------------------------------------------------------------------------------------------------- the plan

def load_plan(path=None):
    plan = json.loads(Path(path or PLAN).read_text(encoding="utf-8"))
    look = dict(LOOK)
    look.update(plan.get("look", {}))
    plan["look"] = look
    return plan


def find_moment(plan, at):
    return next((m for m in plan["moments"] if abs(m["at"] - at) < 1e-6), None)


def segment_at(edit, at):
    return next((s for s in edit["segments"] if abs(s["in"] - at) < 1e-6), None)


def segment_indices(seg):
    src = seg["source"]
    n = frame(seg["out"]) - frame(seg["in"])
    if src["kind"] == "freeze":          # one frame of a take, held: a set as a frame round a full-frame tape
        return [frame(src["at"])] * n
    first, speed = frame(src["in"]), src.get("speed", 1.0)
    return [first + int(speed * i + 1e-6) for i in range(n)]


def track_path(moment, src):
    name = f"{take_key(src)}-ref{moment.get('ref', 0)}.json"
    old = os.environ.get("SCREENS_TRACKS")      # an earlier cut's tracks (a QC baseline): a file there wins
    if old and (Path(old) / name).is_file():
        return Path(old) / name
    return CACHE / "tracks" / name


def load_track(moment, src):
    """take frame -> 3x3 homography from the ref frame to that frame; {} for a static camera."""
    if moment.get("camera", "static") != "tracked":
        return {}
    path = track_path(moment, src)
    if not path.is_file():
        raise SystemExit(f"{path} is missing: run fit-glass.py --track {moment['at']}")
    return {int(k): np.array(v) for k, v in json.loads(path.read_text())["frames"].items()}


def polygon_at(poly, f):
    """A drawn polygon at take frame f: fixed points, or keyframes interpolated (held outside them)."""
    if isinstance(poly, dict):
        keys = sorted((int(k), np.asarray(v, float)) for k, v in poly["keys"].items())
        if f <= keys[0][0]:
            return keys[0][1]
        if f >= keys[-1][0]:
            return keys[-1][1]
        for (fa, pa), (fb, pb) in zip(keys, keys[1:]):
            if fa <= f <= fb:
                return pa + (pb - pa) * (f - fa) / (fb - fa)
    return np.asarray(poly, float)


def load_matte(moment, src, f):
    """The foreground alpha (float H x W, 1 is in front of the sets) of take frame f: the model's matte from the
    cache, its levels, then the drawn polygons."""
    spec = moment.get("matte") or {}
    if spec.get("none"):
        alpha = np.zeros((H, W), np.float32)
    else:
        model = spec.get("model", "lite")
        for o in spec.get("override", []):   # a stronger model for the frames where the moment's own one fails
            if o["frames"][0] <= f <= o["frames"][1]:
                model = o["model"]
        path = CACHE / "mattes" / model / take_key(src) / f"t{f:04}.png"
        img = cv2.imread(str(path), cv2.IMREAD_GRAYSCALE)
        if img is None:
            raise SystemExit(f"{path} is missing: run make-mattes.py --only {moment['at']}")
        lo, hi = spec.get("levels", [0.06, 0.90])
        alpha = np.clip((img.astype(np.float32) / 255 - lo) / (hi - lo), 0, 1)
        for u in spec.get("union", []):      # v3c: another model's matte added (the larger alpha wins) for those frames
            if u["frames"][0] <= f <= u["frames"][1]:
                upath = CACHE / "mattes" / u["model"] / take_key(src) / f"t{f:04}.png"
                more = cv2.imread(str(upath), cv2.IMREAD_GRAYSCALE)
                if more is None:
                    raise SystemExit(f"{upath} is missing: run make-mattes.py --model {u['model']}")
                alpha = np.maximum(alpha, np.clip((more.astype(np.float32) / 255 - lo) / (hi - lo), 0, 1))
        if spec.get("grow"):          # an out-of-focus subject: its soft edge reaches further than the model's alpha
            g = float(spec["grow"])
            k = int(np.ceil(g)) * 2 + 1
            alpha = cv2.dilate(alpha, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
        if spec.get("soft"):
            alpha = cv2.GaussianBlur(alpha, (0, 0), float(spec["soft"]))
    for key, value in (("drop", 0.0), ("add", 1.0)):
        if spec.get(key):
            mask = np.zeros((H, W), np.uint8)
            for poly in spec[key]:
                cv2.fillPoly(mask, [np.round(polygon_at(poly, f) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
            m = cv2.GaussianBlur(mask, (0, 0), 1.0).astype(np.float32) / 255
            alpha = alpha * (1 - m) if value == 0 else np.maximum(alpha, m)
    return alpha


# ------------------------------------------------------------------------------------------- the difference key

def clean_plate(moment, src):
    """The wall with nobody in front of it, for a static camera: per pixel, the median of the take's frames
    "from": [a, b] where the model's matte says nothing is in front (NaN where something always is). Only the box
    round the difference key's polygons is kept. Cached in CACHE/clean/."""
    spec = moment["matte"]["diff"]
    a, b = spec["from"]
    pts = np.concatenate([np.asarray(polygon_at(p, k), float) for p in spec["polys"]
                          for k in ([int(x) for x in p["keys"]] if isinstance(p, dict) else [0])])
    x0, y0 = np.maximum(np.floor(pts.min(axis=0)).astype(int) - 4, 0)
    x1, y1 = np.minimum(np.ceil(pts.max(axis=0)).astype(int) + 4, [W, H])
    path = CACHE / "clean" / f"{take_key(src)}-{a}-{b}-{x0}-{y0}-{x1}-{y1}.npy"
    if path.is_file():
        return np.load(path), (x0, y0, x1, y1)
    plain = {k: v for k, v in (moment.get("matte") or {}).items() if k not in ("diff", "add")}
    stack = []
    for i, raw in enumerate(decode_take_yuv(src, a, b)):
        rgb = yuv_to_rgb(raw)[y0:y1, x0:x1]
        alpha = load_matte({**moment, "matte": plain}, src, a + i)[y0:y1, x0:x1]
        near = cv2.dilate((alpha > 0.03).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0   # keep clear of soft edges
        rgb[near] = np.nan
        stack.append(rgb)
    clean = np.nanmedian(np.stack(stack), axis=0).astype(np.float32)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.save(path, clean)
    return clean, (x0, y0, x1, y1)


def diff_matte(moment, src, plate, f, cache):
    """THE DIFFERENCE KEY ("matte": {"diff": {...}}): where a fast hand or a thin, out-of-focus strand is only half
    opaque, the model's matte lets the tape through it. Over a static wall the clean glass is known (clean_plate), so
    inside the drawn "polys" (fixed or keyed, as for "add") the alpha is how far the plate differs from it:
    (max channel difference - lo) / (hi - lo). A blurred fist over dark glass then keeps its own share of the plate,
    and the tape shows through it only as much as the glass did. "frames": [f0, f1] limits it to those take frames."""
    spec = (moment.get("matte") or {}).get("diff")
    if not spec:
        return None
    if spec.get("frames") and not spec["frames"][0] <= f <= spec["frames"][1]:
        return None
    if "clean" not in cache:
        cache["clean"] = clean_plate(moment, src)
    clean, (x0, y0, x1, y1) = cache["clean"]
    mask = np.zeros((H, W), np.uint8)
    for poly in spec["polys"]:
        cv2.fillPoly(mask, [np.round(polygon_at(poly, f) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    mask = cv2.GaussianBlur(mask, (0, 0), 1.5)[y0:y1, x0:x1].astype(np.float32) / 255
    d = np.abs(plate[y0:y1, x0:x1] - clean).max(axis=2)
    lo, hi = spec.get("lo", 0.05), spec.get("hi", 0.22)
    a = np.clip((np.nan_to_num(d, nan=0.0) - lo) / (hi - lo), 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), spec.get("soft", 0.8)) * mask
    out = np.zeros((H, W), np.float32)
    out[y0:y1, x0:x1] = a
    return out


# ------------------------------------------------------------------------------------------------ the dark-hair key

def dark_matte(moment, plate, fg, f):
    """THE DARK-HAIR KEY ("matte": {"dark": {...}}, v3e): black hair over grey glass. The model's matte stops a pixel or
    two inside a bob's outer strands, so the tape shows in them (the director on v3d, K043: "some places where it
    bleeds"). Inside the drawn "polys" and within "near" px of the model's matte (alpha > 0.5), a pixel darker than the
    glass's own level ("glass", the blank glass's luma) is foreground in proportion: alpha = (glass - luma - lo) /
    (hi - lo). Pixels as light as the glass are left alone, so the key cannot spread over the glass itself; the black
    surround outside the glass is dark too, but no picture is laid there. "frames": [f0, f1] limits it."""
    return _level_matte((moment.get("matte") or {}).get("dark"), plate, fg, f, -1)


def light_matte(moment, plate, fg, f):
    """THE LIGHT-HAIR KEY ("matte": {"light": {...}}, v3k): the dark key's mirror, for fair strands over DARK glass
    (K079: loose blonde wisps at her cheek that both models leave out, so the tape showed in them). Inside the "polys"
    and within "near" px of the matte, a pixel LIGHTER than the glass's level ("glass") is foreground in proportion:
    alpha = (luma - glass - lo) / (hi - lo). The dark glass itself never passes, so the key cannot spread over it."""
    return _level_matte((moment.get("matte") or {}).get("light"), plate, fg, f, 1)


def _level_matte(spec, plate, fg, f, sign):
    if not spec:
        return None
    if spec.get("frames") and not spec["frames"][0] <= f <= spec["frames"][1]:
        return None
    mask = np.zeros((H, W), np.uint8)
    for poly in spec["polys"]:
        cv2.fillPoly(mask, [np.round(polygon_at(poly, f) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
    near = int(spec.get("near", 4))
    if near >= 200:      # v3i: anywhere in the polygons (K045: black leggings that the models miss altogether)
        band = np.ones(fg.shape, np.uint8)
    else:
        band = cv2.dilate((fg > 0.5).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * near + 1, 2 * near + 1)))
    lum = plate @ np.float32([0.2126, 0.7152, 0.0722])
    lo, hi = spec.get("lo", 0.03), spec.get("hi", 0.08)
    a = np.clip((sign * (lum - spec.get("glass", 0.19)) - lo) / (hi - lo), 0, 1)
    a = cv2.GaussianBlur(a, (0, 0), spec.get("soft", 0.6))
    return a * band * (mask.astype(np.float32) / 255)
