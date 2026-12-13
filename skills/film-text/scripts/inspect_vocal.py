#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# dependencies = ["numpy", "matplotlib"]
# ///
"""Look at a stretch of a voice on the film clock: band levels in a table, and a spectrogram with the word
times of a cards file drawn on it. The instrument behind a hand-fixed word time.

  python3 inspect_vocal.py VOCALS.wav 1160 1190 OUT.png --fps 30 --offset 57 --cards cards.json
  python3 inspect_vocal.py FILM.mp4 5195 5330 OUT.png --fps 30          the film's own mix
  python3 inspect_vocal.py VOCALS.wav 1174 1181 --fps 30 --step 0.25    table only, finer steps

Layout (film-project, references/layout.md): the vocal stem is under 01-song/out/stems/, the cards are
src/vfx/data/cards.json; write OUT.png to scratch outside the project.

AUDIO is any file ffmpeg can read: best an isolated vocal stem, or the film itself for a spoken line.
FIRST and LAST are film frames (zero-based, fractions allowed). --offset is the film frame on which the
audio's first sample falls: 0 for the film's own sound, the song's start frame for a stem of the song.

How to read it. A stop (b, d, g, p, t, k) shows as a gap and then a burst in every band at once. s and sh
show as energy above 3.5 kHz with a high zero-crossing rate. A vowel shows as strong bands below 3.5 kHz
with a low one. Read a word's onset where its first sound leaves the level of what came before. When the
opening consonant runs ahead of the vowel, note both: the word's "in" belongs on the voiced onset (it sits
on the beat), and the earlier consonant is a "lead" that a typed-on word may start from.

Write what you read into the word clock's hand-fix file with the evidence in words (the frame of the gap,
the burst, the vowel), so the next reader can check it without repeating the pass.

Reads only. Needs ffmpeg on PATH, numpy and matplotlib (or `uv run`). Generalised from the vocal inspector of the music video "Arch, by the
Way" (film 1 in this skill's notes).
"""
import argparse
import json
import subprocess
import sys

SR = 48000
PAD = 4096                # samples read either side of the range, so edge windows are whole

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("audio", help="a stem, a mix, or a film file (anything ffmpeg reads)")
parser.add_argument("first", type=float, help="first film frame")
parser.add_argument("last", type=float, help="last film frame")
parser.add_argument("png", nargs="?", help="where to write the spectrogram (omit for the table only)")
parser.add_argument("--fps", type=float, required=True, help="the film's frame rate")
parser.add_argument("--offset", type=float, default=0.0, help="film frame of the audio's first sample (default 0)")
parser.add_argument("--cards", help="a cards file whose word ins are drawn on the spectrogram")
parser.add_argument("--step", type=float, default=0.5, help="frames between table rows (default 0.5)")
parser.add_argument("--stream", default="0:a:0", help="which stream of the file to read (default 0:a:0)")
args = parser.parse_args()
try:
    import numpy as np
except ImportError as exc:
    parser.error(f"Install NumPy to inspect audio ({exc})")
if args.last <= args.first:
    parser.error("last must be after first")
FPS = args.fps


def load():
    """Mono samples covering the range plus PAD, and the film frame of sample 0."""
    start = max(0, int(round((args.first - args.offset) / FPS * SR)) - PAD)
    count = int((args.last - args.first) / FPS * SR) + 2 * PAD
    try:
        raw = subprocess.run(
            ["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{start / SR:.6f}", "-t", f"{count / SR:.6f}",
             "-i", args.audio, "-map", args.stream, "-ac", "1", "-ar", str(SR), "-f", "s16le", "pipe:1"],
            stdout=subprocess.PIPE, check=True).stdout
    except FileNotFoundError:
        sys.exit("inspect_vocal: ffmpeg is not on PATH")
    except subprocess.CalledProcessError:
        sys.exit(f"inspect_vocal: ffmpeg could not read {args.audio}")
    samples = np.frombuffer(raw, "<i2").astype(np.float64) / 32768
    if len(samples) < 1024:
        sys.exit("inspect_vocal: no sound in that range (check FIRST, LAST and --offset)")
    return samples, start / SR * FPS + args.offset


audio, frame0 = load()
at = lambda frame: int(round((frame - frame0) / FPS * SR))      # sample index of a film frame

