#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy", "opencv-python-headless"]
# ///
"""Check an upscaled film against the film it was made from, frame for frame, at any upscale factor.

    python3 upscale_check.py SOURCE.mp4 RESULT.mov [--every N] [--report FILE.json]

SOURCE is the silent plate or mapped reel uploaded for this job. Compare it to RESULT in
13-final/master/out/ and keep the report in 13-final/master/ beside the job record.

Graphics use the original plate coordinates. Movement in the upscale can break their alignment. Run it on every upscale, whatever service made it,
1080p or 4K. It reads the luma plane of both films in step, exactly as coded (no colour conversion: a conversion to
RGB reads 8-bit H.264 and 10-bit ProRes slightly differently and would invent a difference), and reports:

- frames: the two frame counts (they must be equal), and whether result frame i really is source frame i and not
  a neighbour (each tested frame is matched against source frames i-1, i and i+1)
- shift: how far the result's picture sits from a plain Lanczos enlargement of the source, in result pixels,
  measured by phase correlation. The limits are written in SOURCE pixels, so they hold at any factor: the median
  within 0.227 source px and 95% of tested frames within 0.533 source px (0.34 and 0.8 result px at 1.5x, the
  1080p limits film 1 passed; 0.68 and 1.6 result px at 3x). Flat frames (a black or one-colour frame, source luma
  standard deviation under 2 codes) are left out of the shift test: phase correlation means nothing there. Film 4's
  check, written with fixed 1080p limits, reported its black last frame as a 1,970 px "shift".
- levels: the difference in mean luma, in 8-bit code values of the video range (16 to 235), and the straight line
  that best maps source luma to result luma: result = gain x source + offset. The report's `undoFilter` holds the
  line that puts it back, for a 10-bit and an 8-bit result, plus a form that leaves black at black
  (`tenBitKeepBlack`: film 2's linear undo lifted true black from 16 to 18, see the skill's references/upscale.md).
- black: the result's mean luma on frames where the source is black (mean 17 or below), so a lifted or crushed black
  shows before export
- repeats: where the source repeats frames (24 fps footage in a 30 fps film repeats every fifth frame) the tracked
  graphics hold still, so the result's repeats must still be near-copies

It reads both films one frame at a time (it never holds the film in memory). Needs ffmpeg and ffprobe on PATH, numpy and
opencv-python-headless (or `uv run`).
Reference results: film 1 (1.5x to 1920x1080): 5,847 frames in and out, median shift about 0.15 px, 1,265 repeats
intact, luma 1.44 codes low (gain 1.00333, offset -1.652). Film 3 (1.5x): luma 1.278 codes low (gain 1.00139,
offset -1.402). Film 4 (3x to 3840x2160): 4,771 frames, median shift -0.63, -0.61 result px, 95% within 0.97,
148 repeats intact, luma 0.88 codes low. Never reuse another film's numbers: run this on every result.
Adapted from the film-1 tool and film-graphics' copy; the scale-aware limits, the flat-frame rule and the black
level were added for 4K in November 2026.

Exit status 0 when every check passes, 1 otherwise. --every N tests every Nth frame for shift and levels (default 3);
frame counts and repeats are always checked on every frame. The report is written beside its final name and renamed.
"""
import argparse
import json
import os
import subprocess
import sys

# numpy and OpenCV are imported after the arguments are read, so --help works without them.
cv2 = np = None

MEDIAN_SRC_PX = 0.34 / 1.5   # film 1's passing limits, expressed in source pixels
P95_SRC_PX = 0.8 / 1.5
FLAT_STD = 2.0               # source luma std below this: the frame is flat, no shift test
BLACK_MEAN = 17.0            # source mean at or below this: a black frame


def size_of(path):
    info = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,pix_fmt',
                           '-of', 'csv=p=0', path], capture_output=True, text=True).stdout.strip().split(',')
    if len(info) < 3:
        sys.exit(f'cannot open {path}')
    return int(info[0]), int(info[1]), info[2]


def luma(path):
    """Every frame's luma plane as float32 in 8-bit code values, straight from the coded picture."""
    w, h, pix = size_of(path)
    bits = 12 if '12' in pix else 16 if '16' in pix else 10 if '10' in pix else 8
    proc = subprocess.Popen(['ffmpeg', '-v', 'error', '-reinit_filter', '0', '-i', path, '-vf', 'extractplanes=y',
                             '-pix_fmt', 'gray' if bits == 8 else f'gray{bits}le', '-f', 'rawvideo', '-'], stdout=subprocess.PIPE)
    n = w * h * (1 if bits == 8 else 2)
    while True:
        buf = proc.stdout.read(n)
        if len(buf) < n:
            break
        if bits == 8:
            yield np.frombuffer(buf, np.uint8).reshape(h, w).astype(np.float32)
        else:
            yield np.frombuffer(buf, np.uint16).reshape(h, w).astype(np.float32) / (1 << (bits - 8))
    proc.stdout.close()
    if proc.wait():
        sys.exit(f"could not decode {path}")


