#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow"]
# ///
"""make_covers: thumbnails from frames of the base film, with the title set in one typeface and nothing else.

  uv run --script make_covers.py --film BASE.mov --font FACE.ttf --out 13-final/launch/out/thumbnails \
      --cover "A-face:74.5:THE TITLE:left" [--cover "B-place:12.0:THE|TITLE:bottom" ...]
      [--size 1280x720] [--prefix film-thumbnail-] [--colour "#f6f2e8"] [--weight 900] [--max-bytes 2000000]
      [--format png|jpg] [--quality 90] [--require-source 3840x2160]

Each --cover is NAME:SECONDS:TEXT:PLACE.
  SECONDS  the film second to take the frame from. Use the base film (the picture without the graphics layer).
  TEXT     the title; "|" starts a new line. Big, and the only type on the picture.
  PLACE    left | right | bottom | top : where the title block sits. The picture is darkened under it by a soft
           gradient so the words read.

Writes OUTDIR/<prefix>NAME.png (or .jpg with --format jpg) at --size (default 1280x720), written beside the final
name and renamed. It refuses to replace an existing file, and fails if a result is over --max-bytes (a platform limit
of 2 MB in November 2026; --max-bytes 0 for masters that are not uploaded). For a variable font --weight sets the weight axis where the font has one.

For a 4K release, take the frames from the 4K upload file or its graphics-free 4K base, and pass
--require-source 3840x2160: a cover whose frame is smaller than that fails, so no thumbnail is made from a 720p
preview. Run once with --size 3840x2160 --format png for the masters and once at 1280x720 --format jpg for the
upload (film 4 kept 3840x2160 PNG masters beside 1280x720 JPGs under 2 MB).

In the project layout the film is 13-final/master/out/<slug>-4k-upload-vNN.mp4 (or its graphics-free 4K base
there), the font comes from public/fonts/, and OUTDIR is 13-final/launch/out/thumbnails (masters and uploads side
by side, told apart by --prefix). Media goes only to out/ folders.

Look at each result at full size: the title must not cover a face, and a real person's face does not belong on a
thumbnail unless the director decided so. Needs ffmpeg on PATH; Pillow comes through uv.
"""
import argparse, os, subprocess, sys, tempfile
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:  # --help must still work without Pillow; anything else says how to get it
    if not {"-h", "--help"} & set(sys.argv[1:]):
        sys.exit("make_covers: Pillow is missing. Run it as: uv run --script make_covers.py ...")


def frame(film, t):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "f.png")
        subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(film), "-frames:v", "1", p], check=True)
        return Image.open(p).convert("RGB").copy()


def font(path, size, weight):
    f = ImageFont.truetype(str(path), size)
    try:
        axes = f.get_variation_axes()
        vals = [max(a["minimum"], min(a["maximum"], weight)) if a["name"] in (b"Weight", "Weight") else a["default"] for a in axes]
        f.set_variation_by_axes(vals)
    except Exception:
        pass
    return f


def shade(img, place):
    """A soft dark gradient under the title: built as one row or column, then stretched (fast at 4K too)."""
    w, h = img.size
    n = w if place in ("left", "right") else h
    reach = 0.62 if place in ("left", "right") else 0.6
    vals = []
    for i in range(n):
        d = i if place in ("left", "top") else n - 1 - i
        vals.append(int(215 * max(0.0, 1 - d / (n * reach)) ** 1.4))
    strip = Image.new("L", (n, 1) if place in ("left", "right") else (1, n))
    strip.putdata(vals)
    mask = strip.resize((w, h), Image.NEAREST)
    return Image.composite(Image.new("RGB", (w, h), (10, 11, 14)), img, mask)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--film", required=True, help="the 4K upload file or its 4K base, in 13-final/master/out/")
    ap.add_argument("--font", required=True, help="the display face, for example from public/fonts/")
    ap.add_argument("--out", required=True, help="the output folder, normally 13-final/launch/out/thumbnails")
    ap.add_argument("--cover", action="append", required=True, metavar="NAME:SECONDS:TEXT:PLACE")
    ap.add_argument("--size", default="1280x720")
    ap.add_argument("--prefix", default="thumbnail-")
    ap.add_argument("--colour", default="#f6f2e8")
    ap.add_argument("--weight", type=int, default=900)
    ap.add_argument("--max-bytes", type=int, default=2_000_000)
    ap.add_argument("--format", choices=("png", "jpg"), default="png")
    ap.add_argument("--quality", type=int, default=90, help="JPEG quality (with --format jpg)")
    ap.add_argument("--require-source", metavar="WxH", help="fail a cover whose source frame is smaller than this")
    a = ap.parse_args()
    W, H = (int(v) for v in a.size.lower().split("x"))
    need_w, need_h = (int(v) for v in a.require_source.lower().split("x")) if a.require_source else (0, 0)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    bad = 0
    for spec in a.cover:
        try:
            name, sec, text, place = spec.split(":", 3)
            assert place in ("left", "right", "bottom", "top")
            sec = float(sec)
        except Exception:
            print(f"make_covers: --cover takes NAME:SECONDS:TEXT:PLACE with PLACE left|right|bottom|top, got {spec!r}", file=sys.stderr)
            return 2
        dest = out / f"{a.prefix}{name}.{a.format}"
        if dest.exists():
            print(f"make_covers: {dest} exists; choose another name (an earlier cover may already be in use)", file=sys.stderr)
            bad += 1
            continue
        img = frame(a.film, sec)
        if img.width < need_w or img.height < need_h:
            print(f"make_covers: {name}: the source frame is {img.width}x{img.height}, smaller than {a.require_source}; "
                  "take it from the 4K file", file=sys.stderr)
            bad += 1
            continue
        scale = max(W / img.width, H / img.height)
        img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
        left, top = (img.width - W) // 2, (img.height - H) // 2
        img = shade(img.crop((left, top, left + W, top + H)), place)
        lines = text.split("|")
        box_w = W * (0.46 if place in ("left", "right") else 0.9)
        size = int(H * 0.26)
        draw = ImageDraw.Draw(img)
        while size > 24:
            f = font(a.font, size, a.weight)
            if max(draw.textlength(l, font=f) for l in lines) <= box_w and size * 0.95 * len(lines) <= H * 0.8:
                break
            size -= 4
        lh = size * 0.95
        block = lh * len(lines)
        margin = int(W * 0.05)
        y = {"top": margin, "bottom": H - margin - block}.get(place, (H - block) / 2)
        for l in lines:
            tw = draw.textlength(l, font=f)
            x = W - margin - tw if place == "right" else margin
            draw.text((x, y), l, font=f, fill=a.colour)
            y += lh
        tmp = dest.with_name(dest.name + ".part")
        if a.format == "jpg":
            img.save(tmp, "JPEG", quality=a.quality, optimize=True)
        else:
            img.save(tmp, "PNG", optimize=True)
        os.replace(tmp, dest)
        n = dest.stat().st_size
        over = bool(a.max_bytes) and n > a.max_bytes
        bad += over
        print(f"{dest}  {W}x{H}  {n / 1e6:.2f} MB  title at {size} px{'  OVER THE LIMIT' if over else ''}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
