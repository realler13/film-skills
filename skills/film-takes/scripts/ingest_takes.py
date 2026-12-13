#!/usr/bin/env python3
"""Ingest downloaded takes: find each one's shot by its first frame, copy it (never move) under the
take plan's name, and record it in takes.json.

  python3 ingest_takes.py --inputs 06-production/shot-inputs.json --takes-dir 09-takes/flow/out \\
          --takes-json 09-takes/takes.json --round 3 09-takes/flow/out/raw/
  python3 ingest_takes.py ... --apply                  # copy and write; without it nothing is written
  python3 ingest_takes.py ... --refs 08-frames/out/current --superseded 08-frames/out/pre --apply
  python3 ingest_takes.py ... --assign "Band_in_bay_a33d.mp4=S030" --apply   # after looking at a flagged take

Paths follow the project layout of film-project (references/layout.md, numbered-v1): downloads stay in
09-takes/<supplier>/out/raw/ under the supplier's names, takes go to 09-takes/<supplier>/out/, the record
is 09-takes/takes.json, the take plan is 06-production/shot-inputs.json, the start frames are
08-frames/out/current/ and the replaced ones 08-frames/out/pre/. Every path is still an argument.

Method (film 6): the take's frame 0 and every reference still are scaled to 48x27 RGB
(ffmpeg: converted to RGB first, then scaled bilinear) and the score is 1 minus the RMS difference
divided by 255 (1.0 = the same picture).
The runner-up is the best still of a DIFFERENT shot, so two stills of one shot never compete. On film 6
the weakest winning match of 53 takes was 0.9789, at least 0.1395 ahead of the runner-up; its third
download (27 takes) scored 0.9869 or better. A take below --min or within --margin of its runner-up is
flagged LOOK and not copied until a person has looked and passed --assign. Film 6 scaled with Pillow;
this ffmpeg chain gave the same four-decimal scores on its takes (0.9893 and 0.9906, re-run 30 Nov 2026).
Scaling before the RGB conversion lowered them by about 0.01, so keep the order.

For Flow elements there is no fixed frame 0. Give --inputs and --assign MEMBER=SHOT after checking
the job record and content. Pass only the identified downloads for such a batch.
References:
  --inputs   shot-inputs.json rows (a list, or {"shots": [...]}): each row's `still.file` (or `still` as a
             string) and its take object's `inputs.still` are references for that row's `id`.
  --refs     extra folders or images; the shot id is taken from the file name with --id-pattern.
  --superseded  folders of start frames that were replaced. A take that matches one of these best was
             made from a superseded start frame: it is reported and never copied.

Names: <prefix><shot>-tNN.mp4 (the standard's -tNN; --pad sets the digits), NN continuing from the takes
of that shot already in --takes-dir or takes.json; an older film's <shot>-take<N> names are counted too
(film-flow cards show these as the ingested names, while downloads keep Flow's own names in raw/; takes are
still matched by picture, never by the name the site or the director gave them). A take whose bytes are already recorded is skipped.

takes.json (film-takes is its only writer) is updated in place through a .part file and a rename:
  {"takes": {"S030-t02": {"shot", "file", "member", "sha256", "bytes", "seconds", "round",
             "ingested", "match": {"ref", "score", "runnerUp", "runnerUpScore", "margin"}}}}
`member` is the downloaded file's base name only (never a path).

Exit 0 when every take was matched (or with --apply, copied), 1 when any take is flagged LOOK or
matched a superseded start, 2 on bad input. Standard library only; needs ffmpeg and ffprobe on PATH.
"""
import argparse
import datetime
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

IMG = ('.png', '.jpg', '.jpeg', '.webp')
VID = ('.mp4', '.mov', '.webm', '.mkv', '.m4v')
W, H = 48, 27


def small(path):
    """frame 0 of a video or an image, as 48x27 RGB bytes."""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', str(path), '-frames:v', '1',
                        '-vf', f'format=rgb24,scale={W}:{H}:flags=bilinear', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                       capture_output=True)
    if r.returncode or len(r.stdout) < W * H * 3:
        sys.exit(f'ffmpeg could not read a frame of {path}: {r.stderr.decode(errors="replace").strip()[:200]}')
    return r.stdout[:W * H * 3]


def score(a, b):
    return 1.0 - math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)) / len(a)) / 255.0


