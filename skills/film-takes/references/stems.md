# Stems: getting the voice alone, and proving it is there

Sync is measured against the voice, not the mix. Everything in `line-table.md` and
`lip-sync.md` starts from a clean lead-vocal (or dialogue) stem.

## 1. Where a stem comes from, best first

1. **The source's own stem export.** A music service's own lead-vocal stem lines up with
   the song to the sample (Claudia films, with Suno). A film shoot's lavalier track is the
   same idea.
2. **A separation with Demucs**, when there is no export.
3. A hosted separator when the machine cannot run Demucs (for example a connected
   provider's stem-separation tool; not tested for this skill). Check its level the same way.

The stem must be the same take of the song or speech that plays in the film. A new master
means a new stem and a new table.

## 2. The Demucs command that works

```bash
scripts/separate_stems.sh IN.wav OUTDIR          # then OUTDIR/htdemucs/<name>/vocals.wav, no_vocals.wav
# in the project layout: IN in 01-song/media/, OUTDIR a new 01-song/out/stems/demucs-YYYYMMDD
```

which runs

```bash
uv run --no-project --python 3.12 --with demucs --with soundfile \
  --with "torch==2.5.1" --with "torchaudio==2.5.1" \
  python -m demucs -n htdemucs --two-stems=vocals -o OUTDIR IN.wav
```

and then `stem_level.py` on both stems.

- **The torch pin.** On an ARM (aarch64) Linux workstation, Demucs with torch 2.8 wrote
  all-zero stems: the model output was NaN, the job exited 0, the files had the right
  length, and the only sign was one warning, "invalid value encountered in cast". Pinning
  torch and torchaudio to 2.5.1 fixed it (found November 2026 on film 2's soundtrack; re-check
  on newer versions and other machines). `TORCH_PIN=` (empty) lets uv choose.
- Recorded speed: four stems of a 5-minute song in about 64 s on 8 CPU threads, 2.7 GB
  peak (Claudia films). Re-run while writing this skill: a 22 s excerpt, two stems, 19 s
  wall on a 10-core ARM machine with everything cached.
- Heavy jobs run under a memory cap (`MEM_MAX=12G scripts/separate_stems.sh ...` uses
  `systemd-run --user --scope -p MemoryMax=...` where it exists). film-workflows explains
  why: an uncapped job once took a whole session down.
- Scratch goes on disk, not in a RAM-backed `/tmp`.

## 3. Always measure a stem's level

```bash
python3 scripts/stem_level.py OUTDIR/htdemucs/<name>/vocals.wav      # exits 1 when silent
ffmpeg -i vocals.wav -af volumedetect -f null -                      # the same check with ffmpeg alone
```

A stem can be silent with exit code 0. Nothing downstream notices on its own: a windowing
tool cuts silence, a model sings without a guide, a sync tool reports nonsense. So the
level check is part of the separation, not an afterthought; `word_times.py` also refuses a
silent stem.

What the check prints: duration, peak and RMS in dBFS, the **working level** (the 95th
percentile of 10 ms frames above -60 dB), the quiet line (18 dB under it) and how much of
the time the stem is above the quiet line. A healthy lead vocal on film 2: peak -6.6 dBFS,
working level -20.8 dB, voiced 83% of the time (a separated stem with some bleed; a clean
export is voiced less of the time).

## 4. Reading the level

```bash
python3 scripts/stem_level.py vocals.wav --profile 35.5 38.6            # 50 ms columns, one row a second
python3 scripts/stem_level.py vocals.wav --frames 850 870 --fps 24      # per half film frame
python3 scripts/stem_level.py vocals.wav --phrases phrases.json --fps 24
```

- A **pause** sits at or under the quiet line for 0.25 s or more.
- A **closure** (b, m, p) is a short dip; the burst follows. On film 2's stem closures
  showed as dips to about -37 dB or lower.
- `--phrases` gives voiced runs from the level alone. It depends on how clean the stem is:
  on film 2's separated stem the default (-18 dB, 0.25 s) joined a 151 s song into 10
  runs, and `--quiet-db -10` gave 32. Tune it against `--profile`, and treat phrases as a
  map of where the voice is, not as lines. Lines need word labels (`line-table.md`).

## 5. Documentary uses

- A clean voice from an interview recorded over music or room noise, for transcription and
  for lip work.
- The music alone, to re-mix under narration.
- For speech transcripts, speaker labels and searchable text, use the installed
  `transcript` skill; this skill only needs word times to place pictures.

A separated voice is still that person's recording: the rules for real people in SKILL.md
apply to what is made from it.
