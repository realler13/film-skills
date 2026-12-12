#!/usr/bin/env python3
"""take_strip: N frames of one clip in a row (or a grid), each labelled with its frame number.

  python3 take_strip.py CLIP OUT.jpg [--frames 8] [--cols N] [--width 320] [--from A] [--to B]
                                     [--every K] [--used A-B,C-D] [--offset N] [--crop w:h:x:y] [--title TEXT]

A strip is how a person or an agent reads a take without playing it: where the action starts, where it stops, whether
the last second freezes, which frames the cut uses. Frame numbers are the clip's own, zero-based, so a number read off
the strip can go straight into an in point or an out point (out points are exclusive).

  --frames N     how many frames to show, evenly spaced from the first to the last of the range (default 8)
  --every K      instead: every K-th frame of the range
  --from A --to B   the range, frames A to B-1 (default: the whole clip)
  --cols N       tiles per row (default: all in one row for up to 8 frames, else 5)
  --width W      tile width in pixels (default 320). Small tiles hide faults: use 640 or more for faces, hands and
                 lettering, and open single frames at full size before a verdict.
  --used A-B,..  frame ranges the cut uses (B exclusive): those tiles stay lit with a green number, the rest are dimmed
                 (A:B is read the same way)
  --offset N     add N to every label, to show film frames instead of clip frames (N = the film frame of clip frame 0)
  --crop w:h:x:y cut every frame to one region first, in the clip's own pixels: a mouth, a hand, a screen
                 (X,Y,W,H with commas is read too, the spelling of film-takes' take_sheets.py)
  --title TEXT   the heading (default: file name, frame count, frame rate, what is shown)
  --font FILE    a .ttf or .otf for the labels (default: the system's bold monospace font, found with fc-match)
  --force        replace OUT if it exists (by rename; the default is to refuse)

Examples
  take_strip.py 09-takes/flow/out/S012-t02.mp4 09-takes/out/sheets/S012-t02.jpg
  take_strip.py 09-takes/flow/out/S012-t02.mp4 09-takes/out/sheets/S012-t02-used.jpg --every 12 --cols 5 --used 30-126
  take_strip.py 09-takes/seedance/out/S025-t01.mp4 09-takes/out/sheets/S025-mouth.jpg --from 20 --to 44 --every 2 --crop 360:240:460:180 --width 360
  take_strip.py 11-cut/out/film-rough-v4.mp4 11-cut/out/sheets/shot-17.jpg --from 595 --to 644 --frames 8 --cols 4 --width 640    eight frames, 4 by 2

Paths follow the film folder standard (film-project, references/layout.md), run from the film root: takes in
09-takes/<supplier>/out/, cuts in 11-cut/out/; a sheet goes in the judged stage's out/ folder (git-ignored),
never beside the takes themselves.

Standard library and ffmpeg (with ffprobe) only. It decodes the clip up to the last frame of the range, so it suits a
take or a short film; for a long film read frames from a base-frames folder with film_sheet.sh instead.
Adapted from the review-sheet tool of a music-video project (per-take strips with the used frames lit).
"""
import argparse, math, shutil, subprocess, sys
from pathlib import Path


def probe(clip):
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries",
                          "stream=nb_read_packets,r_frame_rate", "-of", "default=nw=1", str(clip)],
                         capture_output=True, text=True)
    if out.returncode:
        sys.exit(f"take_strip: ffprobe cannot read {clip}: {out.stderr.strip()}")
    info = dict(line.split("=", 1) for line in out.stdout.split() if "=" in line)
    try:
        n = int(info["nb_read_packets"])
        a, b = info.get("r_frame_rate", "0/1").split("/")
        fps = float(a) / float(b) if float(b) else 0.0
    except (KeyError, ValueError):
        sys.exit(f"take_strip: {clip} has no video stream that can be counted")
    return n, fps


def esc(text):
    """text for ffmpeg's drawtext inside a filter chain"""
    for a, b in (("\\", "\\\\\\\\"), ("'", "’"), (":", "\\:"), ("%", "\\\\%"), (",", "\\,"), (";", "\\;"), ("[", "\\["), ("]", "\\]")):
        text = text.replace(a, b)
    return text


