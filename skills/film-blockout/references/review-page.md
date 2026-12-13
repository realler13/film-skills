# The location review page

## 1. How it is built

The review page is a live camera editor. The first page was static pictures, and the director said: "it needs
to be interactive, not a png, that needs to be code, and I should be able to choose the angle." The live
version was "exactly what I wanted to see". Keep the live controls in the director's review.

**Page route, checked 12 Dec 2026.** `build_page.py` writes the page itself, following
`film-books/references/pagekit.md`, “Decisions sit next to their pictures”. The lead opens it in the director's
browser (Brave Origin in this studio). Show kept material and runnable choices only.
Keep faults, rejected pictures and `--prior` verdicts in the internal review.

From the film root the lead runs these commands outside the sandbox.

```bash
bash scripts/blockout.sh render
bash scripts/blockout.sh render --check
python3 scripts/build_page.py .
bash scripts/blockout.sh review-check --out 06-production/blockouts/out/review-check
```

- The bash entry point calls `scripts/render.mjs` or `scripts/review_check.mjs`.
  The original environment specified Python 3.10+, Node 18+ and the `playwright-core`
  pin in `scripts/package.json`. Install with `npm install` in that script folder or
  set `PLAYWRIGHT_CORE` to an existing installation. Use a working Chromium with SwiftShader.
  Supply Pillow to `python3` for quantisation above the PNG cap (300 KB by default).
- Render one view with `bash scripts/blockout.sh render L03 --shot S070`.
  Inspect `plan.png` and every card. Inspect the clean guide for missing or hidden people.
  `--check` compares guide and card presence and the scene hash for each shot.
- The editor embeds the merged scenes, choices, shot places, `scripts/blockout.js`,
  `scripts/review/` and the checked vendor modules. Blob URLs let the modules load
  from a local file. First frames stay relative links. Keep only approved images in
  the current slots used for director review. For local serving use
  `bash scripts/blockout.sh render --serve`. For a private diagnostic build add
  `--prior 08-frames/reviews/FRAMES-b01.md` with the actual review file.
- `build_page.py` writes `06-production/pages/locations.html` itself (pagekit has no editor embedding).
  Each question sits in one line next to its view, its recommended answer pre-ticked (`"default": true` in
  `review-choices.json`). A default is never camera approval. Link it from the production page.
- An agent without a display applies an export with `--no-render --no-page`; the lead then renders and
  rebuilds the page.

## 2. Editor controls

- **Top bar:** title, the build stamp (`built YYYY-MM-DD HH:MM PT`, also exported as `pageBuilt`), counts (right,
  wrong, open), Export, Theme (auto, light, dark, remembered), `?`. Below 1280 px the title shortens with an
  ellipsis; on a phone the stamp wraps to its own line.
- **Left rail:** filter (all, not reviewed, wrong, camera changed, with notes); locations in first-shot order with
  progress; the selected location's shots with the optional internal verdict chip, the review mark, a dot for a changed camera (hollow: draft, filled: saved)
  and a short line of what the shot shows. The URL hash holds the selection (`#L01/S070`).
- **Question band:** location, shot, setup and place,  Right and Wrong; "For the director"
  and the question as the most prominent text; quick-answer buttons plus "Other (write a note)". A shot and its
  `-ALT` share one answer. A shot without a question shows the brief and notes instead, so the band keeps its height.
- **Plan, live:** an orthographic three.js top view of the scene, with every mesh whose bottom is above 1.5 m hidden so walls read as
  sections and tables as footprints, rendered on demand. An SVG overlay on the same transform draws the selected
  camera (cone, dashed centre line, camera glyph, aim ring), the blockout camera as a dashed ghost when changed, the
  people (shoulder circle, facing line, right-shoulder dot, tag), tags with collision hiding and tooltips, a north
  arrow, a scale bar, a grid, the origin. A straight-down camera shows its footprint. "Other cameras" shows the
  location's other cameras as short wedges, full cone on hover, click to select. Fit shot, fit room, zoom, pan.
- **Choosing the angle:** drag the camera glyph (the aim stays; Shift moves both; Alt turns off the 5 cm snap),
  drag the aim ring, arrow keys nudge a focused handle 5 cm (Shift 50 cm). The angle panel edits x, y, height,
  bearing (with its compass word), tilt, roll, lens (log slider 10 to 135 mm, chips 16 18 24 28 35 50 85, field of
  view shown), distance to aim read only. Height changes keep the tilt, bearing changes keep the distance, tilt
  changes keep the distance to the aim; at tilt -89.5 or below the camera keeps an `up` vector. In the camera pane,
  drag looks around, Orbit circles the aim, wheel or pinch changes the lens, Shift + wheel dollies.
