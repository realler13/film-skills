#!/usr/bin/env python3
"""Find the cuts and holds a generated take hides, and the spans the edit may draw from.

Video models cut to their references, jump back to the first pose or park on the last
frame without being asked. This scan gives candidates; a person or a reviewer looks at
each one and writes the verdict (USE, PART, ALT or FAIL) and the usable window.

  usable_window.py TAKE.mp4 [TAKE.mp4 ...] [--json OUT.json]

Method (standard library + ffmpeg and ffprobe): every frame at 96x54 grey; the step of a frame is its
mean absolute difference from the frame before, in levels (0-255).
  cut   a frame whose step passes max(12 levels, 5 x the take's median step) and is the
        largest within three frames either side.
  hold  --hold-frames or more frames in a row whose step is under --hold-level
        (defaults 12 frames and 0.6 levels).
  pop   the first step against the median (the first frame is the input still, sharper
        than what follows): the default rule is never to show a take's first two frames.
Spans are the stretches between cuts, starting no earlier than frame --skip-head (2).

Where the numbers come from: the cut rule is the Claudia toolkit's, recorded at 96x54. The
hold rule (12 frames under 0.6 levels) was recorded there at 160x90 grey and is applied
here at 96x54, so treat holds as candidates. A one-frame glitch can sit under 5 x the
median (one was recorded at 2.7 x): for a second, more sensitive pass try
--cut-floor 6 --cut-ratio 4 and look at everything it lists.

Limits: it catches the model's own edits, not a slow morph (a face drifting, a prop
changing shape); a whole-frame step stays low on flat colour even while a person moves;
a person who freezes while rain or the camera keeps moving is invisible to it. Look.

Frame numbers count from 0; spans are [in, out) with out exclusive.
Method adapted from the Claudia toolkit (claudia.gallery), "The usable window of a take"
and "Hidden cuts and held frames in a take".
"""
import argparse, json, os, statistics, subprocess, sys

W, H = 96, 54


def steps(path):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-vf', f'scale={W}:{H}:flags=bilinear,format=gray',
                          '-f', 'rawvideo', '-pix_fmt', 'gray', '-'], stdout=subprocess.PIPE)
    out, prev = [], None
    while True:
        b = p.stdout.read(W * H)
        if len(b) < W * H: break
        if prev is not None:
            out.append(sum(abs(x - y) for x, y in zip(b, prev)) / (W * H))
        prev = b
    p.wait()
    return out            # out[i] is the step INTO frame i + 1


def fps_of(path):
    r = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                 'stream=avg_frame_rate', '-of', 'csv=p=0', path], text=True).strip().split(',')[0]
    a, b = (r.split('/') + ['1'])[:2]
    return float(a) / float(b) if float(b) else 0.0


def scan(path, o):
    d = steps(path)
    n = len(d) + 1
    if n < 4: return {'take': path, 'frames': n, 'error': 'too short to scan'}
    med = statistics.median(d)
    thr = max(o.cut_floor, o.cut_ratio * med)
    cuts = []
    for i, v in enumerate(d):
        if v > thr and v >= max(d[max(0, i - 3):i + 4]):
            cuts.append({'frame': i + 1, 'step': round(v, 2), 'timesMedian': round(v / med, 1) if med else None})
    holds, i = [], 0
    while i < len(d):
        if d[i] < o.hold_level:
            j = i
            while j < len(d) and d[j] < o.hold_level: j += 1
            if j - i >= o.hold_frames: holds.append({'in': i + 1, 'out': j + 1, 'frames': j - i})
            i = j
        else: i += 1
    edges = [0] + [c['frame'] for c in cuts] + [n]
    spans = [[max(a, o.skip_head) if k == 0 else a, b] for k, (a, b) in enumerate(zip(edges, edges[1:]))]
    spans = [s for s in spans if s[1] - s[0] > 0]
    return {'take': path, 'frames': n, 'fps': round(fps_of(path), 3), 'medianStep': round(med, 2), 'maxStep': round(max(d), 2),
            'cutThreshold': round(thr, 2), 'firstStep': round(d[0], 2), 'pop': bool(med and d[0] > 2 * med),
            'cuts': cuts, 'holds': holds, 'spans': spans}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('takes', nargs='+')
    ap.add_argument('--json', help='also write the results to this file')
    ap.add_argument('--cut-floor', type=float, default=12.0, help='smallest step that can be a cut, in levels (default 12)')
    ap.add_argument('--cut-ratio', type=float, default=5.0, help='a cut is this many times the median step (default 5)')
    ap.add_argument('--hold-level', type=float, default=0.6, help='a held frame steps less than this (default 0.6 levels)')
    ap.add_argument('--hold-frames', type=int, default=12, help='shortest run that counts as a hold (default 12)')
    ap.add_argument('--skip-head', type=int, default=2, help='frames at the head never offered (default 2)')
    o = ap.parse_args()
    res = []
    for t in o.takes:
        if not os.path.exists(t): sys.exit(f'not found: {t}')
        r = scan(t, o); res.append(r)
        if 'error' in r: print(f"{os.path.basename(t)}: {r['error']}"); continue
        print(f"{os.path.basename(t)}: {r['frames']} frames, median step {r['medianStep']}, max {r['maxStep']}, "
              f"cut threshold {r['cutThreshold']}")
        print('  cuts : ' + (', '.join(f"at {c['frame']} (step {c['step']}, {c['timesMedian']}x)" for c in r['cuts']) or 'none found'))
        print('  holds: ' + (', '.join(f"{h['in']}-{h['out']} ({h['frames']} f)" for h in r['holds']) or 'none found'))
        if r['pop']: print(f"  pop  : first step {r['firstStep']} is over twice the median; keep off the first frames")
        print('  spans: ' + ', '.join(f'[{a}, {b})' for a, b in r['spans']) + '   (candidates; look before using)')
    if o.json:
        with open(o.json + '.part', 'w', encoding='utf-8') as f: json.dump(res, f, indent=1)
        os.replace(o.json + '.part', o.json)


if __name__ == '__main__':
    main()
