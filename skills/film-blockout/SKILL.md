---
name: film-blockout
description: Builds a film's locations as measured three.js grey-box blockouts before any still is made, and lets the director choose and approve each shot's camera on an interactive page. One geometry file and one cameras file per location (metres, x east, y north, compass facing, every assumption listed), mannequins with marks and hands, headless guide renders and the layout in words, an interactive review page (live plan and camera, drag to move and aim, height, tilt, roll and lens, wipe, onion and blink against the first frame, right or wrong, quick answers, notes, JSON export), a script that applies the director's export, per-shot Codex prompt lines (attachment order, guide render, coordinates, shared cameras), and a gate that blocks stills until the camera is approved. Use for 'block out the locations', 'build the sets in 3D', 'where is the camera', 'camera plan', 'check the location', 'the room keeps changing', 'review the cameras', 'apply my camera notes', 'coordinates for the image prompt'.
---

# Film blockout

The image model can paint but it cannot measure, so the measuring happens before the painting. Every wall, door,
prop, person and camera gets a coordinate in a small three.js scene; the director sees each shot's camera on the
plan and through the lens, moves it if it is wrong and says right or wrong; only then does Codex get a grey-box
render of that camera and the layout in words. On film 7, 33 of 90 first frames had failed on geometry the
model guessed (a chair inside a wall, a door standing alone in a park, a CRT that moved round the desk from shot to
shot); the blockouts turned the impossible briefs into questions for the director instead of more failed stills.

This skill builds and reviews the blockouts. It does not write the location bibles or the catalog
(`film-characters`, `film-project`), it does not make the stills (`film-stills`), and in a film made in code it
does not render the film (`film-code`).

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`06-production/blockouts/<L##>/` (`<L##>.json` geometry, `cameras.json` shots), `06-production/blockouts/review-choices.json`,
`06-production/blockouts/out/<L##>/` (git-ignored renders, `layout.json`, `SHOTS.md`), `06-production/pages/locations.html`,
`06-production/reviews/LOCATIONS-*.json` and `-applied.md`, and `08-frames/prompts/<ID>-blockout.md`; never create
new top-level folders; run check_layout.py before reporting done. The code is this skill's `scripts/`, run with
paths from the film's `project.json`; a film that wants it pinned copies `scripts/` into `src/blockouts/`.
A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

Scripts need `python3` 3.10+, Node 18+ and `playwright-core` 1.65.1 with a Chromium build (`npm install` in
`scripts/`, or set `PLAYWRIGHT_CORE`); renders use SwiftShader, never the GPU. In a chat with no shell the rules,
the schema and the prompt shape still apply.

## 1. When

