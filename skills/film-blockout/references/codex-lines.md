# From an approved camera to the image prompt

How film 7 put blockouts into its round 2 first-frame prompt for Codex, and how `scripts/codex_lines.py`
writes the same block per shot. The still prompt itself (look, light, hands, negative rules) stays with
`film-stills`; this block is its geometry part.

## 1. Split the round by need

- Part A: repairs that do not depend on geometry (a hand, a prop's colour) run at once.
- Part B: every shot that depends on geometry waits, shot by shot, until the director has approved that camera on
  the page and answered its question. Film 7: 33 shots in part A, 45 waiting in part B.
- Claude tells Codex which cameras are approved (`check_cameras.py --ids <batch>` passes). If a camera changes,
  the guide and the words change with it: regenerate the block, never edit it.
- Where a block depends on a faulty wall sheet, fix and log the sheet first.

## 2. The block per shot

`python3 scripts/codex_lines.py S070 --write` writes `08-frames/prompts/S070-blockout.md`:

1. **Make after:** the shot whose camera this one repeats (same numbers, or `sameCameraAs`), approved first.
   Shared cameras are made in order, each after the one it repeats is approved (film 7: three shots repeated one
   camera; three more were made from one approved plate; one was a byte copy of another).
2. **Guide render:** `06-production/blockouts/out/<L##>/<ID>-guide.png`.
3. **Attach, in order:** (1) the place sheet, the wall view the lens looks at, chosen from the camera bearing
   (`07-sheets/out/walls/<SET>-<N|E|S|W>.webp`; a straight-down camera takes the set sheet); (2) the guide render,
   with the fixed sentence; (3) the cast sheets of the people in frame; (4) the props of the shot row. Never the
   card, a measuring sheet (`neverAttach`) or a faulty earlier try. Name the wrong wall view too when one caused the
   fault ("do not attach <SET>-N").
4. **Layout (paste into the prompt):** the camera line, one line per person, then the blockout notes, as computed.
   Once the director's camera has replaced the blockout camera (`review.camera` is `"director"`), the notes are left
   out: they describe the old camera and would contradict the camera line.
5. **Props fixed for the setup:** each setup or shot override with its position in the location's frame. Film 7
   wrote these once per set in a continuity section ("Keyboard: straight in front of the CRT (x 2.45, y 6.63),
   square to the desk edge"; "her orange at x 3.24 y 4.55, whole until S490").
6. **Open question and the director's answer.**
7. **The occlusion warning and the REDO rule.**

Then the shot's own repair or prompt text, written to agree with the guide: what is on picture left and right, each
hand by owner, picture side, palm or back, thumb side and grip. If a block contradicts the book or the blockout,
Codex holds the shot and says so.

## 3. A worked block (film 7, shot H070, before approval)

```text
## H070

Location L01 (Union workroom and west cradle bay), set WORK, setup SU04.

Guide render: `06-production/blockouts/out/L01/H070-guide.png`

Attach, in this order:
1. 07-sheets/out/walls/WORK-S.webp  (the S wall view of WORK: the lens looks 175 degrees)
2. `06-production/blockouts/out/L01/H070-guide.png`, with this sentence in the prompt: "The second image is the
   camera and layout guide: copy its camera position, lens, horizon, wall positions, furniture and the place and
   facing of every figure. Its grey shapes are stand-ins; take people, materials and light from the other images."
3. <the scientist's cast sheet> (C02, cast)
Never attach the card, a measuring sheet or a faulty earlier try.

Layout (paste into the prompt):

- Camera at x 2.45, y 7.06, height 1.60 m, looking 175 degrees (compass) and 22 degrees down; 16 mm on a 36 mm
  wide frame (97 degrees across, 16:9).
- scientist: sit, feet at x 3.00, y 6.00, facing 0 degrees, 1.2 m from camera, picture left, about 53 percent of
  frame height; faces the camera; anatomical RIGHT on picture LEFT.
- Camera on a bracket above the CRT against the whiteboard, 1.60 m, 16 mm, tilted 22 degrees down; ...

Question on the card: The brief's 'CRT's own camera' sees the desk from directly above ... Pick one for the whole
SU04 family.
The director's answer: Use H070-ALT, the north-east corner.
```

That answer names another camera, so `apply_review.py` lists it under "needs a decision" and `codex_lines.py`
refuses H070 until the chosen camera is approved: Claude copies H070-ALT's camera into the SU04 family (or retires
H070), rebuilds, and the director confirms.

## 4. The words, checked

The side and hand lines are computed from geometry. Facing north with the camera to the east, the camera sees the
person's right side, and the words say so. Copy them; do not rewrite them from the side rule (`rules.md` section 9).
