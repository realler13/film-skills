#!/usr/bin/env python3
"""Song intake: measure a song file without touching it, and print the SONG.md and CUES.md blocks.

  python3 song_intake.py 01-song/media/song-r3-take2.wav [--fps 30] [--title "R3 take 2"] [--json]
  python3 song_intake.py 01-song/media/song-r3-take2.wav --json   # measurements for the picked WAV

Paths follow film-project's folder standard (numbered-v1): the picked WAV is in
01-song/media/, the master block goes in 01-song/SONG.md (and 01-song/master.json), the cues header
in 03-review/analysis/CUES.md. Run from the film root.

What it measures (ffprobe and ffmpeg must be on PATH; standard library otherwise):
  - SHA-256 of the file as it is on disk;
  - container, codec, sample format, sample rate, channels, duration, samples per channel;
  - integrated loudness (LUFS), loudness range, sample peak and true peak (ffmpeg ebur128);
  - leading and trailing silence below -50 dBFS (ffmpeg silencedetect), and the mean level of the
    last two seconds, so the ending (clean stop, fade, cut off) can be described;
  - any tags in the file (a song service may embed its own id);
  - the frame math for the picture: frame 0 = sample 0, samples per frame, frame count, exclusive OUT.

It never edits, converts or re-encodes the file. It writes nothing unless --out is given; then it
writes the Markdown block to a new file beside OUT and renames it into place.

Flags in the output:
  POSSIBLE CLIPPING   sample peak at or above -0.1 dBFS
  FRAME MATH          samples per frame is not a whole number at this fps (say so in
                      03-review/analysis/CUES.md)

Every number printed is a [W] measurement (taken on the file itself). Values a song service reports
(its BPM estimate, its word aligner) are [S] and are not produced here.
"""
import argparse, hashlib, json, math, os, re, subprocess, sys


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        sys.exit(f"command failed: {' '.join(cmd[:3])} ...\n{p.stderr[-800:]}")
    return p


def sha256(path):
    h = hashlib.sha256()
    with open(path, 'rb') as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b''):
            h.update(chunk)
    return h.hexdigest()


def probe(path):
    p = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', path])
    d = json.loads(p.stdout)
    audio = [s for s in d.get('streams', []) if s.get('codec_type') == 'audio']
    if not audio:
        sys.exit('no audio stream found')
    return d.get('format', {}), audio[0], len(audio)


def loudness(path):
    p = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0',
                        '-af', 'ebur128=peak=sample+true', '-f', 'null', '-'])   # fail loudly: a failed ffmpeg would read as no silence
    err = p.stderr
    summ = err[err.rfind('Summary:'):] if 'Summary:' in err else ''
    def grab(label, unit):
        m = re.search(label + r':\s*(-?[\d.]+|-inf)\s*' + unit, summ)
        if not m:
            return None
        return None if m.group(1) == '-inf' else float(m.group(1))
    lufs = grab(r'\bI', 'LUFS')
    lra = grab('LRA', 'LU')
    # the summary lists "Sample peak:" then "Peak:" under it, and "True peak:" then "Peak:"
    sp = re.search(r'Sample peak:\s*Peak:\s*(-?[\d.]+|-inf)', summ)
    tp = re.search(r'True peak:\s*Peak:\s*(-?[\d.]+|-inf)', summ)
    f = lambda m: None if not m or m.group(1) == '-inf' else float(m.group(1))
    return lufs, lra, f(sp), f(tp)


def silences(path, duration):
    p = run(['ffmpeg', '-hide_banner', '-nostats', '-i', path, '-map', '0:a:0',
                        '-af', 'silencedetect=noise=-50dB:d=0.25', '-f', 'null', '-'])   # fail loudly: a failed ffmpeg would read as no silence
    starts = [float(x) for x in re.findall(r'silence_start:\s*(-?[\d.]+)', p.stderr)]
    ends = [float(x) for x in re.findall(r'silence_end:\s*([\d.]+)', p.stderr)]
    lead = ends[0] if starts and abs(starts[0]) < 0.01 and ends else 0.0
    trail = 0.0
    if starts and (len(starts) > len(ends) or (ends and ends[-1] >= duration - 0.05)):
        trail = max(0.0, duration - starts[-1])
    return round(lead, 3), round(trail, 3)


def tail_level(path):
    p = run(['ffmpeg', '-hide_banner', '-nostats', '-sseof', '-2', '-i', path, '-map', '0:a:0',
                        '-af', 'volumedetect', '-f', 'null', '-'])   # fail loudly: a failed ffmpeg would read as no silence
    m = re.search(r'mean_volume:\s*(-?[\d.]+|-inf) dB', p.stderr)
    return None if not m or m.group(1) == '-inf' else float(m.group(1))