def block_motion(a, b):
    """Largest block-mean absolute difference between two frames, on a 320x180 copy (the tracker's measure)."""
    sa = cv2.resize(a, (320, 180), interpolation=cv2.INTER_AREA)
    sb = cv2.resize(b, (320, 180), interpolation=cv2.INTER_AREA)
    return float(np.abs(sb - sa).reshape(9, 20, 16, 20).mean(axis=(1, 3)).max())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('source')
    ap.add_argument('result')
    ap.add_argument('--every', type=int, default=3)
    ap.add_argument('--report', help='write the report here; in the layout 13-final/master/<name>.check.json')
    args = ap.parse_args()
    if args.every < 1:
        ap.error("--every must be positive")
    global cv2, np
    import cv2
    import numpy as np

    sw, _, _ = size_of(args.source)
    rw, _, _ = size_of(args.result)
    factor = rw / sw
    lim_med, lim_p95 = MEDIAN_SRC_PX * factor, P95_SRC_PX * factor

    src_iter, res_iter = luma(args.source), luma(args.result)
    window = None
    prev_src = prev_res = prev_src_small = None
    n_src = n_res = 0
    shifts, level, psnrs, neighbours, blacks = [], [], [], [], []
    flat = 0
    fit = np.zeros(5)  # n, sum x, sum y, sum xx, sum xy over blurred luma samples: result = gain * source + offset
    rep_src, rep_res, moving_res = [], [], []
    pending = None  # (index, result small, source small of i-1, source small of i) waiting for source i+1
    while True:
        s = next(src_iter, None)
        r = next(res_iter, None)
        if s is not None:
            n_src += 1
        if r is not None:
            n_res += 1
        if s is None or r is None:
            n_src += sum(1 for _ in src_iter)
            n_res += sum(1 for _ in res_iter)
            break
        i = n_src - 1
        h, w = r.shape
        sg = cv2.resize(s, (w, h), interpolation=cv2.INTER_LANCZOS4)
        s_small = cv2.resize(sg, (480, 270), interpolation=cv2.INTER_AREA)
        r_small = cv2.resize(r, (480, 270), interpolation=cv2.INTER_AREA)
        if pending is not None:
            j, rj, before, same = pending
            # Compare shapes, not levels: with the means removed, a result that is a touch darker than its source
            # cannot look like the next, darker frame of a fade.
            errs = [float(np.mean(((rj - rj.mean()) - (x - x.mean())) ** 2)) for x in (before, same, s_small)]
            neighbours.append((j, int(np.argmin(errs)) - 1, errs))
            pending = None
        if prev_src is not None:
            ms, mr = block_motion(prev_src, sg), block_motion(prev_res, r)
            if ms < 1.0:
                rep_src.append(ms)
                rep_res.append((i, mr))
            else:
                moving_res.append(mr)
                if i % (args.every * 5) == 0:
                    pending = (i, r_small, prev_src_small, s_small)
        if float(s.mean()) <= BLACK_MEAN:
            blacks.append((i, float(r.mean())))
        if i % args.every == 0:
            if float(s_small.std()) < FLAT_STD:
                flat += 1
            else:
                if window is None:
                    window = cv2.createHanningWindow((w, h), cv2.CV_32F)
                (dx, dy), _ = cv2.phaseCorrelate(sg, r, window)
                shifts.append((i, dx, dy))
            level.append(float(r.mean()) - float(sg.mean()))
            xs = cv2.GaussianBlur(s_small, (0, 0), 3).ravel()[::7]
            ys = cv2.GaussianBlur(r_small, (0, 0), 3).ravel()[::7]
            fit += (len(xs), xs.sum(), ys.sum(), (xs * xs).sum(), (xs * ys).sum())
            mse = float(np.mean((r - sg) ** 2))
            psnrs.append(10 * np.log10(255 * 255 / max(mse, 1e-6)))
        prev_src, prev_res, prev_src_small = sg, r, s_small

    sh = np.array([(dx, dy) for _, dx, dy in shifts]) if shifts else np.zeros((1, 2))
    mag = np.hypot(sh[:, 0], sh[:, 1])
    worst = shifts[int(np.argmax(mag))] if shifts else None
    # A neighbour only counts as the better match when it is clearly better: beside a repeated frame the two are
    # the same picture and the smaller error is noise.
    wrong = [(j, k) for j, k, errs in neighbours if k != 0 and errs[k + 1] < 0.8 * errs[1]]
    rep_vals = np.array([m for _, m in rep_res]) if rep_res else np.zeros(1)
    move_med = float(np.median(moving_res)) if moving_res else 0.0
    broken = [(i, round(m, 2)) for i, m in rep_res if m > max(2.5, 0.35 * move_med)]
    n, sx, sy, sxx, sxy = fit
    gain = (n * sxy - sx * sy) / max(1e-9, n * sxx - sx * sx)
    offset = (sy - gain * sx) / max(1.0, n)
    report = {
        'source': args.source, 'result': args.result, 'factor': round(factor, 4),
        'limits': {'shiftMedianResultPx': round(lim_med, 3), 'shiftP95ResultPx': round(lim_p95, 3),
                   'meanLumaCodes': 2.5, 'note': 'shift limits are 0.227 and 0.533 source px, scaled by the factor'},
        'frames': {'source': n_src, 'result': n_res, 'equal': n_src == n_res,
                   'neighbourTests': len(neighbours), 'matchedOwnFrame': len(neighbours) - len(wrong), 'mismatches': wrong[:20]},
        'shiftPx': {'medianX': round(float(np.median(sh[:, 0])), 3), 'medianY': round(float(np.median(sh[:, 1])), 3),
                    'p95': round(float(np.percentile(mag, 95)), 3), 'max': round(float(mag.max()), 3),
                    'worstFrame': worst[0] if worst else None, 'tested': len(shifts), 'flatFramesSkipped': flat},
        'lumaCodes': {'meanDelta': round(float(np.mean(level)), 3) if level else 0,
                      'maxAbsDelta': round(float(np.max(np.abs(level))), 3) if level else 0,
                      'fit': {'gain': round(float(gain), 5), 'offset': round(float(offset), 3)}},
        'black': {'sourceBlackFrames': len(blacks),
                  'resultMeanOnThem': round(float(np.mean([b for _, b in blacks])), 3) if blacks else None},
        'psnrDbAgainstLanczos': {'median': round(float(np.median(psnrs)), 2) if psnrs else 0, 'min': round(float(np.min(psnrs)), 2) if psnrs else 0},
        'repeats': {'inSource': len(rep_src), 'sourceMedianMotion': round(float(np.median(rep_src)), 3) if rep_src else 0,
                    'resultMedianMotion': round(float(np.median(rep_vals)), 3), 'resultMaxMotion': round(float(rep_vals.max()), 3),
                    'movingFramesMedianMotion': round(move_med, 3), 'noLongerRepeats': len(broken), 'examples': broken[:12]},
    }
    fails = []
    if not n_src or not n_res:
        fails.append('no frames decoded')
    if not report['frames']['equal']:
        fails.append('frame counts differ')
    if wrong:
        fails.append(f'{len(wrong)} tested frames match a neighbour better than their own')
    if report['shiftPx']['p95'] > lim_p95:
        fails.append(f"shift p95 {report['shiftPx']['p95']} > {lim_p95:.3f} result px")
    if max(abs(report['shiftPx']['medianX']), abs(report['shiftPx']['medianY'])) > lim_med:
        fails.append(f"median shift over {lim_med:.3f} result px")
    if abs(report['lumaCodes']['meanDelta']) > 2.5:
        fails.append('mean luma moved more than 2.5 codes')
    if len(broken) > max(1, len(rep_src) // 50):
        fails.append(f'{len(broken)} repeated frames no longer repeat')
    report['fails'] = fails
    report['pass'] = not fails
    # The line that puts the result's luma back: y' = (y - offset) / gain, with the offset in the result's own code
    # values (x4 for 10-bit). Only worth applying when the shift is real; record the one used in FINAL.md.
    g, o = report['lumaCodes']['fit']['gain'], report['lumaCodes']['fit']['offset']
    report['undoFilter'] = {
        'tenBit': f"lutyuv=y='(val{-o * 4:+.3f})/{g:.5f}+0.5'",
        'eightBit': f"lutyuv=y='(val{-o:+.3f})/{g:.5f}+0.5'",
        # Film 2's form: black (10-bit 64) untouched, the full correction from 72 up, a ramp between.
        'tenBitKeepBlack': f"lutyuv=y='val+clip((val-64)/8,0,1)*((val{-o * 4:+.3f})/{g:.5f}+0.5-val)'",
    }
    print(json.dumps(report, indent=1))
    if args.report:
        tmp = args.report + '.part'
        with open(tmp, 'w') as fh:
            json.dump(report, fh, indent=1)
        os.replace(tmp, args.report)
    sys.exit(0 if report['pass'] else 1)


if __name__ == '__main__':
    main()
