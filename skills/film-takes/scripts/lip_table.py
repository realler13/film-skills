#!/usr/bin/env python3
"""The lip check table: fit one in-point and one speed per sung take, and check the table that the cut
review page shows.

  python3 lip_table.py fit pins.json --out lipfit.json
  python3 lip_table.py check 12-notes/lip-table-v04.json --cut 11-cut/edit-decisions.json --require-pass

fit (film 6's method, numbers only): for each sung segment, pins are syllable events of the line at their
master times (vowel nuclei, and the seals of m, b and p), and events are the same events measured on the
take (in the take's seconds; null when the take did not make it). It searches speeds from --speed-min to
--speed-max in steps of 0.0005 and, for each, the in-point that centres the residuals; it keeps the speed
whose worst residual is smallest. A missing event is a failed pin and is listed. Input:
  {"segments": [{"id": "22", "take": "C1-t07", "slotStart": 29.10,
                 "pins": [29.62, 31.95, 32.30], "events": [0.61, 2.88, null],
                 "speedMin": 0.90, "speedMax": 1.15}]}
  slotStart = master seconds where the segment starts; the take's in-point is returned in take seconds.
Output per segment: speed, inSeconds, residualMs (the worst), residualsMs, missed (pin indexes).

The fit is a number to rank takes and place them. It does not decide: on film 6 the verdict was given by
eye on a mouth strip of the cut (every 2nd frame, cropped to the mouth, with the master time, the word
sung and the stem's waveform), and the residual was kept beside it for reference.

check: the table (templates/lip-table.json.tmpl) has one row per sung segment of the cut, with segment,
take, speed, residualMs, verdict (pass, marginal, fail, not judged) and strip (a path relative to the
table, unless --no-files). It fails a speed outside the band, a missing field, a strip not on disk, and
with --cut a sung segment (one that has "sync" or "sung": true; mark lip-synced segments of
edit-decisions.json with "sung": true) with no row. --require-pass also fails
any verdict other than pass or marginal.

Exit 0 ok, 1 a problem, 2 bad input. Standard library only. fit writes only --out (through a .part file).
"""
import argparse
import json
import os
import sys
from pathlib import Path

VERDICTS = {'pass', 'marginal', 'fail', 'not judged'}


def fit_one(seg, smin, smax, step=0.0005):
    pins, ev = seg['pins'], seg['events']
    if len(pins) != len(ev):
        return dict(error='pins and events differ in length')
    ok = [(e, m) for e, m in zip(ev, pins) if e is not None]
    missed = [i for i, e in enumerate(ev) if e is None]
    if len(ok) < 2:
        return dict(error='fewer than two events measured', missed=missed)
    slot = float(seg['slotStart'])
    lo, hi = float(seg.get('speedMin', smin)), float(seg.get('speedMax', smax))
    best = None
    for i in range(int(round((hi - lo) / step)) + 1):
        s = lo + i * step
        off = [slot + e / s - m for e, m in ok]          # residual_i = off_i - in / s
        mid = (max(off) + min(off)) / 2
        res = [o - mid for o in off]
        w = max(abs(r) for r in res)
        if best is None or w < best[0]:
            best = (w, s, mid * s, res)
    w, s, inn, res = best
    return dict(speed=round(s, 4), inSeconds=round(inn, 4), residualMs=round(w * 1000, 1),
                residualsMs=[round(r * 1000, 1) for r in res], missed=missed)


def cmd_fit(a):
    data = json.loads(Path(a.pins).read_text(encoding='utf-8'))
    out = {}
    for seg in data.get('segments', []):
        r = fit_one(seg, a.speed_min, a.speed_max)
        r['take'] = seg.get('take')
        out[str(seg.get('id'))] = r
        print(f"{seg.get('id')!s:<8} {seg.get('take') or '':<20} "
              + (r['error'] if 'error' in r else
                 f"speed {r['speed']:.4f}  in {r['inSeconds']:.3f} s  worst {r['residualMs']} ms  missed {r['missed']}"))
    if a.out:
        p = Path(a.out)
        part = p.with_name(p.name + '.part')
        part.write_text(json.dumps(out, indent=1) + '\n', encoding='utf-8')
        os.replace(part, p)
        print(f'wrote {p}')
    return 0


def cmd_check(a):
    p = Path(a.table)
    T = json.loads(p.read_text(encoding='utf-8'))
    rows = T.get('rows', []) if isinstance(T, dict) else T
    probs, seen, counts = [], set(), {}
    for r in rows:
        sid = str(r.get('segment', '?'))
        seen.add(sid)
        for k in ('segment', 'take', 'speed', 'verdict'):
            if r.get(k) in (None, ''):
                probs.append(f'segment {sid}: no {k}')
        v = r.get('verdict')
        if v not in VERDICTS:
            probs.append(f'segment {sid}: verdict {v!r} is not one of {sorted(VERDICTS)}')
        counts[v] = counts.get(v, 0) + 1
        sp = r.get('speed')
        if isinstance(sp, (int, float)) and not (a.speed_min - 1e-9 <= sp <= a.speed_max + 1e-9):
            probs.append(f'segment {sid}: speed {sp} outside {a.speed_min}-{a.speed_max}')
        if v != 'not judged' and not isinstance(r.get('residualMs'), (int, float)):
            probs.append(f'segment {sid}: judged without a residual (residualMs)')
        if v != 'not judged' and not r.get('strip'):
            probs.append(f'segment {sid}: judged without a mouth strip')
        if r.get('strip') and not a.no_files and not (p.parent / r['strip']).exists():
            probs.append(f'segment {sid}: strip not on disk: {r["strip"]}')
        if a.require_pass and v not in ('pass', 'marginal'):
            probs.append(f'segment {sid}: verdict {v}')
    if a.cut:
        C = json.loads(Path(a.cut).read_text(encoding='utf-8'))
        segs = C if isinstance(C, list) else (C.get('segments') or C.get('segs') or [])
        if not segs:
            probs.append(f'{a.cut}: no segments found, so no sung segment could be checked')
        for i, s in enumerate(segs):
            src = s['source'] if isinstance(s.get('source'), dict) else {}
            if any('sync' in obj or obj.get('sung') is True for obj in (s, src)):
                sid = str(s.get('id', s.get('n', i)))
                if sid not in seen:
                    probs.append(f"segment {sid}: sung in the cut, no row in the lip table")
    print(f'{len(rows)} row(s): ' + ', '.join(f'{k}: {n}' for k, n in sorted(counts.items(), key=str)))
    for x in probs:
        print('PROBLEM ' + x)
    return 1 if probs else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--speed-min', type=float, default=0.90)
    ap.add_argument('--speed-max', type=float, default=1.15)
    sub = ap.add_subparsers(dest='cmd', required=True)
    f = sub.add_parser('fit', help='fit speed and in-point to measured pins')
    f.add_argument('pins')
    f.add_argument('--out')
    c = sub.add_parser('check', help='check a lip table')
    c.add_argument('table')
    c.add_argument('--cut', help='the cut JSON, to require a row for every sung segment')
    c.add_argument('--no-files', action='store_true', help='do not look for the strips on disk')
    c.add_argument('--require-pass', action='store_true', help='fail any verdict but pass or marginal')
    a = ap.parse_args()
    try:
        return cmd_fit(a) if a.cmd == 'fit' else cmd_check(a)
    except (OSError, json.JSONDecodeError, KeyError) as e:
        print(f'bad input: {e}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
