# The motion audit

A forced end frame left a character frozen for the last second on film 2. Other takes
settle before acting or reset to the first pose. Retiming can repeat frames.
The scan suggests candidates. Inspect them and test the fixes before picture lock.
The original evidence covers the brief, scan and applied join, not a final audit tally.

## 1. Base frames

Create a new scratch directory for this revision. Extract one JPEG per film frame.

```bash
ffmpeg -i 11-cut/out/film-rough-v03.mp4 -start_number 0 -fps_mode passthrough -q:v 3 SCRATCH/v03/f%05d.jpg
```

Make the folder again whenever the edit changes, and keep one folder per revision. `SCRATCH` is the film's
scratch folder outside the repository (`film-project/references/layout.md` section 17): frames are never kept in a stage
folder. Put it on disk, not on a RAM-backed temporary folder: film 2 lost a session to memory exhaustion that way
(`film-workflows`).

## 2. The scan

```bash
python3 scripts/motion_scan.py SCRATCH/v03 --shots SHOTS.json --out 12-notes/reviews/motion-scan-v03.json
```

- The report goes in `12-notes/reviews/`, one per cut version, never over an earlier one.
- `SHOTS.json`: the film-frame range of each shot, from `11-cut/edit-decisions.json` or `06-production/shots.json`
  moved to the film clock; a list of shots (or an object with a `shots` list or id-keyed object), each with
  `startFrame` and `endFrame` (optional: the next shot's start, or `totalFrames` for the last) in film frames, end exclusive (or one `[start, end]` pair named `range` or `film`); `id`, `title` and
  `roi` optional. Without `--shots` the folder is one
  shot, which is how to scan a single take.
- Motion is the mean absolute difference between neighbouring frames in grey levels, at 192 px wide.
- A **stop** is a run of at least 5 frames (`--min-run`) under max(0.35, 0.2 x the shot's median) (`--floor`,
  `--rel`). A shot is flagged if it has a stop, or if it is lively (median above 1.5) and its last 12 frames
  average under a quarter of the median (`--lively`, `--tail`, `--tail-ratio`).
- `--repeat-below 0.02` also lists frames that repeat the one before, which is how slow retimes and end padding
  show. This option was added for this skill and tested only on a synthetic clip; real encoded repeats are not
  always exactly zero, so tune the level on a known repeat first.
- Frames are read one at a time. Film 2's 3,624 frames took about 12 seconds, and the scan flagged 16 of its 71
  shots: the one defect the director had seen, and inserts that were still by design.

The thresholds are film 2's (1280x720, 24 fps, mostly handheld-looking takes). A film of locked-off photographs
needs none of this; a film of fast action may need a higher floor.

### The limit, and the region option

Over the whole frame the scan only catches a freeze when **everything** stops. A person who freezes while rain,
lights or the camera keep moving is invisible to it. It also flags stillness that is meant: an object on a table,
a held title.

So measure inside the region that should move. Give a shot `"roi": [x, y, w, h]` (pixels of the stored frames, or
fractions of the frame when all four values are 1 or less), or pass `--roi` for every shot without one. Use the
face box grown to the body for a person, or a box round the acting hand. Tested on a synthetic clip with a
permanently noisy background and a box that stops at frame 60: the whole-frame scan reported nothing, and the
region scan reported a stop over [60, 120).

Check background people separately. A moving lead can mask a frozen crowd. Inspect
contact, collisions and paths through solid objects frame by frame on coded action.

## 3. Looking

List the intentional stillness first, so no one reports it: stills moved in code, objects that are meant to be
dead still, a shot's hidden lead-in.

Then, per shot, flag:

- (a) 10 or more frames (0.4 s at 24 fps) where a visible person or acting hand is still while the shot goes on;
- (b) exact repeated frames, with their positions;
- (c) a shot that opens on 10 or more frames of a take still settling;
- (d) a move that reverses or jumps (a cut baked into the take, a morph).

Look at every flagged stretch as a strip of frames labelled with film frame numbers (`film-books` section 7), and decide: a defect the audience would feel, or natural stillness (listening, an acted held pose, a still
object).

## 4. Fixes, least costly first, each one tested

1. **Another in or out point.** Measure motion over the new range. For a retime use
   `film-takes/references/placement.md` section 1. Film 2 tested 0.9x to 1.1x and checked playback.
2. **Another take of the shot already on disk.**
3. **Only for shots with no person: a slow push made in code** ([code-moves.md](code-moves.md)).
4. **A new take from the frozen frame, joined** ([joins.md](joins.md)).

For 1 and 2 keep the shot's film range, and for a sung or spoken shot keep the lips on the sound: say so if a
change would move them (`film-takes`).

## 5. Running it with agents

Film 2 used three auditors, a third each, and one cross-checker. Use the
[brief](../templates/audit-brief.md) for the common inputs, scratch limits, output
schema and independent checks. Follow `film-workflows` sections 3 to 5.
Only the cross-checker writes `12-notes/reviews/motion-audit-vNN.md` or the JSON
equivalent. Lead with the most visible defect. Spend nothing during review.

## 6. After the fixes

Rebuild the cut under a new name, make the base frames again, scan again, and compare the unchanged shots with the
previous cut (difference zero), so a fix in one shot did not move another (`film-conform`).

## The physics review of a raw cut (film 3)

Run before graphics. Save `12-notes/reviews/physics-vNN.md`.

How it was checked:

- Every frame of the export was extracted. Each take segment was laid out on its own sheet (12 frames a second, 6
  for segments over 2.5 s), and the frames before and after each cut were set side by side.
- Every frame was stepped through at full size around fast action: drops, hand-offs, pulls, arrivals, impacts.
  Small objects were cropped at full size.
- Counts were followed across shots (how many keys on the ring, how many chips, which side each person stands on).

Each finding gets a grade and the smallest fix:

| Grade | Meaning | What to do |
|---|---|---|
| VISIBLE | seen at normal speed | fix now, from the edit ladder first |
| ONLY ON PAUSE | found by stepping frames | log it with the cost and raise unresolved decisions with the director |
| NONE | checked, holds | record it, so the next reviewer does not re-open it |

Film 3: 7 visible, 26 only on pause, 5 checked and holding. The report also lists what holds (counts, sides), which
is what makes the visible list credible.
