#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "scipy"]
# ///
"""Measure a soundtrack's beat grid and per-frame levels on the film clock, for graphics that move with the
music (a beat stamp, a meter, words that land on a hit) and for edit decisions (a cut on a downbeat).

    python3 analyze_audio.py SOUND.wav --fps 30 --outdir DIR [--start F] [--end F] [--bpm-min 110 --bpm-max 150]

SOUND.wav is the film's soundtrack as a WAV whose first sample is film frame 0 (or --offset frames in). Its
sample rate must be a whole multiple of the frame rate (48000 Hz works for 24, 25, 30, 50 and 60 fps):
    ffmpeg -i FILM.mp4 -vn -ac 2 -ar 48000 -c:a pcm_s16le SOUND.wav

Layout (film-project, references/layout.md): DIR is src/vfx/data/audio/, where the film code reads it.

Writes DIR/beats.json and DIR/levels.json:
  beats.json   {"bpm": mean tempo, "beats": [film frames, fractional], "bars": [index into beats of each bar's
               first beat], "fps", "note"}. Bars assume 4/4 throughout.
  levels.json  {"rms": [...], "low": [...], "fps", "note"}: one value per film frame, 0..1 for display. rms is
               the full mix, low the band under --low-hz (kick and bass). Linear in dB: 0.8 is an ordinary loud
               passage (the 85th percentile of the music's frames), 1 the 99.5th, 0 is 30 dB under the 0.8 point.
With --debug SCRATCH it also writes SCRATCH/analysis.npz (envelopes, tempo curve, beat features) for plotting;
SCRATCH is a folder outside the project, never src/vfx/data/audio/ (the .npz is not film data).

How it measures. Onset envelopes (log spectral flux, broadband and below --low-hz) give a local tempo every
second (autocorrelation in 8 s windows) and a dynamic-programming beat path. Each beat is then timed on its
kick (the low-band peak) or, with no kick, on the broadband attack, and the times are smoothed with a robust
local line over about five beats. Beats with no onset take their neighbours' line. So the beats are where
they fall, not a fixed grid: a song's tempo can drift (film 1's rose from about 123 to 129 BPM), and a grid
computed from one BPM number walks off the music.

Check it before trusting it. Give --refs FILE, a JSON list of [film frame, "what"] for hits you measured
another way (a snare you can see in a waveform, a kick under a word): it prints each one's distance from the
nearest beat, which a correct grid puts within about a frame. --cards FILE counts which beat of the bar the
sung lines start on, a second opinion on where the bar line is. Set --bpm-min and --bpm-max to a narrow range
around the song's tempo: a wide range invites half- and double-time answers.

Deterministic: the same WAV and options give the same bytes. Files are written beside their final names and
renamed into place. Generalised from the audio analyser of the music video "Arch, by the Way" (film 1 in this
skill's notes); the measuring code is unchanged, the film's own numbers became options.

Needs numpy and scipy (or run it with `uv run`, which reads the header above).
"""
import argparse
import json
import math
import os
import sys

# Set from the options in main().
FPS = 30
FILM_FRAMES = 0
MUSIC_START = 0           # film frame the beat search starts on
MUSIC_END = 0             # film frame it ends on (exclusive)
HOP = 240                 # analysis hop in samples: 200 envelope samples a second at 48 kHz
NFFT = 2048
LOW_HZ = 150              # the "low" band: kick and bass
BPM_MIN, BPM_MAX = 80.0, 160.0
K = 1.0                   # FPS / 30: the windows below were tuned in frames at 30 fps and are scaled to keep their length in time


def load(path):
    sr, x = wavfile.read(path)
    if x.dtype.kind == 'i':
        x = x.astype(np.float64) / float(np.iinfo(x.dtype).max + 1)
    else:
        x = x.astype(np.float64)
    if x.ndim == 2:
        x = x.mean(axis=1)
    return sr, x


def spectrogram(x, sr):
    """Magnitude STFT, frames centred on k * HOP samples (time k * HOP / sr)."""
    f, t, z = sig.stft(x, sr, window='hann', nperseg=NFFT, noverlap=NFFT - HOP, boundary='even', padded=True)
    return f, t, np.abs(z)


