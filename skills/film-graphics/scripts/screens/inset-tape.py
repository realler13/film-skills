#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["numpy<2.2", "opencv-python-headless"]
# ///
"""A screens tape from a code piece's RGBA frames, its UI inset inside a ground that fills the glass (film 8, 6 Dec 2026).

    python3 inset-tape.py FRAMES_DIR OUT.mp4 \
        [--inset 0.04] [--top '#e9fbff'] [--bottom '#c6eef4'] [--fps 24]

Film 8, S010 r2 note: the dialog filled the glass edge to edge, so READY and the lock badge touched the glass's
sides. The ground (a vertical gradient, the LCD's own colours) fills the whole frame; the piece's frame is scaled by
1 - 2 * inset and centred on it, so the UI keeps an inset margin on every side. Tape frame n = piece frame n.
Refuses an existing OUT.
"""
import argparse, subprocess, sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
from pathlib import Path
import cv2, numpy as np

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument("frames"); ap.add_argument("out")
ap.add_argument("--inset", type=float, default=0.04)
ap.add_argument("--top", default="#e9fbff"); ap.add_argument("--bottom", default="#c6eef4")
ap.add_argument("--fps", type=int, default=24)
a = ap.parse_args()
out = Path(a.out)
if out.exists(): sys.exit(f"exists: {out}")
hexbgr = lambda h: np.array([int(h[5:7], 16), int(h[3:5], 16), int(h[1:3], 16)], np.float32)
files = sorted(Path(a.frames).glob("f*.png"))
if not files: sys.exit(f"no f*.png frames in {a.frames}")
im0 = cv2.imread(str(files[0]), cv2.IMREAD_UNCHANGED); H, W = im0.shape[:2]
t = np.linspace(0, 1, H, dtype=np.float32)[:, None, None]
ground = hexbgr(a.top) * (1 - t) + hexbgr(a.bottom) * t
ground = np.repeat(ground, W, axis=1)
k = 1 - 2 * a.inset; w, h = round(W * k), round(H * k); x0, y0 = (W - w) // 2, (H - h) // 2
tmp = out.with_name(out.stem + ".part.mp4")
ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                       "-r", str(a.fps), "-i", "-", "-c:v", "libx264", "-crf", "10", "-pix_fmt", "yuv420p", str(tmp)],
                      stdin=subprocess.PIPE)
for f in files:
    im = cv2.imread(str(f), cv2.IMREAD_UNCHANGED).astype(np.float32)
    im = cv2.resize(im, (w, h), interpolation=cv2.INTER_AREA)
    al = im[..., 3:] / 255 if im.shape[2] == 4 else np.ones((h, w, 1), np.float32)   # an opaque frame may be RGB
    fr = ground.copy()
    fr[y0:y0 + h, x0:x0 + w] = im[..., :3] * al + fr[y0:y0 + h, x0:x0 + w] * (1 - al)
    ff.stdin.write(np.clip(fr + .5, 0, 255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
if ff.returncode: sys.exit("ffmpeg failed")
tmp.rename(out)
print(out, f"{len(files)} frames, {W}x{H}, UI {w}x{h} at ({x0}, {y0})")
