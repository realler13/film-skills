#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["faster-whisper", "numpy"]
# ///
"""Line and word times of sung or spoken words, measured on a vocal stem.

  python3 word_times.py VOCALS.wav LYRICS OUT.json [--fps 24] [--fixes line-fixes.json]

In the project layout of film-project: VOCALS from 01-song/out/stems/, LYRICS the sung lines of
01-song/lyrics.md (as 03-review/analysis/lyrics-lines.txt), OUT 03-review/analysis/words.json and the
fixes 03-review/analysis/line-fixes.json.

LYRICS is the words as they are meant to be heard: a text file with one line per line, or
a JSON list of {"text": ...} objects (optional "startSeconds"/"endSeconds" per line narrow
the matching). The lyric sheet decides the words; this tool only finds where they are.

Three sources, in rising trust:
 1. A speech recogniser (faster-whisper) says WHICH word is where. Its times are labels
    only: after a pause it puts the next word early (0.2 to 1.2 s on a stem, up to 2 s in
    the Claudia films), and on short hooks it starts a word at 0 s or inside the last one.
 2. The stem itself says WHEN: each matched word's start is moved to the strongest onset
    of the stem (spectral flux, 150 Hz to 5 kHz) within --snap seconds (default 0.12).
    Line starts and ends come from the stem's level (voiced = within --voiced-db of the
    working level).
 3. A hand-fix file (--fixes; see templates/line-fixes.json.tmpl) overrides single words.
    Every entry names the word's text, and the tool refuses an entry whose text no longer
    matches the sheet, or whose reviewed measurement ("was") has moved.

Each word comes out with "label_t" (recogniser), "onset" (seconds) and "src": "stem",
"fix" or null. A word with src null was not heard: measure it by hand (stem_level.py
--frames, a mouth strip) and add a fix; do not guess. With --fps, "frame" is onset x fps
as a fractional film frame; --offset is the film time of the stem's first sample.

The recogniser runs on the CPU; --model medium.en (default) took a few minutes for a
2.5-minute song on a 10-core machine. Use --language and a multilingual model (small,
medium, large-v3) for other languages. Needs ffmpeg on PATH.
Adapted from the "Please Approve" word-clock tool and the Claudia kit's line table (MIT, claudia.gallery).
"""
import argparse, difflib, json, os, re, subprocess, sys

SR = 16000; HOP = 160


def norm(w): return re.sub(r"[^\w']", '', w.lower().replace('’', "'"), flags=re.UNICODE).replace('_', '')