def flux(bands):
    """Half-wave rectified rise of log band energy, summed over bands."""
    lg = np.log1p(100.0 * bands)
    return np.maximum(0.0, np.diff(lg, axis=1, prepend=lg[:, :1])).sum(axis=0)


def envelopes(f, S):
    edges = np.geomspace(30, 16000, 41)
    broad = flux(np.stack([S[(f >= a) & (f < b)].sum(axis=0) for a, b in zip(edges[:-1], edges[1:])]))
    lo_edges = [30, 60, 100, LOW_HZ]
    low = flux(np.stack([S[(f >= a) & (f < b)].sum(axis=0) for a, b in zip(lo_edges[:-1], lo_edges[1:])]))
    # a light smoothing (10 ms) so a peak's position can be read to a fraction of a sample
    broad = ndi.gaussian_filter1d(broad, 1.0)
    low = ndi.gaussian_filter1d(low, 1.0)
    return broad, low


def normalise(e, rate):
    """Remove the slow level (1 s moving mean) and scale by a robust maximum."""
    m = ndi.uniform_filter1d(e, int(rate))
    e = np.maximum(0.0, e - m)
    return e / (np.percentile(e, 99.5) + 1e-12)


def local_period(E, rate, lo, hi):
    """Beat period in envelope samples, one value per sample: autocorrelation in 8 s windows every second,
    scored at the beat, two beats and a bar, then median-smoothed over five windows."""
    win, step = int(8 * rate), int(rate)
    lags = np.arange(int(lo), int(math.ceil(hi)) + 1)
    centres, periods, strengths = [], [], []
    for c in range(win // 2, len(E) - win // 2, step):
        seg = E[c - win // 2:c + win // 2]
        seg = seg - seg.mean()
        ac = np.correlate(seg, seg, 'full')[len(seg) - 1:]
        if ac[0] <= 0:
            centres.append(c); periods.append(np.nan); strengths.append(0.0)
            continue
        ac = ac / ac[0]
        sc = np.array([ac[L] + 0.5 * ac[2 * L] + 0.25 * ac[4 * L] for L in lags])
        i = int(np.argmax(sc))
        p = float(lags[i])
        if 0 < i < len(sc) - 1:
            a, b, cc = sc[i - 1], sc[i], sc[i + 1]
            den = a - 2 * b + cc
            if den < 0:
                p += 0.5 * (a - cc) / den
        centres.append(c); periods.append(p); strengths.append(float(sc[i]))
    periods = np.array(periods)
    good = ~np.isnan(periods)
    periods = np.interp(np.arange(len(periods)), np.flatnonzero(good), periods[good])
    periods = ndi.median_filter(periods, 5, mode='nearest')
    per = np.interp(np.arange(len(E)), centres, periods)
    return per, np.array(centres), periods, np.array(strengths)


def dp_beats(E, per, start, end, tightness):
    """Ellis's dynamic-programming beat tracker with a period that varies along the song."""
    n = end - start
    score = np.zeros(n)
    back = -np.ones(n, dtype=int)
    for t in range(n):
        P = per[start + t]
        lo, hi = t - int(round(2 * P)), t - int(round(0.5 * P))
        best, arg = 0.0, -1
        if hi >= 0:
            taus = np.arange(max(0, lo), hi + 1)
            pen = -tightness * np.log((t - taus) / P) ** 2
            cand = score[taus] + pen
            j = int(np.argmax(cand))
            if cand[j] > 0:
                best, arg = cand[j], int(taus[j])
        score[t] = E[start + t] + best
        back[t] = arg
    # end on the best-scoring local peak in the last beat of the span
    P = per[end - 1]
    tail = np.arange(max(0, n - int(round(1.5 * P))), n)
    t = int(tail[np.argmax(score[tail])])
    out = []
    while t >= 0:
        out.append(t + start)
        t = back[t]
    return np.array(out[::-1])


def peak_near(e, centre, radius):
    """Highest local maximum of e within centre +- radius: (position with sub-sample interpolation, height) or None."""
    a, b = max(1, int(centre - radius)), min(len(e) - 2, int(centre + radius) + 1)
    seg = e[a:b + 1]
    if len(seg) < 3:
        return None
    i = int(np.argmax(seg)) + a
    if not (e[i] >= e[i - 1] and e[i] >= e[i + 1]):
        return None
    y0, y1, y2 = e[i - 1], e[i], e[i + 1]
    den = y0 - 2 * y1 + y2
    off = 0.5 * (y0 - y2) / den if den < 0 else 0.0
    return i + off, float(y1)



def onset_features(x, sr):
    f, _, S = spectrogram(x, sr)
    rate = sr / HOP
    broad, low = envelopes(f, S)
    return rate, normalise(broad, rate), normalise(low, rate)


def anchor(bn, ln, approx, spf, radius, lead=None):
    """Measure each beat near its approximate position (envelope samples, film frames out).

    The beat is timed by the kick. A kick shows twice in the onset envelopes: a broadband attack, and a low-band
    peak that on film 1's mix came 10 to 50 ms later; kicks measured independently there sat on the low-band peak. A low-band peak counts as a kick only when a broadband attack
    sounds with it (the attack no more than 17 ms later, no more than 53 ms earlier): in the intro the low band is a
    sustained bass whose note changes come late and loose, and those are not beats. Where no kick sounds (intro,
    breaks, the band gap) the beat is the broadband attack moved by `lead` (per beat): inside a passage that has kicks,
    the median kick-after-attack delay, so the grid stays on the kick's scale; in a passage without kicks, nothing. Returns positions in film frames (nan where nothing sounds), weights, sources and the
    kick-minus-attack delays seen (frames)."""
    pos, w, src, delays = [], [], [], []
    leads = np.broadcast_to(np.asarray(0.0 if lead is None else lead, dtype=float), (len(approx),))
    for x, lead_i in zip(approx, leads):
        lp = peak_near(ln, x, radius * spf)
        bp = peak_near(bn, x, radius * spf)
        has_b = bool(bp) and bp[1] >= 0.3
        has_l = bool(lp) and lp[1] >= 0.3
        if has_l and has_b:
            d = (lp[0] - bp[0]) / spf
            has_l = -0.5 * K <= d <= 1.6 * K
            if has_l:
                delays.append(d)
        elif has_l:
            has_l = lp[1] >= 0.6          # a lone low-band hit must be a clear one
        if has_l:
            pos.append(lp[0] / spf); w.append(1.0); src.append('kick')
        elif has_b:
            pos.append(bp[0] / spf + lead_i); w.append(0.6); src.append('attack')
        else:
            pos.append(np.nan); w.append(0.0); src.append('none')
    return np.array(pos), np.array(w), np.array(src), np.array(delays)


def robust_fit(pos, w, sigma=3.0, reach=8, c=None, rounds=4):
    """Each beat's time from a weighted local straight line through its neighbours' measurements (Gaussian over
    beat index, sigma beats), with Tukey biweights so a measurement off by more than c (same units) drops out.
    Follows the tempo where it wanders; a single mis-measured beat or a beat with no onset takes its neighbours' line."""
    c = 1.5 * K if c is None else c
    n = len(pos)
    ok = ~np.isnan(pos) & (w > 0)
    y = np.where(ok, pos, 0.0)
    rw = np.ones(n)
    fit = np.interp(np.arange(n), np.flatnonzero(ok), pos[ok])
    for _ in range(rounds):
        new = np.empty(n)
        for i in range(n):
            j = np.arange(max(0, i - reach), min(n, i + reach + 1))
            ww = w[j] * rw[j] * ok[j] * np.exp(-0.5 * ((j - i) / sigma) ** 2)
            if (ww > 0).sum() < 2:
                new[i] = fit[i]
                continue
            X = np.stack([np.ones(len(j)), j - i], axis=1)
            A_ = X.T @ (X * ww[:, None])
            coef = np.linalg.solve(A_, X.T @ (ww * y[j]))
            new[i] = coef[0]
        fit = new
        r = np.where(ok, pos - fit, 0.0)
        u = np.clip(np.abs(r) / c, 0, 1)
        rw = (1 - u ** 2) ** 2
    return fit, np.where(ok, pos - fit, np.nan), rw


def track_beats(bn, ln, rate):
    """Beat times in film frames from MUSIC_START to MUSIC_END, and what each was measured on."""
    spf = rate / FPS
    E = bn + ln
    per, _, tempo_periods, _ = local_period(E, rate, 60 * rate / BPM_MAX, 60 * rate / BPM_MIN)
    dp = dp_beats(E, per, int(MUSIC_START * spf), int(MUSIC_END * spf), tightness=200.0).astype(float)

    # how late the kick's low band peaks after its broadband attack, on this mix
    _, _, src, delays = anchor(bn, ln, dp, spf, 1.5 * K)
    lead = float(np.median(delays)) if len(delays) else 0.0
    # applied only where kicks play: the share of kicks among the sounding beats within four beats either side
    is_kick = (src == 'kick').astype(float)
    sounding = (src != 'none').astype(float)
    k9 = np.convolve(is_kick, np.ones(9), 'same')
    s9 = np.convolve(sounding, np.ones(9), 'same')
    local_lead = lead * np.where(s9 > 0, k9 / np.maximum(s9, 1), 0.0)

    approx, radius = dp, 1.5 * K
    for _ in range(2):
        pos, w, src, _ = anchor(bn, ln, approx, spf, radius, local_lead)
        fit, res, _ = robust_fit(pos, w, sigma=2.0)
        approx, radius = fit * spf, 1.2 * K
    # the smooth local line, plus the beat's own measured offset from it up to 0.4 frame
    beats = fit + np.clip(np.nan_to_num(res), -0.4 * K, 0.4 * K)
    return beats, src, res, lead, per, tempo_periods


def downbeat_phase(x, sr, beats):
    """Which beat of four starts the bar: score each phase by how much the bass's pitch class changes on it (chord
    changes fall on the bar line), and in two-bar windows count how often each phase wins."""
    f, t, Z = sig.stft(x, sr, window='hann', nperseg=8192, noverlap=8192 - sr // FPS)
    S = np.abs(Z) ** 2
    fr = t * FPS
    k = (f >= 30) & (f < LOW_HZ)
    pc = np.round(69 + 12 * np.log2(f[k] / 440.0)).astype(int) % 12
    C = np.stack([S[k][pc == p].sum(axis=0) for p in range(12)])
    C = C / (C.sum(axis=0) + 1e-12)

    def mean_between(a, b):
        sel = (fr >= a) & (fr < b)
        return C[:, sel].mean(axis=1) if sel.any() else np.zeros(12)

    n = len(beats)
    nov = np.zeros(n)
    for i in range(1, n - 1):
        u, v = mean_between(beats[i - 1], beats[i]), mean_between(beats[i], beats[i + 1])
        nov[i] = 1 - u @ v / (np.linalg.norm(u) * np.linalg.norm(v) + 1e-12)
    whole = np.array([nov[p::4].mean() for p in range(4)])
    wins = np.zeros(4, dtype=int)
    for s0 in range(0, n - 8, 4):
        wins[int(np.argmax([nov[s0 + p:s0 + 8:4].mean() for p in range(4)]))] += 1
    return int(np.argmax(whole)), whole, wins, nov


def frame_levels(x, sr):
    """RMS per film frame, a Hann window two frames wide centred on the frame (so mostly the frame's own sound)."""
    hop = sr // FPS
    win = np.hanning(2 * hop + 1)
    win /= win.sum()
    p = np.convolve(x ** 2, win, 'same')
    centres = (np.arange(FILM_FRAMES) * hop + hop // 2).clip(0, len(x) - 1)
    return 10 * np.log10(p[centres] + 1e-12)


def display_curve(db, ref_mask):
    """Map dB to 0..1 for a meter: linear in dB (a perceptual scale). The 85th percentile of the music's frames
    (an ordinary loud passage) sits at 0.8, the 99.5th reaches 1, and 0 is 30 dB under the 0.8 point."""
    vals = db[ref_mask & (db > -70)]
    loud, peak = np.percentile(vals, 85), np.percentile(vals, 99.5)
    floor = loud - 30.0
    v = np.where(db <= loud, 0.8 * (db - floor) / (loud - floor), 0.8 + 0.2 * (db - loud) / max(peak - loud, 1e-6))
    return np.clip(v, 0.0, 1.0), (floor, loud, peak)


def main():
    global FPS, FILM_FRAMES, MUSIC_START, MUSIC_END, LOW_HZ, BPM_MIN, BPM_MAX, K
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('wav', help='the soundtrack as a WAV on the film clock')
    ap.add_argument('--fps', type=int, required=True, help='the film\'s frame rate (a whole number)')
    ap.add_argument('--outdir', required=True, help='where beats.json and levels.json go (in the film-project layout: src/vfx/data/audio)')
    ap.add_argument('--offset', type=int, default=0, help='film frame of the WAV\'s first sample (default 0)')
    ap.add_argument('--frames', type=int, help='the film\'s length in frames (default: to the end of the WAV)')
    ap.add_argument('--start', type=int, help='film frame the music starts on (default: --offset)')
    ap.add_argument('--end', type=int, help='film frame the music ends on, exclusive (default: the film\'s end)')
    ap.add_argument('--bpm-min', type=float, default=BPM_MIN)
    ap.add_argument('--bpm-max', type=float, default=BPM_MAX)
    ap.add_argument('--low-hz', type=float, default=LOW_HZ, help='top of the low band (default 150)')
    ap.add_argument('--refs', help='JSON list of [film frame, "what"]: hits measured another way, to check the grid against')
    ap.add_argument('--cards', help='a cards file: counts which beat of the bar the lines start on')
    ap.add_argument('--debug', help='write analysis.npz here (a scratch folder outside the project)')
    a = ap.parse_args()
    global np, wavfile, ndi, sig
    try:
        import numpy as np
        import scipy.io.wavfile as wavfile
        import scipy.ndimage as ndi
        import scipy.signal as sig
    except ImportError as exc:
        ap.error(f"Install NumPy and SciPy to analyse audio ({exc})")
    if a.fps <= 0 or a.offset < 0:
        sys.exit('--fps must be positive and --offset 0 or more')
    FPS, LOW_HZ, BPM_MIN, BPM_MAX = a.fps, a.low_hz, a.bpm_min, a.bpm_max
    K = FPS / 30.0
    if not BPM_MIN < BPM_MAX:
        sys.exit('--bpm-min must be under --bpm-max')

    try:
        sr, film = load(a.wav)
    except (OSError, ValueError) as err:
        sys.exit(f'cannot read {a.wav} as a WAV ({err}); convert it: ffmpeg -i IN -vn -ar 48000 -c:a pcm_s16le OUT.wav')
    if sr % FPS:
        sys.exit(f'sample rate {sr} is not a whole multiple of {FPS} fps; resample: ffmpeg -i IN -ar 48000 -c:a pcm_s16le OUT.wav')
    if a.offset:
        film = np.concatenate([np.zeros(a.offset * sr // FPS), film])
    FILM_FRAMES = a.frames if a.frames else int(math.ceil(len(film) * FPS / sr))
    need = FILM_FRAMES * sr // FPS
    if len(film) < need:
        film = np.concatenate([film, np.zeros(need - len(film))])
    MUSIC_START = a.start if a.start is not None else a.offset
    MUSIC_END = a.end if a.end is not None else FILM_FRAMES
    if not 0 <= MUSIC_START < MUSIC_END <= FILM_FRAMES:
        sys.exit(f'the music range [{MUSIC_START}, {MUSIC_END}) is not inside the film (0 to {FILM_FRAMES})')
    if (MUSIC_END - MUSIC_START) / FPS < 20:
        sys.exit('the music range is under 20 seconds: too short for the tempo windows (8 s each)')

    rate, bn, ln = onset_features(film, sr)
    spf = rate / FPS

    beats, src, res, lead, per, tempo_periods = track_beats(bn, ln, rate)
    # the fade: keep a beat only while the music is still sounding (within 45 dB of its loud level)
    db = frame_levels(film, sr)
    music = np.zeros(FILM_FRAMES, bool)
    music[MUSIC_START:MUSIC_END] = True
    loud = np.percentile(db[music], 85)
    audible = db > loud - 45
    keep = np.array([audible[min(FILM_FRAMES - 1, int(b))] or audible[min(FILM_FRAMES - 1, int(b) + 1)] for b in beats])
    if not keep.any() or len(beats) < 9:
        sys.exit('no beats found: check --start, --end and the BPM range')
    last = int(np.flatnonzero(keep)[-1]) + 1
    beats, src, res = beats[:last], src[:last], res[:last]

    phase, whole, wins, nov = downbeat_phase(film, sr, beats)
    bars = list(range(phase, len(beats), 4))
    if phase:
        print(f'note: the first {phase} beats are a pickup before bar 1')
    line_phase = None
    if a.cards:
        line_phase = np.zeros(4, dtype=int)
        with open(a.cards, encoding='utf-8') as fh:
            for card in json.load(fh)['cards']:
                i = int(np.argmin(np.abs(beats - card['in'])))
                if abs(beats[i] - card['in']) < 4 * FPS / 30:
                    line_phase[(i - phase) % 4] += 1
        print(f'lines (cards) starting on a beat, by beat of the bar 1-4: {line_phase}')

    iv = np.diff(beats)
    bpm_local = 60.0 * FPS / iv
    bpm = 60.0 * FPS * (len(beats) - 1) / (beats[-1] - beats[0])
    n16 = min(64, len(beats) - 1)
    first_bpm = 60 * FPS * n16 / (beats[n16] - beats[0])
    last_bpm = 60 * FPS * n16 / (beats[-1] - beats[-1 - n16])
    print(f'{len(beats)} beats, film {beats[0]:.2f} to {beats[-1]:.2f}; {len(bars)} bars, downbeat = beat {phase} of 4')
    print(f'tempo: mean {bpm:.1f} BPM; per beat {bpm_local.min():.1f} to {bpm_local.max():.1f}; '
          f'first {n16 // 4} bars {first_bpm:.1f}, last {n16 // 4} bars {last_bpm:.1f}')
    if len(bars) > 2:
        bar_bpm = 240.0 * FPS / (beats[np.array(bars[1:])] - beats[np.array(bars[:-1])])
        trend = ndi.uniform_filter1d(bar_bpm, min(16, len(bar_bpm)), mode='nearest')
        print(f'per bar: {bar_bpm.min():.1f} to {bar_bpm.max():.1f} BPM; around a 16-bar running mean it wanders by '
              f'{np.std(bar_bpm - trend):.2f} BPM (sd), at most {np.abs(bar_bpm - trend).max():.2f}')
    print(f'measured on: kick {np.sum(src == "kick")}, attack {np.sum(src == "attack")}, none {np.sum(src == "none")}; '
          f'kick lags its attack by {lead:.2f} frames (median); measured minus grid: median |r| {np.nanmedian(np.abs(res)):.2f}, '
          f'90% {np.nanpercentile(np.abs(res), 90):.2f}')
    print(f'downbeat phase scores (bass pitch change by beat of bar) {np.round(whole, 3)}; two-bar windows won {wins}')
    print('silent beats (no onset, placed by their neighbours):', ' '.join(f'{b:.0f}' for b in beats[src == 'none']) or 'none')
    check = 'Not checked against independently measured times (give --refs).'
    if a.refs:
        with open(a.refs, encoding='utf-8') as fh:
            refs = json.load(fh)
        errs = []
        print('check against independently measured times:')
        for ref, what in refs:
            i = int(np.argmin(np.abs(beats - ref)))
            errs.append(beats[i] - ref)
            print(f'  {ref:8.2f}  beat {i:3d} at {beats[i]:8.2f}  {beats[i] - ref:+.2f}  ({src[i]}) {what}')
        errs = np.abs(errs)
        print(f'  worst {errs.max():.2f} frames, median {np.median(errs):.2f}')
        check = f'Against {len(refs)} independently measured times: worst {errs.max():.2f} frames, median {np.median(errs):.2f}.'

    # levels
    lowpass = sig.butter(4, LOW_HZ, 'low', fs=sr, output='sos')
    db_low = frame_levels(sig.sosfiltfilt(lowpass, film), sr)
    rms, (f0, l0, p0) = display_curve(db, music)
    low, (f1, l1, p1) = display_curve(db_low, music)
    print(f'levels: full mix 0 / 0.8 / 1 at {f0:.1f} / {l0:.1f} / {p0:.1f} dBFS; low band at {f1:.1f} / {l1:.1f} / {p1:.1f}')

    name = os.path.basename(a.wav)
    os.makedirs(a.outdir, exist_ok=True)
    beats_doc = {
        'bpm': round(float(bpm), 1),
        'beats': [round(float(b), 2) for b in beats],
        'bars': bars,
        'fps': FPS,
        'note': (
            f'Measured by analyze_audio.py from {name} (film clock, {FPS} fps, music over film frames {MUSIC_START} to '
            f'{MUSIC_END}). beats are film frames, fractional; bars are indexes into beats. Onset envelopes (log spectral '
            f'flux, broadband and below {LOW_HZ:g} Hz) give a local tempo every second and a dynamic-programming beat path; '
            f'each beat is then timed on its kick (the low-band peak, here {lead:.1f} frame after the broadband attack) or, '
            f'with no kick, on the attack, and smoothed with a robust local line over about five beats, keeping a little of '
            f'each beat\'s own offset. Silent beats take their neighbours\' line. Tempo: {first_bpm:.1f} BPM over '
            f'the first {n16 // 4} bars, {last_bpm:.1f} over the last {n16 // 4}; bpm is the mean. Bars assume 4/4; the '
            f'downbeat is beat {phase} of the first four (the bass changes pitch there in {wins[phase]} of {wins.sum()} '
            f'two-bar windows)' + (f', and {line_phase[0]} of the {line_phase.sum()} lines that start on a beat start on it' if line_phase is not None else '')
            + f'. Beats stop where the music drops below hearing. {check}'),
    }
    levels_doc = {
        'rms': [round(float(v), 3) for v in rms],
        'low': [round(float(v), 3) for v in low],
        'fps': FPS,
        'note': (
            f'One value per film frame ({FILM_FRAMES}), 0..1 for display, measured by analyze_audio.py from {name}. rms: the '
            f'full mix; low: the band below {LOW_HZ:g} Hz (4th-order Butterworth, zero phase), kick and bass. Each is the RMS '
            f'over a Hann window two frames wide centred on the frame, in dB, mapped linearly in dB: 0.8 is the 85th '
            f'percentile of the music\'s frames (an ordinary loud passage), 1 the 99.5th (peaks, clipped above), 0 is 30 dB '
            f'under the 0.8 point. Full mix: 0 / 0.8 / 1 at {f0:.1f} / {l0:.1f} / {p0:.1f} dBFS; low band: {f1:.1f} / '
            f'{l1:.1f} / {p1:.1f}. Raw per-frame values: give a meter its own ballistics (fast rise, slower fall) if it '
            f'should not flicker.'),
    }
    for fname, doc in (('beats.json', beats_doc), ('levels.json', levels_doc)):
        path = os.path.join(a.outdir, fname)
        tmp = path + '.tmp'
        with open(tmp, 'w') as fh:
            json.dump(doc, fh, separators=(',', ':'))
            fh.write('\n')
        os.replace(tmp, path)
        print('wrote', path)

    if a.debug:
        os.makedirs(a.debug, exist_ok=True)
        np.savez(os.path.join(a.debug, 'analysis.npz'), bn=bn, ln=ln, rate=rate, per=per, tempo_periods=tempo_periods,
                 beats=beats, src=src, res=res, nov=nov, db=db, db_low=db_low, rms=rms, low=low)


if __name__ == '__main__':
    main()
