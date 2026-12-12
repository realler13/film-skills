# Reviewing takes: intake, sheets, the review round

Contents: 1. Intake · 2. Sheets and scans · 3. The seven failure classes · 4. The review
round · 5. What cross-checkers caught · 6. Checks reviewers ran · 7. Fresh eyes and
calibration · 8. Other checks before release

Worked example throughout: film 2, "Please Approve" (a 2:31 music video, 24 fps, takes from
Veo by hand in Google Flow and from Seedance 2.5; five regeneration rounds, each reviewed this
way, in about a day and a half; model versions as of November 2026).
Lessons marked "Claudia films" come from the Claudia guides (claudia.gallery).

## 1. Intake: which take is which shot

Sites save takes under their own names. Do not rename them in the download folder
(`09-takes/<supplier>/out/raw/`) and do not ask the director to. The project's own copies get the take plan's names on intake
(`scripts/ingest_takes.py`: 48x27 RGB, 1 minus normalised RMSE, copy never move, `takes.json`;
`data-files.md` section 2). The correlation matcher below reports only.

```bash
uv run --script scripts/match_takes.py --refs 08-frames/out/current/ --out 09-takes/reviews/rNN-match.json 09-takes/flow/out/raw/*.mp4
```

- A take made from a still starts on that still. Film 2: real matches scored 0.996 to
  0.999; the next candidate about 0.13. (Re-run on four takes while writing this skill:
  0.997 to 0.999; runners-up 0.15 to 0.61, the highest between two near-identical props.)
- Put every candidate first frame in `--refs`: the stills, and the first frames a model
  kit built (a kit may crop or pad the still).
- A score in between (the tool marks it `??` under 0.9, a working default) means look:
  the model reframed, the take came from an edited still, or the reference is missing.
- A take that continues another take starts on a frame of that take, not on a still: add
  that extracted frame to the references.
- A take generated from a vocal window carries the window as its soundtrack, so it can
  also be matched by sound: correlate the take's level envelope (10 ms, log energy) with
  each job's window over about ±0.4 s and take the best. Film 2 did this for hand-run
  Seedance takes; the lag found is a first hint of the offset.
- The match file lives in the review folder (`09-takes/reviews/`). The takes' folders are
  never touched: no renames, no moves. If the conform reads another folder, hard-link the
  chosen takes into it under their own names (film-conform owns that step).
- Some site file names contain a real ellipsis character (U+2026), not three dots. Quote
  paths and never retype a name.

## 2. Sheets and scans

"Contact sheets are how agents look. A sheet nobody opened is not a review." (Claudia films)

```bash
python3 scripts/take_sheets.py strip TAKE.mp4 <scratch>/sheets/TAKE.jpg                 # whole take, 15 tiles
python3 scripts/take_sheets.py strip TAKE.mp4 <scratch>/sheets/TAKE.jpg --used 24:85    # used frames lit
python3 scripts/take_sheets.py shots table.json <scratch>/sheets/ --takes-dir 09-takes/flow/out/ --spares
python3 scripts/take_sheets.py strip TAKE.mp4 <scratch>/mouth.jpg --from 40 --to 70 --every 1 \
        --crop 520,120,240,200 --cols 10                                      # every frame, enlarged
python3 scripts/usable_window.py 09-takes/flow/out/*.mp4 --json <scratch>/windows.json  # cuts, holds, spans
```

- **A strip per take**: tiles labelled with source frame numbers, so a finding can name
  frames. Film 2 used every 6th or 12th frame; the default here spreads 15 tiles.
- **A sheet per shot** when a cut exists: the still, seven frames of the plate as cut
  labelled with film frames, then each take the shot uses, used frames lit and the rest
  dimmed. A sheet per spare take too (`--spares`): spares are where free fixes hide.
