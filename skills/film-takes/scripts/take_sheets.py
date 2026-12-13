#!/usr/bin/env python3
"""Review sheets for video takes: a strip per take, and a sheet per shot with the frames
the edit uses lit and the rest dimmed. Reviewers (people or agents) read takes as frames,
never by playing them (film-takes/references/strict-review.md); every tile carries its source frame number, so a finding can name frames.

  take_sheets.py strip TAKE.mp4 OUT.jpg                      # the whole take, 5 x 3 tiles
  take_sheets.py strip TAKE.mp4 OUT.jpg --used 20:65         # frames 20-64 lit, the rest dimmed
  take_sheets.py strip TAKE.mp4 OUT.jpg --from 40 --to 70 --every 1 --crop 520,120,240,200
                                                             # every frame of a region, enlarged:
                                                             # a face or mouth strip for lip reading
  take_sheets.py shots TABLE.json OUTDIR --takes-dir DIR     # one sheet per shot, plus --spares

TABLE.json is a list of shots (only "id" and "segments" are required):
  [{"id": "22", "title": "First chorus", "film": [856, 900], "sung": true,
    "still": "08-frames/out/current/22-start.png",   the first frame the take was made from
    "plate": "11-cut/out/plates/22.mp4",            the shot as cut; its frame 0 is film[0]
    "segments": [{"file": "22-t01.mp4", "in": 21, "out": 45}]}]
Paths in the table are relative to the table's folder unless --takes-dir / --root say
otherwise (in the project layout of film-project: --root the film, --takes-dir
09-takes/<supplier>/out/; kept sheets go to 09-takes/out/sheets/). Frame numbers count from 0 and out points are exclusive.

A shot sheet is, top to bottom: a header line; the still (cyan label) and seven frames of
the plate labelled with film frame numbers; then each take the shot uses as a strip.
--spares also writes a strip for every take in --takes-dir that no shot uses.

Standard library + ffmpeg/ffprobe (built with drawtext). Pass --font FILE.ttf if your
ffmpeg has no default font. Adapted from a scratch tool of the film "Please Approve".
"""
import argparse, json, math, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

VID = ('.mp4', '.mov', '.webm', '.mkv', '.m4v')
BG = '0x101010'


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode: sys.exit('ffmpeg failed:\n' + ' '.join(cmd[:6]) + ' ...\n' + r.stderr[-1500:])


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height,nb_frames', '-of', 'json', path], text=True)
    s = json.loads(out)['streams'][0]
    n = s.get('nb_frames')
    if not n or not str(n).isdigit():
        n = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries',
                                     'stream=nb_read_frames', '-of', 'csv=p=0', path], text=True).strip().split(',')[0]
    return int(s['width']), int(s['height']), int(n)


def font(o): return f"fontfile='{o.font}':" if o.font else ''


def label(text, w, out, o, size=20, h=40):
    tf = out + '.txt'
    with open(tf, 'w', encoding='utf-8') as f: f.write(text)
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f'color=c={BG}:s={w}x{h}', '-vf',
         f"drawtext={font(o)}textfile='{tf}':expansion=none:x=10:y=(h-text_h)/2:fontsize={size}:fontcolor=0xf0f0f0",
         '-frames:v', '1', '-update', '1', out])
    os.remove(tf)


def stack(parts, out, how='vstack'):
    if len(parts) == 1: shutil.copyfile(parts[0], out); return
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for p in parts: cmd += ['-i', p]
    run(cmd + ['-filter_complex', f'{how}=inputs={len(parts)}', '-frames:v', '1', '-update', '1', '-q:v', '3', out])


