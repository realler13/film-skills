---
name: film-motion
description: "Chooses how every shot moves and plans the takes inside a budget. Picks a supplier and an approach per shot (Google Flow from a first frame, first plus last frame, continue from a frame, elements; Seedance reference mode for lip sync; code; a still with a code move; a local edit or a reused clip), writes the take plan (outputs, seconds, retries, ceilings, budget sums per supplier, run five first) and checks it. Also gives code-made moves, joins, the dead-motion scan and the edit ladder that repairs a take without a new generation, and says which methods invent pixels. Use when asked 'which supplier', 'plan the takes', 'how many generations', 'stay in budget', 'elements or first frame', 'animate this photo', 'add a Ken Burns move', 'join these two takes', 'the take stops moving', 'make a loop', or 'can we fix this take without regenerating'."
---

# film-motion

How a shot moves is a decision before it is a technique. This skill makes that decision for every shot (step 7
of the director's process: which supplier, which approach, how many generations and how long, inside a budget),
writes it down as the take plan, then gives the code-made moves and the joins in full. For each model method it
gives one paragraph and a link: the prompt detail lives in `film-flow` and `film-seedance`, code-made pictures in
`film-code`.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`06-production/shot-inputs.json` (the `take` objects of the take plan), `10-code/out/moves/` (code-move clips),
`08-frames/out/joins/` (frames extracted for a continuation), `09-takes/<supplier>/out/` (joined clips and loops,
under new names), `11-cut/` (edit-ladder repairs in the edit data, repaired stills in `11-cut/out/stills/`) and
`12-notes/reviews/` (motion scans, motion audits, physics reviews); never create new top-level folders; run
check_layout.py before reporting done. Frames extracted for a scan go in scratch outside the repository.

The lessons come from four music videos used here as worked examples: film 1 ("Arch, by the Way"), film 2
("Please Approve", with the open character Claudia), film 3 ("Five Percent (Still Mine)") and film 4,
from the motion package of a documentary in production (section 3a), and from the published notes of
the Claudia films (claudia.gallery). They are examples, never assumptions about your project.

Terms used throughout: a **still** is one image; a **take** is one generated or shot clip; a **plate** is a take
conformed to its shot's exact length; a **code move** is camera motion computed from a still, with every output pixel
taken from that still; frames are zero-based and out points are exclusive.

## 1. The ladder of motion

Start at the top. Go down a rung only when the shot needs what the rung above cannot give. The third column decides
what may be shown as record.

| Rung | Method | Inputs | Changes the source picture? | Use it for | Where |
|---|---|---|---|---|---|
| 1 | Code move: push, pull, pan | one still | No. Every pixel is the picture | archival photographs, documents, maps, letters; a failed insert | section 3 |
| 2 | Parallax (2.5D) | one still and a depth map | Slightly: what was hidden behind the foreground is filled in | a picture that deserves a shot of its own | section 4 |
| 3 | Motion graphics in code | data, type, the picture underneath | No. Drawn on top and plainly graphic | dates, names, quotes, maps, timelines, any interface or text | `film-graphics`, `film-text` |
| 4 | Joins and dissolves | two stills or two takes | No | between stills; a take continued from its own frame | section 5 |
| 5 | Image-to-video from a first frame | a still and a prompt | **Yes. Everything after frame 0 is invented** | generated B-roll and reconstructions only | `film-flow`, `film-seedance` |
| 6 | First and last frame | two stills (the last an edit of the first) | Yes | a move that must land on a known picture | section 7 |
| 7 | Lip-synced take from real audio | a still, a face sheet, a voice window | Yes | a fictional or consented character speaking or singing | `film-seedance` |

Rungs 5 to 7 invent pixels. Never run them (or a video edit, an extension, or a learned upscaler) on a real
photograph, document or piece of footage that the film presents as record. The full rules are in
[references/real-people.md](references/real-people.md); read it before any shot that shows a real person.

More on each rung, with costs: [references/ladder.md](references/ladder.md).

## 1a. The edit ladder: before any new take

When a take in the cut has a fault, climb this ladder before asking for a generation. Each rung is a change to the
edit data and a rebuild (`film-conform` has the keys). On film 3, six of eight director's notes on a preview were
fixed here. Detail and the cases: [references/edit-ladder.md](references/edit-ladder.md).

| Rung | Fix | Holds when | Limit found |
|---|---|---|---|
| 1 | **Trim** past the fault, or end before it | the fault is at an end of the window | the slot must be filled by another rung or a neighbour |
| 2 | **Slow the stillest seconds** to cover a trim | nothing visibly moves: no hand in frame, no cloth, no walk | 0.3x to 0.9x was used; any visible slow motion is a failure |
| 3 | **Punch in** so the fault leaves the frame | the fault is near an edge; the subject survives the crop | 1.5x to 1.9x from a 720p take is a little soft and was accepted |
| 4 | **Freeze on a repaired still**, with a small change of size to hide the jump | the shot is nearly static at that moment | the repaired still is a new file, never written over the take |
| 5 | **Paint out** a small stray object | a locked shot, a patch of a few pixels (15 x 23 px on film 3) | not for anything that moves across texture |
| 6 | **An in-world glitch** of 2 to 4 frames over a continuity break | the film's world has screens or power that can flicker | once or twice a film |
| 7 | **A grade** to close a colour gap between two takes of one view | the gap is tone, not content | |
| 8 | **Cut in a spare take** already reviewed as usable | a KEEP alternate exists | check its own window |

Only then: a new take from the same still with one clause changed, then a new still (`film-flow`, `film-stills`).

## 2. Decide by shot type

1. **Archival photograph.** A code move (rung 1). At most a small parallax (rung 2) that adds or moves no person.
   Never image-to-video. Keep the source id in the clip's name.
2. **Document, map, letter, newspaper page.** A code move to the passage, then a highlight or caption drawn in code
   (rung 3). The text must stay the real text: never a model.
3. **Interface, screen, any readable text.** Always code. Never ask a video model for text or an interface (on a
   Claudia film one wrote "Windows nects our permision"). In generated takes ask for blank screens and draw the text afterwards
   (`film-graphics`).
4. **Generated B-roll** (a place, an object, weather). A still first, approved; then image-to-video with one action
   and one camera move (rung 5). If the take fails twice and no living person is in it, fall back to a code move on
   the still.
5. **Reconstruction** (a scene re-staged with a designed character). The same as B-roll, with the character built
   by `film-characters`, and a label on screen while it plays. Not modelled on a real person without consent.
6. **Performance** (a character sings or speaks). Rung 7 with the real voice (`film-seedance`). A single short hook
   can work from Veo and be placed by the lips; anything faster or longer needs the audio reference (learned on
   film 2: Veo cannot hear the song and sang an eight-word line about twice too slowly).
7. **Interview or real footage.** Found and cut, not generated (`archive-footage`, `transcript`, `shotfinder`).
   Reframe or move it only in code. Never a generated mouth or voice on a real person.
8. **A take that is nearly right but stops moving.** Section 5 and section 6.

Documentary cases in detail: [references/documentary-motion.md](references/documentary-motion.md).

## 2a. Supplier and approach

After the first frames pass (G6) and before any take, every shot gets one supplier and one approach. Read the
picker and the provider's quote on the day; the names below are November 2026. Full table with inputs, failure
modes and the films' evidence: [references/suppliers.md](references/suppliers.md).

| Approach | Fits | Goes in | Owner |
|---|---|---|---|
| Flow, Omni 1.2, **start frame only** | **the default** for a generated shot with no sung or spoken words | the approved still, a 60 to 140 word prompt | `film-flow` |
| Flow, start plus end frame | only when the end still is a one-change edit of the start; end-frame takes park, so the tail is unused | start still, end still | `film-flow` |
| Flow, continue from a frame | a take right until it parks; a shot longer than one take | the earlier take's own frame | `film-flow`, section 5 |
| Flow, elements or ingredients | a prop or sheet a first frame cannot hold. **Untested, Nov 2026**: no project used it; try on one clip and record | reference sheets | `film-flow` |
| Seedance 2.5, reference mode | **sung or spoken lip sync** (the director's rule: Seedance when a film needs lip sync) | still, face sheet, a gated window of the vocal stem | `film-seedance` |
| Seedance elements; Seedance start plus end | **untested, Nov 2026** | sheets; start and end stills | `film-seedance` |
| Code | interfaces, text, designed pieces, real 3D, coded films (Three.js, Blender, Remotion, HyperFrames) | edit data, a render line | `film-code` |
| A still with a code move | a push, pull or pan is enough; the fallback after two failed takes with no living person | the still, an exact frame count | section 3 |
| Local edit, zero paid tries | the still, a composite, black, or a trim of material already held | what is on disk | `film-conform` |
| Reuse a clip | the same picture twice | the downloaded take and a window | `film-conform` |

- **Plates and sheets stay out of Flow.** They are inputs for stills, not takes (film 4: "they never go into
  Flow"), unless an elements mode is chosen deliberately and the reason written in the row.
- **One still, one clip.** The same picture twice is a reused clip, never a second generation from one still.
- **Lip sync is Seedance.** Film 6 tried sung close-ups in Flow alone to spend nothing extra; five of its six
  were held on the approved still in the cut pending a reroll.
- **Screen and page content is post** (`film-graphics`): every take asks for blank screens with trackable corners.

## 2b. The take plan

One row per clip, as the `take` object inside each row of `06-production/shot-inputs.json` (no second
take-plan file; film-project owns the rows; an older film maps the path in `project.json` `paths`). Fields: shot id, supplier, model, approach, inputs (paths), the still's
SHA-256, prompt file, outputs planned, seconds per output, planned retries, rate (credits or money per second or
per output, with the date it was read), ceiling, the edit length and the handle, and the "in post" line saying
what code adds. Code rows carry zero credits and a render line (engine, frames, machine). Schema and rules:
[references/take-plan.md](references/take-plan.md); example rows:
[templates/take-plan.json.tmpl](templates/take-plan.json.tmpl).

- **Generated length is at least the edit length plus the handle.** The prompt finishes the action in the first
  N seconds and holds for the rest (film 7).
- **Budget sums by supplier** against the caps in `project.json` (film-project), first pass and with retries.
  The director approves the plan with a number at C7 (`film-director`); gate G7 needs that yes.
- **Run five first**, look at them, then the rest in batches.
- **A new still makes its prompt stale**: the row records the still's SHA-256.
- Rates come from the picker on the day; free-credit days (film 6 counted 50 free Flow credits a day, Nov 2026)
  are an option for the director, not the plan.
- **Takes are generated at 720p** (step 9: everything is first made at 720p). The upscale waits for the final
  cut (`film-finish`).

Film 7, priced and not run on 30 Nov 2026: Frames to Video, Omni Flash 1.2, 720p, at 3 credits per
generated second. First pass 69 outputs, 304 s, 912 credits; with all planned retries 91 outputs, 402 s, 1,206
credits. Each row reads like "One 4-second output, up to 2 total. Ceiling 24 credits."; 21 of its 90 shots read
"Local edit. Zero paid tries or generated seconds."

```bash
python3 scripts/check_take_plan.py --budget flow=1206      # 06-production/shot-inputs.json by default
python3 scripts/check_take_plan.py --batch 1 --takes 09-takes
```

The checker sums outputs, seconds and cost per supplier; fails on a row over its ceiling, a total over the
budget, a paid row with no still or prompt file, a stale still, a Flow prompt outside 60 to 140 words, or an edit
longer than the generated take; and prints the generate-now list. It writes nothing: `film-flow` and
`film-seedance` write `09-takes/generate-now.json` from the same rows.

## 3. Code moves

A move needs a reason: reveal a detail, follow a gaze, land on a face as its name is said. "A still with a slow
zoom is not a shot", and a viewer's verdict on unmotivated moves was "i hate the random camera movements" (both
from the Claudia notes). If no reason comes to mind, hold the still or cut.

`scripts/photo_move.sh` makes the clip with ffmpeg:

```bash
scripts/photo_move.sh 08-frames/out/current/S020-start.png 10-code/out/moves/S020-push-v01.mp4 --move push --frames 150
scripts/photo_move.sh 04-archive/A07/media/group.png 10-code/out/moves/S031-A07-push-v01.mp4 --move push --amount 0.3 --focus 0.62,0.35 --frames 96 --fps 24
scripts/photo_move.sh 04-archive/A12/media/letter.jpg 10-code/out/moves/S044-A12-pan-down-v01.mp4 --move pan-down --frames 120 --fps 24 --size 1280x720 --fit cover
```

- Moves: `push`, `pull`, `pan-right`, `pan-left`, `pan-down`, `pan-up`. Defaults: 1920x1080, 30 fps, 15 % push,
  1.2x pan zoom, smooth easing.
- **Exact length.** `--frames N` gives exactly N frames; the script counts them and fails otherwise. Compute N from
  the shot's length in the edit data, not from seconds by eye.
- **Oversize first.** ffmpeg's `zoompan` places its window on whole source pixels, so a slow move on a small picture
  stutters. The script scales the picture to four times the output first (`--oversize`). Measured on ffmpeg n9.1,
  a 5 % push over 150 frames at 1920x1080: frame-to-frame change had a spread of 2.8 levels without oversizing and
  0.5 with it.
- **Shape is a decision.** A picture that is not the output's shape is refused until you choose `--fit cover`
  (crop) or `--fit pad` (plain background), per picture.
- **Nothing is overwritten.** An existing output is refused; write a new name (the next `-vNN`).
- **Where it goes.** Clips in `10-code/out/moves/`, named by shot, source id and move; the source stays in
  `08-frames/out/` or `04-archive/<source-id>/media/`, never copied. The command goes in the shot's note in
  `11-cut/edit-decisions.json`.

For sub-pixel moves, custom easing curves, or a move that must follow keyed positions, do it in Remotion with
`interpolate` on `scale` and `translate`. The raw ffmpeg lines, the Remotion component and the keyed-pan pattern
from film 1's vertical promos are in [references/code-moves.md](references/code-moves.md).

Limits learned on film 2: a code push replaced an insert the video model failed three times, and it worked because
the shot was 18 frames long and showed no living person. A long code move on a person reads as a photograph.

## 3a. Designed pieces: one thing moves

A designed piece is code-drawn motion with objects in it: a title sign, a television set that archive plays in, a
page that lifts a quote, a card with a small visual. A documentary's package of eighteen such pieces, reviewed in
five waves by two directors, left these rules. Numbers, versions and the notes behind each:
[references/designed-pieces.md](references/designed-pieces.md).

- **Hold the set still and move only the hero object.** A set, its camera and its background all drifting read as
  "the whole thing moves". The accepted version locked the camera from frame 0 and moved one cassette: in, seated,
  picture, out. A second mover needs a reason as much as a camera move does (section 3).
- **Slow the key action until it cannot be missed, and give it a beat when it lands.** An insert of 16 frames was
  missed, 24 was "still too fast", 48 frames plus an 8-frame seated beat was accepted (about 24 fps). The way out
  may be shorter than the way in, but not a blink (14 frames became 36).
- **Ease by role.** The object eases out into its rest; a camera, where one moves, eases in and out; nothing
  starts or stops linearly. Write each move's top speed per frame in the version's notes, so "a bit faster" is a
  number between two known ones.
- **Slower is a time map, not a re-animation.** Stretch the approved timing by mapping frames, and re-time by hand
  only what must keep its natural rate (a flicker hashed on the output frame). The approved motion stays the motion.
- **Draw real objects at their true proportions.** A cassette drawn 10.3:1 read as "a cartridge, not a VHS"; the
  real spine is 187 x 25 mm, 7.48:1. Look up the dimensions before drawing anything a viewer has held.
- **Look for what was never asked for.** A flat offset shadow read as a dark slab and a floor plane as a stray
  line, for three versions. Step through stills on the brightest background and name every shape; delete the ones
  nobody ordered.
- **Where the files go.** Source in `src/pieces/<piece>/`, its spec and reviews in `10-code/<piece>/`, renders
  in `10-code/out/<piece>-vNN/` (film-project's layout).
- **Labels on objects come from data**, per use (the act, a number, the clip's year), never one drawn label.
- **Never a hole or a cut-out where something is excluded.** A rule kept a real face out of a traced treatment;
  the first version left a black hole over it and the second let the faces float alone. The answer was the whole
  real image dim (about 30 %) under the treatment from frame 0. Check what the frame says, not only that the rule
  was obeyed.
- **Real archive inside a drawn set stays untreated**: no scan lines or grain on the record's pixels
  ([references/documentary-motion.md](references/documentary-motion.md)).
- **Real 3D goes to a path tracer once idea and timing are agreed.** Glass, light, reflections and a 3D camera in
  a browser renderer were slow and flat; flat type, graphics and compositing stay in code. Export the timing from
  the code version so the approved motion does not change. How to run it (Blender on a second machine, one job
  at a time, every frame checked): `film-code`.
- **Sound for a physical object is modelled on its real sources.** A generated hum that drifted in pitch was
  heard as "radio waves"; the replacement used fixed mains harmonics, noise for everything that moves, and a relay
  clunk on the exact sample. Motion and sound are designed together.
- **Every option reaches the director as a playing clip**, in each aspect, with its sound: "I can't approve stills
  for a moving thing". Stills are the builder's own checks (`film-books`, section 5).

## 4. Parallax

A depth map (for example from Depth Anything V2) splits a still into layers that move at different speeds, so the
camera seems to travel through the picture. Per-frame mattes (BiRefNet, SAM 2) can also let type pass behind a
subject. The Claudia notes add: each 2.5D shot needs a treatment of its own, and never the same one twice in a row.

- **It fills in.** Whatever was behind the foreground is invented. On an archival photograph keep the move to a few
  percent of the frame so nothing invented becomes readable, and never let it add or move a person. If that is not
  enough motion, use rung 1.
- **Tool, untested here.** DepthFlow (on PyPI, licence AGPL-3.0) turns one image into a parallax video from a depth
  map. Neither film used it. Test it on the target machine before promising it, call it as a tool, and do not copy
  its code into a project with another licence.

## 5. Joins

Use a join when a take is right until it parks, or when a shot needs more length than one take gives.

1. Find the frame where the earlier take is still good (section 6, then by eye).
2. Extract **that take's own frame**, unchanged:
   `scripts/extract_frame.sh 09-takes/flow/out/S029-t02.mp4 N 08-frames/out/joins/S029-hold-fN.png`. Not the still the take
   was asked to reach, and not an edit: on one Claudia film an edited still was 1.7 % larger and the seam jumped.
3. Generate take B from that frame as its first frame (`film-flow`). Write that the subject moves from the very
   first moment, and lock the camera as in the first frame.
4. Join: `scripts/join_takes.py 09-takes/flow/out/S029-joined-r01.mp4 --a TAKE_A IN OUT --b TAKE_B IN OUT
   --dissolve 6`, the takes being `09-takes/<supplier>/out/<ID>-tNN.mp4`. The result is
   (OUT_A - IN_A) + (OUT_B - IN_B) - N frames. The short dissolve hides the small colour and grain difference a
   re-render leaves. The script keeps take A's colour tags, checks the frame count and refuses an existing name.
5. Point the shot at the joined clip in `11-cut/edit-decisions.json` (`film-conform`) and put both takes and the
   rebuild command in the shot's note.

Do not chain many continuations: each one darkens and drifts (the Claudia notes replaced a chain with one long take).
Between two stills, a plain cross-dissolve is enough. A loop is a join of a clip with itself:
`scripts/loop_clip.sh 09-takes/flow/out/S012-t01.mp4 09-takes/flow/out/S012-loop-r01.mp4 --dissolve 0.5`, for
locked-off ambient takes only.

Step by step, with film 2's join as the worked example and the plan template:
[references/joins.md](references/joins.md), [templates/join-plan.md](templates/join-plan.md).

## 6. Finding dead motion

Generated takes stop: a take made with a forced last frame parks on it (film 2: it moved until source frame 107,
then stood still for a second), and models reset to the first pose or settle before acting.

```bash
ffmpeg -i 11-cut/out/<slug>-rough-v03.mp4 -start_number 0 -fps_mode passthrough -q:v 3 SCRATCH/v03/f%05d.jpg
uv run --script scripts/motion_scan.py SCRATCH/v03 --shots SHOTS.json --out 12-notes/reviews/motion-scan-v03.json
```

`SCRATCH` is the film's scratch folder outside the repository (never a folder a reboot clears); `SHOTS.json`
gives each shot's film-frame range (from `11-cut/edit-decisions.json`, or `06-production/shots.json` moved to the
film clock). The scan measures frame-to-frame change per shot and lists "stops": runs of 5 or more frames under
max(0.35 levels, 0.2 x the shot's median). It reads one frame at a time.

**Its limit:** over the whole frame it only sees a freeze when everything stops. A person who freezes while rain,
lights or the camera keep moving is invisible to it, and a deliberately still object is flagged. So give shots a
region (`"roi": [x, y, w, h]` on the shot, or `--roi`) round the person or the acting hand, treat every result as a
candidate, and look at each one. Run on film 2's cut it flagged 16 of 71 shots: the one
defect the director had seen, and also inserts that were still by design.

The full audit (scan, then agents look, then the least costly fix, tested):
[references/motion-audit.md](references/motion-audit.md), [templates/audit-brief.md](templates/audit-brief.md).

**A physics review of the raw cut** finds the opposite fault: things that move wrongly. A critic steps through
every frame around fast action and around every cut, counts objects across shots (keys on a ring, chips, fans), and
grades each finding VISIBLE at normal speed, ONLY ON PAUSE, or NONE (checked, holds), each with the smallest fix
from the edit ladder. Film 3's raw cut: 7 visible, 26 only on pause, 5 checked and holding. Fix the visible ones;
list the rest for the director. Reports go in `12-notes/reviews/` (`motion-audit-vNN.md`, `physics-vNN.md`).
Method: [references/motion-audit.md](references/motion-audit.md).

## 7. Model methods, one paragraph each

Which supplier and approach a shot gets is section 2a and [references/suppliers.md](references/suppliers.md).
Prompt rules, settings and prices belong to `film-flow` and `film-seedance`; model lists change monthly, so check
which models exist today. The full table with the films' notes: [references/model-methods.md](references/model-methods.md).

- **First frame and prompt.** The default. Approve the still first (`film-stills`): its faults are in every frame.
  One action timed in seconds, one camera move, the light, what must not happen, what must stay fixed. One take, or two where the stakes are high (`film-flow`).
- **First and last frame.** Only when a move must land on a known picture. The last frame must be an edit of the
  first, or the two do not share a camera and the model joins them with a dissolve. Expect the tail to park on the
  last frame: cut before it or continue from it.
- **Continuation.** Section 5: start from the earlier take's own frame at the moment the new take begins.
- **Extension.** Give a real clip as the video reference; the model returns only new frames. Product support
  changes: Veo Extend in Flow was retired on 5 November 2026 (to be re-checked), so plan on continuation instead.
- **Video edit.** Re-dress, re-light or replace a background on a take. It re-renders every pixel and re-textures
  without recomposing, so keep original pixels where small detail matters. Never on record footage.
- **Motion reference.** A rough guide clip or clay render steers the movement. It is a rough guide, not a precise
  reference: a guide that lost a limb loses it in the result.
- **Lip-synced take.** A first frame, the face sheet and a window of the real vocal (`film-seedance`). Fictional or
  consented characters only.
- **Loop.** One still as both first and last frame, camera locked, then `scripts/loop_clip.sh`.
- **Cut-out on green.** A first frame on one flat green, edge to edge, with room above the head; key it and place
  it in a coded world. Shoot wider than the shot needs.

## 8. Standing rules

Each one was paid for on a film; the reason is given so it can be weighed, not just obeyed.

- **Never slow a take below 1x where anything visibly moves.** The motion steps. Cut away, add a take or shoot
  again. (Film 2's conform repeats frames between 0.84x and 1x and interpolates below 0.84x, which smears.) The one
  exception film 3 used: the stillest seconds of a take, with no hand or cloth in frame, slowed to cover a trim
  (section 1a).
- **A motion take may run up to about 1.3x** so an action lands on its sound (the Claudia notes; film 2's reviewers
  found fast-forward begins to show above about 1.25x). A sung take stays at 1x while singing; film 2's house range
  for sung shots was 0.9x to 1.15x. Retime itself is `film-conform`.
- **Never show a take's first two frames.** The input still is sharper than what follows, and it pops.
- **The camera rests before the cut**, and a move starts on a downbeat. One dominant move per take.
- **Write movement, not posture.** Posture rules in every prompt froze the character; mood words stack and read cold.
- **Know each take's usable window** before editing, and draw only inside it (`film-takes`).
- **No learned upscaler on generated takes unless tested for the film.** The Claudia films found them waxy and
  shimmering and kept Lanczos; film 1 tested one for its whole picture, with a frame-for-frame check, and used it
  (`film-finish`). Test on one shot, then decide.
- **Try a new method on one shot before the film.**
- **Fix in the edit first (section 1a); then by shooting again with better words or a better first frame.** Do not
  repaint a face, a hand or an action in a take. A patch of a few pixels over a stray object on a locked shot, and
  a freeze on a repaired still, are edit repairs recorded in the edit data, not painting.
- **A lit screen with nothing on it reads as empty.** Where a take leaves sets or monitors glowing blank and no
  footage belongs there, draw snow or a tint in code at the take's own glow level, seeded by the film frame, so
  the light on the room still matches ([references/code-moves.md](references/code-moves.md)).
- **Label what is generated**, and keep provenance marks (SynthID, C2PA, visible watermarks) on generated takes.

## Files in this skill

All scripts run with `--help`. The shell scripts and `join_takes.py` need only ffmpeg; `motion_scan.py` runs
through `uv`, which fetches numpy and Pillow; `check_take_plan.py` is standard library only.

| File | Does |
|---|---|
| `scripts/check_take_plan.py` | checks the take plan, sums it per supplier against the budget, prints the generate-now list |
| `scripts/photo_move.sh` | push, pull or pan from a still to a clip of exact length |
| `scripts/extract_frame.sh` | one exact frame of a take as a PNG, for a continuation |
| `scripts/join_takes.py` | two takes into one clip with a short dissolve |
| `scripts/loop_clip.sh` | a seamless loop by dissolving a clip's end into its start |
| `scripts/motion_scan.py` | per-shot motion and the runs where the picture stops |
| `references/suppliers.md` | every supplier and approach: when, inputs, failure modes, owner |
| `references/take-plan.md` | the `take` object, the rules, the budget, film 7's worked example, the checker |
| `references/ladder.md`, `references/edit-ladder.md` | the ladder of motion and the edit ladder, in detail |
| `references/code-moves.md`, `references/joins.md` | code moves and joins, step by step |
| `references/designed-pieces.md`, `references/documentary-motion.md` | designed pieces; documentary cases |
| `references/model-methods.md`, `references/motion-audit.md` | every model method; the motion audit |
| `references/real-people.md` | the rules for real people and record material |
| `templates/take-plan.json.tmpl` | example rows of the `take` object, one per approach |
| `templates/join-plan.md`, `templates/audit-brief.md` | a join plan; a motion audit brief |

`join_takes.py` and `motion_scan.py` are adapted from film 2's own tools.

## Related skills

`film-director` (where this step sits, C7 and the spending rules), `film-project` (`project.json` budget caps,
`shot-inputs.json` rows, gate G7), `film-stills` (first and last frames), `film-flow` and `film-seedance` (prompts,
settings, runs and `generate-now.json`), `film-code` (code-made pictures: Three.js, Blender, Remotion,
HyperFrames), `film-takes` (review, usable windows, sync), `film-conform` (retime, crop, placing a take or a
joined clip in the cut), `film-graphics` (tracked graphics, screens), `film-finish` (upscale), `film-text`
(labels and captions), and the installed `archive-footage` and `shotfinder` for real material.
