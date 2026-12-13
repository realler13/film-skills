#!/usr/bin/env python3
"""Hash, check and compare the PNG frames of a code-made render.

A code-made picture (Three.js, Blender, Remotion, HyperFrames) is a folder of numbered PNG frames
(`f00000.png`, `f00001.png`, ...) before it is encoded. This tool keeps that folder honest:

  manifest DIR [--out FILE]            hash every PNG into a manifest (JSON); invalid frames are listed and
                                       make the exit code 1. Default output: for a render in the film layout,
                                       10-code/out/<piece>-vNN[/frames], the piece's tracked determinism record
                                       10-code/<piece>/frames-vNN.sha256.json; for any other folder,
                                       DIR/frames.sha256.json.
  verify DIR MANIFEST                  re-hash the frames on disk against a saved manifest: damaged, missing
                                       and extra frames all fail, as does an incomplete manifest.
                                       Use before reusing saved frames for a resume or an encode.
  missing DIR --from N --to M          list frames of [N, M) that are missing or invalid (a resume list), as
                                       ranges, or one number per line with --list.
  compare A B                          compare two renders (each a folder or a manifest). Reports frames whose
                                       bytes differ (non-deterministic frames) and frames present in only one.
                                       Exit 1 on any difference. With --only-common, frames present in only one
                                       side are reported but do not fail (for comparing a sample against a full
                                       render).

A frame is valid when it starts with the PNG signature, its first chunk is IHDR, it ends with an IEND chunk
(a half-written file does not), and, with --size WxH, its width and height match. Frames are matched by name;
the frame number is the run of digits in the name (`f00042.png` is frame 42). A render folder
with no frames of its own and a frames/ subfolder (10-code/out/<piece>-vNN) is read through that subfolder,
and manifest refuses a folder with no frames, so it never writes an empty record over a good one.

The determinism gate before a code piece enters the rough cut: render a sample of frames twice (the second
time in a fresh browser or process, in reverse order), then `compare` the two folders. Every frame must match
byte for byte, and `missing` over the piece's full range must print nothing.

Paths follow film-project's layout (references/layout.md): renders live in 10-code/out/<piece>-vNN/frames/
(git-ignored), determinism records in 10-code/<piece>/ (tracked). The tool never creates a top-level folder.

Writes only the manifest, beside its final name first and then renamed into place. Standard library only.

Exit codes: 0 pass, 1 a check failed, 2 bad input.

Examples:
  python3 frame_hashes.py manifest 10-code/out/piece-v03/frames --size 1920x1080
      (writes 10-code/piece/frames-v03.sha256.json)
  python3 frame_hashes.py missing 10-code/out/piece-v03/frames --from 0 --to 480
  python3 frame_hashes.py verify 10-code/out/piece-v03/frames 10-code/piece/frames-v03.sha256.json
  python3 frame_hashes.py compare 10-code/out/piece-proof-a 10-code/out/piece-proof-b
  python3 frame_hashes.py compare 10-code/out/piece-proof-reverse 10-code/piece/frames-v03.sha256.json --only-common
"""
import argparse
import hashlib
import json
import os
import re
import struct
import sys
from pathlib import Path

SIGNATURE = b"\x89PNG\r\n\x1a\n"
IEND = b"\x00\x00\x00\x00IEND\xaeB`\x82"
NUMBER = re.compile(r"(\d+)")


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(2)


def frame_number(name):
    digits = NUMBER.findall(name)
    return int(digits[-1]) if digits else None


def check_png(data, size=None):
    """Return (width, height, problem). problem is None for a valid frame."""
    if len(data) < 33 or not data.startswith(SIGNATURE):
        return None, None, "not a PNG"
    if data[12:16] != b"IHDR":
        return None, None, "no IHDR chunk first"
    width, height = struct.unpack(">II", data[16:24])
    if not data.endswith(IEND):
        return width, height, "truncated (no IEND at the end)"
    if size and (width, height) != size:
        return width, height, f"size {width}x{height}, expected {size[0]}x{size[1]}"
    return width, height, None


def frame_folder(folder, pattern):
    """The folder that holds the frames: a render folder 10-code/out/<piece>-vNN with no frames of its own
    but a frames/ subfolder means that subfolder (the layout keeps frames in <render>/frames/)."""
    folder = Path(folder)
    sub = folder / "frames"
    if folder.is_dir() and sub.is_dir() and not any(p.is_file() for p in folder.glob(pattern)):
        return sub
    return folder


