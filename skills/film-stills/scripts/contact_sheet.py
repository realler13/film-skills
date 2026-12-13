#!/usr/bin/env python3
"""contact_sheet: one labelled grid of stills, large enough to read, for a person or an agent to look over a round.

  python3 contact_sheet.py OUT.jpg IMAGE_OR_FOLDER [...] [--columns 4] [--cell 640] [--label name]

Each input is an image file or a folder (its .png, .jpg, .jpeg and .webp files, sorted by name; --recursive goes into
sub-folders). Every still is fitted into a cell without cropping and without being enlarged, and labelled underneath with
its file name and its pixel size, so a still that came back portrait, or too small, shows on the sheet. --mark W:H
draws a red label on every still whose aspect ratio is not W:H.

A contact sheet is for the overview and for comparing stills side by side (the same hand, the same prop, the same
face). It is not the check: hands, lettering and corners are checked on each still at full size.

The output is never written over an existing file (a new round gets a new sheet name) unless --force is given, and it
is written beside its final name and renamed into place. In a film under the folder standard
(film-project/references/layout.md) a contact sheet is media and goes in the round's out/ folder: 07-sheets/out/contact-rNN.jpg for a
sheet round, 08-frames/out/bNN/contact-bNN.jpg for a batch of first frames.

Examples:
  python3 contact_sheet.py 07-sheets/out/contact-r03.jpg 07-sheets/out/looks 07-sheets/out/sets 07-sheets/out/props
  python3 contact_sheet.py 08-frames/out/b04/contact-b04.jpg 08-frames/out/b04/tries/*-r04.png --columns 2 --cell 960 --mark 16:9 --title "Batch 04"
Uses local Pillow or ImageMagick (magick). No package download.
"""
import argparse, os, shutil, subprocess, sys, tempfile
from pathlib import Path

EXT = {".png", ".jpg", ".jpeg", ".webp"}


def gather(inputs, recursive):
    files = []
    for x in inputs:
        p = Path(x)
        if p.is_dir():
            it = p.rglob("*") if recursive else p.iterdir()
            files += sorted(f for f in it if f.is_file() and f.suffix.lower() in EXT)
        elif p.is_file():
            files.append(p)
        else:
            sys.exit(f"not a file or folder: {x}")
    return files


def shorten(name, room):
    """Keep both the shot ID and the try suffix visible."""
    if len(name) <= room:
        return name
    left = room // 2
    return name[:left] + "…" + name[-(room - left - 1):] if room > 2 else ""