- **Camera, live:** the shot camera at 16:9 with the guide render's lighting, so an unchanged camera matches
  `<ID>-guide.png` (the acceptance run checks it). Toggles: Labels (tags, R and L hands), Thirds, Orbit; on touch,
  Adjust (otherwise a swipe scrolls the page).
- **Reset to blockout**, **Back to my saved camera**, **Save my camera**, and an amber "Camera changed, not saved"
  pill. An unsaved edit is kept as a draft per shot. "Who stands where" is recomputed for the working camera.
- **First frame:** the same size, under the camera view. Side by side, wipe (draggable divider over the live view),
  onion (opacity slider), blink (every 0.7 s; hold `b`). Because it overlays the live view, an edited camera can be
  checked against what the image model drew. Variants show their base shot's frame; click opens the full PNG.
- **Notes** per shot, saved as typed. Folded: brief and notes, who stands where, assumptions, the legend.

## 3. Keys

`j`/`k` next/previous (follows the filter, crosses locations), `r`/`w` right/wrong (again clears), `1` to `9` quick
answers, `n` note, `s` save camera, `z` reset, `o` orbit, `b` hold for the first frame, `f` fit, `l` locations
drawer, `?` help. Keys do nothing while typing in a field.

## 4. Layouts

Desktop from 1280 px: rail 272 px, two columns, question band, plan, camera and first frame all visible without
scrolling at 1440 x 900. 900 to 1279 px: the rail becomes a drawer. Under 900 px: one column with a shot picker
sheet, wide answer buttons, camera, first frame, plan, controls and a sticky Previous/Next bar.

## 5. State and export

One localStorage key (project.json `blockout.storageKey`), every access in try/catch; without storage the page
still works and the export dialog says "This browser is not keeping your marks; export before closing." Export
opens a dialog with the JSON, the counts, Copy and Download; shots with unsaved drafts are listed with "Save them
and include". Schema `film-blockout-review/1` (`schema.md`). The page never writes scene files and never edits
rooms, objects or people. Edit geometry in the source files. Save the camera export
separately. Only this export carries `cameraFrom`. Never feed a pagekit answer file
to `scripts/apply_review.py`.

## 6. The acceptance run, `scripts/review_check.mjs`

SwiftShader only. Opens the page from `file://` and once through `render.mjs --serve`; 1440 x 900 and 390 x 844,
light and dark; a 1100 px drawer view; a throwing localStorage. Test shots come from the page's own data (the
first shot, the first with two or more answers, the first straight-down camera, the other cameras of
the dragged shot's location). It fails on any console or page error, horizontal scroll, panes off screen on load, unequal or non-16:9
camera and frame panes, a blank canvas, dead keys, a drag that moves under 0.3 m or moves the aim or changes
nothing, no pill or ghost, Save without a filled dot, Reset not restoring, blink not alternating, the wrong number
of other cameras, no footprint for a straight-down camera, an export without the camera, the answer or
`cameraFrom`, reload losing state, a served view more than 6 of 255 from its guide render, a path outside the
project not refused, a first frame not loading, an em-dash, a page over 4 MB. Each location's first, middle and
last shots must render a plan and a cone, and the lens and height sliders must change both views.

The lead inspects every screenshot, and the page itself at desktop and 390 px
in light and dark modes with the controls open. Check filters, blank states, long
questions, comparisons and export. Fix and repeat if anything clips or hides a choice. On film 7's 23 locations and 97 cameras (split into this
form, 30 Nov 2026) the page was 1.45 MB and every check passed.

## 7. What film 7 fixed on the way

- The first page was pictures: every cone of a location at once (29 in one room, labels on top of each other), 9 px
  text, a cream plan in dark mode, a 48,800 px page, guide and frame side by side at 340 px and never overlaid, the
  question under everything with no answer buttons. Fixed by writing a UI spec from those screenshots first, then
  building to it.
- Pane sizes jumped with the length of the question; the header wrapped and pushed Right and Wrong to a second row;
  28 full cones were unreadable. Fixed with a fixed-height band, a one-line header, other cameras as short wedges.
- Unsaved cameras were missing from the export; "Save them and include" was added.