def scan(folder, pattern, size):
    folder = frame_folder(folder, pattern)
    if not folder.is_dir():
        fail(f"not a folder: {folder}")
    frames, invalid = {}, {}
    for path in sorted(folder.glob(pattern)):
        if not path.is_file():
            continue
        data = path.read_bytes()
        width, height, problem = check_png(data, size)
        if problem:
            invalid[path.name] = problem
            continue
        frames[path.name] = {"sha256": hashlib.sha256(data).hexdigest(), "width": width, "height": height}
    return frames, invalid


def load(source, pattern, size):
    """A folder is scanned; a .json file is read as a manifest. Returns {name: sha256}, {name: problem}."""
    p = Path(source)
    if p.is_dir():
        frames, invalid = scan(p, pattern, size)
        return {k: v["sha256"] for k, v in frames.items()}, invalid
    if p.is_file():
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            fail(f"cannot read manifest {p}: {e}")
        if not isinstance(data, dict) or data.get("algorithm") != "sha256" or not isinstance(data.get("frames"), dict):
            fail(f"{p} is not a frame manifest written by this tool")
        if data.get("count", len(data["frames"])) != len(data["frames"]):
            fail(f"{p}: manifest count does not match its frame list")
        if any(not isinstance(v, dict) or not isinstance(v.get("sha256"), str)
               for v in data["frames"].values()) or not isinstance(data.get("invalid", {}), dict):
            fail(f"{p}: malformed frame records")
        invalid = dict(data.get("invalid", {}))
        if size:   # a manifest records each frame's size: hold it to --size like a scanned folder
            for k, v in data["frames"].items():
                if (v.get("width"), v.get("height")) != tuple(size):
                    invalid[k] = f"size {v.get('width')}x{v.get('height')}, expected {size[0]}x{size[1]}"
        return {k: v["sha256"] for k, v in data["frames"].items() if k not in invalid}, invalid
    fail(f"no such folder or manifest: {source}")


def ranges(numbers):
    out, start, prev = [], None, None
    for n in sorted(numbers):
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            out.append((start, prev))
            start = prev = n
    if start is not None:
        out.append((start, prev))
    return [f"{a}" if a == b else f"{a}-{b}" for a, b in out]


def parse_size(text):
    if not text:
        return None
    m = re.fullmatch(r"(\d+)x(\d+)", text)
    if not m:
        fail(f"--size must look like 1920x1080")
    return int(m.group(1)), int(m.group(2))


def write_atomic(path, text):
    path = Path(path)
    tmp = path.with_name("." + path.name + f".{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8")
    os.replace(tmp, path)


RENDER_DIR = re.compile(r"^(?P<piece>.+?)-(?P<version>(?:4k-)?v\d+)$")


def default_manifest(folder):
    """The layout's home for a render's record: 10-code/<piece>/frames-vNN.sha256.json for a folder
    10-code/out/<piece>-vNN or 10-code/out/<piece>-vNN/frames; DIR/frames.sha256.json otherwise."""
    folder = Path(folder).resolve()
    render = folder.parent if folder.name == "frames" else folder
    match = RENDER_DIR.match(render.name)
    out_dir = render.parent
    if match and out_dir.name == "out" and out_dir.parent.name == "10-code":
        return out_dir.parent / match["piece"] / f"frames-{match['version']}.sha256.json"
    return folder / "frames.sha256.json"


