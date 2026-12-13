#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""The screens pass of cut v3: plate, then the tapes in the glass, then the foreground matte on top.

    python3 comp-screens.py --pilot DIR --only 11.4 20.69
        each of those moments of the screens plan, built from its take: DIR/<n>-<take>/
        first.png, mid.png, last.png (1280x720), edge-<frame>-<k>.png (2x crops of every place where the cast
        meets a lit glass), clip.mp4, and a line of timings
    python3 comp-screens.py --at 11.4 --indices 0,1,2,... < frames.yuv > out.yuv
        the filter a cut renderer calls: raw 1280x720 yuv420p frames in, as many out; --indices are the take
        frames shown (for the matte and the track)

For each frame and each set that a play names:

  1. the set's glass at this frame: its fitted outline (corners, corner radius, bow; fit-glass.py) carried
     by the wall's homography when the camera moves;
  2. the tape's frame, levelled (screenkit.LOOK: black, white, mid, saturation, bloom), laid edge to edge into the
     glass in the glass's own bowed coordinates, cover-cropped to the glass's aspect (never squeezed; "zoom" and
     "focus" show a closer piece); in wall mode the picture is laid in the wall's plane instead and each set
     shows its own part of it;
  3. scanlines (the same number per glass height on every set), edge darkening, soft glass edge, all computed at
     2x or 3x and averaged down;
  4. the plate's own blank glass (its grey and every reflection in it) screened over the picture at one strength;
  5. the matting equation with the foreground alpha a of make-mattes.py (plus drawn mattes):
         out = plate + glass * (1 - a) * (picture - clean glass)
     where "clean glass" is the plate itself where nothing is in front and a blur of the glass round it under the
     cast. Hair keeps its strands because a strand's own light stays in the plate term;
  6. a little of the picture's light on the bezel just outside the glass.

Pixels outside the sets' boxes are the plate's own bytes. CPU only: about 0.1 to 0.3 s a frame.
"""

import argparse
import json
import subprocess
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
import time
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import screenkit as sk  # noqa: E402

W, H, FPS = sk.W, sk.H, sk.FPS


# ------------------------------------------------------------------------------------------------------ tapes

_probe = {}


def tape_info(path):
    if path not in _probe:
        out = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                                  "stream=width,height,sample_aspect_ratio:format=duration", "-of", "json", str(path)]))
        st = out["streams"][0]
        sar = st.get("sample_aspect_ratio", "1:1")
        num, den = (int(x) for x in sar.split(":")) if ":" in sar and "N/A" not in sar else (1, 1)
        _probe[path] = (st["width"] * (num or 1) / (den or 1) / st["height"], float(out["format"]["duration"]))
    return _probe[path]


def tape_stats(path):
    """2nd, 50th and 98th percentile of the tape's luma over its whole length (one frame a second), cached."""
    cache = sk.CACHE / "tape-stats.json"
    table = json.loads(cache.read_text()) if cache.is_file() else {}
    key = f"{path.relative_to(sk.ROOT)}:{path.stat().st_size}"
    if key not in table:
        data = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(path), "-an", "-vf",
                                        "fps=1,scale=160:120:flags=area,format=gray", "-f", "rawvideo", "-"])
        v = np.frombuffer(data, np.uint8).astype(np.float32)
        v = np.clip((v - 16) / 219, 0, 1) if len(v) else np.float32([0, 0.5, 1])
        table[key] = [float(np.percentile(v, q)) for q in (2, 50, 98)]
        cache.parent.mkdir(parents=True, exist_ok=True)
        cache.write_text(json.dumps(table, indent=0))
    return table[key]


def tape_bars(path):
    """Black bars baked into a tape (letterbox, pillarbox): the picture's box as parts of the frame, cached. A row or
    column is a bar when it is black on every sampled frame of the whole tape."""
    cache = sk.CACHE / "tape-bars.json"
    table = json.loads(cache.read_text()) if cache.is_file() else {}
    key = f"{path.relative_to(sk.ROOT)}:{path.stat().st_size}"
    if key not in table:
        data = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(path), "-an", "-vf",
                                        "fps=3,scale=320:240:flags=area,format=gray", "-f", "rawvideo", "-"])
        v = np.frombuffer(data, np.uint8).reshape(-1, 240, 320).astype(np.float32)
        top = v.max(axis=0)                                  # the brightest each pixel ever gets
        rows, cols = np.percentile(top, 97, axis=1), np.percentile(top, 97, axis=0)

        def run(values):
            k = 0
            while k < len(values) // 3 and values[k] < 16 + 14:
                k += 1
            return k
        y0, y1 = run(rows), 240 - run(rows[::-1])
        x0, x1 = run(cols), 320 - run(cols[::-1])
        box = [x0 / 320, y0 / 240, x1 / 320, y1 / 240]
        box = [box[0] + (0.004 if x0 else 0), box[1] + (0.006 if y0 else 0), box[2] - (0.004 if x1 < 320 else 0),
               box[3] - (0.006 if y1 < 240 else 0)]          # a hair inside the bar's soft edge
        table[key] = [round(b, 4) for b in box]
        cache.parent.mkdir(parents=True, exist_ok=True)   # runs before tape_stats() makes the folder
        cache.write_text(json.dumps(table, indent=0))
    return table[key]


