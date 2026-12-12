# The audio window

Contents: [What the model is given](#what-the-model-is-given) · [The recipe](#the-recipe) ·
[The line table](#the-line-table) · [line_fixes](#line_fixes) · [Cutting a window](#cutting-a-window) ·
[What goes wrong](#what-goes-wrong) · [After the take comes back](#after-the-take-comes-back)

## What the model is given

`@Audio1` is the lead voice alone, with no music: the song service's own vocal stem when it exports one (it lines up
with the mix to the sample), otherwise a separated stem (see film-takes for separation and its traps). The window is
exactly as long as the take. The take's own soundtrack is thrown away afterwards and the song is laid back over the
picture.

Always check a stem's level before using it. On the machine film 2 was made on, a stem separator wrote all-zero files
and exited 0 (the cause and the fix are in film-takes). `scripts/cut_window.py` refuses a silent stem.

## The recipe

| Step | Number | Why |
|---|---|---|
| Open the window before the first word, in silence | 0.7 s (0.5 to 1.0 copies best) | 0.26 s lost first words; 1.6 s lost the copy; opening inside a held note dropped whole words |
| Run whole seconds | 4 to 15 | The model's range. The kit's length is the smallest whole number that reaches 0.9 s past the last word and 0.05 s past the end of the show span, at least 4. `cut_window.py` knows only the words: pass `--duration` when the cut shows the shot for longer |
| Gate to this take's own lines | 20 ms fades; up to 0.07 s before the first word and 0.25 s after the last; never into a neighbouring line (at least 0.03 s of margin) | A take hears only what its timeline names; a neighbour's word in the window gets sung |
| One or two lines a take | One line for anything fast (4 s: silence, the line, a rest); two lines in 9 to 10 s for verses | Two-line takes were never worse than one-line takes in the Claudia films |
| One take per job | | Read the result before paying for another |
| Format | 48 kHz stereo 16-bit WAV; a 320 kb/s MP3 beside it for a site that refuses WAV | As the kit writes it and film 2's packs shipped it |

The window's start in song time is `w0`. Everything later depends on it: clip time = song time − `w0`, before any
sync map.

## The line table

Line times come from the stem's level, not from speech recognition. A recogniser says which words are where; after a
pause it puts the next word early by up to 2 s, and a window cut on that time loses the first word. The kit's
`songmap` sets its thresholds relative to the stem's working loudness (a pause is 18 dB under it), with no pause the
boundary is the dip nearest the recogniser's own boundary, and close boundaries are checked by eye on a 50 ms profile:

```sh
python -m claudia_kit songmap words BOOK      # optional word labels (faster-whisper); without them the table is a first guess
python -m claudia_kit songmap all BOOK        # beats, hits, phrases, lines; prints the table
python -m claudia_kit songmap prof BOOK 35.0 38.0 --stem lead     # the level from A to B, 50 ms a column
```

Measured on one real song: without word labels about one line in five landed within 0.1 s; with them every line
landed within 0.06 s of an earlier hand-checked tool. Shots name lines, never times, so a new take of the song
re-times the whole book after `songmap all` and `shotbook build`.

film-takes owns the measurements themselves (stems, word times, lip closures). This file only says what the window
needs from them.

## line_fixes

When the table is wrong, correct it in the book, with the evidence:

```json
"line_fixes": {"L12": [35.62, 37.42], "L14": [38.94, null], "L61": [null, 142.2]},
"line_fixes_why": {"how": "Read off the lead stem with songmap prof and 10 ms spectrograms.",
                   "L12": "The held note before ends 35.40, a breath, the P closure at 35.62, vowel 35.66; fades by 37.42, the next P bursts at 37.50."}
```

`null` keeps the measured edge. `line_fixes_why` is not read by the kit: it is there so the next person can check the
fix. In film 2 the first table split two-part hooks at the P closure inside a word, and left one line untimed because
the transcription missed it, so the first gate ran 0.2 s into the next line. Twenty-four lines were then corrected from the
stem by hand (breaths, P closures and bursts, pitch scoops, dips in level). **The timing table must be right before
any job is cut**: a re-run is a paid job.

## Cutting a window

With a book, `shotbook build` cuts every window and prints one line a shot:

```
A1     sung   w0   31.70   5 s  show 32.10-35.40  voice 0.70-3.67 s, timeline 0.70-3.66 s
```

Read each line: `voice` should start at 0.5 to 1.0 s and match `timeline`. "the window is silent" means the line
times are wrong.

Without a book, for one take:

```sh
python3 scripts/cut_window.py 01-song/out/stems/lead.wav 09-takes/seedance/media/S22-vocal-window.wav \
    --start 35.62 --end 37.42 --prev-end 35.40 --next-start 37.47 --mp3 --json
```

It prints `w0`, the length, the gate, where the voice sits in the window and its level, and writes exactly that many
whole seconds. Checked against the kit on a demo line: the two windows differ by at most 2 of 32,768 levels.

## What goes wrong

| Fault | What you see | Fix |
|---|---|---|
| The gate ends before a word that falls inside the shot | Lips closed on that word in the cut. Film 2: one job's gate closed at 91.56 s, the shot is shown to 92.25 s, and the next line starts at 91.54 s | Check the shot's **whole film range** against the words, not only "its" line; widen the window to the next line (`--end`, or add the line to the shot's timeline) |
| The gate opens inside sound | The first word is clipped | The line's start is late: read it off the stem; `cut_window.py` and `shotbook lint` warn |
| Lead-in too short | The first word is lost | 0.5 to 1.0 s |
| A neighbour's word in the window | The model sings it | Give `--prev-end` and `--next-start`, or fix the neighbour's times |
| The window shorter than the words shown | The window may end inside a word on purpose when the shot only shows the first word: film 2 ran a 4 s job for a shot that shows one word of a longer line | Allowed; say so in the book's notes |
| A full stop in the quoted words where the voice does not pause | A pause in the take | A comma (the kit does this from the measured pauses) |
| A silent stem | A window of zeros, a take that invents its own song | Check the stem's level first |

## After the take comes back

Placement is by measurement and belongs to film-takes; the short version:

- **Sync is a path, not an offset.** Takes came back 0.6 s early to 0.4 s late, each phrase with its own offset, often
  10 to 16% slower than the stem. `sync align` maps song time to clip time per phrase; `sync check` prints a cost per
  phrase: 0.05 to 0.2 is a clean copy, 0.2 to 0.4 re-sung (look at it), above that it sang something else. Film 2's
  thirteen takes scored 0.06 to 0.39, with one at 0.88 that was made again.
- **The consonant check**: `sync lips` asks whether the lips are shut on every b, m and p.
- **Never slow a sung take.** A map that runs a take below 1× repeats frames and the motion steps. Cut away, shorten
  the show span or make the take again.
- **The first two frames of a take are never shown**: the first is the input still, sharper than what follows, and it
  pops.
- **Judge by eye with the song laid over.** A spectrogram comparison called an in-sync take "re-sung". If a phrase
  fails three times it becomes a cutaway or an insert.
