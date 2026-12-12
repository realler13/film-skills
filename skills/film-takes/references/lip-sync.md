# Lip sync: three measurements, in rising trust

Never judge sync by "it looks about right", and never by one number. Three measurements
are used; each fails somewhere, and the last word belongs to lips against the stem, seen
by eye with the sound laid over.

| # | Measurement | Good for | Fails on |
|---|---|---|---|
| 1 | Word onsets from a recogniser on the take's own sound | ranking takes, a first in-point, spotting a take that sings too slowly | short hooks; first words after a pause; takes with no sound |
| 2 | Lip closures read off frames against the stem | the decision; any take, with or without sound | faces turned away, a covered mouth, tiny faces; languages where you do not know the closures |
| 3 | A sync path from the take's own soundtrack (takes generated from the stem) | placing those takes phrase by phrase, with a cost | takes whose sound is the model's own invention; held, processed vowels |

## 1. Word onsets (`scripts/take_sync.py`)

```bash
uv run --script scripts/take_sync.py --words 03-review/analysis/words.json --fps 24 --out <scratch>/sync.json \
    22:856:900:09-takes/flow/out/22-t01.mp4
```

For a take from a model that did not hear the song. It transcribes the take, matches its
words in order to the song's measured onsets, and fits one speed
(`film_time = a + take_time / speed`, searched 0.80x to 1.25x, median error plus a small
penalty for leaving 1.0x). Per take: words matched, the best fit and the 1.0x fit (median
and max error in ms), and the segment that fills the shot.

- **Recogniser onsets are wrong on short hooks.** Film 2, round 2: first words at 0 s or
  inside the previous word; the cross-check's instruction was "use the lip-measured fits,
  not the Whisper onsets". The tool prints this warning for hooks of three words or fewer.
  (Re-run while writing this skill on a two-word hook: 2 words matched, first word at 0 s,
  best fit pinned at the 1.25x limit with 495 ms error: a take that sings too slowly.)
- What it is good at: telling quickly that a model sings slowly. Film 2: every Veo take of
  the hook sang it about 1.6 to 2x slower than the song; single hooks could be landed
  within about 3 frames at 0.91 to 1.14x, a fast line and back-to-back hooks could not.
  Those shots went to a model that hears the stem (film-seedance).
- Small word errors are not sync: an inherited cut had words within about 50 to 270 ms and
  looked wrong, because it reached them by chopping the take into 3 to 8 pieces at 0.64x
  to 3x.

## 2. Lip closures against the stem (the one that decides)

Lips must be **shut** on every b, m and p, and open on the open vowels. Closures are the
only mouth events precise to a frame, on the picture and on the stem.

1. From the word table, list the b, m, p words in the shot and their onsets, and the long
   open vowels. Skip a word right after a pause: its time is the least reliable.
2. Make a mouth strip of every frame around each one:
   `take_sheets.py strip TAKE.mp4 mouth.jpg --from A --to B --every 1 --crop X,Y,W,H --cols 10`
   and read the frame where the lips close and the frame where they part.
3. Read the stem at the same film frames: `stem_level.py vocals.wav --frames F0 F1 --fps 24`.
   A closure is a dip (about -37 dB or lower on film 2's stem), the burst follows it.
4. Map take frames to film frames with the candidate segment (film = src + constant at
   1.0x) and write the difference per event, in frames: "P of 'approve' shut 1.25 f early
   and opens 1.0 f late".

Tolerances as recorded:
- Film 2 accepted a cut where every event was within about **3 frames at 24 fps**.
- The Claudia films' consonant check: lips shut within about **0.08 s** of every b, m and
  p; the kit's `sync lips` passes at a **median within 0.09 s**.
- The bar is "most lips", like a pop video, not every phoneme (Claudia films).

Limits:
- **English only as tested.** The b, m, p list is by spelling of English words. Another
  language needs its own list of bilabial sounds, and an untested check should be called
  untested.
- A mouth strip needs a face large enough to read. Enlarge 2x or 3x when the face is small.
- Do not fit mouth opening against voice level: it "looked right and shut the lips 0.3 to
  0.45 s late" (Claudia films). Use the closures.
- A spectrogram comparison once called an in-sync take "re-sung" (Claudia films). A
  disagreement between a measurement and the eye is a lead: look again, with the song laid
  over, before deciding.

## 3. The sync path (takes generated from the stem)

A take made in reference mode from a window of the stem returns with that window as its
soundtrack, moved. Measured in the Claudia films: takes come back 0.6 s early to 0.4 s
late, each phrase with its own offset (the model shortens the silences), and often 10 to
16% slower than the stem. So **sync is a path, not an offset**: one offset per take drifts
after the first pause.

The kit aligns the take's sound to its window (log-mel features every 10 ms, subsequence
DTW per sung phrase, smoothed over 0.25 s, the rate held within 0.7 to 1.4 between knots)
and writes `take-N.sync.json`: per phrase a **cost** and knots, and a **map** of
`[song seconds, take seconds]`. Commands in `kit-sync.md`.

Cost bands (the kit's):

| Cost | Reading | Do |
|---|---|---|
| 0 | the same sound | |
| 0.05 to 0.2 | a clean copy | place by the map; still check two or three closures |
| 0.2 to 0.4 | re-sung | look at it: read the lips on every phrase |
| above 0.4 | it sang something else | do not place by sound; lips, or another take |

Film 2's takes came back at 0.09, 0.15, 0.17, 0.22, 0.24, 0.27 and 0.39. A rate more than
18% off 1 is flagged as drift. The kit's `check` also lists pauses the take made that the
song does not have.

If the take's sound is the model's own invention (a first-frame model that never heard the
song), its soundtrack is no reference: place it by the lips, whatever sound it has.

## 4. What to do with the result

- All three agree, cost clean, closures within tolerance: place it (`placement.md`).
- Onsets say fine, lips say late: believe the lips.
- A phrase fails three times: it becomes a cutaway or an insert (Claudia films). Do not
  chase it with retimes.
- Sing-too-slow takes: another route (film-seedance), not a speed-up.
- First frame matters more than any fix afterwards: "a sung line that would not sync" had
  something over the mouth, or the face turned away, in the first frame. Ask for a still
  with an unblocked mouth, lips closed or just parted (film-stills).

Record the result per sung segment in the lip check table (`data-files.md` section 6,
`templates/lip-table.json.tmpl`): take, speed, worst residual, the verdict by eye and the
mouth strip. film-books' cut review page shows it.

Always finish by watching the placed shot with the song laid over. Open a video for the
director only when asked; send strips otherwise.
