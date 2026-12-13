#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12,<3.14"
# dependencies = ["numpy", "librosa", "matplotlib"]
# ///
"""Vocal profile: where the sung melody sits, how far the chorus lifts above the verse, how long notes are held.
Compares one or more songs (a reference hit first, then the candidates) from their separated vocal stems.

  python3 vocal_profile.py "Reference=ref-vocals.wav,ref-mix.wav" "R3 take 1=vocals.wav,mix.wav" \\
      --spans "Reference=verse:11-34,chorus:35.7-57" --spans "R3 take 1=verse:10-40,chorus:48.3-62" [--tempo]

Each song is LABEL=VOCALS.wav[,MIX.wav]. VOCALS is a vocal stem (film-takes/scripts/separate_stems.sh, Demucs
htdemucs two stems); MIX, optional, is the full song and adds loudness, the strongest pitch class and, with
--tempo, librosa's tempo estimate. --spans names the sections of one song in seconds, from the song service's
aligned lyrics [S] or by ear: any names, but "verse" and "chorus" give the lift (chorus median minus verse median,
in semitones) and the pass mark (default 7). Run from the film root, the output goes to a new folder
01-song/out/vocal-profile-YYYYMMDD-HHMM/ (film-project's numbered-v1 layout); --out names another new folder.

Writes, into the output folder (never into an existing non-empty one):
  profiles.json   every number below, per song
  NN-<label>.png  sung pitch (MIDI) over time, the five longest holds in yellow, the spans shaded, a line at each
                  section's median; loudness under it when a mix was given
  compare.png     every song stacked on the same pitch scale, the first song on top: the picture to read
Prints a Markdown table for the diagnosis (or JSON with --json).

What each number is ([W]: measured here, on the files given):
  first_voice_s      start of the first voiced run of 0.5 s or more (is the voice in by 0:05?)
  range_st           5th to 95th percentile of sung pitch over the whole song. A weak number: stray dots (octave
                     errors, synth bleed in the stem) inflate it. On 4 Dec 2026 a flat take scored 19.3 against
                     the reference's 17.2. Read the lift and the chart instead.
  band_spread_st     80th minus 20th percentile of the medians of 5-s windows: high when some parts of the song
                     sit clearly higher than others, low when the whole song sits in one band. No spans needed.
  sections           median pitch (MIDI and note name) and seconds voiced per span name
  lift_st, pass      chorus median minus verse median; pass when lift_st >= --pass-mark
  movement_st_per_s  mean pitch change between voiced frames, per second
  distinct_notes     pitch classes holding more than 2% of voiced frames
  longest_holds      runs that stay within 0.6 semitone of their median for 0.4 s or more
  windows            per --window seconds (default 20): range, median, voiced share
  loudness_spread_db (mix) 90th minus 10th percentile of loudness in dB
  pitch_class_first_third / _last_third (mix) the strongest chroma bin: a hint at the key, not a key
  tempo_bpm          (mix, --tempo) librosa's beat tracker. It can only return 60*22050/512/n BPM: 129.2, 123.0,
                     117.5, 112.3 ... so it is a coarse grid. A tempo the project measured beats it.

Pitch: librosa pYIN, 22050 Hz, hop 256, fmin 110 Hz and fmax 1000 Hz by default (a low male lead needs
--fmin 70). Voiced runs shorter than --min-run (0.1 s) are dropped as stray dots.

A stem and a mix whose lengths differ by more than 1 s get a warning: they are probably not the same take (a
draft's stem beside the final mix, for example), and the loudness and pitch-class columns then describe another
file.

Exit 0; 1 when a file is missing or is not audio, or a stem is nearly unvoiced (under 5% voiced: check it with
film-takes/scripts/stem_level.py); 2 on bad arguments or an output folder that is not empty. Heavy on memory for long songs: run under a cap
(systemd-run --user --scope -p MemoryMax=8G ...). Needs NumPy, librosa and Matplotlib in the Python environment.
"""
import argparse, json, os, re, sys, time

