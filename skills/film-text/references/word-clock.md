# The word clock: when each word is heard

The word clock is the table of every sung or spoken word with the time it starts. Everything the viewer reads in
time with a voice is drawn from it: styled lyrics, typed-on titles, captions, a cut on a word. It is measured, then
corrected by hand with evidence. It is never guessed.

Sources: film 1 ("Arch, by the Way", 30 fps, 311 sung words audited) and film 2 ("Please Approve", 24 fps, 338 sung
words), both November 2026, and the Claudia kit's notes (adapted from the Claudia kit, MIT, claudia.gallery).

## Contents

1. Three sources, in rising trust
2. The pipeline, with commands
3. Conventions: onset, lead, end, sample frame
4. The hand-fix file
5. Auditing the cards against the stem
6. Reading a spectrogram
7. Beats and levels, for motion
8. What went wrong, and the rule each left

## 1. Three sources, in rising trust

| Source | Gives | Trust |
|---|---|---|
| A speech recogniser on the vocal stem | **which** word is where | Labels only. After a pause it puts the next word early: by 0.2 to 1.2 s on a stem, up to 2 s in the Claudia films. On short hooks it can start a word at 0 s or inside the previous one. |
| The stem's own level and spectral flux | **when** a sound starts | Within about 0.06 s where the label is right. It cannot tell which word the onset belongs to. |
| A hand-fix file | single words, with evidence | Final. Each entry names the word's text and what was measured, so it goes stale loudly. |

A transcription says which words are where, not exactly when. Film 2's first table left 46 of 338 words unmeasured
and had one line whose labels were one word off; its second, contiguous segmentation ran early by a median of 3.8
frames at 24 fps. Film 1 ran two forced aligners over its lyric and found them unreliable alone: both put one word
thirteen frames early.

## 2. The pipeline, with commands

Stems, the recogniser pass and the line table belong to the `film-takes` skill; this skill starts where a word
table exists.

```bash
# 1. An isolated voice. Use the music service's own stem export when there is one; otherwise separate it.
#    (film-takes: separate_stems.sh; on one ARM machine Demucs needed torch 2.5.1, newer gave silent stems)
# 2. Words and onsets, with the sheet deciding the words (film-takes: word_times.py)
#    VOCALS.wav is the vocal stem under 01-song/out/stems/ (film-takes writes it there)
uv run --script <film-takes>/scripts/word_times.py VOCALS.wav 03-review/analysis/lyrics-lines.txt \
        03-review/analysis/words.json --fps 24 --fixes 03-review/analysis/line-fixes.json
# 3. The cards the film draws from, on the film clock
node scripts/words_to_cards.mjs 03-review/analysis/words.json --fps 24 --offset 0 --out src/vfx/data/cards.json
# 4. After any hand edit of the cards: are they still on the voice?
node scripts/check_card_timing.mjs src/vfx/data/cards.json 03-review/analysis/words.json --fps 24
# 5. A word that looks wrong: read it on the stem
uv run --script scripts/inspect_vocal.py VOCALS.wav 1160 1190 /path/to/scratch/w.png --fps 24 --cards src/vfx/data/cards.json
```

- `words_to_cards.mjs` applies the frame rule (`ceil(fps × seconds) + offset`, see `clocks.md`), refuses a table
  with an unheard word, and refuses to overwrite an existing cards file without `--force`.
- The recogniser settings film 2 used: `faster-whisper`, `medium.en`, CPU, `int8`, `word_timestamps=True`,
  `vad_filter=False`, `beam_size=5`, `condition_on_previous_text=False`, the lyric as `initial_prompt`. Both
  `medium.en` and `large-v3` ran on an ARM machine with current versions (November 2026; re-check).
- For speech in a documentary the installed `transcript` skill wraps the same kind of model: `speech.py` writes a
  `.vtt` and a per-word `.words.tsv`. Names, places and numbers in an automatic transcript are corrected by hand
  against the recording before any of it reaches the screen.

## 3. Conventions

Write these in the note of the word table and the cards file.

- **Onset (`on`, `in`)** is the word's **voiced onset** on the stem: where the vowel or voiced consonant starts.
  That is what sits on the beat.
- **Lead (`lead`)** is an unvoiced consonant before it (an s, t, k or p). A word that types on with the voice may
  start on its lead; a word that cuts in belongs on the onset. Film 2: a title's "Same" streams from its S.
- **End** is the next word's onset. For a line's last word it is the measured end of the voice, capped by the next
  line's first onset.
- **The sample frame** is where a gate looks for the word:
  `s = on + clamp((end − on) / 2, 0.03 s, 0.12 s)`, then `floor(s)`. A little after the onset, never past the
  word's middle. (0.03 to 0.12 s is 0.72 to 2.88 frames at 24 fps.)
- **The sheet decides what counts.** The lyric sheet is the list of words. A held note that glides is not a word.
  An ad-lib the director does not want on screen stays off the sheet and off the screen.
- Keep measurements **fractional** (frame 1898.9). Whole frames appear only in the cards file.

## 4. The hand-fix file

One file, edited by hand, read by the builder. Film 2's shape (the first entry is the film's own; the `ends` entry
is invented to show the fields):

```json
{"note": "Hand-reviewed word-clock entries: corrections, and confirmations where a reading once disagreed. on is the voiced onset in film frames; lead an unvoiced lead before it. Each entry carries its evidence.",
 "fixes": [
  {"line": 30, "word": 1, "text": "tick", "on": 1910.0, "lead": 1908.0, "vocal": 1904.9,
   "evidence": "closure 1907 (-53 dB), aspiration 1908-1909.5, vowel 1910-1913, k 1913.5; the table gives this word and the one before it a single onset."}],
 "ends": [{"line": 12, "word": 5, "text": "home.", "end": 742.5, "evidence": "level under -45 dB from 742.5"}]}
```

