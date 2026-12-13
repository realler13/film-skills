# The line table and the word table

Everything timed to the voice (a vocal window for a sung take, a placement, a caption, a
word on screen) is built on one table: when each line, and each word, really starts and
ends. Build it once per master, from the stem.

## 1. The rule: the recogniser says which, the stem says when

A speech recogniser's word times are labels, not measurements.

- After a pause it puts the next word early: up to 2 s in the Claudia films ("Ask again on
  Saturday" at 15.02 s against 16.93 s in the stem; verse lines 0.3 to 0.5 s early). A
  vocal window cut on those times loses the first word of the line.
- A recogniser that returns contiguous words runs early throughout: film 2's large-v3
  table started words early by a median of 3.8 frames at 24 fps.
- On short hooks (two or three words) it reports a word at 0 s or inside the previous one.
- It gives two neighbouring words one onset, or a label one word late. Film 2: 46 of 338
  words unmeasured and "in places a label is one word off".

So: **words from the recogniser for labels only, onsets from the stem, a hand-fix file on
top**, and one build that reads all three. Measured on a Claudia film: with level-based
times every line landed within 0.06 s of a hand-checked table; without word labels only
about one line in five landed within 0.1 s. Both halves are needed.

## 2. Build it

Set `STEMS` to the folder containing `vocals.wav`. Omit `--fixes` on the first pass.
Use `--offset` only once. It already shifts the saved onsets to the film clock.
Leave `take_sync.py --song-offset` at zero for a shifted table.

```bash
python3 scripts/word_times.py "$STEMS/vocals.wav" 03-review/analysis/lyrics-lines.txt \
        03-review/analysis/words.json --fps 24 --fixes 03-review/analysis/line-fixes.json
```

- `lyrics-lines.txt`: the words as meant (the sung lines of `01-song/lyrics.md`, no headings), one line per line. The sheet decides the words; the
  tool only finds them. (A JSON list of `{"text", "startSeconds", "endSeconds"}` also
  works. Line times narrow the matching.)
- Output per line: `line` (from 1), `text`, `t0`, `t1` (from the stem's level), `got`
  ("7/7" words found), and `words[]`: `w`, `label_t` (recogniser), `onset` (the strongest
  onset of the stem within 0.12 s of the label), `end`, `strength`, `src` (`stem`, `fix`
  or null), and `frame` with `--fps`.
- `src: null` means not heard. `shared: true` means two neighbours got one onset. Both
  need a look and usually a fix. Do not spread or guess times to make the table complete:
  a guessed word time is how lips end up "nearly" in sync.
- Tested on a 22 s excerpt of film 2's stem: 42 of 49 words timed in 48 s (`medium.en`,
  CPU); the two hooks came out wrong (one hook's second half not heard, one labelled early),
  five pairs shared an onset. That is the normal state before fixes, and why section 3 exists.
- Line `t0` and `t1` are only as good as the stem is clean. On a separated stem with bleed
  (film 2's read as voiced 98% of the time in a 12 s excerpt) a line's end ran on to the next
  line's start across a real pause. Lower `--voiced-db` (10 instead of 20) and check against
  `stem_level.py --profile`; the word onsets do not depend on it.
- Two lines sung without a pause are parted at the next line's first word and marked
  `legato_into_next`. The Claudia kit does this better (the dip nearest the recogniser's
  boundary; the deepest dip in a wide search was wrong twice): see `kit-sync.md`.

For a song with a shot book, prefer the kit's line table (`kit-sync.md`): it also handles
group voices and writes the windows a sung take is generated from (film-seedance).

## 3. Check it and fix it by hand

1. Read the tool's list of lines with unheard words, and every line that starts after a
   pause, and every short hook.
2. Look at the stem there: `stem_level.py --profile A B` (50 ms columns) or
   `--frames F0 F1 --fps N` (half frames). Read the onset off the level: a closure, then
   the burst, then the vowel.
3. Write the result into the fix file (`templates/line-fixes.json.tmpl`): the word's
   place, its text, what the tool measured (`was`), the onset you read, and the evidence in
   `why`. Example of evidence from film 2: "Closure at 1907 (-53 dB), the t's aspiration
   over 1908 to 1909.5, the vowel over 1910 to 1913, the k closure at 1913.5."
4. Re-run. The tool refuses a fix whose `text` no longer matches the sheet, or whose `was`
   has moved (a new stem or master), so stale fixes fail loudly.

Conventions worth keeping (film 2's word clock):
- `onset` is the **voiced** onset. An unvoiced lead before the vowel (an s, t, k or p) is
  recorded separately as `lead`; words on screen may start on it.
- A word right after a pause is the least trustworthy time in the table. Do not use it as
  a sync reference (`lip-sync.md`).
- Quote levels as the stem's RMS per half frame when writing evidence.

## 4. Use it

- **Shots name lines, never times** (Claudia films): a new master re-times the whole book
  by rebuilding the table.
- Film frame = seconds x fps on a film that starts with the music; otherwise add the
  offset (`--offset`). Where a time becomes a frame for display, film-text owns the
  rounding rule.
- The same table feeds lip checks (`lip-sync.md`), sung-take windows (film-seedance) and
  words on screen and captions (film-text).
- Other languages: pass `--language` and a multilingual model. The b, m, p check in
  `lip-sync.md` was only used on English; the level-based times do not depend on language.
