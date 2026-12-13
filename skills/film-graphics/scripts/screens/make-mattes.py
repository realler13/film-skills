#!/usr/bin/env python3
# /// script
# requires-python = "==3.12.*"
# dependencies = ["torch==2.5.1", "torchvision==0.20.1", "transformers==4.46.3", "timm==1.0.11", "kornia==0.7.4",
#                 "einops", "numpy<2.2", "opencv-python-headless", "pillow"]
# ///
"""Foreground mattes for the screens pass: everything in front of the television sets, per take frame.

    python3 make-mattes.py --project FILM               every take segment of the cut that has a screens moment
    python3 make-mattes.py --project FILM --only 11.4 18.83
                                                              only the segments that start at these song seconds
    python3 make-mattes.py --project FILM --take 09-takes/flow/out/S12-t01.mp4 --frames 0 43
                                                              one take file (relative to the project), these frames
    python3 make-mattes.py --segments --only 24.4 --part 0/2 --threads 5
                                                              a segment with no moment yet; half of its frames
    python3 make-mattes.py --model general ...        another model (see MODELS); each has its own folder

Project options (--project, --edit, --screens, --cache, --fps, --size, or SCREENS_* variables) are read by
screenkit.py beside this file; the defaults follow the numbered layout (11-cut/...).

The model is BiRefNet (ZhengPeng7, MIT licence, checked 12 Dec 2026), run on the CPU with PyTorch: a prompt-free matting network that
keeps hair strands. One frame at a time, the whole 1280x720 frame resized to the model's square, the alpha resized
back. Which variant a moment uses is said in the screens plan ("matte": {"model": ...}); the default
is "lite". A frame already in the cache is not computed again.

The cache is CACHE/mattes/<model>/<take>[-rect]/tNNNN.png: an 8-bit grey alpha per TAKE frame
(white is foreground), as the renderer decodes that take (its reframe included), so a take used by two segments is
matted once. comp-screens.py reads it and adds the drawn mattes of the plan on top.

Heavy: run it capped and under the render lock,

    bash "$SKILLS/film-workflows/scripts/render_slot.sh" --mem 8G -- python3 make-mattes.py ...
    (render_slot.sh already caps memory and nices the command)

No GPU is used (CUDA is hidden before torch loads). Times on the CPU (film 4, 1280x720, 8 threads): lite about
6.5 s a frame; general and portrait about 17 to 18 s. The first run downloads the model weights from Hugging Face
(on disk in Dec 2026: lite 170 MB, general 425 MB, matting and portrait 845 MB each) into the Hugging Face
cache.
"""

import argparse
import json
import os
import subprocess
import sys
sys.dont_write_bytecode = True   # leave no __pycache__ inside the skill folder
import time
from pathlib import Path

os.environ["CUDA_VISIBLE_DEVICES"] = ""

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from screenkit import CACHE, EDIT, FPS, H, PLAN, PROJECT_HELP, ROOT, W  # noqa: E402  (also takes the project options)
# name: (Hugging Face repository, pinned revision or None, square size)
MODELS = {
    "matting": ("ZhengPeng7/BiRefNet-matting", None, 1024),
    "hr-matting": ("ZhengPeng7/BiRefNet_HR-matting", None, 2048),
    "general": ("ZhengPeng7/BiRefNet", None, 1024),
    "portrait": ("ZhengPeng7/BiRefNet-portrait", None, 1024),
    "lite": ("ZhengPeng7/BiRefNet_lite", None, 1024),
}


def frame(seconds):
    return int(seconds * FPS + 0.5)


def take_key(src):
    """The cache folder of a take as the renderer shows it: its name, and its reframe when it has one."""
    name = Path(src["file"]).stem
    if src.get("rect"):
        name += "-rect" + "x".join(str(int(v)) for v in src["rect"])
    if src.get("zoom"):
        name += f"-zoom{src['zoom']}"
    return name


def decode(src, first, last):
    """Take frames first..last as the renderer decodes them, as RGB arrays."""
    chain = [f"trim=start_frame={first}:end_frame={last + 1}", "setpts=PTS-STARTPTS"]
    if src.get("rect"):
        x, y, w, h = src["rect"]
        chain.append(f"crop={w}:{h}:{x}:{y}")
    if src.get("zoom"):
        z = src["zoom"]
        chain.append(f"crop=trunc(iw/{z}/2)*2:trunc(ih/{z}/2)*2")
    chain.append(f"scale={W}:{H}:flags=lanczos:out_color_matrix=bt709:out_range=limited,setsar=1,format=yuv420p,"
                 f"scale=in_color_matrix=bt709:in_range=limited:out_range=full,format=rgb24")
    data = subprocess.check_output(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", str(ROOT / src["file"]), "-an",
                                    "-vf", ",".join(chain), "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt",
                                    "rgb24", "-"])
    count = last - first + 1
    if len(data) != count * W * H * 3:
        raise RuntimeError(f"{src['file']}: asked for {count} frames, got {len(data) / (W * H * 3):g}")
    return np.frombuffer(data, np.uint8).reshape(count, H, W, 3)