Rules that made it safe:

- The example above is film 2's own file, in film frames. The `film-takes` tool that reads a fix file
  (`word_times.py --fixes`) has its own template, in seconds, with the fields `line`, `word`, `text`, `was`,
  `onset`, `lead`, `end` and `why`: start from that one (`<film-takes>/templates/line-fixes.json.tmpl`).
- Every entry carries the word's **text** and the **measurement it was reviewed against** (`vocal` above; `was`
  in the `film-takes` tool, which refuses the entry when the measurement has moved by more than 0.02 s). The builder refuses an entry whose text no longer matches the sheet, or whose
  reviewed measurement has moved: a fix never silently applies to a different word.
- Every entry carries **evidence in words**: the frames of the gap, the burst and the vowel, or the formant that
  tells two vowels apart. The next reader checks it without repeating the pass.
- A **confirmation** is an entry whose `on` equals the measurement: it records that someone looked.
- Words that stay uncertain are **listed** with their tolerance ("±4 frames, none moves a line's in or out") and
  listened to before export.
- Fix a mistimed word **here or in the cards, never in the drawing code**. A nudge inside a component is
  invisible to the captions and to every check.

## 5. Auditing the cards against the stem

Film 1 audited all 311 words: each was located three ways (two forced alignments, energy onsets at 0.1-frame
steps, band levels read against spectrograms), given a confidence (high: a clear boundary and the aligners agree;
medium: a change of vowel inside connected singing; low: a judgement call), and compared with the card. Twelve word
starts were moved by two to five frames.

The audit's verdicts, at a tolerance of 2 frames:

| Verdict | Meaning | Action |
|---|---|---|
| ok | the card is within tolerance of the onset | none |
| late | the card comes after the word has started | move the word's `in`; pull the previous word's `out` back |
| early | the card is ahead of the voice | move it, unless the line is designed to come in early as a whole |
| lead | the card sits on the vowel and the opening consonant runs ahead | not an error; matters only where type lands with the first sound |

`check_card_timing.mjs` re-runs the comparison from the saved word table after any edit, without repeating the
acoustic pass. It only reports, unless `--strict` is given.

## 6. Reading a spectrogram

`inspect_vocal.py` prints band levels per half frame and draws a spectrogram with the cards' word ins on it.

- A **stop** (b, d, g, p, t, k) is a gap, then a burst in every band at once.
- **s and sh** are energy above 3.5 kHz with a high zero-crossing rate.
- A **vowel** is strong bands below 3.5 kHz with a low zero-crossing rate.
- A word's onset is where its first sound leaves the level of what came before.
- Two words on one held note are parted by the change of vowel: a front vowel has its second formant high (film 2
  read 2330 to 2490 Hz for one), an open vowel has its first formant high (820 to 1000 Hz).
- Silence has a number: film 2 called a stretch silent at −47 to −63 dB and "voice" at −26.6 dB.

Use the isolated stem. For a spoken line recorded with the picture, read the film's own sound.

## 7. Beats and levels, for motion

Graphics that move with the music read a measured beat grid and per-frame levels, not a BPM number.

```bash
ffmpeg -i FILM.mp4 -vn -ac 2 -ar 48000 -c:a pcm_s16le /path/to/scratch/sound.wav
uv run --script scripts/analyze_audio.py /path/to/scratch/sound.wav --fps 30 --outdir src/vfx/data/audio \
    --bpm-min 110 --bpm-max 150 --refs /path/to/scratch/refs.json --cards src/vfx/data/cards.json
```

- `beats.json`: mean bpm, fractional film-frame beats, bar indexes (4/4 assumed). `levels.json`: `rms` and `low`
  (kick and bass) per film frame, 0 to 1 for display.
- "The beats are where they fall, not a fixed grid": film 1's tempo rose from about 123 to 129 BPM across the song.
- Check the grid against a few hits measured another way (`--refs`): a correct grid puts them within about a frame.
- Where voices or effects cover the music (an opener), analyse the music alone with `--offset` set to the film
  frame it starts on. Checked on film 1: on the film mix the first eight beats under the opener's voices came out
  wrong and the first two were missed; on the song alone with `--offset 57` all 400 beats matched the film's own
  grid within 0.7 frame, 389 of them exactly.
- Deterministic: the same WAV and options give the same bytes.
- Uses: a half-beat lead for a line's entrance (film 2: half a beat was 5.64 frames), an accent that changes on
  a downbeat, an end card that lands on one, a meter. Give a meter its own ballistics or it flickers.

## 8. What went wrong, and the rule each left

| What happened | Rule |
|---|---|
| A whole line's words were one word late in the table, the spec and the design at once (film 2) | A second reading on the stem for every line after a pause and every run of short words |
| Two neighbouring words shared one onset (film 2, five places) | The builder flags shared onsets; one of each pair gets a hand fix |
| Both aligners put a word thirteen frames early (film 1) | Aligners and recognisers label; the stem times |
| Twelve words were two to five frames late after the first pass (film 1) | Audit every word against the stem once; re-run the comparison after edits |
| A fix written for one word applied to its neighbour after a re-measure | Every fix names its text and the measurement it reviewed, and is refused when either changes |
| The same word had three different times in three files | One cards file; captions and styled words are both built from it |
| A separation job wrote silent stems and exited 0 | Check a stem's level before trusting anything measured on it (`film-takes`) |
