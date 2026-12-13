# Stems: getting the voice alone, and proving it is there

Sync is measured against the voice, not the mix. Everything in `line-table.md` and
`lip-sync.md` starts from a clean lead-vocal (or dialogue) stem.

## 1. Where a stem comes from, best first

1. **The source's own stem export** or a shoot's lavalier track. Check alignment against
   the picked master. A stem that appears aligned can still start on a different clock.
   Suno allows word edits on the picked take without regenerating the song (checked 12 Dec 2026).
   Compare edits in the embed, download only the approved pick, then remeasure changed audio.
2. **A separation with Demucs**, when there is no export.
3. If local separation is impractical, discuss a hosted separator with the director before
   uploading any recording. This route was untested here in November 2026.

The stem must be the same take of the song or speech that plays in the film. A new master
means a new stem and a new table.

## 2. Separate and check both files

Run from the film root with Demucs, soundfile, torch and torchaudio installed for `python3`.
The wrapper checks the versions, runs `python3 -m demucs -n htdemucs --two-stems=vocals`
and measures both `vocals.wav` and `no_vocals.wav`. Use a fresh output folder.
Replace the sample input with `song.file` from `project.json`.

```bash
bash scripts/separate_stems.sh 01-song/media/master.wav 01-song/out/stems/demucs-YYYYMMDD
```

- **The torch pin.** On an ARM (aarch64) Linux workstation, Demucs with torch 2.8 wrote
  all-zero stems: the model output was NaN, the job exited 0, the files had the right
  length, and the only sign was one warning, "invalid value encountered in cast". Pinning
  torch and torchaudio to 2.5.1 fixed it (found November 2026 on film 2's soundtrack; re-check
  on newer versions and other machines). `TORCH_PIN=` (empty) accepts the installed pair.
  `USE_UV=1` selects the original isolated Python 3.12 run.
- Heavy jobs run under a memory cap (`MEM_MAX=12G bash scripts/separate_stems.sh ...` uses
  `systemd-run --user --scope -p MemoryMax=...` where it exists). film-workflows explains
  why: an uncapped job once took a whole session down.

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
- For speech over music slide the proposed line duration in 10 ms steps. Find a rest where
  the loudest 100 ms stays below the chosen limit (film 3 used -36 dB). Use EQ appropriate
  to the source, such as a television speaker. Route paid voice work through `film-director`,
  section 4. A synthetic announcer must not imitate a real person.

A separated voice is still that person's recording: follow `film-director`,
section 6.
