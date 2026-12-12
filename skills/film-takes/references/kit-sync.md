# The kit's songmap and sync commands

"The kit" is the Claudia kit (MIT, claudia.gallery): a small Python package that runs for
any character. It is installed with the `claudia` skill (`~/.claude/skills/claudia/kit/`),
and film-seedance carries the adapted copy (`scripts/kit/` in that skill, with its changes
listed in `ADAPTED.md`) and documents every command and the shot book (`book.json`). This file covers only the two stages this skill uses, with thresholds as
recorded in the kit's source (read November 2026; re-check against `--help`).

Run from the kit's folder: `python3 -m claudia_kit <stage> ...` (Python 3.10+, numpy,
ffmpeg). Where the system Python has no numpy:

```bash
uv run --no-project --python 3.13 --with numpy --with pillow python -m claudia_kit <stage> ...
```

Optional packages, imported only by the step that needs them: `faster-whisper`
(`songmap words`), `demucs` (`songmap separate`), `mediapipe` (`sync mouth`, `sync lips`,
takes without sound; needs the model file `face_landmarker.task` from the MediaPipe Face
Landmarker guide, passed as `--face-model`).

## songmap: the song's map and the line table

| Command | Writes into the book's `build/` |
|---|---|
| `songmap all BOOK [--bpm N]` | `beats.json`, `hits.json`, `phrases.json`, `lines.json`, then prints the line table |
| `songmap phrases BOOK` | `phrases.json`: the voiced phrases of the lead stem |
| `songmap lines BOOK` | `lines.json`: the line table |
| `songmap words BOOK [--model small]` | `words.json`: recogniser word labels on the lead stem (the book's `language`, default `en`) |
| `songmap prof BOOK A B [--stem lead]` | prints the stem's level from A to B seconds, 50 ms a column (`lead`, `group`, `rest` or `song`) |
| `songmap separate IN.wav OUTDIR` | Demucs `htdemucs --two-stems vocals`. It has no torch pin and no level check: prefer `scripts/separate_stems.sh` |

The book's `audio` block names `song` (the mix), `lead` (the lead-vocal stem), `rest`, and
optionally `group` and `words` (a transcription `[{"w", "t0", "t1"}]` from any tool).

Thresholds, in dB relative to the stem's working level (the 95th percentile of 10 ms
frames above -60 dB): a pause is **-18**, a voiced core **-8**, a voice's edge **-22**, a
sung word **-6**. Phrases join gaps under 0.15 s; a pause inside a line is 0.25 s or more.
(The Claudia guides quote an absolute -34 dB for one film's stem; the kit's relative
thresholds are the general form.)

The line table's fields: `id`, `who` (lead or group), `section`, `words`, `t0`, `t1`,
and where a transcription exists `w_t0`, `w_t1`, `got`, `n`, plus `dip`, `gap_to_prev`,
`pauses`, `fixed`, `note`. The printout flags a line whose transcription is more than
0.35 s off the stem ("<< transcription +0.42 s off the stem"), and "<< few words found"
under 70% of a line's words. Without a transcription it says so: "from the stem alone: no
transcription, check by ear".

Hand fixes go in the book: `"line_fixes": {"L14": [null, 65.56]}` (null keeps the measured
edge). Check a close boundary with `songmap prof A B` first.

## sync: placing each take

| Command | Does |
|---|---|
| `sync align BOOK [IDS] [--take N] [--face-model FILE] [--by sound\|lips]` | writes `takes/<id>/take-N.sync.json` (and `take-N.mouth.json` when placed by lips) inside the kit's book; the project keeps the result as `09-takes/<supplier>/sync/<ID>-tNN.sync.json` |
| `sync check BOOK [IDS] [--take N]` | per phrase: cost, rate, offsets at start, middle and end, and flags |
| `sync mouth BOOK [IDS] --face-model FILE [--take N]` | the mouth's opening per frame: `take-N.mouth.json` (`fps`, `open`, `found`) |
| `sync lips BOOK [IDS] [--take N] [--face-model FILE]` | the consonant check: lips shut on every b, m and p? Each word's offset and the median |

`take-N.sync.json` (film 2's example): `{"take": 2, "w0": 87.56, "D": 4, "method":
"sound", "phrases": [{"a": 0.7, "b": 2.48, "words": "Please approve", "cost": 0.168,
"knots": [[0.64, 0.924], ...]}], "map": [[87.274, 0.0], [88.4, 1.126], ..., [91.183, 4.0]]}`.
`w0` is the window's start in song seconds, `D` the take's length; `map` pairs are
`[song seconds, take seconds]`. Film frame / fps = song seconds on a film that starts with
the music, so the map gives the take frame for every film frame.

As recorded in the source:
- **By sound**: log-mel features every 10 ms, subsequence DTW per sung phrase, smoothed
  over 0.25 s, the rate held within 0.7 to 1.4 between knots; phrases with cost above 0.45
  are not used for the map; straight lines through silences.
- **Cost**: 0 the same sound; 0.05 to 0.2 a clean copy; 0.2 to 0.4 re-sung (look at it);
  above that it sang something else. **Drift**: a rate more than 18% off 1 is flagged.
- **By lips** (no sound, or a model that never heard the song): the longest open-mouth
  runs, one per phrase in order, then each b, m and p after a line's first word laid on
  the frame where the lips part. It refuses when the face is found in under half the
  frames or the runs do not match the phrases, and then places the take at its window
  ("judge by eye").
- **`sync lips`** prints "in sync" at a median within 0.09 s, otherwise "<< look at it".
- The book's `knots`, `nudge` (seconds added to a take's clip time) and `picks` (the take
  per shot) are the hand controls; see `placement.md` for when to use knots.

## cut: three checks worth borrowing

- `cut audit BOOK`: holds at a shot's head or tail, one take used in two shots, a map bent
  past 0.3 from 1x, a take of the wrong shape, black at the start or end, gaps and overlaps.
- `cut flash FILM.mp4`: the photosensitivity check after WCAG 2.3.1; more than 3 flashes in
  any second fails; prints JSON, exit code 1 on a failure. Needs no book.
- `cut sheets BOOK FILM.mp4 OUTDIR`: one sheet per shot, eight frames as shown. As shipped
  it passes `-vsync 0`, which ffmpeg n9.1 rejects; the adapted copy uses
  `-fps_mode passthrough` (film-seedance has the fix).

The kit's renderer never shows a take's first two frames and follows the map as measured.
The rules in `placement.md` (a plain copy where it stays within a frame of the map; never
follow a map below 1x) are film 2's, applied on top when the cut is made outside the kit.