# Table: 8 ms windows, so a stop burst is not smeared across a frame.
N = 384
BANDS = [(0, 500), (500, 1500), (1500, 3500), (3500, 6000), (6000, 12000)]
window = np.hanning(N)
freqs = np.fft.rfftfreq(N, 1 / SR)
print(f"{args.audio}, film frames {args.first:g}-{args.last:g} at {FPS:g} fps; levels in dB (relative), zcr in crossings a second")
print("frame      " + "  ".join(f"{lo}-{hi}".rjust(10) for lo, hi in BANDS) + "     total     zcr")
frame = args.first
while frame <= args.last + 1e-9:
    centre = at(frame)
    x = audio[max(0, centre - N // 2): centre + N // 2]
    if len(x) == N:
        power = np.abs(np.fft.rfft(x * window)) ** 2
        levels = [10 * np.log10(power[(freqs >= lo) & (freqs < hi)].sum() + 1e-12) for lo, hi in BANDS]
        zcr = np.mean(np.abs(np.diff(np.sign(x))) > 0) * SR / 2
        print(f"{frame:8.2f}   " + "  ".join(f"{v:10.1f}" for v in levels) + f"  {10 * np.log10(power.sum() + 1e-12):8.1f}  {zcr:6.0f}")
    frame += args.step

if args.png:
    try:
        import matplotlib
    except ImportError:
        sys.exit("inspect_vocal: --png needs matplotlib (pip install matplotlib, or run with uv run); the table above is complete")
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    nfft, hop = 1024, 120
    starts = np.arange(0, len(audio) - nfft, hop)
    spec = np.abs(np.array([np.fft.rfft(audio[i:i + nfft] * np.hanning(nfft)) for i in starts])).T
    f_axis = np.fft.rfftfreq(nfft, 1 / SR)
    t_axis = frame0 + (starts + nfft / 2) / SR * FPS
    db = 20 * np.log10(spec + 1e-6)
    keep = f_axis <= 8000
    fig, (top, bottom) = plt.subplots(2, 1, figsize=(20, 9), sharex=True, gridspec_kw={"height_ratios": [3.2, 1]})
    top.imshow(db[keep], origin="lower", aspect="auto", extent=[t_axis[0], t_axis[-1], 0, 8000], cmap="magma",
               vmin=db.max() - 72, vmax=db.max() - 4)

    # Level traces from 5 ms windows: everything, and the part above 3.5 kHz where consonants live.
    n2, h2 = 256, 60
    st2 = np.arange(0, len(audio) - n2, h2)
    s2 = np.abs(np.array([np.fft.rfft(audio[i:i + n2] * np.hanning(n2)) for i in st2])).T
    f2 = np.fft.rfftfreq(n2, 1 / SR)
    t2 = frame0 + (st2 + n2 / 2) / SR * FPS
    full = 20 * np.log10(np.sqrt((s2 ** 2).sum(axis=0)) + 1e-6)
    high = 20 * np.log10(np.sqrt((s2[f2 > 3500] ** 2).sum(axis=0)) + 1e-6)
    bottom.plot(t2, full - full.max(), lw=0.9, label="level, all bands (dB below the peak in view)")
    bottom.plot(t2, high - full.max(), lw=0.9, label="above 3.5 kHz")
    bottom.set_ylim(-70, 3)
    bottom.legend(loc="lower right", fontsize=8)
    bottom.grid(alpha=0.25)

    # Word ins from the cards as labelled lines; a dotted stub at the bottom marks each word's out.
    shown = 0
    if args.cards:
        with open(args.cards, encoding="utf-8") as fh:
            cards = json.load(fh)["cards"]
        for card in cards:
            for word in (w for row in card["rows"] for w in row):
                if args.first - 2 <= word["in"] <= args.last + 2:
                    top.axvline(word["in"], color="white", lw=1.3)
                    bottom.axvline(word["in"], color="black", lw=1.3)
                    top.text(word["in"] + 0.15, 7650 - 420 * (shown % 3), f"{word['t']} {word['in']}", color="white", fontsize=10,
                             fontweight="bold", clip_on=True, bbox=dict(facecolor="black", alpha=0.55, pad=1, lw=0))
                    top.plot([word["out"], word["out"]], [0, 350], color="white", lw=1, ls=":")
                    shown += 1
    lo, hi = int(np.ceil(args.first)), int(np.floor(args.last))
    for axis in (top, bottom):
        for f in range(lo, hi + 1):
            axis.axvline(f, color="white" if axis is top else "gray", lw=0.25 if f % 5 else 0.7, alpha=0.3 if f % 5 else 0.6)
    every = max(1, (hi - lo) // 70)
    bottom.set_xticks(range(lo, hi + 1, every))
    bottom.tick_params(axis="x", labelrotation=90, labelsize=8)
    top.set_xlim(args.first, args.last)
    top.set_ylabel("Hz")
    title = f"film frames {args.first:g}-{args.last:g} at {FPS:g} fps"
    if args.cards:
        title += "   white lines: word ins in the cards file (dotted stub: the word's out)"
    top.set_title(title)
    plt.tight_layout()
    plt.savefig(args.png, dpi=90)
    print("wrote", args.png)
