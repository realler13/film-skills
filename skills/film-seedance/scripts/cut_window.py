#!/usr/bin/env python3
"""cut_window.py: cut one take's audio window from a voice stem, ready to upload as @Audio1.

  python3 cut_window.py STEM.wav OUT.wav --start 35.62 --end 37.42
  python3 cut_window.py 01-song/out/stems/lead.wav 09-takes/seedance/media/S22-vocal-window.wav \\
      --start 35.62 --end 37.42 --prev-end 35.40 --next-start 37.47 --mp3
  python3 cut_window.py 01-song/out/stems/lead.wav 09-takes/seedance/media/S48-vocal-window.wav \\
      --start 88.26 --end 92.30 --duration 5 --json

Paths are those of film-project's layout, run from the film's root: whole-song stems are in 01-song/out/stems/, and a
window, an input sent to the supplier, goes in 09-takes/seedance/media/ as <ID>-vocal-window.wav (the name the take
plan's take.inputs.stem gives it).

STEM is the lead voice alone (a song's vocal stem, or a clean narration or interview recording). --start and --end
are the times, in seconds of the stem, where the take's own words begin and end (first word of the first line, last
sound of the last line). The script then follows the window recipe that the sung takes were made with:

  - the window opens LEAD_IN seconds (0.7) before the first word, so the mouth starts closed;
  - it runs a whole number of seconds: long enough to reach TAIL (0.9 s) past the last word, local defaults 4 to 15
    (or exactly --duration);
  - it is gated: silent outside this take's own words, with 20 ms fades, opening up to 0.07 s before the first word
    and closing up to 0.25 s after the last, and never reaching into a neighbouring line when --prev-end or
    --next-start say where one is (reduce padding to zero for a tight gap);
  - the file is exactly that long: 48 kHz, stereo, 16-bit WAV (and a 320 kb/s MP3 beside it with --mp3, for a site
    that refuses WAV).

It prints the window's start in stem time (w0: clip time = stem time - w0), its length, where the voice sits inside
it, and the voice's level, and writes OUT.json with the same numbers when --json is given. It refuses (exit code 2)
a stem that is silent in the gated span: a stem separator can write all-zero files and still exit 0. It warns when
the gate opens or closes inside sound, which usually means a line time is wrong or a neighbouring line touches.

Standard library, ffmpeg and ffprobe. It writes OUT (and OUT.json, OUT.mp3) beside their final names and renames them
into place; nothing else is written.

Method adapted from the Claudia kit (MIT, claudia.gallery), shotbook.gated().
"""
import argparse, array, json, math, os, shutil, subprocess, sys, wave

SR = 48000
FADE = 0.02


def die(msg, code=1):
    print(f"cut_window: {msg}", file=sys.stderr); sys.exit(code)


