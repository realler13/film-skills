# Location rules

Written from film 7, 30 Nov 2026, after a first-frame round in which 33 of 90 frames failed on geometry
the image model guessed. The aim: nobody guesses. Every wall, door, prop, person and camera has a coordinate before
any image is generated. The director's words that started it: "write down the rules for locations, generate those
locations in three.js or an engine that gives the right size understanding, provide the coordinates as part of the
imagegen prompt for Codex; I want to see the camera angle for the shots on the plan of the location and to be able
to say if it's right or wrong". Then, after a page of pictures: "it needs to be interactive, not a png, that needs
to be code, and I should be able to choose the angle".

## 1. One source of truth per location

1. Every set has one catalog entry (`06-production/catalog.json`: name, dimensions, the four wall descriptions,
   the shot list) and belongs to one location folder `06-production/blockouts/<L##>/`. The geometry file holds the
   geometry. If they disagree, the geometry file wins for geometry, and the catalog and MODEL-BOOK are corrected in
   the same commit. *Why: two sources drift; film 7's book said a 7.2 m room while the kept plate only worked at
   about 4.5 m, and nobody knew until a camera was put in it.*
2. Geometry and shots are two files. Applying the director's answers only ever touches `cameras.json`, and a diff
   of the geometry stays readable.
3. Sets that are one journey (a route, a crossing seen from both sides, a corridor and the lift at its end) share
   one coordinate frame, so one location. *Film 7: the fork, the branch and the crossing on one "route" origin; the
   crossing's front and rear views had shown the same facade on both sides until they were placed in one frame.*

## 2. Everything has a coordinate

The origin (a named inside corner at finished floor level), the axes (x east, y north, z up); every room with its
ceiling height and the walls it does not have; every opening on its wall with its extent and heights (sill and
head, hinge, lever, swing, mullions, transom); every fixed piece of furniture, fitting and light; every prop seen in
more than one shot. Compass degrees for every facing.

## 3. No silent numbers

Anything the book does not state is an `assumed` field on that item and a line under `assumptions` (film 7: 229
lines over 23 locations). Sizes come from the catalog's cast and props tables, unrounded (a 42 x 42 x 41 cm CRT, a
177 cm man). A number that only looks better is not a reason to change it.

## 4. Every shot gets a camera and a blocking

Camera (pos, target, lens, roll; `up` for a straight-down insert), every person with cast id, height and shoulders
from the catalog, feet, facing, pose, arms and head; every prop that is not in its setup position (`props`, with
the reason in `notes`); `brief`, `notes` and `decision`. Shots that repeat a setup use the same camera numbers
exactly (or `sameCameraAs`), so their guide renders are identical.

When the brief cannot be shot, the blockout says so instead of forcing it. Film 7's examples: "the CRT's own camera"
cannot see the desk directly below it (a variant camera was offered); "same framing as" a shot cannot include a TV
on the other side of the door; from the brief's 1.40 m camera the man pushing the cradle hides the lead, so the
camera rose to 1.95 m; guards could only "stare into the wall" in a 1.80 m corridor, so they turned side-on and a
door opened onto a corridor beyond; a street shot was a mirror image of its street. Each became a question for the
director, not another failed still.

## 5. The director approves each camera before any still

The order is fixed:

1. Claude builds or updates the scene, renders it (`render.mjs`), looks at the plan and every card, and builds the
   page (`build_page.py`), then runs the acceptance check and looks at its screenshots.
2. The director reviews each shot on the interactive page: the plan with the camera cone, the people with their
   facing and right-shoulder marks, the live view with R and L on every hand, the first frame laid over it. He
   answers each question, says right or wrong, and moves the camera if it is wrong.
3. His export is applied (`apply_review.py`); `check_cameras.py` passes for the batch.
4. Only an approved camera goes to Codex. A still made without one is not reviewed.

## 6. What goes into the image prompt

1. Attachment order: the place sheet (the wall view the lens looks at), then the guide render, then the cast
   sheets, then the props. The prompt says: "The second image is the camera and layout guide: copy its camera
   position, lens, horizon, wall positions, furniture and the place and facing of every figure. Its grey shapes
   are stand-ins; take people, materials and light from the other images."
2. The guide has no labels. The card, which has labels, is for the director only and is never attached; nor is a
   measuring sheet or a faulty earlier try.
3. The layout is stated in words from `layout.json`: the camera line, then one line per person with the side the
   camera sees and which picture side the right hand is on. The blockout notes follow. Prop positions are given
   once per setup in the location's frame.
4. The film's negative rules stay as they are (no text, blank screens, lips closed, hand counts).
5. If a camera changes, the guide and the words change with it: regenerate the lines, never edit them by hand.

## 7. Continuity

1. A prop has one position per setup and moves only when the action moves it; the shot that moves it says so in
   `props` with a reason.
2. Setup props live in `setups.<SU>.props`; a shot inherits its setup and may override it.
3. A repeated setup reuses the master plate where the shot list says so, and its camera is identical.
4. An insert that would be a crop of a wide narrower than about half the frame width is its own camera at the same
   position with a longer lens (the blockout shows the lens). *Film 7: a crop of the lobby wide deep enough to show
   three 30 cm panels was a fifth of the frame.*

## 8. Checking a still against the blockout

A still that disagrees with its approved blockout is a REDO, whatever else is right in it. At full size, and with
the page's wipe, onion and blink over the live camera:

- walls, doors, windows and glass on the frame sides the guide shows;
- furniture at the right distance: where the desk front, the floor line and the wall corners fall;
- every person at the guide's place, side and facing, with the right and left hands on the picture sides the words
  state, then the hand rules (trace each hand to its forearm and shoulder, thumb side, five digits, natural joints);
- every prop where the setup puts it.

## 9. The side rule

A person in profile facing picture LEFT shows their LEFT side; facing picture RIGHT, their RIGHT side. Test it:
stand facing east with the camera to your south; it sees your right side. Film 7's earlier approval checks said the
opposite and every verdict that used the sentence had to be read again. The blockout computes the side from the
facing and the camera position, so the words in `layout.json` cannot carry this mistake: copy them, do not restate
the rule from memory.

## 10. Exteriors

The same schema: one room for the plot with `ceiling: false` and an `exterior` ground, or no rooms at all and
everything as objects (with `planBounds`); facades are objects. Kerbs, crossings and marks are objects or `mark`
outlines so people's marks can be given in metres ("his marks at x -0.35, hers at x 0.40, on the pavement at
y 31.65").
