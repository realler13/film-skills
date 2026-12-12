#!/usr/bin/env python3
"""Measure the level of a stem (or any audio or video file's sound): is it silent, where
are the voiced phrases, and what does the level do between two times.

  stem_level.py vocals.wav                      # the check: peak, RMS, working level
  stem_level.py vocals.wav --profile 35.5 38.6  # level from A to B seconds, 50 ms a column
  stem_level.py vocals.wav --frames 856 900 --fps 24   # level per half film frame
  stem_level.py vocals.wav --phrases phrases.json      # voiced phrases, from the level

Why the check exists: a separation job can write all-zero stems, exit 0 and give files of
the right length (seen with Demucs and a newer torch on an ARM machine). The check exits 1
when the file is silent (peak under --silent-db, default -60 dBFS), so a script can stop.

Levels are RMS in dBFS per 10 ms frame of the sound mixed to mono at 16 kHz. The working
level is the 95th percentile of the frames above -60 dB (as the Claudia kit defines it);
a pause is 18 dB under it (--quiet-db). Phrases are voiced runs joined across gaps shorter
than --min-pause (0.25 s); runs under 0.06 s are dropped.

Reading a profile: a closure (b, m, p) shows as a short dip, a burst follows it; a real
pause sits at or under the quiet line for 0.25 s or more.

Standard library + ffmpeg. Level conventions adapted from the Claudia kit, MIT, claudia.gallery.
"""
import argparse, array, json, math, os, subprocess, sys

SR, HOP = 16000, 160


def levels(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True).stdout
    if not raw: sys.exit(f'no sound could be read from {path}')
    x = array.array('h'); x.frombytes(raw[:len(raw) // 2 * 2])
    if sys.byteorder == 'big': x.byteswap()
    n = len(x) // HOP; db = []; peak = 0; tot = 0
    for i in range(n):
        seg = x[i * HOP:(i + 1) * HOP]
        s = sum(v * v for v in seg); tot += s
        m = max(max(seg), -min(seg)); peak = max(peak, m)
        db.append(20 * math.log10(math.sqrt(s / HOP) / 32768 + 1e-7))
    peak_db = 20 * math.log10(peak / 32768) if peak else -999.0
    rms_db = 20 * math.log10(math.sqrt(tot / max(1, n * HOP)) / 32768 + 1e-7)
    return db, peak_db, rms_db


def working(db):
    v = sorted(d for d in db if d > -60)
    return v[min(len(v) - 1, int(0.95 * len(v)))] if v else None


def median5(db):
    n = len(db)
    return [sorted(db[max(0, i - 2):min(n, i + 3)])[len(db[max(0, i - 2):min(n, i + 3)]) // 2] for i in range(n)]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio')
    ap.add_argument('--profile', nargs=2, type=float, metavar=('A', 'B'), help='print the level from A to B seconds')
    ap.add_argument('--frames', nargs=2, type=int, metavar=('F0', 'F1'), help='print the level per half film frame, F0 to F1 (needs --fps)')
    ap.add_argument('--fps', type=float, help='the film frame rate, for --frames and for frame fields in --phrases')
    ap.add_argument('--offset', type=float, default=0.0, help='seconds of the film clock at the start of this audio (default 0)')
    ap.add_argument('--phrases', metavar='OUT.json', help='write the voiced phrases to this file')
    ap.add_argument('--quiet-db', type=float, default=-18.0, help='a pause is this far under the working level (default -18)')
    ap.add_argument('--min-pause', type=float, default=0.25, help='shorter gaps are joined into one phrase (default 0.25 s)')
    ap.add_argument('--silent-db', type=float, default=-60.0, help='a peak under this is a silent file (default -60 dBFS)')
    o = ap.parse_args()
    if not os.path.exists(o.audio): sys.exit(f'not found: {o.audio}')
    db, peak, rms = levels(o.audio)
    ref = working(db)
    dur = len(db) / 100
    if ref is None or peak < o.silent_db:
        print(f'{o.audio}: SILENT. {dur:.2f} s, peak {peak:.1f} dBFS, RMS {rms:.1f} dBFS. Do not use this file.')
        sys.exit(1)
    quiet = ref + o.quiet_db
    sm = median5(db)
    voiced = sum(1 for v in sm if v > quiet) / len(sm)
    print(f'{o.audio}: {dur:.2f} s, peak {peak:.1f} dBFS, RMS {rms:.1f} dBFS, working level {ref:.1f} dB, '
          f'quiet line {quiet:.1f} dB, voiced {100 * voiced:.0f}% of the time')
    if voiced < 0.02: print('  warning: almost nothing is above the quiet line; listen before trusting it')

    if o.profile:
        a, b = o.profile
        print(f'level {a:.2f}-{b:.2f} s; each column = the loudest 10 ms in 50 ms; one row = 1 s')
        for i in range(int(a * 100), int(b * 100), 100):
            row = [max(-99, round(max(db[j:j + 5]))) for j in range(i, min(i + 100, int(b * 100), len(db) - 4), 5)]
            print('%8.2f: ' % (i / 100) + ' '.join('%3d' % v for v in row))
    if o.frames:
        if not o.fps: sys.exit('--frames needs --fps')
        print(f'RMS per half film frame at {o.fps:g} fps (first half, second half), quiet line {quiet:.1f} dB; * = under it')
        for f in range(o.frames[0], o.frames[1]):
            vals = []
            for h in (0, 1):
                t0 = (f + h / 2) / o.fps - o.offset; t1 = (f + (h + 1) / 2) / o.fps - o.offset
                i0, i1 = int(round(t0 * 100)), max(int(round(t0 * 100)) + 1, int(round(t1 * 100)))
                seg = [10 ** (d / 10) for d in db[max(0, i0):max(0, i1)]]
                vals.append(10 * math.log10(sum(seg) / len(seg)) if seg else -99.0)
            print(f"{f:6d}  {vals[0]:6.1f} {vals[1]:6.1f}  {'*' if min(vals) < quiet else ''}")
    if o.phrases:
        gap = int(round(o.min_pause * 100)); runs = []; i = 0; n = len(sm)
        while i < n:
            if sm[i] <= quiet: i += 1; continue
            j = i
            while j < n and (sm[j] > quiet or any(v > quiet for v in sm[j:j + gap])): j += 1
            if j - i >= 6:
                t0, t1 = i / 100 + o.offset, j / 100 + o.offset
                r = {'t0': round(t0, 2), 't1': round(t1, 2), 'peak_db': round(max(db[i:j]), 1)}
                if o.fps: r['frames'] = [round(t0 * o.fps, 1), round(t1 * o.fps, 1)]
                runs.append(r)
            i = j
        out = {'source': os.path.basename(o.audio), 'ref_db': round(ref, 1), 'quiet_db': round(quiet, 1),
               'min_pause': o.min_pause, 'phrases': runs}
        with open(o.phrases + '.part', 'w', encoding='utf-8') as f: json.dump(out, f, indent=1)
        os.replace(o.phrases + '.part', o.phrases)
        print(f'{len(runs)} voiced phrases -> {o.phrases}')


if __name__ == '__main__':
    main()
