#!/usr/bin/env python3
"""Check a rendered alpha layer before it is composited: frame count, alpha on every frame, the layer present.

    python3 check_layer_frames.py LAYER --range A-B [--present A-B ...] [--region x,y,w,h] [--min-alpha N] [--report OUT.json]

    python3 check_layer_frames.py 10-code/out/holo-v01 --range 2400-2520 --present 2410-2500 --region 500,120,300,420
    python3 check_layer_frames.py 10-code/out/holo-v01.mov --range 2400-2520 --present 2410-2500

(film-project's numbered layout: code-made renders in 10-code/out/<piece>-vNN/, overlay frames in the export's WORK.)

LAYER is either a folder of PNGs named fNNNNN.png by film frame (the way film-code and the overlay renders write
them), or one video file with an alpha channel (ProRes 4444, PNG in MOV) whose first frame is film frame A. A WebM
with VP9 alpha decodes without alpha in ffmpeg's own decoder and fails the alpha test: convert it to PNGs first. --range A-B is the film frames the layer must cover, B exclusive.

Fails (exit 1) when:
  - a PNG of the range is missing, or a video does not hold exactly B - A frames;
  - the pixel format has no alpha channel (a layer rendered without alpha would cover the picture);
  - on a frame inside a --present range, the largest alpha inside --region (default: the whole frame) is under
    --min-alpha (default 16): the layer is missing on that frame. Renders can drop a whole layer on a frame
    (film 1: 2 of about 1,650 frames, both near the start of a partial render), so run this after every partial
    or range render, and re-render the frames it names.
Frames outside every --present range are reported, never failed: a layer may be empty there by design.

Needs ffmpeg and ffprobe on PATH; otherwise standard library. Reads frames one at a time through ffmpeg.
"""
import argparse
import json
import os
import re
import subprocess
import sys


def span(text):
    m = re.fullmatch(r'(\d+)-(\d+)', text)
    if not m or int(m.group(2)) <= int(m.group(1)):
        raise argparse.ArgumentTypeError(f'{text}: expected A-B with B > A (B exclusive)')
    return int(m.group(1)), int(m.group(2))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('layer', help='a folder of fNNNNN.png, or one video file with alpha')
    ap.add_argument('--range', type=span, required=True, help='film frames the layer covers, A-B, B exclusive')
    ap.add_argument('--present', type=span, action='append', default=[],
                    help='film frames on which the layer must be drawn, A-B (repeatable)')
    ap.add_argument('--region', help='x,y,w,h in the layer\'s pixels where the layer is drawn (default: whole frame)')
    ap.add_argument('--min-alpha', type=int, default=16, help='smallest largest-alpha that counts as drawn (0-255)')
    ap.add_argument('--report', help='write the result as JSON here (beside its final name, then renamed into place)')
    a = ap.parse_args()
    a0, a1 = a.range
    errors = []

    if os.path.isdir(a.layer):
        missing = [f for f in range(a0, a1) if not os.path.isfile(os.path.join(a.layer, f'f{f:05d}.png'))]
        if missing:
            errors.append(f'{len(missing)} PNGs missing in the range, first {missing[:8]}')
        src = ['-start_number', str(a0), '-i', os.path.join(a.layer, 'f%05d.png'), '-frames:v', str(a1 - a0)]
        probe_in = ['-start_number', str(a0), os.path.join(a.layer, 'f%05d.png')]
    elif os.path.isfile(a.layer):
        src = ['-i', a.layer]
        probe_in = [a.layer]
    else:
        print(f'check_layer_frames: no such file or folder {a.layer}', file=sys.stderr)
        return 2

    pix = ''
    try:   # with frames missing, report them (and write --report) instead of probing a file that is not there
        if not errors:
            pix = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=pix_fmt',
                                  '-of', 'csv=p=0'] + probe_in, capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError) as e:
        print(f'check_layer_frames: ffprobe failed: {e}', file=sys.stderr)
        return 2
    if not errors and not pix:
        errors.append('no video stream: not a picture layer')
    # Remotion writes fully opaque PNG frames as RGB and the rest as RGBA (export.md step 6): a folder may open on an
    # RGB frame, so only a video file must carry alpha; every frame is converted to RGBA before the alpha is read
    if pix and not pix.startswith(('yuva', 'rgba', 'bgra', 'argb', 'abgr', 'ya', 'gbrap')) and not (
            os.path.isdir(a.layer) and pix.startswith(('rgb', 'pal'))):
        errors.append(f'pixel format {pix} has no alpha channel')

    vf = 'format=rgba,alphaextract'
    if a.region:
        x, y, w, h = (int(v) for v in a.region.split(','))
        vf += f',crop={w}:{h}:{x}:{y}'
    vf += ',signalstats,metadata=print:key=lavfi.signalstats.YMAX:file=-'
    alpha = []
    if pix and not errors:
        p = subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-reinit_filter', '0'] + src + ['-vf', vf, '-f', 'null', '-'],
                           capture_output=True, text=True)
        if p.returncode != 0:
            errors.append('ffmpeg could not read the layer: ' + p.stderr.strip().splitlines()[-1] if p.stderr.strip()
                          else 'ffmpeg could not read the layer')
        alpha = [int(float(v)) for v in re.findall(r'YMAX=([\d.]+)', p.stdout)]
        if not os.path.isdir(a.layer) and len(alpha) != a1 - a0:
            errors.append(f'the video holds {len(alpha)} frames; the range {a0}-{a1} needs {a1 - a0}')

    absent, empty_ok = [], 0
    for i, m in enumerate(alpha):
        f = a0 + i
        if f >= a1:
            break
        needed = any(p0 <= f < p1 for p0, p1 in a.present)
        if m < a.min_alpha:
            if needed:
                absent.append(f)
            else:
                empty_ok += 1
    if absent:
        errors.append(f'layer missing (largest alpha under {a.min_alpha}) on {len(absent)} frames where it must be '
                      f'drawn: {absent[:12]}{" ..." if len(absent) > 12 else ""}; re-render those frames')

    print(f'{a.layer}: {pix or "unknown"}, {len(alpha)} frames read for {a0}-{a1 - 1}; '
          f'{empty_ok} empty frames outside the --present ranges')
    if a.report:
        tmp = a.report + '.part'
        with open(tmp, 'w', encoding='utf-8') as fh:
            json.dump({'_': 'Generated by check_layer_frames.py; do not edit.', 'layer': a.layer, 'range': [a0, a1],
                       'present': a.present, 'region': a.region, 'pixFmt': pix, 'framesRead': len(alpha),
                       'absent': absent, 'errors': errors}, fh, indent=1)
            fh.write('\n')
        os.replace(tmp, a.report)
    for e in errors:
        print('FAIL ' + e)
    if not errors:
        print('ok')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main())