def read_tape(path, start, n, freeze, height, crop=None, whole=False):
    aspect, length = tape_info(path)
    bars = [0, 0, 1, 1] if whole else tape_bars(path)   # whole ("fit": "contain"): nothing is read as a bar and cut
    x0, y0, x1, y1 = crop or bars
    if crop:                                                 # a drawn crop still loses the bars
        x0, y0, x1, y1 = max(x0, bars[0]), max(y0, bars[1]), min(x1, bars[2]), min(y1, bars[3])
    cropf = ""
    if (x0, y0, x1, y1) != (0, 0, 1, 1):
        cropf = f"crop=iw*{x1 - x0:.4f}:ih*{y1 - y0:.4f}:iw*{x0:.4f}:ih*{y0:.4f},"
        aspect = aspect * (x1 - x0) / (y1 - y0)
    if start > length - 0.3:
        start = start % max(length - 0.3, 0.04)
    th = int(min(720, max(64, height))) // 2 * 2
    tw = int(round(th * aspect / 2)) * 2
    want = 1 if freeze else n
    data = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-ss", f"{start:.3f}", "-i", str(path), "-an",
                                    "-vf", f"fps={FPS}:start_time=0,{cropf}scale={tw}:{th}:flags=area,format=rgb24",
                                    "-frames:v", str(want), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"])
    got = len(data) // (tw * th * 3)
    if got == 0:
        raise RuntimeError(f"{path.name}: no frame at {start}")
    frames = np.frombuffer(data[:got * tw * th * 3], np.uint8).reshape(got, th, tw, 3)
    return [frames[min(i, got - 1) if not freeze else 0] for i in range(n)]


def level(rgb8, stats, look):
    """A tape frame to the film's one look: float R'G'B' with the tape's own black, white and middle normalised."""
    x = rgb8.astype(np.float32) / 255
    if look.get("levels") is False:      # a code-made picture already in the film's look: no levelling, no grade (film 8)
        return x
    p2, p50, p98 = stats
    gain = float(np.clip((look["white"] - look["black"]) / max(p98 - p2, 0.05), *look["gain"]))
    x = np.clip((x - p2) * gain + look["black"], 0, 1)
    mid = float(np.clip((p50 - p2) * gain + look["black"], 0.05, 0.95))
    gamma = float(np.clip(np.log(look["mid"]) / np.log(mid), *look["gamma"]))
    x = x ** gamma
    grey = (0.2126 * x[..., 0] + 0.7152 * x[..., 1] + 0.0722 * x[..., 2])[..., None]
    x = np.clip(grey + (x - grey) * look["saturation"], 0, 1)
    soft = cv2.GaussianBlur(x, (0, 0), max(0.8, look["bloomSigma"] * x.shape[0]))
    return 1 - (1 - x) * (1 - look["bloom"] * soft)


# ------------------------------------------------------------------------------------------------- one moment

