# The motion audit: finding every place where the picture dies

A generated take can stop moving while the shot goes on: it parks on a forced last frame, settles before it acts,
resets to its first pose, or a slow retime repeats frames. One such freeze seen by a viewer makes the whole film
look generated. The audit finds them all, once, before the picture is frozen.

It has three stages: a scan that proposes candidates, people or agents who look at each one, and fixes that are
tested before they are proposed. It was run on film 2 ("Please Approve") after the director noticed a character
standing frozen for the last second of a shot.

**What could not be confirmed:** film 2's final audit report had not been written into the project when these notes
were made; only the brief, the scan and the one join that was applied are known. The method below is the brief as
given, not a report of its results.

## 1. Base frames

Every downstream tool reads the delivered cut as one JPEG per film frame:

```bash
ffmpeg -i 11-cut/out/<slug>-rough-v03.mp4 -start_number 0 -fps_mode passthrough -q:v 3 SCRATCH/v03/f%05d.jpg
```

Make the folder again whenever the edit changes, and keep one folder per revision. `SCRATCH` is the film's
scratch folder outside the repository (film-project's layout, section 7): frames are never kept in a stage
folder. Put it on disk, not on a RAM-backed temporary folder: film 2 lost a session to memory exhaustion that way
(`film-workflows`).

## 2. The scan

```bash
uv run --script scripts/motion_scan.py SCRATCH/v03 --shots SHOTS.json --out 12-notes/reviews/motion-scan-v03.json
```

- The report goes in `12-notes/reviews/`, one per cut version, never over an earlier one.
- `SHOTS.json`: a list of shots (or an object with a `shots` list or id-keyed object), each with `startFrame` and
  `endFrame` in film frames, end exclusive (or one `[start, end]` pair named `range` or `film`); `id`, `title` and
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

Even with regions the scan only produces candidates.

## 3. Looking

List the intentional stillness first, so no one reports it: stills moved in code, objects that are meant to be
dead still, a shot's hidden lead-in.

Then, per shot, flag:

- (a) 10 or more frames (0.4 s at 24 fps) where a visible person or acting hand is still while the shot goes on;
- (b) exact repeated frames, with their positions;
- (c) a shot that opens on 10 or more frames of a take still settling;
- (d) a move that reverses or jumps (a cut baked into the take, a morph).

Look at every flagged stretch as a strip of frames labelled with film frame numbers (`film-books` has the sheet
tools), and decide: a defect the audience would feel, or natural stillness (listening, an acted held pose, a still
object).

## 4. Fixes, least costly first, each one tested

1. **Another in or out point, or a speed within 0.9x to 1.1x, in the same take.** Prove it: measure the take's own
   motion over the new range.
2. **Another take of the shot already on disk.**
3. **Only for shots with no person: a slow push made in code** ([code-moves.md](code-moves.md)).
4. **A new take from the frozen frame, joined** ([joins.md](joins.md)).

For 1 and 2 keep the shot's film range, and for a sung or spoken shot keep the lips on the sound: say so if a
change would move them (`film-takes`).

## 5. Running it with agents

Film 2 used three auditors, a third of the film each, and one cross-checker (pattern and safety rules in
`film-workflows`; the brief is [../templates/audit-brief.md](../templates/audit-brief.md)).

- Every auditor gets the same preamble: why the audit exists, the material (cut, base frames, shot ranges, edit
  data with speeds, the scan, face boxes if any), the known intentional stillness, the method, the fix order, and
  where they may write (a scratch folder each, outside the repository; no project files).
- Each returns a fixed shape: the shots checked (including those with no finding), and per finding the shot, film
  range, kind, defect or not, severity (obvious, noticeable, minor, none), what, evidence, and a fix with its route
  (retrim, retime, other-take, code-push, new-take, none) and detail.
- The cross-checker (1) confirms every shot was covered and audits any that was missed; (2) looks again at every
  finding marked a defect, confirms or overturns it with evidence, and tests its fix again; (3) looks again at
  three stretches marked natural, chosen where a person is on screen, so nothing is waved through; (4) writes the
  one report file, `12-notes/reviews/motion-audit-vNN.md` (or `.json`): every shot with its verdict, the defects ranked most visible first with their fixes, the new
  takes needed (first-frame path, prompt, join frame), and the edit changes as exact new segments.
- Tell agents to read frames one at a time or in small batches and to cap memory on heavy commands.
- The audit spends nothing: it proposes new takes, the director approves them.

## 6. After the fixes

Rebuild the cut under a new name, make the base frames again, scan again, and compare the unchanged shots with the
previous cut (difference zero), so a fix in one shot did not move another (`film-conform`).

## The physics review of a raw cut (film 3)

Run on the first cut made of takes alone, before graphics.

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
| ONLY ON PAUSE | found by stepping frames | list for the director with its cost; most stay |
| NONE | checked, holds | record it, so the next reviewer does not re-open it |

Film 3: 7 visible, 26 only on pause, 5 checked and holding. The report also lists what holds (counts, sides), which
is what makes the visible list credible.
