# The kit's songmap and sync commands

For setup, dependencies and book paths see `film-seedance/references/kit.md`, “Run it”
and “The project folder”. If the face model is unavailable, use the manual strip in
`lip-sync.md` section 2.

## songmap: the song's map and the line table

Use `film-seedance/references/kit.md`, “songmap” for commands and “book.json” for audio fields.
Prefer `scripts/separate_stems.sh` to `songmap separate`. The kit lacks the torch pin
and level check that catch silent stems.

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
edge). Check a close boundary with `songmap prof BOOK A B` first.

## sync: placing each take

Run `film-seedance/references/kit.md`, “sync”. Copy the alignment from the book's take
folder to `09-takes/<supplier>/sync/<ID>-tNN.sync.json`. For lip placement inspect
`take-N.mouth.json` (`fps`, `open`, `found`).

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
- Interpret cost and rate flags with `film-seedance/references/kit.md`, “sync”.
- **By lips** (no sound, or a model that never heard the song): the longest open-mouth
  runs, one per phrase in order, then each b, m and p after a line's first word laid on
  the frame where the lips part. It refuses when the face is found in under half the
  frames or the runs do not match the phrases, and then places the take at its window
  ("judge by eye").
- **`sync lips`** flags a missing median, insufficient hits or a median outside 0.09 s.
- The book's `knots`, `nudge` (seconds added to a take's clip time) and `picks` (the take
  per shot) are the hand controls; see `placement.md` for when to use knots.

## cut: three checks worth borrowing

- `cut audit BOOK`: holds at a shot's head or tail, one take used in two shots, a map bent
  past 0.3 from 1x, a take of the wrong shape, black at the start or end, gaps and overlaps.
- `cut flash FILM.mp4` counts pairs of opposing luminance changes. The local test flags
  more than three qualifying flashes in a one-second window and prints JSON. Inspect
  failures. This sampling check alone cannot certify a cut.
- `cut sheets BOOK FILM.mp4 OUTDIR` gives eight frames per shot. The adapted copy uses
  `-fps_mode passthrough` because the older `-vsync 0` failed in the recorded ffmpeg n9.1 run.

For the renderer's first-frame and timing behaviour see `film-seedance/references/kit.md`,
“cut”. Outside the kit use `placement.md` section 2. The kit follows the measured map
even where a plain copy would avoid a visible stutter.