SR, HOP = 22050, 256
NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def note(m):
    m = int(round(m))
    return f"{NAMES[m % 12]}{m // 12 - 1}"


def bad(msg):
    print(msg, file=sys.stderr)
    sys.exit(2)


def parse_item(s):
    if "=" not in s:
        bad(f"bad song '{s}': write LABEL=VOCALS.wav[,MIX.wav]")
    label, files = s.split("=", 1)
    parts = [p for p in files.split(",") if p]
    if not label.strip() or not 1 <= len(parts) <= 2:
        bad(f"bad song '{s}': write LABEL=VOCALS.wav[,MIX.wav]")
    return label.strip(), parts[0], (parts[1] if len(parts) > 1 else None)


def parse_spans(values):
    out = {}
    for v in values or []:
        if "=" not in v:
            bad(f"bad --spans '{v}': write LABEL=name:A-B,name:A-B")
        label, rest = v.split("=", 1)
        spans = []
        for part in rest.split(","):
            m = re.fullmatch(r"\s*([A-Za-z][\w-]*)\s*:\s*([\d.]+)\s*-\s*([\d.]+)\s*", part)
            if not m or float(m.group(3)) <= float(m.group(2)):
                bad(f"bad span '{part}' in --spans '{v}': write name:START-END in seconds")
            spans.append((m.group(1).lower(), float(m.group(2)), float(m.group(3))))
        out.setdefault(label.strip(), []).extend(spans)
    return out