In step 4, as part of the pre-production package of every film with locations: built from the location bibles and
the catalog once they are written, and checked at G4 (film-project's `check_gates.py`: every active set with shots
is in a location's `sets`, and `06-production/pages/locations.html` exists). The director's camera approval comes
in C5 (it may start beside C4) and must be applied before the first frames of the places concerned (step 6). Block
out every set the shot list uses; only a one-shot insert with no room around it may skip it, said in its location
bible and as `"noBlockout": "<reason>"` on its catalog entry.

## 2. The rules (references/rules.md has them in full)

1. **One geometry source per location.** `06-production/blockouts/<L##>/<L##>.json` holds rooms, openings,
   objects, setups and assumptions; `cameras.json` holds the shots. The catalog holds names, dimensions, wall
   descriptions and shot lists. If they disagree the geometry file wins, and the catalog and MODEL-BOOK are
   corrected in the same commit. Sets that are one journey share one coordinate frame (one location).
2. **Units and axes.** Metres. Origin at a named inside corner at finished floor level (`origin`, `originShort`).
   x east, y north, z up. Compass degrees: 0 north, 90 east, 180 south, 270 west; an object's `yaw` is the
   direction its front faces. Lens in mm on a 36 mm wide 16:9 frame (18 mm is 90 degrees across, 35 mm is 54).
3. **Every assumption listed.** A number the book does not state is an `assumed` field on its item and a line
   under `assumptions`. Sizes come from the catalog unrounded.
4. **A camera and marks per shot.** Every shot has `camera` (pos, target, focal, roll; `up` for straight down),
   every person with cast id, height and shoulders from the catalog, feet, facing, pose, arms and head, prop
   overrides with the reason in `notes`, plus `brief`, `notes` and `decision` (the question before the still).
   Shots that repeat a setup use the same camera numbers exactly, or say `sameCameraAs`.
5. **The director approves each camera on the interactive page before any still.** Not a PNG: the page in
   section 4. A still made without an approved camera is not reviewed.
6. **The guide render goes second**, right after the place sheet (the wall view the lens looks at), with the fixed
   sentence; then cast sheets, then props. The card (with labels) is for the director only and is never attached.
7. **Layout in words in the prompt**: the camera line and one line per person (place, facing, the side the camera
   sees, which picture side the anatomical right hand is on), from `layout.json`, never retyped by hand.
8. **Props fixed per setup.** A prop has one position per setup and moves only when the action moves it, said in
   the shot's `props` with a reason. An insert narrower than about half the frame is its own camera with a longer
   lens, not a crop.
9. **A still that disagrees with its approved blockout is a REDO**, whatever else is right in it: walls and
   openings on the frame sides the guide shows, furniture distances, every person's place, side, facing and hands,
   every prop where the setup puts it.
10. **The side rule, corrected.** A person in profile facing picture LEFT shows their LEFT side; facing picture
    RIGHT, their RIGHT side (stand facing east with the camera to your south: it sees your right side). Film 7's
    earlier checks had it backwards. The blockout computes the side from the geometry, so take the words from
    `layout.json` and do not restate the rule from memory.

## 3. Workflow: shot list to approved cameras to prompt lines

1. **Group the sets into locations.** One `L##` per location bible group (`06-production/locations/`); a location
   may hold several catalog sets (`sets` list). Copy `templates/L00.json` and `templates/cameras.json` into
   `06-production/blockouts/L##/`, or turn older one-file scenes into this form with `scripts/split_scene.py`.
2. **Build the geometry** from the catalog `dims`, the four wall descriptions, the measured plan and the props
   table. Openings on their wall with `from`, `to`, `z`; furniture and fittings as objects (kind presets or
   `parts`); every assumption written down. Schema: `references/schema.md`.
3. **Add one camera per shot** of every set the location holds (`shot-inputs.json` rows and the catalog's `shots`
   lists), with the people and the question. Where the brief cannot be shot (a camera that cannot see what it
   must, a room too small for the lens), say so in `decision` and offer a variant (`S070-ALT`) instead of forcing it.
4. **Render**: `node scripts/render.mjs` (or `render.mjs L03`, `render.mjs L03 --shot S070`). About 2 s a camera
   on this kind of machine (film 7: 97 cameras in 155 s). Look at `plan.png` and every card yourself first.
5. **Write the quick answers** in `06-production/blockouts/review-choices.json` (`templates/review-choices.json`):
   short, in the question's own words, at most 8 per shot.
6. **Build the page**: `python3 scripts/build_page.py` writes `06-production/pages/locations.html` (one file,
   about 1.5 MB for 23 locations, opens from `file://`). `--prior 08-frames/reviews/FRAMES-bNN.md` shows the last
   first-frame verdicts. Then `node scripts/review_check.mjs` (section 5) and look at every screenshot.
7. **The director reviews** (in checkpoint C5, before the first frames of those places): right or wrong per
   shot, answers, notes, cameras moved and saved, then Export. Save his file unedited in `06-production/reviews/`.
8. **Apply**: `python3 scripts/apply_review.py 06-production/reviews/LOCATIONS-....json --dry-run`, read it, then
   without `--dry-run`. It refuses any shot whose camera changed since the page was built, writes cameras, verdicts,
   answers and notes into `cameras.json` (old camera kept in `history`), re-renders the changed shots, rebuilds
   the page and writes `LOCATIONS-...-applied.md` with a row for `DECISIONS.md`. An answer that picks another
   camera (`S070-ALT`) is listed under "needs a decision": apply it by hand, then rebuild and ask again.
9. **Gate**: `python3 <film-project>/scripts/check_gates.py <project> --before-frames <batch ids>` must exit 0
   before the batch's first frames (it runs G0 to G5 and `scripts/check_cameras.py --ids <batch>`).
10. **Prompt lines**: `python3 scripts/codex_lines.py <ids> --write` writes `08-frames/prompts/<ID>-blockout.md`
    per approved shot, in a safe order; `film-stills` pastes it into the still prompt. `references/codex-lines.md`.
11. **Check the stills against the blockout**: on the page, the first-frame pane's wipe, onion and blink lay the
    still over the live camera. A disagreement is a REDO (rule 9).

## 4. The review page (references/review-page.md)

One self-contained page: three.js r187 (vendored, SHA-256 checked), `blockout.js`, the app and every location
embedded; first frames linked from `08-frames/out/current/<ID>-start.png`. The director sees, for each shot: the
question band (shot, setup, place, last first-frame verdict, Right and Wrong, the question, quick answers), a live
plan (walls cut at 1.5 m, the camera cone, people with facing and right-shoulder marks, other cameras on demand), a
live camera view, and the first frame at the same size with side by side, wipe, onion and blink. He drags the
camera or its aim on the plan, or edits x, y, height, bearing, tilt, roll and lens (chips 16 to 85 mm); plan, view
and numbers move together; "who stands where" is recomputed for his camera. Keys: `j`/`k` next/previous, `r`/`w`,
`1` to `9` answers, `n` note, `s` save camera, `z` reset, `o` orbit, `b` hold for the first frame, `f` fit, `l`
locations, `?` help. Marks live in his browser (one localStorage key, the page still works without it) and leave
only through Export, schema `film-blockout-review/1`, where every listed shot carries `cameraFrom`.

## 5. Checks before showing anything

- `node scripts/render.mjs --check`: every shot rendered from the current scene (sceneHash per shot in
  `layout.json`). Rendering is deterministic, so a difference is staleness, not noise.
- `python3 scripts/build_page.py --check`: no shot without a camera, no shot id in two locations, quick answers
  valid; a question with " or " and no answers is a warning.
- `node scripts/review_check.mjs`: the acceptance run (desktop 1440 x 900 and phone 390 x 844, light and dark, a
  throwing localStorage, through the server and from `file://`, every location's sample shots). It fails on any
  console error, horizontal scroll, panes off screen, a blank view, dead keys, a drag that does not move the
  camera, an export without the camera or `cameraFrom`, a live view more than 6 of 255 from its guide render.
  When it passes, **look at every screenshot**. Film 7's first page was shown without that look and the director
  rejected it: "it needs to be interactive, not a png".
- `python3 scripts/check_cameras.py`: the gate (section 6).

## 6. The gate

`check_cameras.py` exits 1, listing which stills wait and why, when a shot whose set has a blockout has: no camera;
no camera with verdict `right` whose `cameraApproved` equals the camera now in the file (an approval does not
survive a later camera change); an approved camera whose question has neither answer nor note; a missing or stale
guide render; a `sameCameraAs` that differs; or a shot id in two files. Shots whose sets have no blockout are a
warning (`--require-all` makes them fail). Run it for each first-frame batch through film-project
(`check_gates.py <project> --before-frames <ids>`, which also needs G0 to G5) and record the pass in the batch
task's CAMERA APPROVAL section (film-workflows `templates/codex-prompt.md.tmpl`). G6 runs it over every shot.
`codex_lines.py` refuses the same shots.

## 7. A film made in code

When the film is three.js (film 5), the blockout scene is the set: keep one scene format, let the film's dressed
assets replace the grey boxes by id, and use `cameras.json` as the shot cameras (add `in`, `out` and keyed moves
in the film's own data). The review page then reviews the real picture. Determinism and native 4K stay in
`film-code`; the blockout's SwiftShader renders are for review only. Untested on a code film as of 30 Nov 2026.

## 8. What is not done yet (30 Nov 2026)

- Occlusion is not computed: a person hidden behind a desk still gets a picture side. The words and the prompt
  lines say so; trust the guide render.
- No JSON Schema validator: a misspelt field falls back to a default (a misspelt `facing` gives 0, a misspelt kind
  gives a box). Read the card.
- Fill-the-frame inserts give a guide of one flat colour; the words carry those shots.
- Labels can collide on the PNG cards; the page hides colliding labels.
- Whether the blockouts improve the stills was not yet measured when this was written: on film 7 no still had
  been made from an approved camera yet.

## References and files

- `references/schema.md`: the geometry, cameras, review-export and layout.json formats, every field.
- `references/rules.md`: the location rules in full, with the reason for each.
- `references/review-page.md`: the page's panes, camera model, keys, export, layouts and its acceptance run.
- `references/codex-lines.md`: what goes into the image prompt and in which order, with a worked block.
- `references/lessons.md`: what film 7 taught, the side-rule lesson first.
- `templates/L00.json`, `templates/cameras.json`: a starter location (one room, a door, a window, a desk and
  chair, one setup, one shot with one person). `templates/review-choices.json`: the quick-answer file.
- `scripts/blockout.js` (scene, mannequins, cameras, plan, words), `scripts/viewer.html` (viewer and headless
  modes), `scripts/render.mjs`, `scripts/build_page.py` with `scripts/review/app.js`, `scripts/review/app.css`,
  `scripts/review/skeleton.html`, `scripts/review_check.mjs`, `scripts/apply_review.py` (stands alone: copy it into
  a film that keeps its own blockout code), `scripts/codex_lines.py`, `scripts/check_cameras.py`,
  `scripts/split_scene.py`, `scripts/blockout_data.py` (shared library), `scripts/package.json`,
  `scripts/vendor/three-0.187.0/` (three.js r187 with `SHA256SUMS`).
