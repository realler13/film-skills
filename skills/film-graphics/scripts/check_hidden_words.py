#!/usr/bin/env python3
"""Check that every hidden word has both a bleep and a mouth bar, over its whole span plus padding.

    python3 check_hidden_words.py HIDE.json [--tracks DIR] [--report OUT.json]

    python3 check_hidden_words.py src/vfx/data/hide.json --tracks src/vfx/data/tracks --report 11-cut/motion/reviews/hide-check.json

For real footage that hides a word (a name, a result, a swear word): the word is bleeped on the sound and a black bar
covers the mouth on every frame it is spoken, so it can be neither heard nor lip-read. The method is in
references/bleep-and-bar.md. HIDE.json (hand data; times in seconds of the piece's own sound, frame 0 = sample 0):

    {
      "fps": 30,
      "pad": 0.08,
      "footage": {"owner": "director", "note": "the director's own recording, 2026-11-30"},
      "words": [
        {"id": "HW01", "word": "<the hidden word>", "start": 12.34, "end": 12.71,
         "bleep": [12.26, 12.79],
         "bar": {"left": "hw01-mouth-l", "right": "hw01-mouth-r"}}
      ]
    }

`start` and `end` come from word times measured on the audio (film-takes, word_times.py), never typed from a
transcript. `footage.owner` is "director" (his own footage) or "written-permission" (the permission named in `note`;
"cleared" in older data is read the same); any other value fails, because the bleep-and-bar gag is used only on
footage the director owns or has written permission to use.
`bar.left` and `bar.right` name two track files written by track.py (a small box on each mouth corner, or on each
eye when the corners are hidden); the bar is drawn through their centres, so it tilts with the head.

Fails (exit 1) when, for any word:
  - the bleep does not cover [start - pad, end + pad];
  - a bar track is missing, or does not cover every frame from floor(fps x (start - pad)) to ceil(fps x (end + pad))
    (exclusive), or has a missing box on one of those frames;
  - the two bar tracks are measured on different frame sizes;
  - end is not after start, or two hidden words have the same id.
Reports, per word, the frames covered and the largest tilt of the bar (degrees), so a bar that should tilt and
does not is visible. Standard library only. Nothing is rendered or played.
"""
import argparse
import json
import math
import os
import sys


def load(path):
    with open(path, encoding='utf-8') as fh:
        return json.load(fh)