def pcm(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vn', '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768


def read_lyrics(path):
    txt = open(path, encoding='utf-8').read()
    if path.lower().endswith('.json'):
        d = json.loads(txt); d = d.get('lines', d) if isinstance(d, dict) else d
        return [{'text': (l if isinstance(l, str) else l['text']),
                 'a': None if isinstance(l, str) else l.get('startSeconds'), 'b': None if isinstance(l, str) else l.get('endSeconds')} for l in d]
    return [{'text': l.strip(), 'a': None, 'b': None} for l in txt.splitlines() if l.strip() and not l.strip().startswith(('#', '['))]


def main():
    global np
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('stem'); ap.add_argument('lyrics'); ap.add_argument('out')
    ap.add_argument('--fps', type=float, help='also give each onset as a fractional film frame')
    ap.add_argument('--offset', type=float, default=0.0, help='film seconds at the stem\'s first sample (default 0)')
    ap.add_argument('--fixes', help='a hand-fix JSON file applied on top')
    ap.add_argument('--model', default='medium.en', help='faster-whisper model (default medium.en)')
    ap.add_argument('--language', default='en', help='language code for the recogniser (default en)')
    ap.add_argument('--threads', type=int, default=max(1, (os.cpu_count() or 4) - 2))
    ap.add_argument('--snap', type=float, default=0.12, help='how far a label may move to a stem onset, seconds (default 0.12)')
    ap.add_argument('--voiced-db', type=float, default=20.0, help='voiced = within this many dB of the working level (default 20)')
    ap.add_argument('--window', type=float, default=1.5, help='with line times in LYRICS: how far outside its line a word may be heard (default 1.5 s)')
    o = ap.parse_args()
    try:
        import numpy as np
    except ImportError:
        ap.error("install numpy and faster-whisper in the python3 environment")

    lines = read_lyrics(o.lyrics)
    x = pcm(o.stem)
    n = len(x) // HOP
    db = 20 * np.log10(np.sqrt((x[:n * HOP].reshape(n, HOP) ** 2).mean(1)) + 1e-9)
    if not (db > -60).any(): sys.exit('the stem is silent: check the separation (stem_level.py) before anything else')
    pad = np.pad(db, 2, mode='edge'); sm = np.median(np.stack([pad[i:i + n] for i in range(5)]), axis=0)
    ref = float(np.percentile(sm[sm > -60], 90)); voiced = sm > ref - o.voiced_db

    # onset strength of the stem: positive spectral flux, 150 Hz to 5 kHz, 10 ms hops
    N = 512; win = np.hanning(N); k = 1 + (len(x) - N) // HOP
    idx = np.arange(N)[None, :] + HOP * np.arange(k)[:, None]
    f = np.fft.rfftfreq(N, 1 / SR); band = (f >= 150) & (f <= 5000)
    flux = np.zeros(k, np.float32); prev = None
    for c in range(0, k, 4000):                       # in blocks, so a long file never sits in memory at once
        L = np.log1p(50 * np.abs(np.fft.rfft(x[idx[c:c + 4000]] * win, axis=1))[:, band])
        d = np.diff(L, axis=0, prepend=L[:1] if prev is None else prev[None, :])
        flux[c:c + 4000] = np.maximum(0, d).sum(1); prev = L[-1]
    flux = np.convolve(flux, [0.25, 0.5, 0.25], mode='same'); flux /= np.percentile(flux, 99) + 1e-9
    tf = (np.arange(k) * HOP + N / 2) / SR

    def onset_near(sec):
        sel = np.flatnonzero(np.abs(tf - sec) <= o.snap)
        if not len(sel): return sec, 0.0
        j = sel[np.argmax(flux[sel])]; return float(tf[j]), float(flux[j])

    def edge(t, step):                                # walk from t to the edge of its voiced run
        i = int(np.clip(round(t * 100), 0, n - 1))
        while 0 < i < n - 1 and voiced[i + step]: i += step
        return i / 100

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        ap.error("install faster-whisper in the python3 environment")
    model = WhisperModel(o.model, device='cpu', compute_type='int8', cpu_threads=o.threads)
    segs, _ = model.transcribe(x, language=o.language, word_timestamps=True, vad_filter=False, beam_size=5,
                               condition_on_previous_text=False, initial_prompt=' '.join(l['text'] for l in lines)[:800])
    heard = [(w.start, w.end, norm(w.word)) for s in segs for w in s.words if norm(w.word)]
    lyric = [(li, tok) for li, l in enumerate(lines) for tok in l['text'].replace('\u2014', ' ').split() if norm(tok)]
    A, B = [h[2] for h in heard], [norm(t) for _, t in lyric]
    times = [None] * len(lyric)
    for blk in difflib.SequenceMatcher(None, B, A, autojunk=False).get_matching_blocks():
        for j in range(blk.size):
            li = lyric[blk.a + j][0]; h = heard[blk.b + j]; a, b = lines[li]['a'], lines[li]['b']
            if a is None or (a - o.window <= h[0] - 0 <= (b if b is not None else a) + o.window): times[blk.a + j] = h

    out = []
    for li, l in enumerate(lines):
        ws = []
        for i, (lj, tok) in enumerate(lyric):
            if lj != li: continue
            if times[i]:
                s0, s1, _ = times[i]; r, st = onset_near(s0)
                ws.append({'w': tok, 'label_t': round(s0 + o.offset, 3), 'onset': round(r + o.offset, 3),
                           'end': round(s1 + o.offset, 3), 'strength': round(st, 2), 'src': 'stem'})
            else:
                ws.append({'w': tok, 'label_t': None, 'onset': None, 'end': None, 'strength': None, 'src': None})
        out.append({'line': li + 1, 'text': l['text'], 'words': ws})

    if o.fixes:
        fx = json.load(open(o.fixes, encoding='utf-8')); fx = fx.get('fixes', fx)
        for e in fx:
            try: w = out[e['line'] - 1]['words'][e['word']]
            except (IndexError, KeyError): sys.exit(f"fix refused: no line {e.get('line')} word {e.get('word')} on the sheet")
            if norm(w['w']) != norm(e['text']): sys.exit(f"fix refused: line {e['line']} word {e['word']} is '{w['w']}' on the sheet, the fix says '{e['text']}'")
            if e.get('was') is not None and (w['onset'] is None or abs(w['onset'] - e['was']) > 0.02):
                sys.exit(f"fix refused: line {e['line']} '{w['w']}' was reviewed at {e['was']} and now measures {w['onset']}; review it again")
            w.update(onset=e['onset'], src='fix', why=e.get('why'))
            if e.get('lead') is not None: w['lead'] = e['lead']
            if e.get('end') is not None: w['end'] = e['end']

    for L in out:
        got = [w for w in L['words'] if w['onset'] is not None]
        L['got'] = f"{len(got)}/{len(L['words'])}"
        if got:
            a = edge(got[0]['onset'] - o.offset, -1) + o.offset; b = edge((got[-1]['end'] or got[-1]['onset']) - o.offset, +1) + o.offset
            L['t0'], L['t1'] = round(min(a, got[0]['onset']), 2), round(b, 2)
        else: L['t0'] = L['t1'] = None
    for p, q in zip(out, out[1:]):                    # two lines sung without a pause share a voiced run: part them at the next line's first word
        if p['t1'] is not None and q['t0'] is not None and q['t0'] < p['t1']:
            first = next(w['onset'] for w in q['words'] if w['onset'] is not None)
            p['t1'] = q['t0'] = round(first, 2); p['legato_into_next'] = True
    flat = [w for L in out for w in L['words'] if w['onset'] is not None]
    shared = 0
    for u, v in zip(flat, flat[1:]):                  # two words on one onset: one of them is not measured
        if abs(u['onset'] - v['onset']) < 0.03 and 'fix' not in (u['src'], v['src']): u['shared'] = v['shared'] = True; shared += 1
    if o.fps:
        for L in out:
            for w in L['words']: w['frame'] = None if w['onset'] is None else round(w['onset'] * o.fps, 1)
            L['frames'] = [None if L['t0'] is None else round(L['t0'] * o.fps, 1), None if L['t1'] is None else round(L['t1'] * o.fps, 1)]
    res = {'source': f'{os.path.basename(o.stem)}; labels: faster-whisper {o.model}; onsets: stem spectral flux within {o.snap} s of the label',
           'ref_db': round(ref, 1), 'fps': o.fps, 'offset': o.offset, 'fixes': os.path.basename(o.fixes) if o.fixes else None,
           'lines': out, 'heard': [[round(a, 3), round(b, 3), w] for a, b, w in heard]}
    with open(o.out + '.part', 'w', encoding='utf-8') as fh: json.dump(res, fh, indent=1, ensure_ascii=False)
    os.replace(o.out + '.part', o.out)
    tot = sum(len(L['words']) for L in out); hd = sum(1 for L in out for w in L['words'] if w['onset'] is not None)
    print(f'{hd}/{tot} words timed; {len(heard)} words heard -> {o.out}')
    for L in out:
        if any(w['onset'] is None for w in L['words']):
            print(f"  line {L['line']:3} {L['got']:>6}  not heard: " + ' '.join(w['w'] for w in L['words'] if w['onset'] is None))
    if shared: print(f'  {shared} pairs of neighbouring words share one onset ("shared": true): one of each pair needs a hand fix')
    print('Recogniser times are labels. Check line starts after a pause and every short hook against the stem before relying on them.')


if __name__ == '__main__':
    main()
