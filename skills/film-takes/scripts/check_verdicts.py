#!/usr/bin/env python3
"""Compute the verdict of a take review in code, instead of taking the reviewer's word.

  check_verdicts.py REVIEW.json [REVIEW.json ...] [--shots ID ...] [--out FINAL.json]

REVIEW.json is a reviewer's result in the shape of templates/verdict.schema.json. The tool
checks what can be checked without looking, and exits 1 when anything fails:
  - an empty or missing review is a failure, never a pass (a run that hit a usage limit
    once reported success with nothing in it);
  - every shot named with --shots is covered by some review;
  - every take has a verdict of USE, PART, ALT or FAIL; USE, PART and ALT carry a window;
  - every issue names frames (a digit in "frames"): frame numbers, not adjectives;
  - a chosen take is USE or PART, its segment lies inside one of its windows, starts at
    frame --skip-head (2) or later (earlier starts warn), and "frames" equals the shot's film length;
  - speed = source seconds / film seconds (give filmFps and takeFps when rates differ): sung shots
    --sung-min..--sung-max (0.9 to 1.15, and anything but 1.0 is a warning), other shots
    --min..--max (0.9 to 1.3);
  - a shot with no chosen take has a reroll that quotes the change to make.
It prints one line per shot (use / reroll / INVALID) and, with --out, writes the list
{use, reroll, invalid, warnings} for the cross-checker to start from. It cannot see the
picture: it proves the review is complete and consistent, not that it is right.

Standard library only. Frame numbers count from 0; out points are exclusive.
"""
import argparse, json, os, re, sys


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('reviews', nargs='+'); ap.add_argument('--shots', nargs='*', help='shot ids that must be covered')
    ap.add_argument('--out', help='write the computed list here')
    ap.add_argument('--skip-head', type=int, default=2)
    ap.add_argument('--sung-min', type=float, default=0.9); ap.add_argument('--sung-max', type=float, default=1.15)
    ap.add_argument('--min', type=float, default=0.9); ap.add_argument('--max', type=float, default=1.3)
    o = ap.parse_args()
    shots, errors, warnings = {}, [], []
    for p in o.reviews:
        try: d = json.load(open(p, encoding='utf-8'))
        except Exception as e: errors.append(f'{p}: unreadable ({e})'); continue
        rows = d.get('shots') if isinstance(d, dict) else d
        if not rows: errors.append(f'{p}: an empty review is a failure, not a pass'); continue
        for s in rows:
            if str(s.get('id')) in shots: warnings.append(f"shot {s.get('id')}: reviewed twice; the later file wins ({p})")
            shots[str(s.get('id'))] = s
    for sid in o.shots or []:
        if sid not in shots: errors.append(f'shot {sid}: no review covers it')
    use, reroll, invalid = [], [], []
    for sid, s in shots.items():
        bad = []
        takes = {t.get('take'): t for t in s.get('takes') or []}
        if not takes: bad.append('no takes listed')
        for name, t in takes.items():
            v = t.get('verdict')
            if v not in ('USE', 'PART', 'ALT', 'FAIL'): bad.append(f'{name}: verdict {v!r} is not USE, PART, ALT or FAIL')
            if v in ('USE', 'PART', 'ALT') and not t.get('window'): bad.append(f'{name}: {v} without a usable window')
            if v in ('PART', 'FAIL') and not t.get('issues'): bad.append(f'{name}: {v} without an issue')
            for i in t.get('issues') or []:
                if not re.search(r'\d', str(i.get('frames', ''))): bad.append(f"{name}: issue without frame numbers: {str(i.get('what'))[:60]!r}")
        ch, g = s.get('chosen'), s.get('segment') or {}
        if ch:
            t = takes.get(ch)
            if not t: bad.append(f'chosen take {ch!r} is not among the reviewed takes')
            elif t.get('verdict') not in ('USE', 'PART'): bad.append(f"chosen take is {t.get('verdict')}; only USE or PART may be chosen")
            try:
                a, b, n = int(g['inFrame']), int(g['outFrame']), int(g['frames'])
            except (KeyError, TypeError, ValueError):
                bad.append('chosen take without a segment {inFrame, outFrame, frames}'); a = None
            if a is not None:
                film = s.get('film')
                if film and n != film[1] - film[0]: bad.append(f'segment fills {n} frames; the shot is {film[1] - film[0]}')
                if b <= a or n <= 0: bad.append('segment is empty')
                else:
                    if (t or {}).get('takeFps') and not s.get('filmFps'):
                        bad.append('takeFps is given but the segment has no filmFps')
                    film_fps = float(s.get('filmFps', 1))
                    take_fps = float((t or {}).get('takeFps', film_fps))
                    if film_fps <= 0 or take_fps <= 0:
                        bad.append('frame rates must be positive')
                        film_fps = take_fps = 1
                    sp = (b - a) * film_fps / (n * take_fps)
                    sung = bool(s.get('sung'))
                    lo, hi = (o.sung_min, o.sung_max) if sung else (o.min, o.max)
                    if not lo - 1e-6 <= sp <= hi + 1e-6: bad.append(f"speed {sp:.3f}x is outside {lo} to {hi} for a {'sung' if sung else 'silent'} shot")
                    elif sung and abs(sp - 1) > 0.005: warnings.append(f'shot {sid}: sung take at {sp:.3f}x; 1.0x is the rule while singing, look at it')
                    elif sp < 1 - 0.005: warnings.append(f'shot {sid}: {sp:.3f}x is slower than the take; frames will repeat or be interpolated')
                    if g.get('speed') is not None and abs(float(g['speed']) - sp) > 0.01: bad.append(f"segment says speed {g['speed']}, its frames say {sp:.3f}")
                if a < o.skip_head: warnings.append(f'shot {sid}: the segment starts on frame {a}; the first {o.skip_head} frames of a take usually pop')
                if t and t.get('window') and not any(w[0] <= a and b <= w[1] for w in t['window']):
                    bad.append(f"segment [{a}, {b}) is outside the take's usable window {t['window']}")
        else:
            r = s.get('reroll')
            if not r or not r.get('why'): bad.append('no take chosen and no reroll with a reason')
            elif not (r.get('promptChange') or r.get('stillChange')): bad.append('reroll without the exact change to the prompt or the still')
        if bad:
            invalid.append({'id': sid, 'problems': bad}); print(f'INVALID {sid}: ' + '; '.join(bad))
        elif ch:
            use.append({'id': sid, 'take': ch, **{k: g[k] for k in ('inFrame', 'outFrame', 'frames', 'speed', 'crop') if k in g}}); print(f"use     {sid}: {ch} [{g['inFrame']}, {g['outFrame']}) -> {g['frames']} frames")
        else:
            reroll.append({'id': sid, **s['reroll']}); print(f"reroll  {sid}: {s['reroll']['why'][:90]}")
    for w in warnings: print('warning: ' + w)
    for e in errors: print('ERROR: ' + e)
    if o.out:
        with open(o.out + '.part', 'w', encoding='utf-8') as f:
            json.dump({'use': use, 'reroll': reroll, 'invalid': invalid, 'warnings': warnings, 'errors': errors}, f, indent=1, ensure_ascii=False)
        os.replace(o.out + '.part', o.out)
    print(f'{len(use)} use, {len(reroll)} reroll, {len(invalid)} invalid, {len(errors)} errors')
    sys.exit(1 if invalid or errors else 0)


if __name__ == '__main__':
    main()