def drop_short(ok, min_frames):
    import numpy as np
    ok = ok.copy()
    i, n = 0, len(ok)
    while i < n:
        if not ok[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and ok[j + 1]:
            j += 1
        if j - i + 1 < min_frames:
            ok[i:j + 1] = False
        i = j + 1
    return ok


def holds_of(midi, ok, t):
    import numpy as np
    out, i, n = [], 0, len(midi)
    while i < n:
        if not ok[i]:
            i += 1
            continue
        j = i
        while j + 1 < n and ok[j + 1] and abs(midi[j + 1] - np.median(midi[i:j + 2])) <= 0.6:
            j += 1
        dur = (j - i + 1) * HOP / SR
        if dur >= 0.4:
            out.append({"t": round(float(t[i]), 2), "dur": round(dur, 2), "note": note(float(np.median(midi[i:j + 1])))})
        i = j + 1
    return sorted(out, key=lambda h: -h["dur"])


def profile(label, vocals, mix, spans, a):
    import numpy as np, librosa
    y, _ = librosa.load(vocals, sr=SR, mono=True)
    f0, voiced, _ = librosa.pyin(y, fmin=a.fmin, fmax=a.fmax, sr=SR, hop_length=HOP, frame_length=2048)
    t = librosa.times_like(f0, sr=SR, hop_length=HOP)
    midi = librosa.hz_to_midi(f0)
    ok = voiced & np.isfinite(midi)
    ok = drop_short(ok, max(1, int(round(a.min_run * SR / HOP))))
    m = midi[ok]
    res = {"label": label, "vocals": os.path.basename(vocals), "mix": os.path.basename(mix) if mix else None,
           "duration_s": round(len(y) / SR, 1), "voiced_pct": round(100 * float(ok.mean()), 1)}
    # first voiced run of 0.5 s or more
    need, run, first = int(0.5 * SR / HOP), 0, None
    for k, v in enumerate(ok):
        run = run + 1 if v else 0
        if run >= need:
            first = float(t[k - need + 1])
            break
    res["first_voice_s"] = round(first, 2) if first is not None else None
    res["range_st"] = round(float(np.percentile(m, 95) - np.percentile(m, 5)), 1) if m.size else 0.0
    # band spread from 5-s window medians (windows with at least 1 s voiced)
    meds = []
    for s in np.arange(0, t[-1], 5.0):
        sel = ok & (t >= s) & (t < s + 5)
        if sel.sum() * HOP / SR >= 1.0:
            meds.append(float(np.median(midi[sel])))
    res["band_spread_st"] = round(float(np.percentile(meds, 80) - np.percentile(meds, 20)), 1) if len(meds) >= 3 else None
    # sections
    secs = {}
    for name, s0, s1 in spans:
        sel = ok & (t >= s0) & (t < s1)
        d = secs.setdefault(name, {"spans": [], "_vals": []})
        d["spans"].append([s0, s1])
        d["_vals"].extend(midi[sel].tolist())
    for name, d in secs.items():
        vals = np.array(d.pop("_vals"))
        d["voiced_s"] = round(len(vals) * HOP / SR, 1)
        d["median_midi"] = round(float(np.median(vals)), 1) if vals.size else None
        d["median_note"] = note(float(np.median(vals))) if vals.size else None
    res["sections"] = secs
    v, c = secs.get("verse", {}).get("median_midi"), secs.get("chorus", {}).get("median_midi")
    res["lift_st"] = round(c - v, 1) if v is not None and c is not None else None
    res["pass"] = (res["lift_st"] >= a.pass_mark) if res["lift_st"] is not None else None
    d = np.abs(np.diff(midi))
    dv = ok[1:] & ok[:-1]
    res["movement_st_per_s"] = round(float(np.mean(d[dv]) * SR / HOP), 1) if dv.any() else 0.0
    pcs = np.bincount(np.round(m).astype(int) % 12, minlength=12) if m.size else np.zeros(12)
    res["distinct_notes"] = int((pcs > 0.02 * pcs.sum()).sum()) if m.size else 0
    holds = holds_of(midi, ok, t)
    res["longest_holds"] = holds[:8]
    win = []
    for s in np.arange(0, t[-1], a.window):
        sel = ok & (t >= s) & (t < s + a.window)
        mm = midi[sel]
        allf = ((t >= s) & (t < s + a.window)).sum()
        win.append({"start": round(float(s), 1),
                    "range_st": round(float(np.percentile(mm, 95) - np.percentile(mm, 5)), 1) if mm.size > 40 else None,
                    "median_midi": round(float(np.median(mm)), 1) if mm.size > 40 else None,
                    "voiced_pct": round(100 * float(sel.sum()) / max(1, int(allf)))})
    res["windows"] = win
    tr = db = None
    if mix:
        ym, _ = librosa.load(mix, sr=SR, mono=True)
        rms = librosa.feature.rms(y=ym, hop_length=2048)[0]
        tr = librosa.times_like(rms, sr=SR, hop_length=2048)
        db = librosa.amplitude_to_db(rms, ref=np.max)
        if abs(len(ym) - len(y)) / SR > 1.0:
            print(f"{label}: the stem is {len(y) / SR:.1f} s and the mix {len(ym) / SR:.1f} s; are they the same take?",
                  file=sys.stderr)
            res["length_mismatch_s"] = round((len(ym) - len(y)) / SR, 1)
        res["loudness_spread_db"] = round(float(np.percentile(db, 90) - np.percentile(db, 10)), 1)
        chroma = librosa.feature.chroma_cqt(y=ym, sr=SR, hop_length=4096)
        third = max(1, chroma.shape[1] // 3)
        res["pitch_class_first_third"] = NAMES[int(chroma[:, :third].mean(1).argmax())]
        res["pitch_class_last_third"] = NAMES[int(chroma[:, -third:].mean(1).argmax())]
        if a.tempo:
            tempo, _ = librosa.beat.beat_track(y=ym, sr=SR, hop_length=512)
            bpm = float(np.atleast_1d(tempo)[0])
            unit = 60 * SR / 512
            lag = max(2, round(unit / bpm)) if bpm > 0 else 0
            res["tempo_bpm"] = round(bpm, 1)
            res["tempo_grid_neighbours"] = [round(unit / (lag + 1), 1), round(unit / (lag - 1), 1)] if lag else None
    return res, (t, midi, ok, holds, tr, db)


def draw(ax, res, data, ylim):
    t, midi, ok, holds, _, _ = data
    colours = {"verse": "#3b7dd8", "chorus": "#e08a1e"}
    for name, d in res["sections"].items():
        col = colours.get(name, "#8e8e8e")
        for s0, s1 in d["spans"]:
            ax.axvspan(s0, s1, color=col, alpha=0.12)
            if d["median_midi"] is not None:
                ax.hlines(d["median_midi"], s0, s1, colors=col, linewidth=2)
    for h in holds[:5]:
        ax.axvspan(h["t"], h["t"] + h["dur"], color="#f1c40f", alpha=0.35)
    ax.plot(t[ok], midi[ok], ".", ms=1.2, color="#c0392b")
    ax.set_ylim(*ylim)
    ax.set_ylabel("sung pitch (MIDI)")
    lift = f", lift {res['lift_st']:+.1f} st" if res["lift_st"] is not None else ""
    spread = f", band spread {res['band_spread_st']} st" if res["band_spread_st"] is not None else ""
    ax.set_title(f"{res['label']}: range {res['range_st']} st{spread}{lift}", fontsize=10)
    ax.grid(alpha=0.3)


def table(rows, pass_mark):
    head = ("| Song | Length s | Voice in s | Verse | Chorus | Lift st | Pass (>= %g) | Band spread st | Range st "
            "| Longest hold | Pitch class (first, last third) | Tempo [W, coarse] |" % pass_mark)
    out = [head, "|" + "---|" * 12]
    for r in rows:
        s = r["sections"]
        vs = s.get("verse", {})
        cs = s.get("chorus", {})
        h = r["longest_holds"][0] if r["longest_holds"] else None
        out.append("| {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} | {} |".format(
            r["label"], r["duration_s"], r["first_voice_s"] if r["first_voice_s"] is not None else "none",
            f"{vs['median_note']} ({vs['median_midi']})" if vs.get("median_midi") is not None else "no span",
            f"{cs['median_note']} ({cs['median_midi']})" if cs.get("median_midi") is not None else "no span",
            f"{r['lift_st']:+.1f}" if r["lift_st"] is not None else "n/a",
            {True: "yes", False: "NO", None: "n/a"}[r["pass"]],
            r["band_spread_st"] if r["band_spread_st"] is not None else "n/a", r["range_st"],
            f"{h['dur']} s {h['note']} at {h['t']} s" if h else "none",
            f"{r['pitch_class_first_third']}, {r['pitch_class_last_third']}" if r.get("pitch_class_first_third") else "no mix",
            r.get("tempo_bpm", "not run")))
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("songs", nargs="+", metavar="LABEL=VOCALS.wav[,MIX.wav]")
    ap.add_argument("--spans", action="append", metavar="LABEL=name:A-B,...", help="sections in seconds; repeatable")
    ap.add_argument("--out", help="a new output folder (default 01-song/out/vocal-profile-YYYYMMDD-HHMM)")
    ap.add_argument("--pass-mark", type=float, default=7.0, help="lift in semitones a chorus must reach (default 7)")
    ap.add_argument("--window", type=float, default=20.0, help="window length in seconds for the windows list (20)")
    ap.add_argument("--min-run", type=float, default=0.1, help="drop voiced runs shorter than this, in seconds (0.1)")
    ap.add_argument("--fmin", type=float, default=110.0, help="lowest pitch searched in Hz (110; 70 for a low male lead)")
    ap.add_argument("--fmax", type=float, default=1000.0, help="highest pitch searched in Hz (1000)")
    ap.add_argument("--tempo", action="store_true", help="also run librosa's beat tracker on each mix (coarse)")
    ap.add_argument("--json", action="store_true", help="print JSON instead of the Markdown table")
    a = ap.parse_args()

    items = [parse_item(s) for s in a.songs]
    spans = parse_spans(a.spans)
    unknown = set(spans) - {i[0] for i in items}
    if unknown:
        bad(f"--spans names a label that is not a song: {', '.join(sorted(unknown))}")
    missing = [p for _, v, m in items for p in (v, m) if p and not os.path.isfile(p)]
    if missing:
        print("not found: " + ", ".join(missing), file=sys.stderr)
        sys.exit(1)
    # A refused download can be saved under an audio name: on 4 Dec 2026 a 403 from the song service's CDN left a
    # 146-byte XML error called .mp3. Check size and the first bytes before measuring.
    for p in [p for _, v, m in items for p in (v, m) if p]:
        with open(p, "rb") as f:
            head = f.read(64).lstrip()
        if os.path.getsize(p) < 10000 or head.startswith((b"<", b"{")):
            print(f"not audio: {p} ({os.path.getsize(p)} bytes, starts {head[:20]!r}); a refused download?",
                  file=sys.stderr)
            sys.exit(1)
    out = a.out or os.path.join("01-song", "out", time.strftime("vocal-profile-%Y%m%d-%H%M"))
    if os.path.isdir(out) and os.listdir(out):
        bad(f"{out} exists and is not empty; nothing in an out/ folder is overwritten: give a new --out")

    import numpy as np, matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(out, exist_ok=True)
    rows, datas, status = [], [], 0
    for label, v, m in items:
        print(f"measuring {label} ...", file=sys.stderr)
        r, d = profile(label, v, m, spans.get(label, []), a)
        if r["voiced_pct"] < 5:
            print(f"{label}: only {r['voiced_pct']}% voiced; is {v} a vocal stem, and is it silent?", file=sys.stderr)
            status = 1
        rows.append(r)
        datas.append(d)
    allm = np.concatenate([d[1][d[2]] for d in datas if d[2].any()]) if any(d[2].any() for d in datas) else np.array([60.0])
    ylim = (float(np.floor(np.percentile(allm, 1))) - 2, float(np.ceil(np.percentile(allm, 99))) + 2)

    def save(fig, name):
        path = os.path.join(out, name)
        tmp = path + ".part.png"
        fig.savefig(tmp, dpi=90)
        plt.close(fig)
        os.replace(tmp, path)

    for n, (r, d) in enumerate(zip(rows, datas), 1):
        mix = d[4] is not None
        fig, ax = plt.subplots(2 if mix else 1, 1, figsize=(16, 6 if mix else 3.5), sharex=True, squeeze=False)
        draw(ax[0][0], r, d, ylim)
        if mix:
            ax[1][0].plot(d[4], d[5], color="#2c3e50")
            ax[1][0].set_ylabel("loudness dB")
            ax[1][0].grid(alpha=0.3)
        ax[-1][0].set_xlabel("seconds")
        fig.tight_layout()
        save(fig, f"{n:02d}-" + re.sub(r"[^A-Za-z0-9._-]+", "_", r["label"]) + ".png")   # numbered: no two labels collide
    fig, ax = plt.subplots(len(rows), 1, figsize=(16, 3.2 * len(rows)), squeeze=False)
    for i, (r, d) in enumerate(zip(rows, datas)):
        draw(ax[i][0], r, d, ylim)
    ax[-1][0].set_xlabel("seconds")
    fig.tight_layout()
    save(fig, "compare.png")
    jpath = os.path.join(out, "profiles.json")
    with open(jpath + ".part", "w", encoding="utf-8") as f:
        json.dump({"tool": "film-hook vocal_profile.py", "pass_mark_st": a.pass_mark, "fmin": a.fmin, "fmax": a.fmax,
                   "min_run_s": a.min_run, "songs": rows}, f, indent=1)
    os.replace(jpath + ".part", jpath)
    if a.json:
        print(json.dumps(rows, indent=1))
    else:
        print(table(rows, a.pass_mark))
        print(f"\nwritten: {out}/profiles.json, compare.png and one PNG per song. Look at compare.png before quoting a number.")
    sys.exit(status)


if __name__ == "__main__":
    main()