def cmd_manifest(a):
    size = parse_size(a.size)
    frames, invalid = scan(a.dir, a.pattern, size)
    src = frame_folder(a.dir, a.pattern)
    numbers = [frame_number(n) for n in frames if frame_number(n) is not None]
    manifest = {
        "algorithm": "sha256",
        "folder": "/".join(src.resolve().parts[-2:]) if src.name == "frames" else src.name,
        "count": len(frames),
        "first": min(numbers) if numbers else None,
        "last": max(numbers) if numbers else None,
        "frames": frames,
        "invalid": invalid,
    }
    if not frames and not invalid:
        fail(f"no frames matching {a.pattern} in {frame_folder(a.dir, a.pattern)}; no manifest written")
    out = Path(a.out) if a.out else default_manifest(a.dir)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_atomic(out, json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    print(f"{len(frames)} valid frames hashed into {out}")
    for name, problem in sorted(invalid.items()):
        print(f"invalid: {name}: {problem}")
    return 1 if invalid else 0


def cmd_verify(a):
    size = parse_size(a.size)
    want, rejected = load(a.manifest, a.pattern, size)
    if not want or rejected:
        print(f"invalid reference: {len(want)} hashed frames, {len(rejected)} rejected")
        return 1
    have, invalid = scan(a.dir, a.pattern, size)
    bad = 0
    for name in sorted(want):
        if name in invalid:
            print(f"invalid: {name}: {invalid[name]}")
            bad += 1
        elif name not in have:
            print(f"missing: {name}")
            bad += 1
        elif have[name]["sha256"] != want[name]:
            print(f"damaged: {name} (bytes differ from the manifest)")
            bad += 1
    stray = sorted(set(invalid) - set(want))
    for name in stray:
        print(f"invalid: {name}: {invalid[name]} (not in the manifest)")
    extra = sorted(set(have) - set(want))
    for name in extra:
        print(f"extra: {name} (on disk, not in the manifest)")
    print(f"verify: {len(want) - bad} of {len(want)} frames match the manifest; "
          f"{len(extra)} extra and {len(stray)} invalid frames on disk outside it")
    return 1 if bad or stray or extra else 0


def cmd_missing(a):
    size = parse_size(a.size)
    if a.to <= a.from_:
        fail(f"--to must be greater than --from (out point is exclusive)")
    frames, invalid = scan(a.dir, a.pattern, size)
    good = {frame_number(n) for n in frames}
    bad_numbers = {frame_number(n) for n in invalid}
    todo = [n for n in range(a.from_, a.to) if n not in good]
    for name, problem in sorted(invalid.items()):
        print(f"# invalid: {name}: {problem}", file=sys.stderr)
    if a.list:
        for n in todo:
            print(n)
    elif todo:
        print(",".join(ranges(todo)))
    print(f"# {len(todo)} of {a.to - a.from_} frames to render "
          f"({len([n for n in todo if n in bad_numbers])} invalid on disk)", file=sys.stderr)
    return 1 if todo else 0


def cmd_compare(a):
    size = parse_size(a.size)
    left, left_bad = load(a.a, a.pattern, size)
    right, right_bad = load(a.b, a.pattern, size)
    common = sorted(set(left) & set(right), key=lambda n: (frame_number(n) or 0, n))
    differ = [n for n in common if left[n] != right[n]]
    only_left = sorted(set(left) - set(right))
    only_right = sorted(set(right) - set(left))
    for name in differ:
        print(f"differs: {name}")
    for name, problem in sorted({**left_bad, **right_bad}.items()):
        print(f"invalid: {name}: {problem}")
    if only_left:
        print(f"only in A ({len(only_left)}): {', '.join(ranges([frame_number(n) for n in only_left if frame_number(n) is not None]))}")
    if only_right:
        print(f"only in B ({len(only_right)}): {', '.join(ranges([frame_number(n) for n in only_right if frame_number(n) is not None]))}")
    numbers = [frame_number(n) for n in differ if frame_number(n) is not None]
    print(f"compare: {len(common) - len(differ)} of {len(common)} common frames identical"
          + (f"; non-deterministic frames: {', '.join(ranges(numbers))}" if differ else ""))
    fail = bool(differ or left_bad or right_bad or (not a.only_common and (only_left or only_right)))
    if not common:
        print("compare: no frames in common")
        fail = True
    return 1 if fail else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pattern", default="*.png", help="glob for frame files inside a folder (default *.png)")
    ap.add_argument("--size", help="expected frame size, e.g. 1920x1080 or 3840x2160; other sizes are invalid")
    sub = ap.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("manifest", help="hash every PNG in a folder into a manifest")
    m.add_argument("dir")
    m.add_argument("--out", help="manifest path (default 10-code/<piece>/frames-vNN.sha256.json for a render in "
                        "10-code/out/<piece>-vNN[/frames], else DIR/frames.sha256.json)")
    v = sub.add_parser("verify", help="check frames on disk against a manifest")
    v.add_argument("dir")
    v.add_argument("manifest")
    s = sub.add_parser("missing", help="frames of [FROM, TO) that are missing or invalid")
    s.add_argument("dir")
    s.add_argument("--from", dest="from_", type=int, required=True, help="first frame (inclusive)")
    s.add_argument("--to", type=int, required=True, help="out frame (exclusive)")
    s.add_argument("--list", action="store_true", help="one frame number per line instead of ranges")
    c = sub.add_parser("compare", help="compare two renders (folders or manifests)")
    c.add_argument("a")
    c.add_argument("b")
    c.add_argument("--only-common", action="store_true",
                   help="frames present on one side only are reported but do not fail")
    # Global options may also follow the subcommand.
    for p in (m, v, s, c):
        p.add_argument("--pattern", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
        p.add_argument("--size", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    a = ap.parse_args()
    sys.exit({"manifest": cmd_manifest, "verify": cmd_verify, "missing": cmd_missing,
              "compare": cmd_compare}[a.cmd](a))


if __name__ == "__main__":
    main()