def centre(box):
    x, y, w, h = box
    return x + w / 2, y + h / 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('hide', help='the hidden-word data file (JSON)')
    ap.add_argument('--tracks', default='src/vfx/data/tracks', help='folder holding the track.py files (default src/vfx/data/tracks)')
    ap.add_argument('--report', help='write the result as JSON here (beside its final name, then renamed into place)')
    a = ap.parse_args()

    try:
        d = load(a.hide)
    except (OSError, ValueError) as e:
        print(f'check_hidden_words: cannot read {a.hide}: {e}', file=sys.stderr)
        return 2
    fps = d.get('fps')
    pad = d.get('pad', 0.0)
    errors, rows = [], []
    if not isinstance(fps, (int, float)) or fps <= 0:
        errors.append('fps is missing or not a positive number')
        fps = 30
    if not isinstance(pad, (int, float)) or pad < 0:
        errors.append('pad must be a number of seconds, 0 or more')
        pad = 0.0
    owner = (d.get('footage') or {}).get('owner')
    # "cleared" is still read in older data; new files write "written-permission" (real-people.md: never "cleared")
    if owner not in ('director', 'written-permission', 'cleared'):
        errors.append(f'footage.owner is {owner!r}: bleep and bar only on the director\'s own footage ("director") '
                      'or footage with written permission ("written-permission", the permission named in footage.note)')
    words = d.get('words') or []
    if not words:
        errors.append('no words listed')
    seen = set()
    for w in words:
        wid = w.get('id', '?')
        if wid in seen:
            errors.append(f'{wid}: id used twice')
        seen.add(wid)
        s, e = w.get('start'), w.get('end')
        if not isinstance(s, (int, float)) or not isinstance(e, (int, float)) or e <= s:
            errors.append(f'{wid}: start and end must be seconds with end after start')
            continue
        lo, hi = s - pad, e + pad
        f0, f1 = math.floor(fps * lo + 1e-9), math.ceil(fps * hi - 1e-9)
        row = {'id': wid, 'start': s, 'end': e, 'frames': [f0, f1], 'bleep': 'missing', 'bar': 'missing'}
        b = w.get('bleep')
        if not (isinstance(b, list) and len(b) == 2 and all(isinstance(v, (int, float)) for v in b)):
            errors.append(f'{wid}: no bleep span [in, out] in seconds')
        elif b[0] > lo + 1e-6 or b[1] < hi - 1e-6:
            errors.append(f'{wid}: bleep {b[0]:.3f}-{b[1]:.3f} s does not cover {lo:.3f}-{hi:.3f} s '
                          f'(the word {s:.3f}-{e:.3f} s plus {pad} s each side)')
            row['bleep'] = 'short'
        else:
            row['bleep'] = 'ok'
        bar = w.get('bar') or {}
        tracks = {}
        for side in ('left', 'right'):
            tid = bar.get(side)
            if not tid:
                errors.append(f'{wid}: bar.{side} names no track')
                continue
            path = os.path.join(a.tracks, f'{tid}.json')
            try:
                t = load(path)
            except (OSError, ValueError) as ex:
                errors.append(f'{wid}: bar.{side} track {path} cannot be read: {ex}')
                continue
            tin, tout, boxes = t.get('filmIn'), t.get('filmOut'), t.get('boxes') or []
            if not isinstance(tin, int) or not isinstance(tout, int) or len(boxes) != tout - tin:
                errors.append(f'{wid}: track {tid} has no filmIn/filmOut or its box count does not match them')
                continue
            if tin > f0 or tout < f1:
                errors.append(f'{wid}: track {tid} covers frames {tin}-{tout - 1}; the word needs {f0}-{f1 - 1}')
                continue
            bad = [f for f in range(f0, f1)
                   if not (isinstance(boxes[f - tin], list) and len(boxes[f - tin]) == 4)]
            if bad:
                errors.append(f'{wid}: track {tid} has no box on frames {bad[:8]}{" ..." if len(bad) > 8 else ""}')
                continue
            tracks[side] = t
        if len(tracks) == 2:
            l, r = tracks['left'], tracks['right']
            if l.get('space') != r.get('space'):
                errors.append(f'{wid}: the two bar tracks were measured on different frame sizes '
                              f'({l.get("space")} and {r.get("space")})')
            else:
                tilt = 0.0
                for f in range(f0, f1):
                    (lx, ly) = centre(l['boxes'][f - l['filmIn']])
                    (rx, ry) = centre(r['boxes'][f - r['filmIn']])
                    if math.hypot(rx - lx, ry - ly) < 1:
                        errors.append(f'{wid}: on frame {f} the two bar points coincide; no angle can be taken')
                        break
                    tilt = max(tilt, abs(math.degrees(math.atan2(ry - ly, rx - lx))))
                else:   # only when every frame gave an angle
                    row['bar'] = 'ok'
                    row['maxTiltDegrees'] = round(tilt, 2)
        rows.append(row)

    for r in rows:
        tilt = f", largest tilt {r['maxTiltDegrees']} deg" if 'maxTiltDegrees' in r else ''
        print(f"{r['id']:<8} frames {r['frames'][0]}-{r['frames'][1] - 1}  bleep {r['bleep']:<7} bar {r['bar']}{tilt}")
    if a.report:
        tmp = a.report + '.new'
        with open(tmp, 'w', encoding='utf-8') as fh:
            json.dump({'_': 'Generated by check_hidden_words.py; do not edit.', 'fps': fps, 'pad': pad,
                       'words': rows, 'errors': errors}, fh, indent=1)
            fh.write('\n')
        os.replace(tmp, a.report)
    if errors:
        for e in errors:
            print('FAIL ' + e)
        return 1
    print(f'ok: {len(rows)} hidden words, each bleeped and barred over its span plus {pad} s')
    return 0


if __name__ == '__main__':
    sys.exit(main())
