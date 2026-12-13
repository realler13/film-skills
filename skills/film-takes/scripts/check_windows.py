#!/usr/bin/env python3
"""Stop a cut build when a segment reaches outside the clean seconds of its take.

  python3 check_windows.py 09-takes/verdicts.json 11-cut/edit-decisions.json
  python3 check_windows.py verdicts.json cut.json --only 'BP-' --allow-unjudged

verdicts.json is film-takes' verdict file (templates/take-verdicts.json.tmpl):
  {"takes": {"S030-t02": {"verdict": "PART", "windows": [[0.25, 6.25]], "seconds": 8.04, ...}}}
Windows are in the take's own seconds, [in, out). Verdicts USE, PART, ALT have windows; FAIL has none.
Film 6's words KEEP, PARTIAL and REJECT are read as USE, PART and FAIL.

The cut is film-conform's data. Segments are read from "segments", "segs" or a top-level list; for each:
  take id   "take", "source.take", or the file stem of "file" / "source.file"
  in        "in_s", "sourceIn", "in" (seconds in the take), also inside "source"
  length    "seconds"; else "t1"-"t0", "end"-"start" (film seconds), "end_ms"-"start_ms";
            or give the take-side out directly as "out_s" / "sourceOut"
  speed     "speed" (or "source.speed"), default 1.0; take seconds used = film seconds x speed
In edit-decisions.json source.in/out are take seconds. The enclosing in/out are film seconds.
Check both a declared source.out and the rounded film duration at speed.
A freeze uses source.at. In selects.json each shot holds its own segments.
Frame fields "inFrame"/"outFrame" (take frames) are read when --take-fps is given.
Segments whose take is not a key of verdicts.json are code, stills, cards or archive and are skipped,
unless they look like takes (--only matches, or the stem ends in -tNN or an older film's -takeN) and --allow-unjudged is not set.

Exit 0 when every take segment sits inside one window; 1 with one line per segment that does not
(the build stops: this is film 6's rule, where the plan refused any band take cut outside its checked
windows); 2 on bad input. Standard library only. It writes nothing.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

ALIAS = {'KEEP': 'USE', 'PARTIAL': 'PART', 'REJECT': 'FAIL', 'USABLE': 'PART'}
EPS = 1e-6


def g(seg, *keys):
    for k in keys:
        if k in seg and seg[k] is not None:
            return seg[k]
        src = seg.get('source')
        if isinstance(src, dict) and k in src and src[k] is not None:
            return src[k]
    return None


def take_of(seg):
    t = g(seg, 'take')
    if isinstance(t, str) and not t.isdigit():
        return Path(t).stem if Path(t).suffix.lower() in {".mp4", ".webm", ".mkv", ".mov", ".m4v"} else t
    f = g(seg, 'file')
    return Path(f).stem if isinstance(f, str) else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('verdicts', help="film-takes' verdicts.json")
    ap.add_argument('cut', help='the cut or edit-decisions JSON')
    ap.add_argument('--take-fps', type=float, help='fps of the takes, to read inFrame/outFrame')
    ap.add_argument('--only', help='regex: segments whose take id matches are takes and must be judged')
    ap.add_argument('--allow-unjudged', action='store_true', help='skip take segments missing from verdicts.json')
    ap.add_argument('--edge', type=float, default=0.0,
                    help='seconds a segment must keep from the take\'s own end (film 6 used 0.04)')
    a = ap.parse_args()

    try:
        V = json.loads(Path(a.verdicts).read_text(encoding='utf-8'))
        C = json.loads(Path(a.cut).read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as e:
        print(f'cannot read input: {e}', file=sys.stderr)
        return 2
    takes = V.get('takes', V) if isinstance(V, dict) else {}
    segs = C if isinstance(C, list) else (C.get('segments') or C.get('segs') or [])
    if not segs and isinstance(C, dict) and isinstance(C.get('shots'), dict):
        segs = [seg for shot in C['shots'].values() for seg in shot.get('segments', [])]
    film_fps = C.get('fps') if isinstance(C, dict) else None
    if film_fps is not None and (not isinstance(film_fps, (int, float)) or
                                 not math.isfinite(film_fps) or film_fps <= 0):
        ap.error('film fps must be positive')
    if a.take_fps is not None and (not math.isfinite(a.take_fps) or a.take_fps <= 0):
        ap.error('--take-fps must be positive')
    if not segs:
        print('no segments in the cut', file=sys.stderr)
        return 2
    only = re.compile(a.only) if a.only else None

    bad, checked = [], 0
    for i, s in enumerate(segs):
        sid = s.get('id', s.get('n', i))
        src = s['source'] if isinstance(s.get('source'), dict) else {}
        kind = src.get('kind', s.get('kind'))
        t = take_of(s)
        if not t:
            if kind in ('take', 'freeze'):   # a freeze holds a take's frame: judged like the take (build_cut_review.py)
                bad.append(f'segment {sid}: missing take id or file')
            continue
        v = takes.get(t)
        looks_take = bool(only.search(t)) if only else bool(re.search(r'-t(?:ake)?\d+$', t))
        if v is None:
            if (looks_take or kind in ('take', 'freeze')) and not a.allow_unjudged:
                bad.append(f'segment {sid}: {t} has no verdict; judge the take before it is cut')
            continue
        verdict = ALIAS.get(str(v.get('verdict', '')).upper(), str(v.get('verdict', '')).upper())
        if verdict not in ('USE', 'PART', 'ALT'):
            bad.append(f'segment {sid}: {t} is {verdict or "unjudged"} ({v.get("why", "no reason given")[:80]})')
            continue
        speed = src.get('speed', g(s, 'speed'))
        speed = float(speed) if speed is not None else 1.0
        freeze = kind == 'freeze' and src.get('at') is not None
        if freeze:
            sin = sout = float(src['at'])
        else:
            sin = g(s, 'in_s', 'sourceIn')
            if sin is None:
                sin = src.get('in') if src else s.get('in')
            sout = g(s, 'out_s', 'sourceOut')
            if sout is None:
                sout = src.get('out')
        if sin is None and a.take_fps and g(s, 'inFrame') is not None:
            sin = g(s, 'inFrame') / a.take_fps
            if g(s, 'outFrame') is not None:
                sout = g(s, 'outFrame') / a.take_fps
        if sin is None:
            bad.append(f'segment {sid}: {t} has no source in-point')
            continue
        sin = float(sin)
        if not freeze and src and 'in' in s and 'out' in s:
            # Match film-conform's rounding. A hand-entered out can miss a bad final frame.
            start, end = float(s['in']), float(s['out'])
            if not (math.isfinite(start) and math.isfinite(end)):
                bad.append(f'segment {sid}: {t} invalid film range')
                continue
            dur = end - start
            if film_fps:
                dur = (math.floor(end * film_fps + 0.5) - math.floor(start * film_fps + 0.5)) / film_fps
            if dur <= 0 or (sout is not None and float(sout) <= sin):
                bad.append(f'segment {sid}: {t} empty or reversed interval')
                continue
            used = sin + dur * speed
            sout = used if sout is None else max(float(sout), used)
        if sout is None:
            dur = s.get('seconds')
            if dur is None:
                dur = src.get('seconds')
            if dur is None:
                for x, y, k in (('t0', 't1', 1), ('start', 'end', 1), ('start_ms', 'end_ms', 1000)):
                    if g(s, x) is not None and g(s, y) is not None:
                        dur = (float(g(s, y)) - float(g(s, x))) / k
                        break
            if dur is None:
                bad.append(f'segment {sid}: {t} has no length')
                continue
            sout = sin + float(dur) * speed
        sout = float(sout)
        checked += 1
        if (not all(map(math.isfinite, (sin, sout, speed))) or
                sin < 0 or speed <= 0 or (not freeze and sout <= sin)):
            bad.append(f'segment {sid}: {t} invalid source range or speed')
            continue
        L = v.get('seconds')
        if L is not None and sout > float(L) - a.edge + EPS:
            bad.append(f'segment {sid}: {t} {sin:.2f}-{sout:.2f} s runs past the take\'s end {L}')
            continue
        wins = v.get('windows') or []
        if not any(sin >= w[0] - EPS and sout <= w[1] + EPS and (not freeze or sin < w[1]) for w in wins):
            bad.append(f'segment {sid}: {t} {sin:.2f}-{sout:.2f} s is outside the checked windows {wins}')

    for b in bad:
        print(b)
    print(f'{checked} take segment(s) checked, {len(bad)} problem(s)', file=sys.stderr)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
