# Data to generator to checker to layer

Contents: 1 the rule · 2 who owns which file · 3 the worked example (film 1's picks) · 4 writing rows ·
5 the checker · 6 a ledger · 7 facts on screen · 8 the checks a pass should have.

## 1. The rule

A layer fixes **how** something looks and moves. A data row says **what, where and when**. Between the hand-written
input and the layer sit a generator (when the layer's list is derived) and a checker (always).

- Generated files are never hand-edited: change the input and re-run the writer. A hand edit is lost on the next
  run.
- A checker shares no code with the writer it checks.
- Rebuild commands live in the tool's header or in the data file's `note`.
- Bad data that reaches a render stops it, with the row named.

## 2. Who owns which file

Write a table like this in the project's README, and keep it true:

| File | Written by | Changed by |
|---|---|---|
| word and cue timing (cards) | hand | editing it (`film-text`) |
| the pick list | a generator | editing the generator's input, then running it |
| `tracks/ID.json` | the tracker | changing keys, then running it |
| the shot map | a generator, from the edit | re-running it after the edit changes |
| beat grid and levels | an audio analysis script | re-running it on the soundtrack |
| phrases (generated timing plus hand-set layout fields) | a generator that keeps the hand-set fields | both: the header says which fields are whose |

A file with two owners is allowed only when the writer preserves the hand-set fields and has a `--check` mode that
changes nothing and exits 1 if the file is stale.

## 3. Worked example: film 1's picks

A *pick* is a tracked box with words: a label chip, an optional status line, a tag on a leader, live readouts (the
colour inside the box, its centre), counts, measured values, timers, and wording that changes over time.

```
the trackers' verified report (tracked.json)          tracks/ID.json  (track.py only)
            |                                                |
   build-picks.py  (one add(...) line per pick; a LITE set)  |
            |                                                |
        picks.json  (generated)  -->  check.mjs  -->  PickLayer.tsx
```

- One command rebuilds and checks: `python3 build-picks.py tracked.json picks.json && node check.mjs`.
- The layer loads every file in `tracks/`, so a new track needs no registration.
- The lighter cut is the same list filtered by `"lite": true` (30 of 83 entries).
- The shapes are `../templates/picks.schema.json` and `../templates/track.schema.json`; the generic checker is
  `scripts/check_tracks.mjs`.

How the list itself was made: every proposed pick was tracked and its wording checked against the frames by a
second agent; an automatic check rendered words and picks as separate masks and found 43 overlaps, all cleared;
twelve readers went through the film frame by frame and second readers tried to refute each finding before
anything was changed (`film-workflows` has the pattern).

## 4. Writing rows (film 1's rules)

- A mark never spans a cut. For a cut inside a shot, end the mark on it with `"cut": true` (no fade).
- A label needs about `1 + characters / 2` frames to type on, and a tag arrives 11 frames in: a mark shorter than
  a second says little.
- Three boxes and a counter is as busy as it gets; the checker warns above four at once.
- Layout is automatic and bounded: the label above the box, below if it is too close to the top zone, inside if
  neither fits; no chip leaves the safe area; boxes and leaders are clipped at a band.
- Counts land on the frame the thing happens (claps, hits, steps), listed as film frames.
- Rows never name a colour. Green only for a passing state, red only for a failure.

## 5. The checker

```bash
node scripts/check_tracks.mjs PICKS.json --tracks=DIR --shots=SHOTS.json --size=1280x720 --safe=64,75,1216,636 --frames=frames
```

Errors (exit 1): a row with no track; a range outside its track; a mark across a shot boundary; a track with the
wrong number of boxes, another plate size, or a picture that has changed since it was measured; an unknown style;
a readout the track cannot feed. Warnings: unknown fields, a mark too short to read, a hand-placed chip outside
the safe area, more than four marks at once. `--strict` makes warnings fail. Run it after every edit and as part
of the export's `CHECK`.

Write a checker for every other data-driven layer on the same lines. Film 2's ran every check that could run
today and listed the rest as TODO (waiting for a take, a track or a layer); `--strict` made a TODO fail. Its
reviewed exceptions lived in a waivers file, each with its evidence and valid only while the values it named were
unchanged.

## 6. A ledger

Where numbers appear on screen (a count, a price, a clock), keep **one ledger file** as the single source and give
it a self-check on load: unique ids, counters that never fall, steps that agree. Film 2's broken ledger failed the
render with the row named.

## 7. Facts on screen

Every factual line drawn on screen is a real, dated fact with its `source` in the data file, checked against that
page on a recorded date; a research file lists what was dropped and why (film 1's ticker). On film 2 one briefed
number was wrong and was corrected, and a headline carried no figure unless verified. `film-ideation` owns the
fact check; this layer's job is to keep the source beside the line.

## 8. The checks a pass should have

| Check | Catches |
|---|---|
| types, including imported JSON (`tsc --noEmit`) | broken code, a row missing a required field |
| tracked marks (`check_tracks.mjs`) | missing or stale tracks, marks across cuts, crowding |
| each generator's `--check` | a generated file that no longer matches its input |
| the shot map's `--check` | graphics on the old cut |
| glyph coverage | a character the shipped font lacks |
| provenance (`film-director`) | a generated shot without a label, a real person without consent |
| captions and sung words (`film-text`) | a caption file that disagrees with its inputs; a word that is never shown |
| the upscale check | frame count, shift, levels, repeats |
| a hash manifest of frozen media (`film-conform`) | any frozen file changed |

Human review is a stage of the pipeline as well: readers per section of the film, then second readers who try to
refute each finding. Picture faults they find go to the director as a table, not into the picture.

## Rows anchor to clips, not frames (film 3)

Film 1's data held absolute film frames in the pixels of one picture; every re-cut invalidated it. Film 3's rule
was "data, not frames": a row names what it belongs to (a clip id, an archive id, a card id, or seconds of the
song), and a **generated shot map** (clip to film range, with any punch-in's transform) resolves it at build time.
Nobody types a film frame into a row. The edit's hash is written into the shot map, the tracks and the checks'
reports, so a stale file is detectable. Result: eight edits between the first preview and the final, without
re-keying the graphics data.
