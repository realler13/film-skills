# The word clock

## What the recording says

Use film-takes section 5 for stems, recogniser settings, the measured word table and its correction file.
Confirm the lyric differences from film-ideation section 2 by ear. The sheet helps with spelling. A recogniser
heard “are ready” as “already” and “I'd” as “I”. Check before requesting a change. Suno can change
words without a new generation (checked 12 Dec 2026). After an approved change, identify the new recording
and rebuild its timing, including any lip placements. A held vowel changing pitch is still one word.

Recogniser labels after rests were early by 0.2 to 1.2 s. Two aligners once agreed thirteen frames early.
Check the isolated voice, especially runs of short words. An entire line slipped one word in both a table
and its spec. Check the level first because a silent separation once exited successfully.
Film 2 used `faster-whisper` with `medium.en`, CPU int8, word timestamps, no VAD, beam 5, no previous-text
conditioning and the sheet as initial prompt. The `medium.en` and `large-v3` runs on ARM were November
2026 observations. Recheck locally.

## Build the cards

Use the shell variables in film-text section 1. Supply the actual stem as `vocal`. Here the table and
stem start at film zero and the film runs at 24 fps. See [clocks](clocks.md) for an opener.

```bash
bash "$text/text.sh" words_to_cards "$words" --fps 24 --offset 0 --out "$data/cards.json"
bash "$text/text.sh" check_card_timing "$data/cards.json" "$words" --fps 24 --offset 0 --strict
python3 "$text/inspect_vocal.py" "$vocal" 1160 1190 "$scratch/word.png" --fps 24 --cards "$data/cards.json"
```

- Input `lines[].words[]` contains `w`, `onset`, optional `lead` and `end` in seconds. Start a cut-in word
  on the voiced onset. A type-on can start at the preceding unvoiced consonant. A lead is evidence
  for that choice, not a late word.
- The builder rejects missing onsets. It ends each word at the earlier of its measured end and the next
  onset where available, caps a line against the next line and leaves at least one frame. Investigate
  coincident starts, reversed words and last words with no measured end. One frame is only a fallback.
- `--row-chars N` wraps caption rows. The builder refuses an existing file without `--force`. Rebuild
  beside the hand-edited copy and compare before replacing it. See [cards and hooks](hooks-and-cards.md).
- Run the timing check after any hand edit. Default tolerance is two frames. It matches position and
  spelling, then nearest matching word by time. Strict mode fails on early, late and unknown words.
  Read the dropped-word list separately. Check repetitions and pull the previous out back as needed.
- Keep fixes against the word and original measurement with a reason. A stale index once moved a
  neighbour. Use film-takes `templates/line-fixes.json.tmpl` and rerun the builder. Fix shared onsets
  individually. In one audit 12 of 311 starts moved by two to five frames after a second listen.
- A confirmation is an entry whose `on` equals the measurement: it records that someone listened. List the words
  that stay uncertain with their tolerance ("±4 frames, no line's in or out moves") and listen to them before export.

## Read the sound

`inspect_vocal.py` uses FFmpeg and NumPy. Omit the PNG for a half-frame table, add `--step 0.25` for
closer inspection or install Matplotlib for the plot. Use `--offset` for the stem's film start.
For a recorded interview, measure the clip itself and confirm names, numbers and places by ear.

- A stop leaves a gap then a wide-band burst. S and sh show high zero crossings above 3.5 kHz.
  Vowels have strong low bands and fewer crossings. Find the change from the preceding sound.
- On one sustained note, a vowel change separated two words. A front vowel's second formant reached
  2330 to 2490 Hz and an open vowel's first reached 820 to 1000 Hz. In that stem silence was −47 to
  −63 dB and voice −26.6 dB. Calibrate to the recording. Mark ambiguous changes as lower confidence.

## Beats and levels

For a 30 fps film set `mix` to its sound or video. Use NumPy and SciPy with a PCM WAV.

```bash
ffmpeg -n -i "$mix" -vn -ac 2 -ar 48000 -c:a pcm_s16le "$scratch/sound.wav"
python3 "$text/analyze_audio.py" "$scratch/sound.wav" --fps 30 --outdir "$data/audio" \
  --bpm-min 110 --bpm-max 150 --cards "$data/cards.json"
```

`beats.json` has fractional **film frames** and bar indexes assuming 4/4. Film 1 drifted from 123 to
129 BPM. Check against independent hits with `--refs FILE` (pairs of frame and description). Aim for
about one frame. When speech hid the first two beats, measuring the song alone with `--offset 57` put
all 400 within 0.7 frame. For film-conform's edit grid convert beat frames to master seconds by subtracting
the master start frame and dividing by fps. `levels.json` supplies per-frame `rms` and `low` scaled to
0 through 1. Smooth a meter's attack and release to avoid flicker.