- **Faces enlarged.** A whole-frame tile hides what matters. Use `--crop` with `--every 1`
  for the face, the mouth, a hand or a screen. Film 2 also tiled the largest face of every
  shot into one lineup image (OpenCV face detection over the plates): that single image is
  what made "the walks are three different women" visible at a glance. A lineup is worth
  building whenever one character appears in many shots.
- **Full size when it counts.** Reviewers extract full-size frames into their own scratch
  folder for fingers, faces, screens, the frame an action lands on. A 230 px thumbnail once
  hid a third arm (Claudia films).
- **The cut scan** (`usable_window.py`): a cut is a step over max(12 levels, 5 x the take's
  median) at 96x54 grey, the largest within three frames either side; a hold is 12 frames or
  more under 0.6 levels (that number was recorded in the Claudia toolkit at 160x90, so holds
  here are candidates). Checked while reviewing this skill on a synthetic take with a
  spliced-in cut and a 23-frame freeze: both were found at the right frames; no real take
  with a baked-in cut was in the test set. A one-frame glitch can sit under 5 x the median
  (the toolkit records one at 2.7 x): `--cut-floor 6 --cut-ratio 4` is a more sensitive
  second pass. A still frame (a title card, a locked-off empty set) reads as one long hold.
- The scan gives candidates, not verdicts. It finds the model's own edits; it does
  not find a slow morph, and a whole-frame step stays low on flat colour even while a
  person moves. Film 2's reviewers quoted it as evidence: "frame differences stay even
  (median 6.0, max 7.3), so there is no baked-in cut".

Sheets are made in scratch on disk; only the sheets a later session needs are kept in the project, in
`09-takes/out/sheets/` (git-ignored). film-books owns sheet pages for the director (contact sheets, review
pages); this skill's sheets are for reviewers.

## 3. The seven failure classes

Check all seven on every take. The wording in `templates/review-brief.md` is film 2's
brief made generic.

1. **Story logic.** The shot shows what the board needs, the right way round. (Film 2: a
   badge tap that should open a gate; in the take the barrier swings shut and mist puffs.)
2. **Geography and continuity** with the neighbours: place, wardrobe, light, direction of
   travel, size in frame.
3. **The character.** Identity marks on the correct sides, the right age, the same face
   from shot to shot, the look's wardrobe. The rules come from the project's rules file
   (film-characters owns it).
4. **Other people.** Who may be in focus; everyone else as the rules file says.
5. **AI artifacts.** Morphing, wrong fingers, garbled text or interface, things appearing
   or vanishing, a baked-in cut or camera jump, physics errors, unmotivated mist or glow.
   Lettering holds only when it is big in frame (film 6: a 30 px cap garbled, 200 px held;
   `data-files.md` section 7); read it on crops of the take, not of the still.
6. **Damage done by the edit.** Above about 1.25x fast-forward shows, above 1.5x it is
   obvious on a singing face; below 1.0x frames repeat or are interpolated and may smear;
   a crop softens; a cut inside a shot may jump.
7. **Sung or spoken shots.** The mouth forms words on the words and rests on the rests.

Check a take against the story and the board, not against its own prompt (Claudia films):
a take can do exactly what a bad prompt asked.

## 4. The review round

Run it as a workflow (film-workflows owns orchestration; this is the pattern).

1. **Prepare**: match file, sheets, cut scan, and for sung shots the measurements already
   made (word table, sync cost and map). State them in the brief, so reviewers confirm or
   overturn instead of deriving them again.
2. **Reviewers in parallel by natural group**, not by count: film 2 grouped by place
   (morning, walks, work, home, sung). A group shares a set, a look and continuity, so one
   reviewer sees the neighbours. Each reviewer writes only under its own scratch folder.
3. **Each returns JSON** in the shape of `templates/verdict.schema.json`: every take's
   verdict with frames, the chosen take, the segment, a re-roll with the exact change.
4. **`scripts/check_verdicts.py`** computes use / reroll / invalid from that JSON. An empty
   review is a failure: a run that hit a usage limit once reported success with nothing in
   it (Claudia films).