def decode(path, start, dur):
    """dur seconds of the stem from start (which may be negative, or run past the end): interleaved stereo int16,
    padded with silence to exactly dur seconds."""
    lead = max(0.0, -start); a = max(0.0, start); want = int(round(dur * SR)); pad = int(round(lead * SR))
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.6f}", "-t", f"{max(0.0, dur - lead):.6f}", "-i", path, "-map", "a:0",
                        "-ac", "2", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True)
    if r.returncode: die(f"ffmpeg could not read {path}: {r.stderr.decode(errors='replace')[:300]}")
    y = array.array("h"); y.frombytes(r.stdout[:len(r.stdout) // 4 * 4])
    if sys.byteorder == "big": y.byteswap()
    out = array.array("h", bytes(4 * pad)); out.extend(y[:max(0, (want - pad)) * 2])
    out.extend(array.array("h", bytes(2 * (want * 2 - len(out)))))
    return out


def stem_length(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: die(f"ffprobe could not read {path}: {r.stderr.strip()[:200]}")


def db(x):
    return 20 * math.log10(x / 32768 + 1e-7)


def levels(y, i0, i1):
    """peak and RMS in dBFS over frames [i0, i1) of interleaved stereo."""
    seg = y[2 * max(0, i0):2 * max(0, i1)]
    if not len(seg): return -140.0, -140.0
    peak = max(max(seg), -min(seg)); rms = math.sqrt(sum(v * v for v in seg) / len(seg))
    return db(peak), db(rms)


def frames_db(y, hop=480):
    """RMS in dBFS per 10 ms frame (both channels together)."""
    out = []
    for i in range(0, len(y) // 2 - hop + 1, hop):
        seg = y[2 * i:2 * (i + hop)]; out.append(db(math.sqrt(sum(v * v for v in seg) / len(seg))))
    return out


def replace_into(tmp, dst):
    os.replace(tmp, dst)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("stem", help="the voice alone: a vocal stem from 01-song/out/stems/ or a clean voice recording (any format ffmpeg reads)")
    ap.add_argument("out", help="the window to write, a .wav path: 09-takes/seedance/media/<ID>-vocal-window.wav")
    ap.add_argument("--start", type=float, required=True, help="where this take's first word begins, in seconds of the stem")
    ap.add_argument("--end", type=float, required=True, help="where this take's last word ends, in seconds of the stem")
    ap.add_argument("--lead-in", type=float, default=0.7, help="silence before the first word (default 0.7; 0.5 to 1.0 copied best)")
    ap.add_argument("--tail", type=float, default=0.9, help="room after the last word when the length is chosen (default 0.9)")
    ap.add_argument("--duration", type=int, help="the take's length in whole seconds (default: the shortest of 4 to 15 that fits)")
    ap.add_argument("--min", type=int, default=4, dest="lo", help="local window minimum in seconds (default 4)")
    ap.add_argument("--max", type=int, default=15, dest="hi", help="local window maximum in seconds (default 15)")
    ap.add_argument("--prev-end", type=float, help="where the line before this take's words ends, if it is close")
    ap.add_argument("--next-start", type=float, help="where the line after this take's words begins, if it is close")
    ap.add_argument("--no-gate", action="store_true", help="keep everything in the window (only when no other line falls inside it)")
    ap.add_argument("--mp3", action="store_true", help="also write OUT with .mp3, 320 kb/s")
    ap.add_argument("--json", action="store_true", help="also write OUT.json with the numbers printed")
    ap.add_argument("--force", action="store_true", help="write even when a check that would refuse fails (never for a silent stem)")
    o = ap.parse_args(argv)

    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool): die(f"{tool} is not on PATH")
    if not os.path.isfile(o.stem): die(f"no such file: {o.stem}")
    if not o.out.lower().endswith(".wav"): die("OUT must end in .wav")
    if o.end <= o.start: die("--end must be after --start")
    if not o.no_gate and ((o.prev_end is not None and o.prev_end > o.start)
                          or (o.next_start is not None and o.next_start < o.end)):
        die("the words overlap a neighbour. Check the times or isolate the voice first")
    if not 0 <= o.lead_in <= 3: die("--lead-in must be between 0 and 3 seconds")
    total = stem_length(o.stem)
    if o.start >= total: die(f"--start {o.start} is past the end of the stem ({total:.2f} s)")

    w0 = round(o.start - o.lead_in, 3)
    need = o.end - w0 + o.tail
    D = o.duration if o.duration else max(o.lo, math.ceil(need - 1e-6))
    problems = []
    if not o.lo <= D <= o.hi:
        problems.append(f"the window would be {D} s: keep a take to {o.lo}-{o.hi} whole seconds (split the lines over two takes)")
    if o.duration and o.end - w0 > D:
        problems.append(f"--duration {D} ends {o.end - w0 - D:.2f} s before the last word: the lips will be closed on it")
    if not 0.5 <= o.lead_in <= 1.0:
        print(f"warning: a lead-in of {o.lead_in} s; 0.5 to 1.0 s copied best (0.26 s lost first words, 1.6 s lost the copy)", file=sys.stderr)
    if problems and not o.force:
        die("; ".join(problems) + " (--force writes it anyway)")
    for p in problems: print("warning: " + p, file=sys.stderr)

    # the gate, in stem time: a little before the first word, a little after the last, never into a neighbour
    if o.no_gate:
        a, b = w0, w0 + D
    else:
        pre = 0.07 if o.prev_end is None else min(0.07, max(0.0, o.start - o.prev_end - 0.01))
        post = 0.25 if o.next_start is None else min(0.25, max(0.0, o.next_start - o.end - 0.02))
        a, b = max(w0, o.start - pre), min(w0 + D, o.end + post)

    y = decode(o.stem, w0, D); n = D * SR
    i0, i1, r = int(round((a - w0) * SR)), int(round((b - w0) * SR)), int(FADE * SR)
    i0, i1 = max(0, i0), min(n, i1)
    raw = frames_db(y)                                    # the stem in the window, before gating
    if not o.no_gate:
        for i in range(0, i0): y[2 * i] = y[2 * i + 1] = 0
        for i in range(i1, n): y[2 * i] = y[2 * i + 1] = 0
        for k in range(min(r, i1 - i0)):
            g = 0.5 - 0.5 * math.cos(math.pi * k / r)
            for i in (i0 + k, i1 - 1 - k):
                y[2 * i] = int(y[2 * i] * g); y[2 * i + 1] = int(y[2 * i + 1] * g)

    peak, rms = levels(y, i0, i1)
    if peak < -60:
        die(f"the stem is silent between {a:.2f} and {b:.2f} s (peak {peak:.1f} dBFS): check the stem's level "
            f"(ffmpeg -i STEM -af volumedetect -f null -) and the line times; nothing written", 2)
    gated = frames_db(y); loud = sorted(v for v in gated if v > -60)
    ref = loud[int(0.95 * (len(loud) - 1))] if loud else -20.0   # the working loudness: the 95th percentile of sounding frames
    on = [k for k, v in enumerate(gated) if v > max(-60, max(gated) - 21)]
    voice = (round(on[0] / 100, 2), round(on[-1] / 100 + 0.01, 2)) if on else (None, None)
    warns = []
    if not o.no_gate:
        f0, f1 = int((a - w0) * 100), int((b - w0) * 100)
        if max(raw[max(0, f0 - 6):f0 + 1] or [-140]) > ref - 18 and (o.prev_end is None or o.start - o.prev_end > 0.15):
            warns.append(f"the gate opens at {a:.2f} s inside sound: the first word may be clipped, or --start is late")
        if max(raw[f1:f1 + 6] or [-140]) > ref - 18 and (o.next_start is None or o.next_start - o.end > 0.15):
            warns.append(f"the gate closes at {b:.2f} s inside sound: the last word may be clipped, or --end is early")
    if voice[0] is not None and voice[0] < 0.5: warns.append(f"the voice starts {voice[0]:.2f} s into the window: under 0.5 s loses first words")
    if peak < -30: warns.append(f"the voice is quiet (peak {peak:.1f} dBFS): check it is the right stem")

    tmp = o.out + ".part"
    os.makedirs(os.path.dirname(os.path.abspath(o.out)), exist_ok=True)
    with wave.open(tmp, "wb") as f:
        f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR)
        if sys.byteorder == "big": y.byteswap()
        f.writeframes(y.tobytes())
    replace_into(tmp, o.out)
    info = dict(stem=os.path.basename(o.stem), w0=w0, duration=D, lead_in=o.lead_in, words=[o.start, o.end],
                gate=None if o.no_gate else [round(a, 3), round(b, 3)], voice_in_window=list(voice),
                peak_db=round(peak, 1), rms_db=round(rms, 1), sample_rate=SR, channels=2, warnings=warns)
    if o.mp3:
        mp3 = o.out[:-4] + ".mp3"; part = mp3[:-4] + ".part.mp3"
        r2 = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", o.out, "-c:a", "libmp3lame", "-b:a", "320k", part], capture_output=True)
        if r2.returncode: die(f"ffmpeg could not write the MP3: {r2.stderr.decode(errors='replace')[:300]}")
        replace_into(part, mp3); info["mp3"] = os.path.basename(mp3)
    if o.json:
        with open(o.out + ".json.part", "w") as f: json.dump(info, f, indent=1); f.write("\n")
        replace_into(o.out + ".json.part", o.out + ".json")

    print(f"{o.out}: window from {w0:.2f} s of the stem, {D} s exactly (clip time = stem time - {w0:.2f})")
    print(f"  words {o.start:.2f}-{o.end:.2f} s; " + ("not gated" if o.no_gate else f"gate {a:.2f}-{b:.2f} s, 20 ms fades")
          + (f"; voice at {voice[0]:.2f}-{voice[1]:.2f} s of the window" if voice[0] is not None else ""))
    print(f"  level in the gate: peak {peak:.1f} dBFS, RMS {rms:.1f} dBFS")
    for w in warns: print("  warning: " + w)


if __name__ == "__main__":
    main()