def seconds_of(path):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(path)],
                       capture_output=True, text=True)
    try:
        return round(float(r.stdout.strip()), 3)
    except ValueError:
        return None


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def expand(paths, exts):
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            out += sorted(x for x in p.iterdir() if x.suffix.lower() in exts)
        elif p.exists():
            out.append(p)
        else:
            sys.exit(f'not found: {p}')
    return out


def rows_of(path):
    data = json.loads(Path(path).read_text(encoding='utf-8'))
    return data.get('shots', []) if isinstance(data, dict) else data


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('takes', nargs='+', help='downloaded videos or folders of them (read only)')
    ap.add_argument('--inputs', help='shot-inputs.json: the reference stills of each row')
    ap.add_argument('--root', help='folder the paths in --inputs are relative to (default: the folder above 06-production/ '
                                   'or production/, else the inputs file\'s folder)')
    ap.add_argument('--refs', action='append', default=[], help='an extra reference image or folder (repeatable)')
    ap.add_argument('--id-pattern', default=r'^([A-Za-z]*-?\d+[a-z]?)',
                    help='regex whose group 1 is the shot id in a --refs file name (default: %(default)s)')
    ap.add_argument('--superseded', action='append', default=[], help='a folder or image of replaced start frames (repeatable)')
    ap.add_argument('--takes-dir', required=True, help='where the takes are copied to, e.g. 09-takes/flow/out')
    ap.add_argument('--takes-json', help='takes.json to update (default: the 09-takes/ folder above TAKES_DIR, '
                                         'so 09-takes/takes.json; else TAKES_DIR/takes.json)')
    ap.add_argument('--prefix', default='', help='prefix of take names')
    ap.add_argument('--pad', type=int, default=2, help='digits in the take number (default 2: -t01)')
    ap.add_argument('--round', default='', help='the round or download this batch belongs to')
    ap.add_argument('--min', type=float, default=0.97, help='lowest score accepted without a look (default %(default)s)')
    ap.add_argument('--margin', type=float, default=0.05, help='lowest lead over the runner-up (default %(default)s)')
    ap.add_argument('--assign', action='append', default=[], metavar='MEMBER=SHOT',
                    help='a person looked: copy this downloaded file as a take of SHOT')
    ap.add_argument('--link', action='store_true',
                    help='make each take a hard link of its download (the standard\'s out/<ID>-tNN.mp4 links; raw/ and '
                         'TAKES_DIR on one filesystem) instead of a copy')
    ap.add_argument('--apply', action='store_true', help='copy and write takes.json; without it, report only')
    a = ap.parse_args()

    ingredients = set()
    refs = []                                  # (shot, label, superseded, vector)
    if a.inputs:
        ip = Path(a.inputs).resolve()
        root = Path(a.root) if a.root else (ip.parent.parent if ip.parent.name in ('06-production', 'production')
                                            else ip.parent)
        for row in rows_of(ip):
            sid = row.get('id')
            if (row.get('take') or {}).get('approach') in ('elements', 'ingredients'):
                ingredients.add(sid)
                continue  # ingredient sheets are not start frames
            cands = []
            st = row.get('still')
            cands.append(st.get('file') if isinstance(st, dict) else st)
            t = row.get('take') or {}
            cands.append((t.get('inputs') or {}).get('still'))
            for c in dict.fromkeys(filter(None, cands)):
                p = root / c
                if p.exists():
                    refs.append((sid, c, False, small(p)))
    pat = re.compile(a.id_pattern)
    for p in expand(a.refs, IMG):
        m = pat.match(p.stem)
        if not m:
            sys.exit(f'--id-pattern finds no shot id in {p.name}')
        if m.group(1) not in ingredients:
            refs.append((m.group(1), p.name, False, small(p)))
    for p in expand(a.superseded, IMG):
        m = pat.match(p.stem)
        refs.append((m.group(1) if m else p.stem, p.name, True, small(p)))
    if not refs and not ingredients:
        print('no reference stills found', file=sys.stderr)
        return 2

    assign = {}
    for s in a.assign:
        if '=' not in s:
            sys.exit(f'--assign needs MEMBER=SHOT: {s}')
        k, v = s.split('=', 1)
        assign[k] = v

    tdir = Path(a.takes_dir)
    stage = next((d for d in [tdir.resolve(), *tdir.resolve().parents] if d.name == '09-takes'), None)
    tj = Path(a.takes_json) if a.takes_json else (stage or tdir) / 'takes.json'
    book = json.loads(tj.read_text(encoding='utf-8')) if tj.exists() else {}
    book.setdefault('_about', 'Takes on disk, one entry per copied take. Written only by film-takes '
                              'scripts/ingest_takes.py. member is the downloaded file name; match records a first-frame comparison or manual ingredients assignment.')
    book.setdefault('takes', {})
    known = {v.get('sha256'): k for k, v in book['takes'].items()}
    nxt = {}

    def next_name(shot):
        if shot not in nxt:
            stem = re.escape(a.prefix + shot) + r'-t(?:ake)?(\d+)'
            rx = re.compile(stem + r'\.[A-Za-z0-9]+$')
            ns = [int(m.group(1)) for f in (tdir.iterdir() if tdir.is_dir() else []) if (m := rx.match(f.name))]
            ns += [int(m.group(1)) for k in book['takes'] if (m := re.fullmatch(stem, k))]
            nxt[shot] = max(ns or [0]) + 1
        n = nxt[shot]
        nxt[shot] += 1
        return f'{a.prefix}{shot}-t{n:0{a.pad}d}'

    bad = 0
    today = datetime.date.today().isoformat()
    print(f'{"take":<44} {"shot":<10} {"score":>7} {"runner-up":<14} {"lead":>6}  result')
    for p in expand(a.takes, VID):
        h = sha256(p)
        if h in known:   # recorded already, whatever its match or start frame: skipped (docstring), never a LOOK
            print(f'{p.name[:44]:<44} {"-":<10} {"-":>7} {"-":<14} {"-":>6}  already ingested as {known[h]}')
            continue
        f = small(p)
        sc = sorted(((score(f, v), sid, lab, sup) for sid, lab, sup, v in refs), reverse=True)
        best = sc[0] if sc else (0.0, '-', '-', False)
        other = next((s for s in sc[1:] if s[1] != best[1]), (0.0, '-', '-', False))
        lead = best[0] - other[0]
        shot, result = best[1], ''
        if best[3] and best[0] >= a.min:   # a weak resemblance to an old frame is not evidence
            result, shot = f'SUPERSEDED: made from a replaced start frame ({best[2]})', None
        elif p.name in assign:
            shot = assign[p.name]
            if shot in ingredients:
                result = f'ingredients verified for {shot} by hand'
            elif not sc or (a.inputs and shot not in {r[0] for r in refs if not r[2]}):
                result, shot = 'LOOK: assignment has no current start frame or ingredients row', None
            else:
                result = f'assigned to {shot} by hand'
        elif not sc:
            result, shot = 'LOOK: verify the job and picture, then --assign MEMBER=SHOT', None
        elif best[0] < a.min or lead < a.margin:
            result, shot = 'LOOK: weak or close match, not copied (look, then --assign)', None
        if shot and h in known:
            result = f'already ingested as {known[h]}'
            shot = None
        if shot:
            name = next_name(shot)
            dst = tdir / (name + p.suffix.lower())
            result = result or 'ok'
            result += f' -> {dst.name}' + ('' if a.apply else ' (dry run)')
            if a.apply:
                tdir.mkdir(parents=True, exist_ok=True)
                if dst.exists():
                    sys.exit(f'refusing to overwrite {dst}')
                part = dst.with_name(dst.name + '.part')
                if a.link:
                    os.link(p, part)               # a second name of the download, never a move
                else:
                    shutil.copy2(p, part)
                os.replace(part, dst)
                book['takes'][name] = dict(
                    shot=shot, file=dst.name, member=p.name, sha256=h, bytes=p.stat().st_size,
                    seconds=seconds_of(p), round=a.round, ingested=today,
                    match=dict(assigned=True, method='ingredients') if shot in ingredients else
                          dict(ref=best[2], score=round(best[0], 4), runnerUp=f'{other[1]} ({other[2]})',
                               runnerUpScore=round(other[0], 4), margin=round(lead, 4),
                               assigned=p.name in assign))
                known[h] = name
        elif not result.startswith('already'):
            bad += 1
        if shot in ingredients or not sc:
            print(f'{p.name[:44]:<44} {shot or "-":<10} {"-":>7} {"-":<14} {"-":>6}  {result}')
        else:
            print(f'{p.name[:44]:<44} {best[1]:<10} {best[0]:7.4f} {other[1]:<14} {lead:6.4f}  {result}')

    if a.apply:
        tj.parent.mkdir(parents=True, exist_ok=True)
        part = tj.with_name(tj.name + '.part')
        part.write_text(json.dumps(book, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        os.replace(part, tj)
        print(f'wrote {tj}')
    if bad:
        print(f'{bad} take(s) need a person to look', file=sys.stderr)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
