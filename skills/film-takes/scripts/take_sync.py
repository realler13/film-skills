#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["faster-whisper", "numpy"]
# ///
"""A first placement of a sung or spoken take on the song, from word onsets.

For takes whose model did NOT hear the song (it sang or spoke the words from the prompt).
The take's own soundtrack is transcribed, its words are matched in order to the song's
measured word onsets, and one speed is fitted: film_time = a + take_time / speed.

  python3 take_sync.py --words 03-review/analysis/words.json --fps 24 --out <scratch>/sync.json \\
      22:856:900:09-takes/flow/out/22-t01.mp4  47:2120:2162:09-takes/seedance/out/47-t02.mp4

Each job is SHOT:FILM_IN:FILM_OUT:TAKE (film frames, out exclusive). --words is the file
word_times.py writes (lines[].words[] with "onset" in song seconds; "label_t" is used
only where an onset is missing). For every take it prints and stores: the words heard and
matched, the best single-speed fit and the fit at 1.0x (median and max error in ms), and
the segment the edit needs (inFrame, outFrame in the take's own frames) to fill the shot.

This is the weakest of the three sync measurements. Use it to rank takes and to get a
starting in-point, then decide by the lips:
 - Recogniser onsets fail on short hooks (two or three words): a first word reported at
   0 s, or inside the previous word. The tool prints a warning; believe it.
 - A fit above 1.0x means the take sings slower than the song; slowing or speeding a
   singing face shows. Outside about 0.9x to 1.15x, make the take another way
   (film-seedance: a take generated from the vocal stem itself).
 - Confirm any fit by reading lip closures (b, m, p) against the stem: take_sheets.py
   strip --every 1 --crop ..., and stem_level.py --frames.
If the take returns the supplied vocal as its soundtrack, align it to the same window
(references/kit-sync.md) and verify the lips. An invented soundtrack cannot place it.

Needs ffmpeg and ffprobe. Adapted from a scratch tool of the film "Please Approve".
"""
import argparse, difflib, json, os, re, subprocess, sys


def norm(w): return re.sub(r"[^\w']", '', w.lower().replace('’', "'"), flags=re.UNICODE).replace('_', '')


def probe(path):
    s = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,avg_frame_rate:format=duration',
                                            '-of', 'json', path], text=True))
    v = next((x for x in s['streams'] if x['codec_type'] == 'video'), None)
    has_audio = any(x['codec_type'] == 'audio' for x in s['streams'])
    a, b = (v['avg_frame_rate'].split('/') + ['1'])[:2] if v else ('0', '1')
    return float(s['format']['duration']), (float(a) / float(b) if float(b) else 0.0), has_audio