5. **One cross-checker** (`templates/crosscheck-brief.md`): coverage, every chosen take at
   full size, every positive finding re-looked at, negatives sampled, continuity across the
   groups, segments exact. It writes the one project file.
6. **The director sees pictures**: the chosen frames and the open questions as a sheet or
   page (film-books), never a description of them.

A single-shot round uses the same shape with one reviewer and one cross-checker and the
instruction "compare it honestly with the take in the cut: if the new take's lips are
worse, say so". At most two review-and-fix rounds on one thing before the director decides
(Claudia films).

Cheaper models are fine for reviewers and the catalogue of spares; keep the cross-check and
anything that measures or builds on the session's main model (the director's preference on
both films).

## 5. What cross-checkers caught that reviewers missed (film 2)

- An in-point that put a press outside its graphics window (moved by 5 frames).
- A chosen take that was not in the folder the conform reads.
- A timing change that needed the board and the edit file (`11-cut/edit-decisions.json`) changed together.
- Stills whose screens were smaller than the graphics spec's minimums.
- Small prop continuity slips between adjacent shots.
- A kept shot that now clashed with its re-made neighbour.

## 6. Checks reviewers ran (film 2)

- **Baked-in cuts**: the step between frames along the take; a spike several times its
  neighbours is a cut or a jump.
- **No pop at the head**: compare the step from frame 0 to 1 with the steady level. The
  default is never the take's first two frames: the first is the input still, sharper than
  what follows.
- **Size and light across a cut**: hair width in pixels, wall luma, the frame's mean,
  compared with the shot on the other side of the cut.
- **Room for graphics**: the calmest third of the frame under a line of text; where a hand
  is on the frame a tap must land.
- **Gesture windows**: each gesture has a music target and a window (a key press at film
  1440, window 1434 to 1446). Choose the in-point that lands the gesture at 1.0x. "The fix
  is a new in-point, never a retime: a retimed hand smears."
- **Alternates** recorded with their trade-offs, so the director can swap without another
  review.

## 7. Fresh eyes and calibration (Claudia films)

- Add a **fresh-eyes reviewer who has not read the prompts or seen the film**, on sheets of
  the cut as shown (eight frames a shot, 4 x 2 at 640 x 360, plus full-size frames). People
  who know the prompt see what was asked for; a viewer sees what is there. It fixes nothing:
  it lists faults, and separately lists choices for the director.
- After notes are applied, a **checker that did not do the work** renders each note's moment
  (before, at, after) and reports each note done or not, with what it saw. It never edits.
- **Calibrate on the director.** Reviewers once scored 6 to 7.5 a cut the director called
  "perfect. change nothing." Reviewers find faults; the director decides what matters.

## 8. Other checks before release

- **Logos and brands.** A real logo on a vehicle in a take was listed "for the director"
  (film 2). Surface it; do not decide it.
- **Age and identity drift.** A face that grows younger, rounder or simply other along the
  take. Film 2: a face about 65 px tall in a full-figure frame was "too small for the model
  to hold"; the fix was a closer still (face about a sixth of the frame height), not
  another roll. film-characters owns the drift checks.
- **Hands.** Count fingers at full size on the frames you choose, and on the frame a hand
  acts.
- **Real people.** A generated face that resembles a real person, in a film that did not
  ask for one, goes to the director like a logo does. See the rules in SKILL.md.
- **Flash and strobe.** Before release run a photosensitivity check on the cut: the Claudia
  kit's `cut flash FILM.mp4` follows WCAG 2.3.1 (more than 3 flashes in any second fails;
  it prints JSON and exits 1 on a failure). See `kit-sync.md`.
- **A safety and canon scan** of every generated take before release: one Claudia film
  found 12 blocks in 96 "final" takes.
- **Whole-film motion** (frozen stretches, repeated frames, a move that reverses) is the
  motion audit in film-motion.