class Matter:
    def __init__(self, model, threads):
        import torch
        from transformers import AutoModelForImageSegmentation
        self.torch = torch
        torch.set_num_threads(threads)
        repo, revision, self.size = MODELS[model]
        self.net = AutoModelForImageSegmentation.from_pretrained(repo, revision=revision, trust_remote_code=True)
        self.net.eval()
        self.mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
        self.std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)

    def __call__(self, rgb):
        torch = self.torch
        small = cv2.resize(rgb, (self.size, self.size), interpolation=cv2.INTER_AREA if self.size < W else cv2.INTER_CUBIC)
        x = torch.from_numpy(small).permute(2, 0, 1).unsqueeze(0).float() / 255
        x = (x - self.mean) / self.std
        with torch.inference_mode():
            y = self.net(x)[-1].sigmoid()[0, 0].numpy()
        alpha = cv2.resize(y, (W, H), interpolation=cv2.INTER_LINEAR)
        return np.clip(alpha * 255 + 0.5, 0, 255).astype(np.uint8)


def jobs_from_edit(only, every=False):
    edit = json.loads(EDIT.read_text(encoding="utf-8"))
    plan = json.loads(PLAN.read_text(encoding="utf-8")) if PLAN.is_file() else {"moments": []}
    moments = {round(m["at"], 2): m for m in plan["moments"]}
    out = []
    for seg in edit["segments"]:
        src = seg["source"]
        moment = moments.get(round(seg["in"], 2))
        if src["kind"] not in ("take", "freeze") or (moment is None and not every):   # a freeze holds one take frame
            continue
        if only and not any(abs(seg["in"] - t) < 1e-6 for t in only):
            continue
        if src["kind"] == "freeze":
            wanted = [frame(src["at"])]
        else:
            n = frame(seg["out"]) - frame(seg["in"])
            first, speed = frame(src["in"]), src.get("speed", 1.0)
            wanted = sorted({first + int(speed * i + 1e-6) for i in range(n)})
        out.append((src, wanted, ((moment or {}).get("matte") or {}).get("model")))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog=PROJECT_HELP)
    parser.add_argument("--only", nargs="*", type=float)
    parser.add_argument("--take", help="a take file, relative to the project or absolute, with --frames")
    parser.add_argument("--frames", nargs=2, type=int, metavar=("FIRST", "LAST"))
    parser.add_argument("--step", type=int, default=1, help="with --take: every Nth frame only (a test)")
    parser.add_argument("--model", default=None, choices=sorted(MODELS))
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--segments", action="store_true", help="with --only: those take segments whether or not the "
                        "plan has a moment for them yet (the mattes come first, the geometry after)")
    parser.add_argument("--part", default="0/1", help="K/N: only every Nth frame starting at K, so that N processes "
                        "share one job (they run under ONE render lock)")
    args = parser.parse_args()
    if args.take:
        if not args.frames:
            parser.error("--take needs --frames FIRST LAST")
        src = {"file": args.take}
        jobs = [(src, list(range(args.frames[0], args.frames[1] + 1, args.step)), None)]
    else:
        jobs = jobs_from_edit(args.only, args.segments)
    if not jobs:
        sys.exit(f"nothing to do: no take segment with a moment in {PLAN} matches")
    by_model = {}
    for src, wanted, model in jobs:
        by_model.setdefault(args.model or model or "lite", []).append((src, wanted))
    for model, group in by_model.items():
        matter = None
        for src, wanted in group:
            folder = CACHE / "mattes" / model / take_key(src)
            folder.mkdir(parents=True, exist_ok=True)
            part, parts = (int(x) for x in args.part.split("/"))
            todo = [f for f in wanted if f % parts == part and not (folder / f"t{f:04}.png").is_file()]
            if not todo:
                print(f"{folder.name}: {len(wanted)} frames cached ({model})", flush=True)
                continue
            if matter is None:
                t = time.time()
                matter = Matter(model, args.threads)
                print(f"loaded {model} in {time.time() - t:.1f} s", flush=True)
            frames = decode(src, todo[0], todo[-1])
            t = time.time()
            for f in todo:
                alpha = matter(frames[f - todo[0]])
                part = folder / f".t{f:04}.{os.getpid()}.png"
                cv2.imwrite(str(part), alpha)
                os.replace(part, folder / f"t{f:04}.png")
            took = time.time() - t
            print(f"{folder.name}: {len(todo)} frames in {took:.1f} s, {took / len(todo):.2f} s a frame ({model})", flush=True)


if __name__ == "__main__":
    sys.exit(main())
