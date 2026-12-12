# Engines: which one, and what each cost

Four ways to make a picture in code. Pick by what the picture needs, not by habit, and keep one engine per film
where you can: two engines drawing the same set disagree about light, scale and colour.

## The table

| | Remotion | Three.js | Blender | HyperFrames |
|---|---|---|---|---|
| Good at | flat type, graphics, overlays, screens, data-driven layers | real-time 3D: low-poly or stylised sets, rigs, crowds, a moving camera | real light, glass, reflections, volumes, a path-traced look | HTML, CSS and JavaScript animation rendered to video |
| Runs | headless Chromium on this machine | headless Chromium (Puppeteer or Playwright) on this machine | the Blender binary, headless, on a second machine | its own CLI, on this machine only |
| Determinism | frame from `useCurrentFrame()` | by contract: `renderFrame(f)` and `t = f / fps` | `apply_state(f)` sets every moving thing per frame; nothing reads the clock; byte-identical reruns not recorded | not recorded |
| Output | PNG frames or an encode; alpha overlays | PNG frames read from the canvas | one PNG per frame, written to a temporary name and renamed | MP4 (the documented output) |
| Worked example | film 1 (graphics pass; one full-frame shot used as a plate), the documentary package of designed pieces | film 5 (whole film), film 6 (about 82% of the picture) | film 6's first build; a documentary's neon title | none (untested, Nov 2026) |
| Skill | `film-graphics` for the overlay; this skill for a full-frame piece | this skill | this skill | this skill, [hyperframes.md](hyperframes.md) |

Versions seen in November 2026: Three.js 0.187.0 with Vite 8.4.0 (both films), puppeteer-core 25.19.0 (film 5),
playwright-core 1.65.1 (film 6), Blender 5.3 (film 6). Pin exact versions in the project's lockfile and re-check
them before a new film.

Remotion pins per project (December 2026): the finished Claudia v1 films (film 1 among them) stay frozen on
4.0.545; a documentary project is on 4.0.547; the latest release is 4.0.549 (7 Dec 2026), the pin for a new
film. A finished film keeps the version its cuts were made with, so an old render can be repeated byte for byte.

## Time per frame (measured)

| Engine and setting | Frame | Time | Source |
|---|---|---|---|
| Blender Cycles | 1080p | about 75 s | film 6 look test, second machine |
| Blender Eevee, 24 samples, tuned | 1080p | about 3 to 10 s | same test |
| Blender Workbench (animatic), 50% size | 960x540 | about 0.1 s | film 6 README |
| Blender Cycles on the second machine's GPU | 1080p neon title | about 7 to 36 s | documentary title, `film-motion/references/designed-pieces.md` |
| Three.js on SwiftShader | 1920x1080 and 3840x2160 | not recorded per frame | films 5 and 6 |

Film 6's look-test verdict on Cycles against Eevee: the stills were close, and "that difference does not justify
about 4-5x the time per frame". When Blender is the plan, start with Eevee and move a piece to Cycles only when a
still at full size shows what Eevee cannot do.

## Three.js

Choose it when the look is stylised (film 5: flat-shaded polygons, one colour per face, no shadow maps,
antialiasing off on purpose, scan lines and a chroma offset in a post pass) or when the scene must share code
with something else that runs in a browser (film 6 shares one WebGL renderer, the car mesh and the circuit with
the film's playable racing game, so the racer on Saturday and the stalled shell on Monday are the same object).

What it asks of you: the determinism contract ([determinism.md](determinism.md)), software GL and few pages
([rendering.md](rendering.md)), and your own checks for geometry (bodies inside furniture, cameras inside walls),
because nothing in a real-time engine stops two meshes occupying the same space.

## Blender

Choose it for real light: glass tubes with gas that glows, reflections in a curved screen, a sodium-lit factory
haze. Run it on a second machine, one job at a time, through a lock ([blender.md](blender.md)). Build everything
from a Python script so the scene can be rebuilt, reviewed as text and re-run after a note.

**The move away from Blender (film 6).** The Blender build was complete: every set, 71 cameras, a resumable
overnight Eevee render of all 5,443 frames. Then the director's notes asked for:

- no realistic person;
- the operator in the real T-shirt;
- every screen facing the operator;
- screen content rendered separately, so it can be redrawn without touching a shot.

The Three.js engine met all four and checks each in code: a faceless coded figure, the shirt print vectorised
from a photo of the real shirt, an audit that fails the render when a screen turns more than 25 degrees from the
operator's eye, and screen pictures exported as independent layers. The lesson is not "Three.js beats Blender":
it is that the engine is chosen against the director's notes, and that throwing a build away is allowed once the
knowledge (camera fixes, set measurements) has been carried over.

**The rule after it.** Once a piece's idea, timing and look are agreed in code, real 3D goes to Blender; flat
graphics, type and compositing stay in code. Export the approved timing from the code version as data so the
motion does not change in the move (the documentary's neon title matched its camera to 0 px).

## Remotion

Choose it for anything flat: type, a desktop, an interface, a chart, a screen insert, a mascot drawn in SVG. The
graphics pass over a finished picture is `film-graphics`. A full-frame Remotion picture can also be a shot of the
film: film 1's sampler shot was a Remotion render conformed as a plate like any take. Treat such a piece like any
other here: hash its frames, version it, render it natively at 4K for the master.

**Upgrading Remotion safely (December 2026).** Only at a clean break: never while any render of the project is
running or queued, because a half-old, half-new piece cannot be repeated.

1. Set every `remotion` and `@remotion/*` entry in `package.json` to the same exact version (no `^` or `~`),
   then run `npm install`. All Remotion packages must be on the same version.
2. Re-run the project's renderer patch (for example `tools/remotion/patch_renderer.sh`) straight away, and
   check that it reports success on the new files (it stops on a pattern that no longer matches).
   `npm install` replaces the patched files, and an unpatched renderer quietly drops the house rules the patch
   forces: software GL (swangle), one page per render and the locked Chromium behind the shared lock.
3. Run `npx remotion versions` and confirm every package shows the same version.
4. Render one piece twice and compare the frame hashes (`scripts/frame_hashes.py compare`). Byte-identical
   frames are the proof the upgrade kept the determinism contract; until then, render nothing else.
5. Never use `npx remotion upgrade`: it changes more than the packages (it also updates agent skills) and does
   not re-apply the renderer patch.

Record the old and new version and the hash result in the project's `DECISIONS.md`.

## HyperFrames

An open-source framework from HeyGen (Apache 2.0) that renders HTML, CSS and JavaScript animation to MP4 and
ships agent skills. No project has used it. Rules and the one-piece trial: [hyperframes.md](hyperframes.md).

## Choosing, in order

1. Is it flat (type, interface, chart, screen)? Remotion.
2. Is it 3D with a stylised or flat look, or does it share code with a browser game or tool? Three.js.
3. Does it need real light, glass or reflections, and are idea, timing and look already agreed? Blender.
4. Is it an HTML animation someone wants to try in HyperFrames? Only as the one-piece trial, with the
   director's yes for anything online.
5. In every case: can the shot be a still with a code move instead (`film-motion`, rung 1)? That is cheaper still.
