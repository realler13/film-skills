#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "pillow"]
# ///
"""Match video takes to shots by their first frame.

A take generated from a still starts on (almost exactly) that still, whatever name the
site saved it under. This tool compares each take's first frame with every reference
image and reports the best match and the runners-up.

  python3 match_takes.py --refs 08-frames/out/current/ --out <scratch>/match.json 09-takes/flow/out/raw/*.mp4
  python3 match_takes.py --refs 08-frames/out/current/ 07-sheets/out/sets/ --out <scratch>/match.json 09-takes/flow/out/raw/

Paths follow the project layout of film-project (references/layout.md): start frames in
08-frames/out/current/, downloads in 09-takes/<supplier>/out/raw/; the report goes to scratch
or 09-takes/reviews/.

Method: both pictures are scaled to 96x54 RGB, the mean is removed, the vector is
normalised, and the score is the dot product (1.0 = the same picture). On the film this
came from, real matches scored 0.996 to 0.999 and the next candidate about 0.13, but two
similar references can score close together. A score between those bands means "look at it": the model reframed
the still, the take was made from an edited still, or the reference is missing.

It reads the takes and the references and writes only OUT.json (through OUT.json.part).
Needs ffmpeg and ffprobe on PATH. Adapted from a scratch tool of the film "Please Approve".
"""
import argparse, json, os, subprocess, sys

IMG = ('.png', '.jpg', '.jpeg', '.webp')
VID = ('.mp4', '.mov', '.webm', '.mkv', '.m4v')


def expand(paths, exts):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(exts)]
        elif os.path.exists(p):
            out.append(p)
        else:
            sys.exit(f'not found: {p}')
    return out


def vec(img):
    a = np.asarray(img.convert('RGB').resize((96, 54), Image.BILINEAR), np.float32)
    a = a - a.mean((0, 1))
    return a.ravel() / (np.linalg.norm(a) + 1e-6)


def frame(path, n):
    """Frame n of a video as a PIL image (n counts from 0)."""
    w, h = (int(x) for x in subprocess.check_output(
        ['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
         '-of', 'csv=p=0:s=x', path], text=True).strip().split('x')[:2])
    vf = ['-vf', f"select='eq(n,{n})'"] if n else []
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, *vf, '-frames:v', '1', '-f', 'rawvideo',
                          '-pix_fmt', 'rgb24', '-'], capture_output=True, check=True).stdout
    if len(raw) != w * h * 3:
        raise ValueError(f'could not read frame {n} of {path}')
    return Image.frombytes('RGB', (w, h), raw)


def main():
    global np, Image
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('takes', nargs='+', help='take files, or folders of takes')
    ap.add_argument('--refs', nargs='+', required=True, help='reference stills: image files or folders of images')
    ap.add_argument('--out', required=True, help='the JSON file to write')
    ap.add_argument('--frame', type=int, default=0, help='which frame of each take to compare (default 0, the first)')
    ap.add_argument('--top', type=int, default=3, help='how many candidates to keep per take (default 3)')
    ap.add_argument('--min-score', type=float, default=0.9,
                    help='below this the best match is marked unsure (default 0.9; a working default, not a measured band)')
    ap.add_argument('--note', default='', help='a note to store in the file (which round, which date)')
    o = ap.parse_args()
    try:
        import numpy as np
        from PIL import Image
    except ImportError:
        ap.error("install numpy and Pillow in the python3 environment")

    refs = expand(o.refs, IMG)
    takes = expand(o.takes, VID)
    if not refs: sys.exit('no reference images found')
    if not takes: sys.exit('no takes found')
    names = [os.path.basename(r) for r in refs]
    labels = [r if names.count(os.path.basename(r)) > 1 else os.path.basename(r) for r in refs]
    RV = [vec(Image.open(r)) for r in refs]

    rows = []
    for t in takes:
        try:
            v = vec(frame(t, o.frame))
        except Exception as e:
            print(f'  ?    could not read {t}: {e}', file=sys.stderr)
            rows.append({'take': t, 'best': None, 'score': None, 'next': [], 'sure': False}); continue
        sc = sorted(((float(v @ r), k) for k, r in zip(labels, RV)), reverse=True)[:max(1, o.top)]
        sure = sc[0][0] >= o.min_score
        rows.append({'take': t, 'best': sc[0][1], 'score': round(sc[0][0], 3),
                     'next': [[k, round(x, 3)] for x, k in sc[1:]], 'sure': sure})
        nxt = f'next {sc[1][1]} {sc[1][0]:.3f}' if len(sc) > 1 else ''
        print(f"{sc[0][0]:.3f} {'  ' if sure else '??'} {sc[0][1]:<40} {nxt} | {os.path.basename(t)}")

    by = {}
    for r in rows:
        if r['sure']: by.setdefault(r['best'], []).append(r['take'])
    out = {'note': o.note, 'method': 'first frame against each reference at 96x54 RGB, mean removed, normalised dot product',
           'frame': o.frame, 'minScore': o.min_score, 'takes': rows,
           'byRef': dict(sorted(by.items())),
           'refsWithoutTake': sorted(set(labels) - set(by)),
           'unsure': [r['take'] for r in rows if not r['sure']]}
    part = o.out + '.part'
    with open(part, 'w', encoding='utf-8') as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    os.replace(part, o.out)
    print(f"{len(rows)} takes, {len(out['unsure'])} unsure, {len(out['refsWithoutTake'])} references without a take -> {o.out}")


if __name__ == '__main__':
    main()