def strip(path, out, o, used=(), name=None, tmp=None):
    """A tiled strip of one take with source frame numbers; frames outside `used` are dimmed."""
    w, h, n = probe(path)
    a = max(0, o.frm or 0); b = min(n, o.to) if o.to else n
    count = max(1, b - a)
    every = o.every or max(1, math.ceil(count / (o.cols * o.rows)))
    tiles = math.ceil(count / every); rows = max(1, math.ceil(tiles / o.cols))
    chain = []
    if o.crop:
        if ':' in o.crop:  # w:h:x:y, ffmpeg's order, as film-books' take_strip.py writes it
            cw, ch, x, y = (int(v) for v in o.crop.split(':'))
        else:
            x, y, cw, ch = (int(v) for v in o.crop.split(','))
        chain.append(f'crop={cw}:{ch}:{x}:{y}'); w, h = cw, ch
    tw = o.tile_width; th = max(2, round(tw * h / w / 2) * 2)
    chain.append(f'scale={tw}:{th}:flags=lanczos')
    lit = '+'.join(f'between(n,{i},{j - 1})' for i, j in used) if used else '1'
    fs = max(12, tw // 15)
    if used:
        chain.append(f"drawbox=x=0:y=0:w={tw}:h={th}:color=black@0.55:t=fill:enable='not({lit})'")
        chain.append(f"drawtext={font(o)}text='%{{n}}':x=4:y=4:fontsize={fs}:fontcolor=gray:box=1:boxcolor=black@0.75:enable='not({lit})'")
    chain.append(f"drawtext={font(o)}text='%{{n}}':x=4:y=4:fontsize={fs}:fontcolor=lime:box=1:boxcolor=black@0.75:enable='{lit}'")
    chain.append(f"select='between(n,{a},{b - 1})*not(mod(n-{a},{every}))'")
    chain.append(f'tile={o.cols}x{rows}:color={BG}')
    d = tmp or tempfile.mkdtemp(prefix='sheet-')
    base = os.path.join(d, 's%d' % abs(hash((path, out))))
    run(['ffmpeg', '-v', 'error', '-y', '-i', path, '-vf', ','.join(chain), '-frames:v', '1', '-update', '1', '-q:v', '3', base + '.jpg'])
    span = f'frames {a}-{b - 1}' if (o.frm or o.to) else f'{n} frames'
    text = f"TAKE {name or os.path.basename(path)}  |  {span}  |  every {every}{'st' if every == 1 else 'th'} frame" + \
           ('  |  lit = used ' + ', '.join(f'[{i},{j})' for i, j in used) if used else '') + (f'  |  crop {o.crop}' if o.crop else '')
    label(text, tw * o.cols, base + '.png', o, size=max(13, tw * o.cols // 72), h=max(30, tw * o.cols // 34))
    stack([base + '.png', base + '.jpg'], out)
    if not tmp: shutil.rmtree(d, ignore_errors=True)
    return out


def plate_row(shot, root, W, d, o):
    """The still and seven frames of the plate as cut, labelled with film frame numbers."""
    plate = shot.get('plate') and os.path.join(root, shot['plate'])
    still = shot.get('still') and os.path.join(root, shot['still'])
    if not (plate and os.path.exists(plate)): return None
    w, h, n = probe(plate); a = (shot.get('film') or [0])[0]
    k = 7 if still and os.path.exists(still) else 8
    tw = W // 8; th = max(2, round(tw * h / w / 2) * 2)
    picks = sorted({round(i * (n - 1) / (k - 1)) for i in range(k)})
    sel = '+'.join(f'eq(n,{p})' for p in picks)
    row = os.path.join(d, 'plate.jpg')
    run(['ffmpeg', '-v', 'error', '-y', '-i', plate, '-vf',
         f"scale={tw}:{th}:flags=lanczos,drawtext={font(o)}text='film %{{eif\\:n+{a}\\:d}}':x=4:y=4:fontsize={max(11, tw // 11)}:"
         f"fontcolor=yellow:box=1:boxcolor=black@0.75,select='{sel}',tile={len(picks)}x1:color={BG},pad={tw * k}:{th}:0:0:color={BG}",
         '-frames:v', '1', '-update', '1', '-q:v', '3', row])
    if k == 8: return row
    st = os.path.join(d, 'still.jpg')
    run(['ffmpeg', '-v', 'error', '-y', '-i', still, '-vf',
         f"scale={tw}:{th}:force_original_aspect_ratio=decrease,pad={tw}:{th}:(ow-iw)/2:(oh-ih)/2:color={BG},"
         f"drawtext={font(o)}text='STILL':x=4:y=4:fontsize={max(11, tw // 11)}:fontcolor=cyan:box=1:boxcolor=black@0.75",
         '-frames:v', '1', '-update', '1', '-q:v', '3', st])
    both = os.path.join(d, 'row.jpg'); stack([st, row], both, 'hstack'); return both


def shot_sheet(shot, root, takes_dir, outdir, o):
    sid = str(shot['id']); d = tempfile.mkdtemp(prefix=f'sheet-{sid}-'); W = o.tile_width * o.cols
    parts = []
    film = shot.get('film')
    head = f"SHOT {sid}" + (f"  |  {shot['title']}" if shot.get('title') else '') + \
           (f"  |  film [{film[0]}, {film[1]})  {film[1] - film[0]} frames" if film else '') + \
           ('' if 'sung' not in shot else ('  |  SUNG' if shot['sung'] else '  |  not sung'))
    label(head, W, os.path.join(d, 'head.png'), o, size=max(14, W // 60), h=max(34, W // 30)); parts.append(os.path.join(d, 'head.png'))
    row = plate_row(shot, root, W, d, o)
    if row: parts.append(row)
    files = {}
    for g in shot.get('segments', []): files.setdefault(g.get('file') or g['take'], []).append((int(g['in']), int(g['out'])))
    for i, (f, rg) in enumerate(files.items()):
        p = f if os.path.isabs(f) else os.path.join(takes_dir, f)
        if not os.path.exists(p):
            label(f'TAKE {f}: file not found in the takes folder', W, os.path.join(d, f't{i}.png'), o); parts.append(os.path.join(d, f't{i}.png')); continue
        parts.append(strip(p, os.path.join(d, f't{i}.jpg'), o, used=rg, name=f, tmp=d))
    out = os.path.join(outdir, f'{sid}.jpg'); stack(parts, out); shutil.rmtree(d, ignore_errors=True)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest='cmd', required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument('--cols', type=int, default=5, help='tiles per row (default 5)')
    common.add_argument('--rows', type=int, default=3, help='rows when sampling a whole take (default 3)')
    common.add_argument('--tile-width', type=int, default=256, help='tile width in pixels (default 256)')
    common.add_argument('--font', help='a .ttf or .otf file for the labels (needed when ffmpeg has no default font)')
    s = sub.add_parser('strip', parents=[common], help='one take as a tiled strip')
    s.add_argument('take'); s.add_argument('out')
    s.add_argument('--used', action='append', default=[], metavar='IN:OUT', help='a range the edit uses (repeatable); out is exclusive. IN-OUT and a comma list are read too')
    s.add_argument('--from', dest='frm', type=int, help='first source frame to show')
    s.add_argument('--to', type=int, help='source frame to stop before')
    s.add_argument('--every', type=int, help='show every Nth frame (default: spread over cols x rows tiles)')
    s.add_argument('--crop', metavar='X,Y,W,H', help='show only this region of the source, enlarged to the tile (w:h:x:y with colons is read too)')
    t = sub.add_parser('shots', parents=[common], help='one sheet per shot from a table')
    t.add_argument('table'); t.add_argument('outdir')
    t.add_argument('--takes-dir', help='the folder segment files are in (default: the table root)')
    t.add_argument('--root', help='the folder still and plate paths are relative to (default: the table\'s folder)')
    t.add_argument('--only', nargs='*', help='shot ids to build (default: all)')
    t.add_argument('--spares', action='store_true', help='also a strip for every take in --takes-dir that no shot uses')
    t.add_argument('--jobs', type=int, default=4, help='sheets built at once (default 4)')
    o = ap.parse_args()
    if not shutil.which('ffmpeg'): sys.exit('ffmpeg not found on PATH')
    if o.cmd == 'strip':
        used = [tuple(int(v) for v in r.replace('-', ':').split(':')) for u in o.used for r in u.split(',') if r]
        print(strip(o.take, o.out, o, used=used)); return
    o.frm = o.to = o.every = o.crop = None
    rows = json.load(open(o.table, encoding='utf-8'))
    rows = rows.get('shots', rows) if isinstance(rows, dict) else rows
    root = o.root or os.path.dirname(os.path.abspath(o.table)); takes_dir = o.takes_dir or root
    os.makedirs(o.outdir, exist_ok=True)
    all_rows = rows   # --spares counts takes used by any shot, not only the --only ones
    if o.only: rows = [r for r in rows if str(r['id']) in o.only]
    with ThreadPoolExecutor(max_workers=o.jobs) as pool:
        done = list(pool.map(lambda r: shot_sheet(r, root, takes_dir, o.outdir, o), rows))
        if o.spares:
            usedf = {os.path.basename(g.get('file') or g['take']) for r in all_rows for g in r.get('segments', [])}
            sp = sorted(f for f in os.listdir(takes_dir) if f.lower().endswith(VID) and f not in usedf)
            done += list(pool.map(lambda f: strip(os.path.join(takes_dir, f), os.path.join(o.outdir, 'spare-' + os.path.splitext(f)[0] + '.jpg'), o), sp))
    print(f'{len(done)} sheets in {o.outdir}')


if __name__ == '__main__':
    main()