def main():
    global np
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('jobs', nargs='+', metavar='SHOT:FILM_IN:FILM_OUT:TAKE')
    ap.add_argument('--words', required=True, help='the song\'s word table (word_times.py output)')
    ap.add_argument('--fps', type=float, required=True, help='the film frame rate')
    ap.add_argument('--out', required=True, help='the JSON file to write')
    ap.add_argument('--song-offset', type=float, default=0.0, help='seconds to add to the table\'s times to reach the film clock (default 0)')
    ap.add_argument('--min-speed', type=float, default=0.80); ap.add_argument('--max-speed', type=float, default=1.25)
    ap.add_argument('--model', default='medium.en'); ap.add_argument('--language', default='en')
    ap.add_argument('--threads', type=int, default=max(1, (os.cpu_count() or 4) - 2))
    o = ap.parse_args()
    try:
        import numpy as np
    except ImportError:
        ap.error("install numpy and faster-whisper in the python3 environment")

    table = json.load(open(o.words, encoding='utf-8'))['lines']
    song = []
    for L in table:
        for w in L['words']:
            t = w.get('onset') if w.get('onset') is not None else w.get('label_t')
            if t is not None and norm(w['w']): song.append((float(t) + o.song_offset, norm(w['w']), L['line']))
    text = {L['line']: L['text'] for L in table}
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        ap.error("install faster-whisper in the python3 environment")
    model = WhisperModel(o.model, device='cpu', compute_type='int8', cpu_threads=o.threads)
    out = []
    for arg in o.jobs:
        sid, a, b, path = arg.split(':', 3); a, b = int(a), int(b)
        dur, tfps, has_audio = probe(path)
        res = {'shot': sid, 'take': os.path.basename(path), 'film': [a, b], 'takeFps': round(tfps, 3), 'warnings': []}
        out.append(res)
        if not has_audio:
            res['warnings'].append('the take has no soundtrack: place it by the lips'); print(f"S{sid} {res['take']}: no soundtrack; place it by the lips"); continue
        seg = [x for x in song if a / o.fps - 1.0 <= x[0] < b / o.fps + 0.6]
        prompt = ' '.join(text[ln] for ln in sorted({x[2] for x in seg})) or None
        pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'],
                                           capture_output=True, check=True).stdout, np.int16).astype(np.float32) / 32768
        segs, _ = model.transcribe(pcm, language=o.language, word_timestamps=True, vad_filter=False, beam_size=5,
                                   condition_on_previous_text=False, initial_prompt=prompt)
        heard = [(w.start, norm(w.word)) for s in segs for w in s.words if norm(w.word)]
        sm = difflib.SequenceMatcher(None, [h[1] for h in heard], [x[1] for x in seg], autojunk=False)
        pairs = [(heard[k.a + j][0], seg[k.b + j][0], seg[k.b + j][1]) for k in sm.get_matching_blocks() for j in range(k.size)]
        res.update(heard=' '.join(h[1] for h in heard), song=' '.join(x[1] for x in seg), matched=len(pairs))
        if len(seg) <= 3 or len(pairs) <= 3:
            res['warnings'].append('short hook: recogniser onsets are unreliable on two or three words; read the lips against the stem')
        if heard and heard[0][0] < 0.05:
            res['warnings'].append('the first word is reported at 0 s: its onset is not measured')
        if len(pairs) >= 2:
            tt = np.array([p[0] for p in pairs]); ts = np.array([p[1] for p in pairs]); best = None
            for speed in np.round(np.arange(o.min_speed, o.max_speed + 1e-4, 0.01), 2):
                beta = 1 / speed; alpha = float(np.median(ts - beta * tt)); err = ts - (alpha + beta * tt)
                cost = float(np.median(np.abs(err))) + 0.02 * abs(speed - 1)
                src_in = (a / o.fps - alpha) / beta; src_out = src_in + (b - a) / o.fps * speed
                ok = src_in >= 0 and src_out <= dur
                cand = {'speed': float(speed), 'inFrame': round(src_in * tfps), 'outFrame': round(src_out * tfps), 'frames': b - a,
                        'median_ms': round(1000 * float(np.median(np.abs(err)))), 'max_ms': round(1000 * float(np.max(np.abs(err)))),
                        'covers': bool(ok), 'errors_ms': {f'{p[2]}@{p[1]:.2f}': round(1000 * float(e)) for p, e in zip(pairs, err)}}
                if speed == 1.0: res['at1x'] = cand
                if ok and (best is None or cost < best[0]): best = (cost, cand)
            res['best'] = best[1] if best else None
            if best and not 0.9 <= best[1]['speed'] <= 1.15:
                res['warnings'].append(f"best speed {best[1]['speed']}x is outside 0.9x to 1.15x: a retime this large shows on a singing face")
        else:
            res['warnings'].append('fewer than two words matched: no fit')
        b_ = res.get('best') or {}; one = res.get('at1x') or {}
        print(f"S{sid} {res['take'][:40]:40} matched {res['matched']:2} | best x{b_.get('speed')} in {b_.get('inFrame')}-{b_.get('outFrame')} "
              f"med {b_.get('median_ms')} max {b_.get('max_ms')} ms | 1.0x med {one.get('median_ms')} max {one.get('max_ms')} covers {one.get('covers')}", flush=True)
        for w in res['warnings']: print(f'   warning: {w}')
    with open(o.out + '.part', 'w', encoding='utf-8') as f: json.dump(out, f, indent=1, ensure_ascii=False)
    os.replace(o.out + '.part', o.out)
    print(f'-> {o.out}. A first placement only: confirm each by the lips against the stem.')


if __name__ == '__main__':
    main()
