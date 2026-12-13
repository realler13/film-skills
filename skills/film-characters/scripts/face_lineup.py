#!/usr/bin/env python3
"""Put the same character's face (or whole figure) from many stills and takes side by side
on one labelled sheet, so drift shows at a glance.

You give the boxes; nothing is detected. Each item is a still or a video, an optional time,
and an optional crop box. Every crop is fitted into a tile of the same size without
distortion and labelled with its file name (and time), in the order given. Put the
character's reference sheet first with --ref and it becomes tile one, marked REF.

  ITEM = FILE                      the whole picture
         FILE:x,y,w,h              a box in pixels of that picture (x, y = top-left corner)
         FILE@SECONDS              a video frame at that time (needs ffmpeg)
         FILE@SECONDS:x,y,w,h      a box in that video frame

Examples
  face_lineup.py -o 08-frames/out/lineups/C01-faces.jpg --ref 07-sheets/out/cast/C01.png:40,60,700,700 \\
      08-frames/out/current/S050-start.png:780,120,220,220 08-frames/out/current/S220-start.png:600,150,320,320
  face_lineup.py -o 09-takes/out/lineups/C01-walks.jpg --tile 240x400 --cols 9 \\
      09-takes/flow/out/S120-t01.mp4@0.5:400,60,300,640 09-takes/flow/out/S120-t01.mp4@6.0:380,60,300,640
  face_lineup.py -o 09-takes/out/lineups/C01-faces.jpg --manifest 09-takes/reviews/C01-boxes.json --pad 0.45

Paths follow the film-project layout (references/layout.md), run from the film's root: sheets in
07-sheets/out/, first frames in 08-frames/out/current/, takes in 09-takes/<supplier>/out/. A lineup is
media, so it goes in the out/ of the stage being checked. A manifest is data, kept in that stage's reviews/.

A manifest is a JSON list; each entry has "file" and may have "box" ([x, y, w, h]),
"time" (seconds, for a video) and "label". Relative paths are read from the manifest's folder
(from 09-takes/reviews/, a take is "../flow/out/S120-t01.mp4").

Why a first and a late frame of each take: a face that holds at the start can be redrawn
half a second in, or when the head turns back to the lens. A lineup of whole figures (a tall
tile) shows build, height and wardrobe drift that a face lineup hides.

Run with python3. Use Pillow or the local ImageMagick 7 command (magick).
Video frames also require ffmpeg.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None

BOX = re.compile(r'^(.*):(\d+),(\d+),(\d+),(\d+)$')
TIME = re.compile(r'^(.*)@(\d+(?:\.\d+)?)$')
VIDEO = {'.mp4', '.mov', '.mkv', '.webm', '.m4v', '.avi', '.mxf'}


def parse_item(text):
    box, time = None, None
    m = BOX.match(text)
    if m:
        text, box = m.group(1), [int(m.group(i)) for i in range(2, 6)]
    m = TIME.match(text)
    if m and not os.path.exists(text):
        text, time = m.group(1), float(m.group(2))
    return {'file': text, 'box': box, 'time': time, 'label': None}


def size_arg(text):
    m = re.fullmatch(r'(\d+)(?:[xX](\d+))?', text)
    if not m or min(int(v) for v in m.groups() if v is not None) < 1:
        raise argparse.ArgumentTypeError('write a tile as N or WIDTHxHEIGHT')
    w = int(m.group(1))
    return w, int(m.group(2) or w)


def source_path(item, tmp):
    path = item['file']
    if not os.path.isfile(path):
        raise SystemExit(f'error: no such file: {path}')
    ext = os.path.splitext(path)[1].lower()
    if item['time'] is not None or ext in VIDEO:
        t = item['time'] or 0.0
        out = os.path.join(tmp, f'f{len(os.listdir(tmp)):05d}.png')
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1', out]
        try:
            r = subprocess.run(cmd, capture_output=True, text=True)
        except FileNotFoundError:
            raise SystemExit('error: ffmpeg is needed to read video frames')
        if r.returncode or not os.path.isfile(out):
            raise SystemExit(f'error: no frame at {t:g} s in {path}: {r.stderr.strip()[:200]}')
        path = out
    return os.path.abspath(path)


def bounds(W, H, box, pad):
    if not box:
        return 0, 0, W, H
    x, y, w, h = box
    if w <= 0 or h <= 0 or x < 0 or y < 0 or x >= W or y >= H:
        raise SystemExit(f'error: box {box} is outside the {W}x{H} picture')
    m = int(round(pad * max(w, h)))
    l, t, r, b = max(0, x - m), max(0, y - m), min(W, x + w + m), min(H, y + h + m)
    return l, t, r, b


def fit(img, tw, th, bg):
    w, h = img.size
    s = min(tw / w, th / h)
    nw, nh = max(1, round(w * s)), max(1, round(h * s))
    tile = Image.new('RGB', (tw, th), bg)
    tile.paste(img.resize((nw, nh), Image.LANCZOS), ((tw - nw) // 2, (th - nh) // 2))
    return tile, s


def font(size):
    for name in ('DejaVuSans.ttf', 'LiberationSans-Regular.ttf', 'Arial.ttf', 'Helvetica.ttc'):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def magick(*args):
    try:
        return subprocess.run(["magick", *args], check=True, stdout=subprocess.PIPE, text=True).stdout
    except subprocess.CalledProcessError:
        raise SystemExit("error: ImageMagick could not build the lineup")


def local_font():
    fonts = re.findall(r"^\s*Font: (.+)$", magick("-list", "font"), re.M)
    if not fonts:
        raise SystemExit("error: ImageMagick needs a local font for labels")
    preferred = ("DejaVu-Sans", "Liberation-Sans", "Arial", "Helvetica")
    return next((name for name in preferred if name in fonts), fonts[0])


def magick_cell(path, rect, tile, bg, bar, label, colour, face, dest):
    left, top, right, bottom = rect
    tw, th = tile
    geometry = f"{right-left}x{bottom-top}+{left}+{top}"
    # Use a literal label. ImageMagick treats a leading @ as a file and % as an escape.
    label = " " + label.replace("%", "%%").replace(chr(92), "/")
    magick(path + "[0]", "-crop", geometry, "+repage", "-resize", f"{tw}x{th}",
           "-gravity", "center", "-background", bg, "-extent", f"{tw}x{th}",
           "(", "-background", "black", "-fill", colour, "-font", face,
           "-pointsize", str(max(10, bar - 5)), "label:" + label, "-resize", f"{tw-3}x{bar-1}>",
           "-gravity", "west", "-extent", f"{tw}x{bar}", ")", "-append", dest)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('items', nargs='*', metavar='ITEM', help='FILE[@SECONDS][:x,y,w,h], in the order to show')
    ap.add_argument('-o', '--out', required=True, help='the sheet to write (.jpg or .png)')
    ap.add_argument('--manifest', metavar='JSON', help='a JSON list of {"file", "box", "time", "label"}; its entries come before any ITEMs')
    ap.add_argument('--ref', metavar='ITEM', help='the reference (sheet or its main portrait), shown first and marked REF')
    ap.add_argument('--tile', type=size_arg, default=(240, 240), metavar='N|WxH',
                    help='tile size in pixels (default 240; use a tall tile such as 240x400 for whole figures)')
    ap.add_argument('--cols', type=int, default=8, help='tiles per row (default 8)')
    ap.add_argument('--pad', type=float, default=0.0, metavar='F',
                    help='grow every box by this fraction of its longer side on each side (default 0; 0.45 turns a tight face box into head and hair)')
    ap.add_argument('--no-size', action='store_true', help='leave the box size out of the labels')
    ap.add_argument('--bg', default='#101010', help='background colour (default #101010)')
    a = ap.parse_args()

    items = []
    if a.ref:
        it = parse_item(a.ref)
        it['label'] = 'REF'
        items.append(it)
    if a.manifest:
        base = os.path.dirname(os.path.abspath(a.manifest))
        with open(a.manifest, encoding="utf-8") as f:
            entries = json.load(f)
        if not isinstance(entries, list):
            ap.error('the manifest must be a list')
        for e in entries:
            if not isinstance(e, dict) or not isinstance(e.get('file'), str) or not e['file']:
                ap.error('each entry needs a file name')
            box, time, label = e.get('box'), e.get('time'), e.get('label')
            if box is not None and (not isinstance(box, list) or len(box) != 4 or
                                    not all(type(v) is int for v in box)):
                ap.error('box must contain four pixel coordinates [x, y, width, height]')
            if time is not None and (type(time) not in (int, float) or not math.isfinite(time) or time < 0):
                ap.error('time must be a nonnegative number of seconds')
            if label is not None and not isinstance(label, str):
                ap.error('label must be text')
            items.append({'file': os.path.join(base, e['file']), 'box': box, 'time': time, 'label': label})
    items += [parse_item(t) for t in a.items]
    if len(items) == (1 if a.ref else 0):
        ap.error('nothing to show: give ITEMs or --manifest')
    if a.cols < 1:
        ap.error('--cols must be at least 1')

    tw, th = a.tile
    if tw < 8 or a.pad < 0 or not math.isfinite(a.pad):
        ap.error("use a tile at least 8 pixels wide and nonnegative padding")
    if Image is None and not shutil.which("magick"):
        ap.error("install Pillow or provide ImageMagick 7 (magick) for labelled sheets")
    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    tmp_out = out + '.tmp' + os.path.splitext(out)[1]
    cols = min(a.cols, len(items))
    rows = (len(items) + cols - 1) // cols
    gap = 2
    bar = max(16, tw // 12)
    f = font(max(10, bar - 5)) if Image else local_font()
    tiles = []
    with tempfile.TemporaryDirectory() as tmp:
        for it in items:
            path = source_path(it, tmp)
            if Image:
                with Image.open(path) as src:
                    img = src.convert("RGB")
                size = img.size
            else:
                size = map(int, magick("identify", "-format", "%w %h", path + "[0]").split())
            rect = bounds(*size, it['box'], a.pad)
            boxsize = it['box'][2:] if it['box'] else None
            label = it['label'] or os.path.splitext(os.path.basename(it['file']))[0]
            if it['time'] is not None and not it['label']:
                label += f' @{it["time"]:g}s'
            if boxsize and not a.no_size and it['label'] != 'REF':
                label += f'  {boxsize[0]}x{boxsize[1]}'
            colour = '#60ff90' if it['label'] == 'REF' else '#ffe000'
            if Image is None:
                dest = os.path.join(tmp, f"tile-{len(tiles)}.png")
                magick_cell(path, rect, a.tile, a.bg, bar, label, colour, f, dest)
                tiles.append(dest)
                scale = min(tw / (rect[2] - rect[0]), th / (rect[3] - rect[1]))
                print(f'{len(tiles):3d}  {label}  (shown at {scale:.2f}x)')
                continue
            tile, scale = fit(img.crop(rect), tw, th, a.bg)
            cell = Image.new('RGB', (tw, th + bar), '#000000')
            cell.paste(tile, (0, 0))
            d = ImageDraw.Draw(cell)
            while label and d.textlength(label, font=f) > tw - 6:
                label = label[1:]
            d.text((3, th + 1), label, fill=colour, font=f)
            tiles.append(cell)
            print(f'{len(tiles):3d}  {label}  (shown at {scale:.2f}x)')

        if Image is None:
            grid = os.path.join(tmp, "grid.png")
            magick("montage", *tiles, "-tile", f"{cols}x{rows}", "-geometry", "+1+1",
                   "-background", a.bg, grid)
            magick(grid, "-bordercolor", a.bg, "-border", "1", "-quality", "90", tmp_out)
            os.replace(tmp_out, out)
            print(f'{len(tiles)} tiles, {cols*(tw+gap)+gap}x{rows*(th+bar+gap)+gap}: {out}')
            return 0
    sheet = Image.new('RGB', (cols * (tw + gap) + gap, rows * (th + bar + gap) + gap), a.bg)
    for i, cell in enumerate(tiles):
        sheet.paste(cell, (gap + (i % cols) * (tw + gap), gap + (i // cols) * (th + bar + gap)))
    if out.lower().endswith(('.jpg', '.jpeg')):
        sheet.save(tmp_out, quality=90)
    else:
        sheet.save(tmp_out)
    os.replace(tmp_out, out)
    print(f'{len(tiles)} tiles, {sheet.size[0]}x{sheet.size[1]}: {out}')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError) as exc:
        print(f'error: {exc}', file=sys.stderr)
        sys.exit(2)
