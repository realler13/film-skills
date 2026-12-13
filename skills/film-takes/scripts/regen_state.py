#!/usr/bin/env python3
"""Where each clip of a regeneration list stands: ready to run, awaiting a still repair, or remade and
not yet re-checked.

  python3 regen_state.py 09-takes/                         # the highest regen-NN.json in the folder
  python3 regen_state.py 09-takes/regen-02.json --inputs 06-production/shot-inputs.json
  python3 regen_state.py 09-takes/regen-02.json --write    # set each clip's state and wait in the file

Paths follow the project layout of film-project (references/layout.md): the lists are
09-takes/regen-NN.json, the take plan 06-production/shot-inputs.json, the stills
08-frames/out/current/<ID>-start.png, all relative to the film's root (--root).

regen-NN.json (templates/regen-N.json.tmpl; film-takes is its only writer, film-flow's make_flow_cards.py
reads it and writes generate-now.json, which film-books renders):
  {"round": 2, "redoAt": "2026-11-25T14:20:00", "clips": {"K012": {"reason": "take-failed", "why": "...",
    "add": "...", "verdict": "TAKES-r01, K012" | "note": "N07", "takes": 2, "length": 4, "wait": false,
    "stills": ["08-frames/out/current/K012-start.png"]}}}

The state follows film 4's rule (its cautions file): a still that the takes review failed is AWAITING
REPAIR until its file on disk is newer than the recorded redo time (redoAt: an ISO time or epoch seconds,
on the file or on the clip). After that it is REMADE, NOT RE-CHECKED until a reviewer has checked it at full
size and the clip's reason is changed to new-still-ok. Only READY clips run.

  reason take-failed, no-take, or new-still-ok with fresh files   READY
  reason new-still, a still missing or older than redoAt   AWAITING REPAIR
  reason new-still, every still newer than redoAt          REMADE, NOT RE-CHECKED

It also fails a clip that cites neither a note id ("note") nor a verdict ("verdict"), an unknown reason,
or a new-still clip with no still to look at. A clip's stills come from its "stills" list, else from the
still of the row with the same id in --inputs. Paths are relative to --root (default: the current folder).

With --write it sets "state" and "wait" (true unless READY) on every clip and rewrites the file through a
.part file and a rename. Exit 0 when the list is well formed, 1 on a problem, 2 on bad input.
Standard library only.
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

READY_REASONS = {'take-failed', 'no-take'}
REASONS = READY_REASONS | {'new-still', 'new-still-ok'}


def when(v):
    if v is None:
        return None
    if isinstance(v, bool):   # true/false is not a time (it would read as 1970 and pass every still)
        raise ValueError(f'redoAt {v!r} is not a time')
    if isinstance(v, (int, float)):
        return float(v)
    try:
        return datetime.datetime.fromisoformat(str(v)).timestamp()
    except ValueError:
        raise ValueError(f'redoAt is neither epoch seconds nor an ISO time: {v} (the template placeholder must be replaced)')


def latest(folder):
    fs = [f for f in Path(folder).glob('regen-*.json') if re.fullmatch(r'regen-\d+\.json', f.name)]
    if not fs:
        sys.exit(f'no regen-NN.json in {folder}')
    return max(fs, key=lambda f: int(re.search(r'(\d+)', f.name).group(1)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('regen', help='a regen-NN.json, or a folder such as 09-takes/ (the highest NN is used)')
    ap.add_argument('--inputs', help='shot-inputs.json, for clips without a "stills" list')
    ap.add_argument('--root', default='.', help='folder the still paths are relative to')
    ap.add_argument('--write', action='store_true', help='write state and wait into the file')
    a = ap.parse_args()

    p = Path(a.regen)
    p = latest(p) if p.is_dir() else p
    try:
        R = json.loads(p.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError) as e:
        print(f'cannot read {p}: {e}', file=sys.stderr)
        return 2
    clips = R.get('clips')
    if not isinstance(clips, dict):
        print(f'{p.name}: no "clips" object', file=sys.stderr)
        return 2
    rows = {}
    if a.inputs:
        d = json.loads(Path(a.inputs).read_text(encoding='utf-8'))
        for r in (d.get('shots', []) if isinstance(d, dict) else d):
            st = r.get('still')
            inp = (r.get('take') or {}).get('inputs') or {}
            ends = [] if (r.get('take') or {}).get('startOnly') else [inp.get('endStill')]
            f = lambda xs: [x.get('file') if isinstance(x, dict) else x for x in xs]
            # the start and end stills of the take plan, kept apart so a regen clip's startOnly can drop the end
            rows[r.get('id')] = ([x for x in dict.fromkeys(f([st, inp.get('still')])) if x],
                                 [x for x in f(ends) if x])
    root = Path(a.root)
    try:
        file_redo = when(R.get('redoAt'))
        for c in clips.values():
            when(c.get('redoAt'))
    except ValueError as e:
        print(f'{p.name}: {e}', file=sys.stderr)
        return 2

    problems, counts = [], {}
    print(f'{p.name}  (round {R.get("round", "?")})')
    for cid, c in clips.items():
        reason = c.get('reason')
        if reason not in REASONS:
            problems.append(f'{cid}: unknown reason {reason!r}')
        if not (c.get('note') or c.get('verdict')):
            problems.append(f'{cid}: cites neither a note id nor a verdict')
        state = 'READY' if reason in READY_REASONS else None
        if reason in ('new-still', 'new-still-ok'):
            starts, endst = rows.get(cid) or ([], [])
            stills = c.get('stills') or list(dict.fromkeys(starts + ([] if c.get('startOnly') else endst)))
            redo = when(c.get('redoAt')) if c.get('redoAt') is not None else file_redo
            if not stills:
                problems.append(f'{cid}: {reason} but no still to look at (give "stills" or --inputs)')
                state = 'AWAITING REPAIR'
            elif redo is None:
                problems.append(f'{cid}: {reason} but no redoAt on the clip or the file')
                state = 'AWAITING REPAIR'
            else:
                fresh = all((root / s).is_file() and os.path.getmtime(root / s) > redo for s in stills)
                if fresh:
                    state = 'READY' if reason == 'new-still-ok' else 'REMADE, NOT RE-CHECKED'
                else:
                    state = 'AWAITING REPAIR'
        state = state or 'AWAITING REPAIR'
        counts[state] = counts.get(state, 0) + 1
        cite = c.get('note') or c.get('verdict') or '-'
        print(f'  {cid:<10} {state:<24} {reason or "?":<13} {cite}')
        if a.write:
            c['state'] = state
            c['wait'] = state != 'READY'
    print('  ' + ', '.join(f'{k}: {v}' for k, v in sorted(counts.items())))
    for x in problems:
        print('PROBLEM ' + x)
    if a.write and not problems:
        part = p.with_name(p.name + '.part')
        part.write_text(json.dumps(R, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        os.replace(part, p)
        print(f'wrote {p}')
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
