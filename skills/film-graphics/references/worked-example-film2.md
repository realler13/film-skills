# Worked example: film 2

A music video of 3,624 frames at 24 fps, 71 shots, 1280x720 plates under a 1920x1080 canvas, with the open,
fictional character Claudia. Its graphics infrastructure was ported from film 1 and then extended. Everything
below belongs to that film. Its notes of 22 and 23 November 2026 describe a pass that was built and benched, with
some re-cut shots still to be measured again; the numbers here are build measurements from those notes.

## What it kept from film 1

One film-frame clock; `PlateSpace` and spans; `React.FC<{clock: number}>` layers; one dev bench per layer; stills
from one bundle; previews over base frames; the overlay export with a cut record; one owner per folder with shared
files read-only.

## What it added

| Addition | Why |
|---|---|
| **Two passes**, `over` (alpha) and `light` (additive on black) | glows and blooms cannot be added by an alpha overlay; the export screen-blends light, then lays over on top |
| **A generated shot map** (project generator with `--check`) | film 1's hand snapshot went stale; the generator refuses a timeline with a gap, and signs each shot's cut |
| **A plate hash in every track and bake** | a re-cut shot fails the check until it is measured again |
| **A quad tracker** for flat surfaces, a box and point tracker, a lamp-onset reader | screens are drawn in code on tracked quads instead of baked into plates |
| **Bakers** for glass highlights, finger mattes and wall plates | a drawn screen has to sit under the take's own reflections and fingers |
| **Interim rows** | the pass is built over today's plates; a row waiting for a new take is drawn by an interim layer and flips to final when the take lands |
| **One ledger** behind every number on screen, self-checking on load | a broken ledger fails the render with the row named |
| **Music-locked and gesture-locked events** kept apart | a frame fixed by the music never moves; a frame read off the picture lives in the track |
| **Reading tiers and waivers** | Tier A strings are measured through the track against a 16 px cap floor; reviewed exceptions carry evidence |
| **A root fade** on the overlay | the graphics fade exactly as the picture does |
| **`disable-partial-raster`** on every render path | frames became identical from run to run |
| **The export refuses an existing name and runs the checker first** | film 1's replaced one |

## How it was built

1. **Design by competition** (`film-ideation`): an inventory of the song line by line, three designers from three
   angles, a judge who scored, grafted and wrote the spec; two later addenda in the same way.
2. **Foundation**: an integrator laid down the shared files (clock, zones, tokens, fonts, motion envelopes, ledger,
   data loaders, mount, compositions); the kit, the photographic insert and the tools were built in parallel; the
   integrator re-checked, type-checked and rendered benches.
3. **Layers**: trackers first, then four layer builders in parallel, one folder each, then the integrator mounted,
   checked, previewed key frames and fixed.
4. **A tools-fix round**: fix, bake, verify, repair. After the tracker fix, 22 of 24 earlier tracks re-made
   identically (0.00 px): the regression test.

The integrator's report listed what was not drawn yet and **who must act** on each item, and the handoff file kept
a re-track list for every shot being re-cut. `film-workflows` has these patterns.

## Measured costs

- One Chromium GPU process per browser: a frame with a tracked, defocused insert took up to 3.8 s at 1280x720 and
  up to 11.5 s at 1920x1080; a frame of cards and text 0.05 to 0.7 s; the light pass 0.1 to 0.4 s.
- A whole render of both passes in one browser with one tab: about 35 to 41 min at 1280x720 and 1 h 35 min at
  1920x1080. Two tabs were slower (49 min and 2 h 5 min). Two browsers on disjoint halves at once: 45 min at
  1920x1080.
- Before the defocus was bounded to each insert's box: about 2 h 10 min and 6 h 15 min.
- Scratch for a full cut: about 2 GB at 1280x720, 4.5 GB at 1920x1080.

## Defects worth remembering

- A finger matte missed the lit underside of a finger by 15 to 20 px, so the interface was drawn across the
  finger: the worst defect in the pass, and invisible on most stills.
- A tracker dropped keys it could not register; the fix was to always keep a key and report what was not read.
- A new take replaced a shot after its screen had been measured: the quad still fitted within a pixel, but the
  measured glow and the baked glass belonged to the old take, and the plate hash said so.
- One 25 GB job with scratch in RAM ended the session; from then on scratch was on disk, heavy jobs ran under
  `systemd-run --user --scope -p MemoryMax=12G`, and tools read frames one at a time.