def ranges(text):
    out = []
    for part in filter(None, (text or "").split(",")):
        try:
            a, b = (int(x) for x in part.replace(":", "-").split("-"))
        except ValueError:
            sys.exit(f"take_strip: --used wants ranges like 30-126,140-160 (got '{part}')")
        if b <= a:
            sys.exit(f"take_strip: the range {part} is empty (the second number is exclusive)")
        out.append((a, b))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("clip")
    ap.add_argument("out")
    ap.add_argument("--frames", type=int, default=8)
    ap.add_argument("--every", type=int)
    ap.add_argument("--from", dest="start", type=int, default=0)
    ap.add_argument("--to", dest="end", type=int)
    ap.add_argument("--cols", type=int)
    ap.add_argument("--width", type=int, default=320)
    ap.add_argument("--used", default="")
    ap.add_argument("--offset", type=int, default=0)
    ap.add_argument("--crop")
    ap.add_argument("--title")
    ap.add_argument("--font")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            sys.exit(f"take_strip: {tool} not found")
    clip, out = Path(a.clip), Path(a.out)
    if not clip.is_file():
        sys.exit(f"take_strip: no file {clip}")
    if out.exists() and not a.force:
        sys.exit(f"take_strip: {out} exists; choose a new name or pass --force")
    total, fps = probe(clip)
    start, end = a.start, total if a.end is None else min(a.end, total)
    if not 0 <= start < end:
        sys.exit(f"take_strip: the range {start}-{end} is empty (the clip has {total} frames)")
    n = end - start
    if a.every:
        if a.every < 1:
            sys.exit("take_strip: --every must be 1 or more")
        picks = list(range(0, n, a.every))
        shown = f"every {a.every}{'th' if a.every > 3 else ('st', 'nd', 'rd')[a.every - 1]} frame"
    else:
        count = max(1, min(a.frames, n))
        picks = sorted({round(i * (n - 1) / max(1, count - 1)) for i in range(count)})
        shown = f"{len(picks)} frames, evenly spaced"
    if len(picks) > 400:
        sys.exit(f"take_strip: {len(picks)} tiles is too many for one sheet; raise --every or narrow the range")
    cols = a.cols or (len(picks) if len(picks) <= 8 else 5)
    rows = math.ceil(len(picks) / cols)
    used = [(max(0, x - start), y - start) for x, y in ranges(a.used) if y > start]

    font = a.font or subprocess.run(["fc-match", "-f", "%{file}", "monospace:bold"], capture_output=True, text=True).stdout.strip() \
        if (a.font or shutil.which("fc-match")) else ""
    fontarg = f"fontfile='{font}':" if font and Path(font).is_file() else ""
    size = max(14, a.width // 16)
    label = f"%{{eif\\:n+{start + a.offset}\\:d}}"
    chain = [f"trim=start_frame={start}:end_frame={end}", "setpts=PTS-STARTPTS"]
    if a.crop:
        if "," in a.crop:  # X,Y,W,H as film-takes' take_sheets.py writes it
            try:
                x, y, w, h = (int(v) for v in a.crop.split(","))
            except ValueError:
                sys.exit(f"take_strip: --crop wants w:h:x:y or X,Y,W,H (got '{a.crop}')")
            a.crop = f"{w}:{h}:{x}:{y}"
        chain.append(f"crop={a.crop}")
    chain.append(f"scale={a.width}:-2")
    box = "box=1:boxcolor=black@0.75"
    if used:
        lit = "+".join(f"between(n\\,{x}\\,{y - 1})" for x, y in used)
        chain += [f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.6:t=fill:enable='not({lit})'",
                  f"drawtext={fontarg}text='{label}':x=4:y=4:fontsize={size}:fontcolor=lime:{box}:enable='{lit}'",
                  f"drawtext={fontarg}text='{label}':x=4:y=4:fontsize={size}:fontcolor=gray:{box}:enable='not({lit})'"]
    else:
        chain.append(f"drawtext={fontarg}text='{label}':x=4:y=4:fontsize={size}:fontcolor=yellow:{box}")
    chain.append("select='" + "+".join(f"eq(n\\,{p})" for p in picks) + "'")
    chain.append(f"tile={cols}x{rows}:padding=2:color=0x101010")
    what = "film frames" if a.offset else "frames"
    title = a.title or (f"{clip.name} · {total} frames" + (f" · {fps:.3f}".rstrip("0").rstrip(".") + " fps" if fps else "")
                        + (f" · {what} {start + a.offset}–{end - 1 + a.offset}" if (start or end != total or a.offset) else "")
                        + f" · {shown}" + (" · lit = used" if used else "") + (f" · crop {a.crop}" if a.crop else ""))
    chain += ["pad=iw:ih+36:0:36:color=0x101010",
              f"drawtext={fontarg}text='{esc(title)}':x=8:y=9:fontsize=17:fontcolor=0xf0f0f0"]
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_name(out.stem + ".part" + (out.suffix or ".jpg"))
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clip), "-vf", ",".join(chain), "-fps_mode", "passthrough",
                        "-frames:v", "1", "-q:v", "3", str(tmp)])
    if r.returncode or not tmp.exists():
        tmp.unlink(missing_ok=True)
        sys.exit("take_strip: ffmpeg failed; nothing written")
    tmp.replace(out)
    print(f"{out}: {clip.name}, {what} " + " ".join(str(p + start + a.offset) for p in picks)
          + f" ({cols}x{rows} tiles of {a.width} px)" + (", lit = used" if used else ""))


if __name__ == "__main__":
    main()