class Moment:
    def __init__(self, plan, edit, at):
        self.plan, self.look = plan, plan["look"]
        self.moment = sk.find_moment(plan, at)
        self.seg = sk.segment_at(edit, at)
        if self.moment is None or self.seg is None:
            raise SystemExit(f"no screens moment or segment at {at}")
        self.src = self.seg["source"]
        self.base_sets = sk.resolve_sets(self.moment)
        self.sets = self.base_sets
        self.aspect = self.moment.get("aspect", 4 / 3)
        self.track = sk.load_track(self.moment, self.src)
        self.total = sk.frame(self.seg["out"]) - sk.frame(self.seg["in"])
        self.jobs = []          # (set name, play, picture homography or None)
        taken = set()
        for play in reversed(self.moment.get("plays", [])):      # a later play of a set wins
            if "wall" in play:
                names = [n for row in play["wall"] for n in row if n]
            else:
                names = sorted(self.sets) if play["sets"] == "*" else list(play["sets"])
            names = [n for n in names if n not in taken and n not in self.moment.get("dark", {})]
            taken.update(names)
            for n in names:
                if n not in self.sets:
                    raise SystemExit(f"{at}: a play names set {n}, which the moment does not have")
                self.jobs.append((n, play))
        self.cache = {}
        self.diffcache = {}     # the difference key's clean plate
        self.tapes = {}
        self.suspect = {}       # set -> pixels of coloured, bright plate that the matte leaves under the tape
        self.covered = {}       # set -> the share of its glass under the foreground matte, frame by frame (a check)
        self.checks = {"gold": (0, None, None), "unlit": []}
        lens = self.moment.get("lens")
        self.lens = {} if not lens else self.find_ellipse_lens() if lens.get("shape") == "ellipse" else self.find_lens()

    def find_ellipse_lens(self):
        """A magnifier seen at an angle ("lens": {"shape": "ellipse", "box": [x0, y0, x1, y1]}): its brass rim is an
        ellipse. Per take frame, the gold pixels inside the box that are NOT the static brass of the sets' frames
        (gold on most frames of the segment) are the rim; the largest such blob is fitted with an ellipse, and the
        path is smoothed through time. {take frame: (cx, cy, a, b, angle in degrees)}, a and b the semi-axes."""
        spec = self.moment["lens"]
        frames = sorted(set(sk.segment_indices(self.seg)))
        if spec.get("keys"):
            # drawn by eye on 10 px grids at 3x: {take frame: [cx, cy, a, b, angle]}, interpolated
            keys = sorted((int(k), v) for k, v in spec["keys"].items())
            return {f: tuple(np.interp(f, [k for k, _ in keys], [v[j] for _, v in keys]) for j in range(5)) for f in frames}
        x0, y0, x1, y1 = spec["box"]
        golds = {}
        raws = sk.decode_take_yuv(self.src, frames[0], frames[-1])
        for f in frames:
            raw = raws[f - frames[0]]
            rgb = sk.yuv_to_rgb(raw)[y0:y1, x0:x1]
            chroma = rgb.max(axis=2) - rgb.min(axis=2)
            golds[f] = ((chroma > 0.16) & (rgb[..., 0] > 0.30) & (rgb[..., 0] > rgb[..., 2] + 0.10)).astype(np.uint8)
        static = (np.mean([g for g in golds.values()], axis=0) > 0.55).astype(np.uint8)
        static = cv2.dilate(static, np.ones((5, 5), np.uint8))
        found = {}
        for f, g in golds.items():
            mov = cv2.morphologyEx(g & (1 - static), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
            count, lab, st, _ = cv2.connectedComponentsWithStats(mov, 8)
            if count < 2:
                continue
            k = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
            if st[k, cv2.CC_STAT_AREA] < spec.get("minArea", 60):
                continue
            ys, xs = np.nonzero(lab == k)
            (cx, cy), (w, h), ang = cv2.fitEllipse(np.column_stack([xs, ys]).astype(np.float32))
            found[f] = (cx + x0, cy + y0, w / 2, h / 2, ang)
        if len(found) < max(2, len(frames) // 2):
            raise SystemExit(f"{self.moment['at']}: the lens was found on only {len(found)} of {len(frames)} frames")
        known = sorted(found)
        # the angle is unwrapped before it is interpolated and smoothed
        ang = np.unwrap(np.radians([found[k][4] * 2 for k in known])) / 2
        cols = [[found[k][j] for k in known] for j in range(4)] + [list(np.degrees(ang))]
        path = np.array([[np.interp(f, known, cols[j]) for j in range(5)] for f in frames])
        path[:, 2:4] = np.median(path[:, 2:4], axis=0) * 0.5 + path[:, 2:4] * 0.5
        if len(frames) >= 7:
            k = np.array([1, 3, 6, 7, 6, 3, 1], float)
            k /= k.sum()
            pad = np.pad(path, ((3, 3), (0, 0)), mode="edge")
            path = sum(k[i] * pad[i:i + len(path)] for i in range(7))
        return {f: tuple(path[i]) for i, f in enumerate(frames)}

    def find_lens(self):
        """A magnifier over the glass ("lens" in the moment): its circle at every take frame of the segment, found
        from the brass rim (Hough) and smoothed through time. {take frame: (cx, cy, r)}."""
        spec = self.moment["lens"]
        frames = sorted(set(sk.segment_indices(self.seg)))
        raws = sk.decode_take_yuv(self.src, frames[0], frames[-1])
        lo, hi = spec.get("radius", [70, 125])
        found = {}
        for f in frames:
            grey = np.frombuffer(raws[f - frames[0]], np.uint8)[:W * H].reshape(H, W)
            c = cv2.HoughCircles(cv2.GaussianBlur(grey, (0, 0), 1.5), cv2.HOUGH_GRADIENT, 1.5, 400, param1=90, param2=30,
                                 minRadius=lo, maxRadius=hi)
            if c is not None:
                found[f] = c[0][0]
        if len(found) < max(2, len(frames) // 2):
            raise SystemExit(f"{self.moment['at']}: the lens was found on only {len(found)} of {len(frames)} frames")
        known = sorted(found)
        path = np.array([[np.interp(f, known, [found[k][j] for k in known]) for j in range(3)] for f in frames])
        path[:, 2] = np.median(path[:, 2])                  # the lens does not change size
        if len(frames) >= 7:                                # the hand moves smoothly; the detector jitters
            k = np.array([1, 3, 6, 7, 6, 3, 1], float)
            k /= k.sum()
            pad = np.pad(path[:, :2], ((3, 3), (0, 0)), mode="edge")
            path[:, :2] = sum(k[i] * pad[i:i + len(path)] for i in range(7))
        return {f: tuple(path[i]) for i, f in enumerate(frames)}

    def wall(self, play):
        """Wall mode: the picture's plane. Unit square -> the outer glass corners of the wall's corner sets, widened
        to the tape's aspect in the wall's own plane so that the picture is not squeezed."""
        key = ("wall", id(play))
        if key in self.cache:
            return self.cache[key]
        rows = play["wall"]
        tl, tr = self.sets[rows[0][0]]["c"], self.sets[rows[0][-1]]["c"]
        br, bl = self.sets[rows[-1][-1]]["c"], self.sets[rows[-1][0]]["c"]
        quad = [tl[0], tr[1], br[2], bl[3]]
        hw = sk.unit_h(quad)
        # the wall's aspect: one glass is `aspect` wide for 1 high; its size in wall units says how many fit
        inv = np.linalg.inv(hw)
        sizes = []
        for row in rows:
            for n in row:
                if n:
                    c = sk.apply_h(inv, self.sets[n]["c"])
                    sizes.append(((c[1][0] - c[0][0] + c[2][0] - c[3][0]) / 2, (c[3][1] - c[0][1] + c[2][1] - c[1][1]) / 2))
        su, sv = np.median(sizes, axis=0)
        wall_aspect = self.aspect * sv / su
        self.cache[key] = (hw, float(wall_aspect))
        return self.cache[key]

    def tape(self, play, n, offset):
        key = id(play)
        if key not in self.tapes:
            tape = self.plan["tapes"][play["tape"]]
            path = sk.ROOT / tape["file"]
            if "wall" in play:
                hw, _ = self.wall(play)
                box = sk.apply_h(hw, sk.UNIT)
                tall = np.ptp(box[:, 1])
            else:
                names = [nm for nm, p in self.jobs if p is play]
                tall = max(sk.quad_size(self.sets[nm]["c"])[1] for nm in names) * play.get("zoom", 1.0)
            start = play.get("in", 0.0) + (0 if play.get("freeze") else offset / FPS)
            frames = read_tape(path, start, n, play.get("freeze"), 2.2 * tall, tape.get("crop"),
                               tape.get("fit") == "contain" or tape.get("bars") is False)   # "bars": false: a code tape whose dark ground is not a letterbox (film 8)
            stats = tape_stats(path)
            levelled = {}

            def get(i):
                j = 0 if play.get("freeze") else i
                if j not in levelled:
                    levelled[j] = level(frames[j], stats, self.look)
                return levelled[j]

            self.tapes[key] = get
        return self.tapes[key]

    def geometry(self, name, play, move, tape_shape):
        """Per set and camera position: the box, the 2x maps into the tape, the glass alpha, scanlines and edge."""
        key = (name, id(play), move.tobytes(), tape_shape, tuple(np.ravel(self.sets[name]["c"])))
        if key in self.cache:
            return self.cache[key]
        if len(self.cache) > 400:
            self.cache = {k: v for k, v in self.cache.items() if k[0] == "wall"}
        look, s = self.look, self.sets[name]
        hmat = move @ sk.unit_h(s["c"])
        box = sk.apply_h(hmat, sk.UNIT)
        gw, gh = sk.quad_size(box)
        pad = int(np.ceil(2.5 * look["haloSigma"] * gh)) + 3
        x0, y0 = np.floor(box.min(0)).astype(int) - pad
        x1, y1 = np.ceil(box.max(0)).astype(int) + pad
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x1 - x0 < 2 or y1 - y0 < 2:
            self.cache[key] = None
            return None
        ss = 3 if gh < 160 else 2
        xs = x0 + (np.arange((x1 - x0) * ss) + 0.5) / ss
        ys = y0 + (np.arange((y1 - y0) * ss) + 0.5) / ss
        gx, gy = np.meshgrid(xs, ys)
        inv = np.linalg.inv(hmat)
        den = inv[2, 0] * gx + inv[2, 1] * gy + inv[2, 2]
        den = np.where(np.abs(den) < 1e-9, 1e-9, den)
        u = (inv[0, 0] * gx + inv[0, 1] * gy + inv[0, 2]) / den
        v = (inv[1, 0] * gx + inv[1, 1] * gy + inv[1, 2]) / den
        f, up, vp = sk.glass_f(u, v, s["r"], s["b"][0], s["b"][1], self.aspect)
        f = np.where(den > 0, f, 9.0)           # behind the camera's horizon: never glass
        alpha = np.clip((1 - f) * 0.5 * min(gw, gh) / look["edge"] + 0.5, 0, 1).astype(np.float32)
        th, tw = tape_shape
        tape_aspect = tw / th
        if "wall" in play:
            hw, wall_aspect = self.wall(play)
            winv = np.linalg.inv(move @ hw)
            wd = winv[2, 0] * gx + winv[2, 1] * gy + winv[2, 2]
            pu = (winv[0, 0] * gx + winv[0, 1] * gy + winv[0, 2]) / wd
            pv = (winv[1, 0] * gx + winv[1, 1] * gy + winv[1, 2]) / wd
            target = wall_aspect
        else:
            # THE PICTURE IS FLAT IN THE GLASS'S PLANE (v3c, the director's rule "screens need to feel whole screen
            # space"): the tape is carried by the true homography of the glass's quad, cover-fitted to it, and only
            # CLIPPED by the rounded, bowed outline. It is never bent into the bow (that read as a fish-eye) and its
            # verticals stay parallel to the set's own verticals.
            pu, pv = u / look["overscan"], v / look["overscan"]
            target = self.aspect
        tdef = self.plan["tapes"][play["tape"]]
        zoom = max(1.0, play.get("zoom", tdef.get("zoom", 1.0)))
        # "fit": "contain" on a tape (v3i: the real news clips, whose broadcaster's graphics run to the picture's edges):
        # the whole picture inside the glass, black above and below, as a 4:3 set shows a wide picture
        contain = tdef.get("fit") == "contain"
        fit = 1.06 if contain else 1.0              # contain: 3 % clear of the glass's bowed sides at each end
        cw = (max if contain else min)(tw, th * target) / zoom * fit      # the piece of the tape that is shown, in tape pixels
        ch = (max if contain else min)(th, tw / target) / zoom * fit
        fx, fy = play.get("focus", tdef.get("focus", [0.5, 0.5]))
        cx = tw / 2 if cw >= tw else np.clip(fx * tw, cw / 2, tw - cw / 2)
        # "extend": the picture may run past the tape's bottom or top edge, which is then mirrored (more of the same
        # floor), so a closer piece can put a thing where the plate needs it (K050's toes under the lens)
        cy = fy * th if play.get("extend") else th / 2 if ch >= th else np.clip(fy * th, ch / 2, th - ch / 2)
        mapx = (cx + pu * cw / 2 - 0.5).astype(np.float32)
        mapy = (cy + pv * ch / 2 - 0.5).astype(np.float32)
        pitch = gh / look["lines"]
        depth = look["lineDepth"] * float(np.clip((pitch - 1.3) / 1.5, 0, 1))
        lines = 1 - depth * (0.5 + 0.5 * np.cos(2 * np.pi * (v + 1) / 2 * look["lines"]))
        mod = (lines / (1 - depth / 2) * (1 - look["vignette"] * np.clip(f, 0, 1) ** 4)).astype(np.float32)
        out = dict(box=(x0, y0, x1, y1), ss=ss, mapx=mapx, mapy=mapy, alpha=alpha, mod=mod, gh=gh,
                   glass=cv2.resize(alpha, (x1 - x0, y1 - y0), interpolation=cv2.INTER_AREA))
        self.cache[key] = out
        return out

    def comp(self, raw, take_frame, i, tape_offset, n):
        """One frame: raw yuv in, raw yuv out. i is the frame's place in this call (the tape's clock)."""
        look = self.look
        rgb = sk.yuv_to_rgb(raw)
        move = self.track.get(take_frame, np.eye(3)) if self.track else np.eye(3)
        self.sets = sk.settle_sets(self.moment, self.base_sets, take_frame)   # v3k: sides settled on their glass, per frame
        boxes = []
        for job in self.moment.get("paint", []):
            x0, y0, x1, y1 = job["box"]
            dx, dy = sk.apply_h(move, [[(x0 + x1) / 2, (y0 + y1) / 2]])[0] - [(x0 + x1) / 2, (y0 + y1) / 2]
            x0, x1, xa, xb = (int(round(v + dx)) for v in (x0, x1, *job["from"]))
            y0, y1 = int(round(y0 + dy)), int(round(y1 + dy))
            row = rgb[y0:y1, xa:xb].mean(axis=1, keepdims=True)
            mask = np.zeros((y1 - y0 + 12, x1 - x0 + 12), np.float32)
            mask[6:-6, 6:-6] = 1
            mask = cv2.GaussianBlur(mask, (0, 0), 1.5)[..., None]
            region = rgb[y0 - 6:y1 + 6, x0 - 6:x1 + 6]
            fill = np.repeat(np.pad(row, ((6, 6), (0, 0), (0, 0)), mode="edge"), region.shape[1], axis=1)
            rng = np.random.default_rng(take_frame)
            fill = fill + rng.normal(0, 0.004, fill.shape[:2])[..., None]
            rgb[y0 - 6:y1 + 6, x0 - 6:x1 + 6] = np.clip(region * (1 - mask) + fill * mask, 0, 1)
            boxes.append((x0 - 6, y0 - 6, x1 + 6, y1 + 6))
        plate = rgb.copy()
        fg = sk.load_matte(self.moment, self.src, take_frame)
        spec = self.moment.get("matte") or {}
        trim = spec.get("trim")
        if trim and (spec.get("grow") or spec.get("soft")):
            # v3j, THE HALO TRIM ("matte": {"trim": {"lo", "hi", "sigma"}}): "grow" and "soft" widen the alpha so a soft edge
            # keeps the plate, but round a hand that moves over the glass the widened band is mostly the plate's own dark
            # glass, a dark outline on the bright tape (REVIEW-V3I-B, should fix 3: K071, K098). In the band (the grown alpha
            # above the model's own), the plate is compared with the glass beside it (the plate where nothing is in front,
            # spread over "sigma" px): where it IS that glass the band is dropped, where it differs (the soft edge itself:
            # a sleeve, strands, motion blur) it is kept in proportion, (difference - lo) / (hi - lo).
            core = sk.load_matte({**self.moment, "matte": {k: v for k, v in spec.items() if k not in ("grow", "soft")}},
                                 self.src, take_frame)
            wgl = (fg < 0.03).astype(np.float32)
            sg = float(trim.get("sigma", 3.0))
            den = cv2.GaussianBlur(wgl, (0, 0), sg)
            est = cv2.GaussianBlur(plate * wgl[..., None], (0, 0), sg) / np.maximum(den[..., None], 1e-4)
            d = np.abs(plate - est).max(axis=2)
            lo, hi = trim.get("lo", 0.025), trim.get("hi", 0.08)
            t = np.clip((d - lo) / (hi - lo), 0, 1)
            t = np.where(den > 0.002, t, 1.0).astype(np.float32)
            fg = np.maximum(core, fg * cv2.GaussianBlur(t, (0, 0), 0.7))
        extra =sk.diff_matte(self.moment, self.src, plate, take_frame, self.diffcache)
        if extra is not None:          # the difference key: half-opaque blur and strands keep their share of the plate
            fg = np.maximum(fg, extra)
        dark = sk.dark_matte(self.moment, plate, fg, take_frame)
        if dark is not None:           # v3e: the dark-hair key, black strands over grey glass
            fg = np.maximum(fg, dark)
        light = sk.light_matte(self.moment, plate, fg, take_frame)
        if light is not None:          # v3k: the light-hair key, fair strands over dark glass
            fg = np.maximum(fg, light)
        close = (self.moment.get("matte") or {}).get("close")
        if close and (not close.get("frames") or close["frames"][0] <= take_frame <= close["frames"][1]):
            # v3i, THE SOLID KEY ("matte": {"close": {"polys", "px", "frames"}}): a bob of dark hair is one solid thing, but
            # the model's alpha comes ragged at its sides (half-open notches a few pixels deep) and the tape shows in them,
            # flickering from frame to frame (the director on v3h, K043: "still bleeds through Claudia's hair"). Inside
            # the drawn polygons the alpha is closed over "px" pixels (notches and pinholes filled; the outline kept) and
            # anything over a third is made solid.
            mask = np.zeros((H, W), np.uint8)
            for poly in close["polys"]:
                cv2.fillPoly(mask, [np.round(sk.polygon_at(poly, take_frame) * 8).astype(np.int32)], 255, cv2.LINE_AA, 3)
            mk = cv2.GaussianBlur(mask, (0, 0), 2.0).astype(np.float32) / 255
            k = int(close.get("px", 7)) | 1
            shut = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k)))
            shut = np.clip((shut - 0.2) / 0.25, 0, 1)
            shut = cv2.GaussianBlur(shut, (0, 0), 0.7)
            fg = np.maximum(fg, shut * mk)
        if (self.moment.get("matte") or {}).get("pink"):
            # The bench's pink leather is never glass; where the model's matte lets a cushion through, it is added.
            r_, g_, b_ = plate[..., 0], plate[..., 1], plate[..., 2]
            pink = ((r_ > 0.40) & (r_ - g_ > 0.25) & (b_ > g_ + 0.03)).astype(np.float32)
            pink = cv2.GaussianBlur(cv2.dilate(pink, np.ones((3, 3), np.uint8)), (0, 0), 1.0)
            fg = np.maximum(fg, np.clip(pink * 1.5, 0, 1))
        self.last_glass = np.zeros((H, W), np.float32)
        for name, play in self.jobs:
            tape = self.tape(play, n, tape_offset)(i)
            g = self.geometry(name, play, move, tape.shape[:2])
            if g is None:
                continue
            x0, y0, x1, y1 = g["box"]
            size = (x1 - x0, y1 - y0)
            contain = self.plan["tapes"][play["tape"]].get("fit") == "contain"
            pic = cv2.remap(tape, g["mapx"], g["mapy"], cv2.INTER_LINEAR,
                            borderMode=cv2.BORDER_REFLECT_101 if play.get("extend") else cv2.BORDER_CONSTANT if contain
                            else cv2.BORDER_REPLICATE, borderValue=(0, 0, 0))
            pic = cv2.resize(pic * g["mod"][..., None], size, interpolation=cv2.INTER_AREA)
            glass = g["glass"]
            if self.moment.get("blur"):
                # A wall that is out of focus in the plate: the picture and the glass's edge are as soft as the sets.
                sig = float(self.moment["blur"])
                pic = cv2.GaussianBlur(pic, (0, 0), sig)
                glass = cv2.GaussianBlur(glass, (0, 0), 0.6 * sig)
            p = plate[y0:y1, x0:x1]
            a = fg[y0:y1, x0:x1]
            # the clean glass: the plate where nothing is in front, a blur of the glass round it under the cast
            w = ((a < 0.03) & (glass > 0.6)).astype(np.float32)
            sigma = max(3.0, 0.08 * g["gh"])
            den = cv2.GaussianBlur(w, (0, 0), sigma)
            num = cv2.GaussianBlur(p * w[..., None], (0, 0), sigma)
            base = np.median(p[w > 0], axis=0) if w.sum() > 20 else np.float32([0.07, 0.075, 0.08])
            blur = np.where(den[..., None] > 0.02, num / np.maximum(den[..., None], 1e-4), base)
            clean = np.where((a < 0.03)[..., None], p, blur)
            lit = 1 - (1 - pic) * (1 - look["reflect"] * clean)
            self.covered.setdefault(name, []).append(float((a * glass).sum() / max(glass.sum(), 1e-6)))
            # A hole in the matte: something coloured (cloth, skin) lying on the glass that the matte calls glass.
            # Blank glass is dark and nearly neutral; its reflections are small. Counted in pixels, as a check.
            chroma = p.max(axis=2) - p.min(axis=2)
            beside = cv2.dilate((a > 0.5).astype(np.uint8), np.ones((31, 31), np.uint8)) > 0   # holes lie in or beside the cast
            odd = ((glass > 0.9) & (a < 0.5) & beside & (chroma > 0.16) & (p.max(axis=2) > 0.25)).astype(np.uint8)
            odd = cv2.morphologyEx(odd, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            self.suspect.setdefault(name, []).append(int(odd.sum()))
            lens = None
            lens_sets = self.moment["lens"].get("sets") or [self.moment["lens"]["set"]] if self.lens else []
            if self.lens and (name in lens_sets or lens_sets == ["*"]) and take_frame in self.lens:
                # v3e: "sets" lets the lens work over every set it crosses (K058: it is carried over c1r3 and c2r3
                # before it reaches c2r2), so the tape is never laid flat through the lens's glass
                # Inside the magnifier: the same lit picture, enlarged about the lens's centre (and looked at from
                # a little off its axis, "look"), under the lens's own highlights; the brass rim stays the plate's.
                spec = self.moment["lens"]
                yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
                if spec.get("shape") == "ellipse":
                    # distances in the ellipse's own frame, scaled so that the rim's outer edge is r
                    cx, cy, ea, eb, ang = self.lens[take_frame]
                    t = np.radians(ang)
                    u = (xx - cx) * np.cos(t) + (yy - cy) * np.sin(t)
                    v = -(xx - cx) * np.sin(t) + (yy - cy) * np.cos(t)
                    r = max(ea, eb)
                    dist = np.hypot(u * r / ea, v * r / eb)
                else:
                    cx, cy, r = self.lens[take_frame]
                    dist = np.hypot(xx - cx, yy - cy)
                r_in = r * spec.get("inner", 0.88)
                disc = np.clip((r_in - dist) / 1.5 + 0.5, 0, 1)
                if spec.get("shape") == "ellipse":
                    disc = disc * np.clip(glass * 1.2, 0, 1)     # over the bezel the lens shows the plate's bezel
                    # the brass rim itself is in front of the glass: the plate's own pixels there
                    rim = np.clip((r * 1.04 - dist) / 1.5 + 0.5, 0, 1) * (1 - disc)
                    a = np.maximum(a, rim)
                if disc.max() > 0:
                    mag = spec.get("mag", 1.6)
                    lx, ly = spec.get("look", [0, 0])
                    bend = 1 + 0.18 * (dist / r_in) ** 2          # a simple lens: more enlarged at the centre
                    qx = cx + (xx - cx) / mag * bend + lx - x0
                    qy = cy + (yy - cy) / mag * bend + ly - y0
                    seen = cv2.remap(pic, qx.astype(np.float32), qy.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                    seen = np.clip(seen, 0, 1) * (1 - 0.35 * np.clip(dist / r_in, 0, 1)[..., None] ** 6)
                    lens = (1 - (1 - seen) * (1 - np.clip(p * spec.get("shine", 1.0), 0, 1)), disc[..., None])
                    a = a * (1 - disc)
            cover = (glass * (1 - a))[..., None]
            # onto what is already composited here (a neighbour's box, with its picture and halo, may overlap this one)
            out = rgb[y0:y1, x0:x1] + cover * (lit - clean)
            if lens is not None:
                out = out * (1 - lens[1]) + lens[0] * lens[1]
            halo = cv2.GaussianBlur(pic * glass[..., None], (0, 0), max(1.0, look["haloSigma"] * g["gh"]))
            out = out + look["halo"] * halo * ((1 - glass) * (1 - a))[..., None]
            rgb[y0:y1, x0:x1] = np.clip(out, 0, 1)
            self.last_glass[y0:y1, x0:x1] = np.maximum(self.last_glass[y0:y1, x0:x1], glass)
            boxes.append(g["box"])
        self.last_fg = fg
        self.scan(plate, fg, take_frame)
        return sk.write_back(raw, rgb, boxes)

    def scan(self, plate, fg, take_frame):
        """Two checks on every frame, for the pilot's report. GOLD: brass frame lying inside a lit glass (the tape
        is over the frame: the outline is off). UNLIT: a patch of blank glass that no set covers (a set that came
        into view, or was never listed): pixels the colour of this shot's own blank glass, outside every lit glass
        and outside the cast, in a patch at least a fifth of a set."""
        g = self.last_glass
        chroma = plate.max(axis=2) - plate.min(axis=2)
        gold = (chroma > 0.22) & (plate[..., 0] > 0.38) & (plate[..., 0] > plate[..., 2] + 0.15)
        n_gold = int((gold & (g > 0.8) & (fg < 0.1)).sum())
        if n_gold > self.checks["gold"][0]:
            ys, xs = np.nonzero(gold & (g > 0.8) & (fg < 0.1))
            self.checks["gold"] = (n_gold, take_frame, [int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])
        inside = (g > 0.9) & (fg < 0.03)
        if inside.sum() < 200:
            return
        if "model" not in self.checks:
            px = plate[inside]
            med = np.median(px, axis=0)
            mad = np.median(np.abs(px - med), axis=0)
            self.checks["model"] = (med, np.maximum(0.03, 3.5 * mad))
            self.checks["area"] = float(np.median([sk.quad_size(sk.apply_h(np.eye(3), s["c"]))[0] * sk.quad_size(s["c"])[1]
                                                   for n, s in self.sets.items() if n in {j[0] for j in self.jobs}]))
        med, tol = self.checks["model"]
        like = (np.abs(plate - med) < tol).all(axis=2)
        near = cv2.dilate((g > 0.2).astype(np.uint8), np.ones((9, 9), np.uint8)) > 0
        cast = cv2.dilate((fg > 0.1).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0
        cand = cv2.morphologyEx((like & ~near & ~cast).astype(np.uint8), cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
        count, _, stats, _ = cv2.connectedComponentsWithStats(cand, 8)
        for k in range(1, count):
            x, y, w, h, area = stats[k]
            # on the wall's own grid: level with a row of sets or under a column of them
            lined = False
            for name, st in self.sets.items():
                c = np.asarray(st["c"], float)
                (sx0, sy0), (sx1, sy1) = c.min(0), c.max(0)
                oy = min(y + h, sy1) - max(y, sy0)
                ox = min(x + w, sx1) - max(x, sx0)
                if oy >= 0.5 * h or ox >= 0.5 * w:
                    lined = True
                    break
            if lined and area >= 0.12 * self.checks["area"] and area >= 0.4 * w * h:
                self.checks["unlit"].append((take_frame, int(x), int(y), int(x + w), int(y + h), int(area)))


# ------------------------------------------------------------------------------------------------------ pilot

def bgr(raw):
    return cv2.cvtColor((sk.yuv_to_rgb(raw) * 255 + 0.5).astype(np.uint8), cv2.COLOR_RGB2BGR)


def edge_crops(img, glass, fg, folder, tag, limit=12):
    """2x crops (320x180 windows) of every place where the foreground's edge lies on or beside lit glass."""
    near = cv2.dilate((glass > 0.5).astype(np.uint8), np.ones((9, 9), np.uint8))
    hard = (fg > 0.5).astype(np.uint8)
    rim = cv2.dilate(hard, np.ones((5, 5), np.uint8)) - cv2.erode(hard, np.ones((5, 5), np.uint8))
    edge = (((fg > 0.04) & (fg < 0.96)).astype(np.uint8) | rim) & near
    count, labels, stats, _ = cv2.connectedComponentsWithStats(cv2.dilate(edge, np.ones((31, 31), np.uint8)), 8)
    cw, ch = 320, 180
    windows = []
    for k in range(1, count):
        x, y, w, h, _ = stats[k]
        nx, ny = max(1, int(np.ceil(w / 300))), max(1, int(np.ceil(h / 165)))
        for iy in range(ny):
            for ix in range(nx):
                cx, cy = x + (ix + 0.5) * w / nx, y + (iy + 0.5) * h / ny
                x0 = int(np.clip(cx - cw / 2, 0, W - cw)) // 2 * 2
                y0 = int(np.clip(cy - ch / 2, 0, H - ch)) // 2 * 2
                amount = int((edge[y0:y0 + ch, x0:x0 + cw] & (labels[y0:y0 + ch, x0:x0 + cw] == k)).sum())
                if amount >= 25:
                    windows.append((amount, x0, y0))
    windows.sort(reverse=True)
    paths = []
    for k, (_, x, y) in enumerate(windows[:limit]):
        crop = cv2.resize(img[y:y + ch, x:x + cw], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
        path = folder / f"edge-{tag}-{k + 1}-x{x}-y{y}.png"
        cv2.imwrite(str(path), crop)
        paths.append(path)
    return paths


def pilot(plan, edit, at, folder, clip=True, dump=()):
    t0 = time.time()
    m = Moment(plan, edit, at)
    indices = sk.segment_indices(m.seg)
    low, high = min(indices), max(indices)
    decoded = sk.decode_take_yuv(m.src, low, high)
    out = folder / f"{m.seg['n']:03}-{m.moment['take']}"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("edge-*.png"):
        old.unlink()
    n = len(indices)
    marks = {0: "first", n // 2: "mid", n - 1: "last"}
    t1 = time.time()
    frames = []
    for i, f in enumerate(indices):
        frames.append(m.comp(decoded[f - low], f, i, 0, n))
        if f in dump:
            cv2.imwrite(str(out / f"t{f:04}.png"), bgr(frames[-1]))
        if i in marks:
            img = bgr(frames[-1])
            cv2.imwrite(str(out / f"{marks[i]}.png"), img)
            cv2.imwrite(str(out / f"{marks[i]}-plate.png"), bgr(decoded[f - low]))
            edge_crops(img, m.last_glass, m.last_fg, out, marks[i])
    t2 = time.time()
    if clip:
        proc = subprocess.Popen(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p",
                                 "-s", f"{W}x{H}", "-r", str(FPS), "-color_range", "tv", "-colorspace", "bt709", "-i", "pipe:0",
                                 "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "14", "-preset", "medium",
                                 "-color_range", "tv", "-colorspace", "bt709", "-color_trc", "bt709", "-color_primaries", "bt709",
                                 str(out / "clip.mp4")], stdin=subprocess.PIPE)
        for data in frames:
            proc.stdin.write(data)
        proc.stdin.close()
        proc.wait()
    # A matte that flickers shows as a set whose covered share jumps from one frame to the next.
    report = {}
    for name, series in m.covered.items():
        v = np.array(series)
        jump = float(np.abs(np.diff(v)).max()) if len(v) > 1 else 0.0
        report[name] = {"covered": [round(float(v.min()), 3), round(float(v.max()), 3)], "jump": round(jump, 3),
                        "at": int(indices[int(np.abs(np.diff(v)).argmax()) + 1]) if len(v) > 1 else None}
        if jump > 0.06:
            print(f"  CHECK {name}: the matte's share of this glass jumps by {jump:.0%} at take frame {report[name]['at']}")
    for name, series in m.suspect.items():
        report[name]["uncovered"] = max(series)
        if max(series) > 120:
            worst = indices[int(np.argmax(series))]
            print(f"  CHECK {name}: {max(series)} px of coloured plate under the tape at take frame {worst} (a hole in the matte?)")
    gold = m.checks["gold"]
    if gold[0] > 12:
        print(f"  CHECK gold: {gold[0]} px of brass frame under a lit glass at take frame {gold[1]}, box {gold[2]} (an outline is off)")
    seen = {}
    for f, x0, y0, x1, y1, area in m.checks["unlit"]:
        key = (x0 // 24, y0 // 24)
        seen.setdefault(key, [f, f, x0, y0, x1, y1, 0])
        seen[key][1], seen[key][6] = f, seen[key][6] + 1
    for first, last, x0, y0, x1, y1, times in seen.values():
        print(f"  CHECK unlit: blank glass with no set at x {x0}-{x1}, y {y0}-{y1}, take frames {first}-{last} ({times} frames)")
    report["_gold"] = list(gold)
    report["_unlit"] = [list(v) for v in seen.values()]
    (out / "matte-check.json").write_text(json.dumps(report, indent=1))
    print(f"{out}: {n} frames, {len(m.jobs)} sets lit, camera {m.moment.get('camera', 'static')}; decode {t1 - t0:.1f} s, "
          f"composite {t2 - t1:.1f} s ({(t2 - t1) / n:.2f} s a frame), clip {time.time() - t2:.1f} s", flush=True)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=sk.PROJECT_HELP)
    parser.add_argument("--pilot", metavar="DIR")
    parser.add_argument("--only", nargs="+", type=float)
    parser.add_argument("--no-clip", action="store_true")
    parser.add_argument("--dump", nargs="*", type=int, default=[], help="with --pilot: also write these take frames")
    parser.add_argument("--plan", default=str(sk.PLAN))
    parser.add_argument("--at", type=float)
    parser.add_argument("--indices", help="comma-separated take frames, one per frame on stdin")
    parser.add_argument("--offset", type=int, default=0, help="the first frame's place in its segment (the tape's clock)")
    args = parser.parse_args()
    plan = sk.load_plan(args.plan)
    edit = json.loads(sk.EDIT.read_text(encoding="utf-8"))
    if args.pilot:
        folder = Path(args.pilot).expanduser()
        for at in args.only or [m["at"] for m in plan["moments"]]:
            pilot(plan, edit, at, folder, not args.no_clip, set(args.dump))
        return
    indices = [int(x) for x in args.indices.split(",")]
    m = Moment(plan, edit, args.at)
    size = W * H * 3 // 2
    stdin, stdout = sys.stdin.buffer, sys.stdout.buffer
    for i, f in enumerate(indices):
        raw = stdin.read(size)
        if len(raw) != size:
            raise SystemExit(f"frame {i}: short read")
        stdout.write(m.comp(raw, f, i, args.offset, len(indices)))
    stdout.flush()


if __name__ == "__main__":
    main()