def measure(path, fps):
    fmt, a, n_audio = probe(path)
    sr = int(a.get('sample_rate') or 0)
    dur = float(a.get('duration') or fmt.get('duration') or 0)
    samples = None
    if a.get('duration_ts') and a.get('time_base') == f'1/{sr}':
        samples = int(a['duration_ts'])
    elif sr and dur:
        samples = round(dur * sr)
    lufs, lra, speak, tpeak = loudness(path)
    lead, trail = silences(path, dur)
    spf = sr / fps if sr else None
    frames = math.ceil(samples / spf - 1e-9) if samples and spf else None
    tags = dict(fmt.get('tags') or {})
    tags.update({f'stream:{k}': v for k, v in (a.get('tags') or {}).items()})
    flags = []
    if speak is not None and speak >= -0.1:
        flags.append('POSSIBLE CLIPPING')
    if spf and abs(spf - round(spf)) > 1e-9:
        flags.append('FRAME MATH')
    if n_audio > 1:
        flags.append(f'{n_audio} AUDIO STREAMS (measured the first)')
    return {
        'file': os.path.basename(path), 'sha256': sha256(path), 'bytes': os.path.getsize(path),
        'container': fmt.get('format_name'), 'codec': a.get('codec_name'),
        'sample_fmt': a.get('sample_fmt'), 'bits': int(a.get('bits_per_raw_sample') or a.get('bits_per_sample') or 0) or None,
        'sample_rate': sr, 'channels': a.get('channels'), 'layout': a.get('channel_layout'),
        'duration_s': round(dur, 3), 'samples_per_channel': samples,
        'integrated_lufs': lufs, 'lra_lu': lra, 'sample_peak_dbfs': speak, 'true_peak_dbtp': tpeak,
        'lead_silence_s': lead, 'trail_silence_s': trail, 'last_2s_mean_db': tail_level(path),
        'fps': fps, 'samples_per_frame': spf, 'frames': frames,
        'tags': tags, 'flags': flags,
    }


def fmt_num(x, unit=''):
    return 'not measured' if x is None else f'{x}{unit}'


def markdown(m, title):
    hms = lambda s: f'{int(s // 60):02d}:{s % 60:06.3f}'
    spf = m['samples_per_frame']
    spf_txt = (f"{int(spf):,}" if spf and spf == int(spf) else f"{spf:.3f} (not whole: say how frames are rounded)") if spf else 'not measured'
    tags = '; '.join(f'{k} = {v}' for k, v in m['tags'].items()) or 'none'
    nsamp = f"{m['samples_per_channel']:,}" if m['samples_per_channel'] else 'not measured'
    last = m['frames'] - 1 if m['frames'] else None
    lines = [
        f"## Master{(' · ' + title) if title else ''}",
        '',
        f"Measured [W] on the file itself by song_intake.py. The file is never edited or re-encoded.",
        '',
        '| Field | Value |', '|---|---|',
        f"| File | `{m['file']}` ({m['bytes']:,} bytes) |",
        f"| SHA-256 | `{m['sha256']}` |",
        f"| Format | {m['container']}, {m['codec']}, {m['sample_fmt']}{(', ' + str(m['bits']) + '-bit') if m['bits'] else ''} |",
        f"| Sample rate, channels | {m['sample_rate']:,} Hz, {m['channels']} ({m['layout'] or 'layout not tagged'}) |",
        f"| Duration | {m['duration_s']} s ({hms(m['duration_s'])}) |",
        f"| Samples per channel | {nsamp} |",
        f"| Integrated loudness | {fmt_num(m['integrated_lufs'], ' LUFS')}, range {fmt_num(m['lra_lu'], ' LU')} |",
        f"| Peaks | sample {fmt_num(m['sample_peak_dbfs'], ' dBFS')}, true {fmt_num(m['true_peak_dbtp'], ' dBTP')} |",
        f"| Silence below -50 dBFS | {m['lead_silence_s']} s at the head, {m['trail_silence_s']} s at the tail |",
        f"| Last two seconds | mean {fmt_num(m['last_2s_mean_db'], ' dB')} |",
        f"| Tags | {tags} |",
        f"| Flags | {', '.join(m['flags']) or 'none'} |",
        '',
        '## 03-review/analysis/CUES.md header',
        '',
        f"The master runs from 00:00.000 to {hms(m['duration_s'])}: {m['sample_rate']:,} Hz, {m['channels']} channels, "
        f"{nsamp} samples per channel, SHA-256 `{m['sha256']}`.",
        '',
        f"Picture plan: {m['fps']:g} fps constant. Frame 0 is sample 0. One frame spans {spf_txt} samples. "
        f"{fmt_num(m['frames'])} frames, numbered 0 to {fmt_num(last)}, exclusive OUT {fmt_num(m['frames'])}.",
        '',
        'Tag every time below [S] (the song service\'s estimate: its BPM, beat grid, word aligner) or [W] (measured on this',
        'WAV). Add a section "Listening checks I could not make" for every rest, held syllable or accent taken on trust.',
    ]
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('audio', help='the master WAV in 01-song/media/, or other supplied local audio')
    ap.add_argument('--fps', type=float, default=30.0, help='picture frame rate for the frame math (default 30)')
    ap.add_argument('--title', default='', help='a label for the block, such as "R3 take 2"')
    ap.add_argument('--json', action='store_true', help='print the measurements as JSON instead of Markdown')
    ap.add_argument('--out', help='also write the Markdown block to this file, inside the layout (for example 03-review/analysis/intake.md); new file beside it, then renamed')
    a = ap.parse_args()
    if not os.path.isfile(a.audio):
        sys.exit(f'not a file: {a.audio}')
    m = measure(a.audio, a.fps)
    text = json.dumps(m, indent=1, ensure_ascii=False) + '\n' if a.json else markdown(m, a.title)
    sys.stdout.write(text)
    if a.out:
        tmp = a.out + '.part'
        with open(tmp, 'w', encoding='utf-8') as fh:
            fh.write(markdown(m, a.title))
        os.replace(tmp, a.out)
    if 'POSSIBLE CLIPPING' in m['flags']:
        print('warning: possible clipping; check the peaks by ear before locking the master', file=sys.stderr)


if __name__ == '__main__':
    main()
