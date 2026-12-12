# Lessons from film 7

The blockout system was built on 30 Nov 2026 in about two and a half hours: the rules and the renderer, 23
locations covering the 30 live catalog sets, 97 cameras (89 of the 90 shots plus 8 variants), 1,038 objects, 189
mannequins, 229 written assumptions, 65 questions for the director, then a review page rebuilt once from a spec.

## 1. Our own side rule was backwards

An earlier approval check said "a profile facing picture left shows the person's RIGHT side". Wrong: a person in
profile facing picture LEFT shows their LEFT side; facing picture RIGHT, their RIGHT side (stand facing east with
the camera to your south: it sees your right side). Every verdict that used the sentence had to be read again, and
prompts that carried it may explain some swapped hands, badges and holsters. It was fixed as the first hard rule of
the next prompt. The lesson is larger than the rule: **a rule stated from memory can be wrong for weeks; a rule
computed from geometry cannot.** The blockout's words compute the side from the facing and the camera position;
copy them.

## 2. A review page is a tool, and the screenshot check comes before showing it

The first page was static PNGs: all 29 cones of one room at once, 9 px text, a cream plan in dark mode, a page 48,800
px long, the guide beside the frame and never overlaid, the question under everything with no answer buttons. The
director: "it needs to be interactive, not a png, that needs to be code, and I should be able to choose the angle.
Did you check the html before presenting it to me and do you feel it's good UI?" The honest answer was no. The fix
was to write a UI spec from those screenshots first (problems, goals, every pane, the acceptance check), build to
it, and look at the screenshots before showing it. Two rounds of fixes followed (pane sizes jumping, a wrapped
header, unreadable other cameras, unsaved cameras missing from the export).

## 3. The blockout's main find is the shot no camera can take

Putting a camera in a measured room exposed briefs that were impossible: a "CRT's own camera" that cannot see the
desk below it, a "same framing as" that cannot reach a TV behind a door, a plate that only works in a room 4.5 m wide
when the book says 7.2 m, guards who could only stare into a wall, a street shot that was a mirror image. Each
became a question with quick answers on the page instead of another round of failed stills. Write the question;
offer a variant camera; let the director pick.

## 4. Renders go stale silently

While harvesting the system, 18 of the 263 committed render files were older than their scene files (a pole read
22.6 m away in the committed words and 23.5 m in a fresh render). Rendering is deterministic, so the difference
was staleness, and nothing recorded which scene a render came from. Hence the `sceneHash` per shot in
`layout.json`, `render.mjs --check`, and the gate's stale-render check, and renders kept out of git in `out/`.

## 5. Small things that bit

- A fill-the-frame insert (a slate, a CRT's glass, a door seam) renders as one flat colour: correct, but useless to
  the image model; the words carry it.
- Labels collide on the PNG cards; only the page hides colliding labels.
- The project story file kept describing the static page after the rebuild. Update the story with the change.
- One shot had no camera because no catalog set listed it; a retired set still listed shots; 13 shots were listed
  under two sets. `check_cameras.py` now reports catalog sets with shots that no location lists.
- About 20 fields used in the data were missing from the written schema. `schema.md` lists them all; add a field
  there when you add it to the code.
- The renders were committed (31 MB). In the folder standard they live in `out/`, git-ignored.

## 6. Not yet known

As of the last commit of that day no review had been exported and applied, and no still had been made from an
approved camera, so whether the blockouts improve the stills was not yet measured. Measure it on the next round:
REDO count on geometry before and after.