def annotation(x, y, size, color, text):
    # Keep file names literal, including percent signs and a leading @.
    literal = text.replace("%", "%%")
    if literal.startswith("@"):
        literal = " " + literal
    return ["-fill", color, "-pointsize", str(size), "-annotate", f"+{x}+{y}", literal]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", help="the sheet to write (.jpg or .png), in the round's out/ folder, e.g. 08-frames/out/b01/contact-b01.jpg")
    ap.add_argument("inputs", nargs="+", help="image files and folders, in the order they should appear")
    ap.add_argument("--columns", type=int, default=4, help="stills per row (default: 4)")
    ap.add_argument("--cell", type=int, default=640, help="width of a cell in pixels (default: 640)")
    ap.add_argument("--cell-ratio", default="16:9", metavar="W:H", help="shape of a cell (default: 16:9)")
    ap.add_argument("--label", choices=["name", "stem", "path", "none"], default="name",
                    help="label under each still: file name, name without extension, path as given, or none (default: name)")
    ap.add_argument("--mark", metavar="W:H", help="label in red every still whose aspect ratio is not this, for example 16:9")
    ap.add_argument("--title", help="a line of text across the top")
    ap.add_argument("--recursive", action="store_true", help="go into sub-folders of a folder input")
    ap.add_argument("--quality", type=int, default=88, help="JPEG quality (default: 88)")
    ap.add_argument("--force", action="store_true", help="replace an existing output file")
    o = ap.parse_args(argv)


    def ratio(text, flag):
        try:
            a, b = (float(v) for v in text.split(":"))
            if a <= 0 or b <= 0:
                raise ValueError
            return a / b
        except Exception:
            sys.exit(f"{flag} is W:H, for example 16:9")

    out = Path(o.out)
    if out.suffix.lower() not in (".jpg", ".jpeg", ".png"): sys.exit("the output is a .jpg or a .png")
    if out.exists() and not o.force: sys.exit(f"{out} exists: give a new name (a new round, a new sheet) or --force")
    files = [f for f in gather(o.inputs, o.recursive) if f.resolve() != out.resolve()]
    if not files: sys.exit("no images found")
    if o.columns < 1 or o.cell < 120: sys.exit("--columns is 1 or more and --cell is 120 or more")
    cell_w = o.cell; cell_h = round(cell_w / ratio(o.cell_ratio, "--cell-ratio")); want = ratio(o.mark, "--mark") if o.mark else None
    pad = max(8, cell_w // 40); size = max(14, cell_w // 34)
    label_h = 0 if o.label == "none" else round(size * 1.7)
    title_h = round(size * 3) if o.title else 0
    cols = min(o.columns, len(files)); rows = -(-len(files) // cols)
    W = pad + cols * (cell_w + pad); H = title_h + pad + rows * (cell_h + label_h + pad)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as folder:
        tmp = Path(folder) / ("sheet" + out.suffix)
        try:
            from PIL import Image, ImageDraw, ImageFont, ImageOps
            font = ImageFont.load_default(size=size)
            big = ImageFont.load_default(size=round(size * 1.5))
        except (ImportError, TypeError):
            if not shutil.which("magick"):
                sys.exit("contact_sheet needs Pillow with scalable fonts or the magick command")
            font = None

        if font:
            sheet = Image.new("RGB", (W, H), "#18181a")
            draw = ImageDraw.Draw(sheet)
            if o.title:
                draw.text((pad, pad), o.title, fill="#ecece8", font=big)
        else:
            args = ["magick", "-size", f"{W}x{H}", "xc:#18181a", "-gravity", "NorthWest"]
            if shutil.which("fc-match"):
                face = subprocess.check_output(["fc-match", "-f", "%{file}", "monospace"], text=True)
                if face:
                    args += ["-font", face]
            if o.title:
                args += annotation(pad, pad, round(size * 1.5), "#ecece8", o.title)

        odd = 0
        for i, f in enumerate(files):
            x = pad + (i % cols) * (cell_w + pad)
            y = title_h + pad + (i // cols) * (cell_h + label_h + pad)
            rect = (x, y, x + cell_w - 1, y + cell_h - 1)
            if font:
                draw.rectangle(rect, fill="#28282c")
            else:
                args += ["-fill", "#28282c", "-draw", "rectangle %d,%d %d,%d" % rect]
            try:
                if font:
                    with Image.open(f) as src:
                        im = ImageOps.exif_transpose(src).convert("RGBA")
                    w, h = im.size
                    im.thumbnail((cell_w, cell_h), Image.LANCZOS)
                    sheet.paste(im, (x + (cell_w - im.width) // 2, y + (cell_h - im.height) // 2), im)
                else:
                    # Fit one file at a time. A bad source must not spoil the rest of the sheet.
                    thumb = Path(folder) / f"{i}.png"
                    box = f"{cell_w}x{cell_h}"
                    dims = subprocess.check_output([
                        "magick", str(f.resolve()) + "[0]", "-auto-orient", "-print", "%w %h",
                        "-thumbnail", box + ">", "-gravity", "center", "-background", "#28282c",
                        "-extent", box, str(thumb)], text=True, stderr=subprocess.PIPE)
                    w, h = map(int, dims.split())
                    args += [str(thumb), "-geometry", f"+{x}+{y}", "-composite"]
                off = bool(want) and abs(w / h - want) > 0.01 * want
                info = f"{w}x{h}"
            except Exception as e:
                print(f"{f.name}: unreadable ({type(e).__name__})", file=sys.stderr)
                info, off = "unreadable", True
            odd += off
            if o.label == "none":
                continue
            name = {"name": f.name, "stem": f.stem, "path": str(f)}[o.label]
            ink = "#ff6050" if off else "#ecece8"
            ty = y + cell_h + 2
            if font:
                original = name
                width = draw.textlength(info, font=font)
                room = len(name)
                while name and draw.textlength(name + "  ", font=font) + width > cell_w:
                    room -= 1
                    name = shorten(original, room)
                draw.text((x, ty), name, fill=ink, font=font)
                draw.text((x + cell_w - width, ty), info, fill=ink if off else "#aaaaaa", font=font)
            else:
                room = max(0, int(cell_w / (size * 0.66)) - len(info) - 2)
                name = shorten(name, room)
                args += annotation(x, ty, size, ink, (name + "  " + info).strip())

        if font:
            options = {"quality": o.quality, "optimize": True} if out.suffix.lower() != ".png" else {}
            sheet.save(tmp, **options)
        else:
            subprocess.run(args + ["-quality", str(o.quality), str(tmp)], check=True)
        os.replace(tmp, out)
    print(f"{out}: {len(files)} stills, {cols} x {rows}, {W}x{H}" + (f"; {odd} not {o.mark} or unreadable" if want or odd else ""))


if __name__ == "__main__":
    main()
