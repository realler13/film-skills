---
name: film-code
description: "Makes video in code, with no generation: a whole film, most of a film, or pieces inside a mixed-media film (sets, screens, designed pieces, CGI effects such as a hologram). Chooses the engine (Three.js in headless Chromium, Blender on a second machine, Remotion, HyperFrames as an untested option), holds the determinism contract (frame f is t = f/30, no clock, no unseeded random, same frame same bytes), renders safely (software GL, few pages, a shared lock, resume from hashed PNGs, versions never overwritten), sets footage slots and screen layers for mixed media, briefs Codex as the builder and reviews by frame and cause, and renders natively at 3840x2160. Use when asked to 'make it in code', 'three.js film', 'render in Blender', 'coded scene', 'mixed media', 'hologram', 'CGI effect', 'HyperFrames', or 'native 4K render'."
---

# film-code

Pictures made by a program instead of a video model: Three.js scenes, Blender scenes, Remotion pictures and, as
an option no project has used yet, HyperFrames. This is step 8 of the director's process (code-made video needs
no video generation; code-made pieces are part of a mixed-media film, mixed and matched with generated shots) and
the CGI part of step 9 (effects and motion are done in post-production).

What it does not hold: choosing which shots are code (`film-motion`, the `code` supplier in the take plan); the
graphics overlay, tracking and compositing in Remotion (`film-graphics`); cutting code pieces into the film
(`film-conform`); the upscale and the 4K master of the whole film (`film-finish`); the render slot, memory caps
and agent patterns (`film-workflows`); proof pages (`film-books`).

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `10-code/`
(per piece `10-code/<piece>/SPEC.md`, `review.md`, `review-items.json` and `frames-vNN.sha256.json`; frames and
review renders in `10-code/out/<piece>-vNN/`), the build folder `src/pieces/<piece>/` (with its own `data/`), and
the build brief `06-production/tasks/CODEX-BUILD-BRIEF.md`; never create new top-level folders; run
check_layout.py before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

The method comes from two films made in November 2026, used as labelled worked examples: **film 5** ("A Pint or
Two", 100% Three.js, built by Codex from Claude's brief, eight review cuts, a native 4K master) and **film 6**
(film 6, about 82% code: a factory built first in Blender, then in one Three.js engine, with generated band
takes playing on CRT televisions inside it). Their numbers are examples, never assumptions about your film.
Versions and timings are dated November 2026: re-check them.

Terms: a **piece** is one code-made picture with its own frame range (a shot, a sequence, a whole film); a
**render** is one numbered folder of PNG frames plus its manifest; a **version** is a render that has been
encoded and shown, and its name is never written again; a **layer** is a picture rendered separately so it can
be redrawn or composited without re-rendering the shot; a **slot** is a place in a coded scene where footage
plays. Frames are zero-based on the film clock; out points are exclusive.

## 1. When code

- **A whole film.** Film 5: no generated images, no generated video, no footage. Every set, character, screen
  and label is Three.js geometry drawn at 30 fps (4,941 frames). What it bought: nothing to generate, so nothing
  billed; no off-canon character footage to fix; every frame reproducible by a program.
- **Mostly code.** Film 6: 71 shots of factory, booth, bedroom arcade and clock room in code; the band tape
  (generated stills animated in Google Flow) only ever plays on CRTs inside the coded factory. The contrast is
  the point: clean code world, grubby generated life on its televisions.
- **Pieces in a generated film.** Designed pieces (a title, a television set that archive plays in,
  `film-motion` section 3a), interfaces and desktops (never asked of a video model), full-frame code shots in
  the cut (film 1's sampler shot was a Remotion render used as a plate), and CGI effects in the motion pass
  (section 9).

Code is decided per shot at C7 in the take plan (`film-motion`): a code row carries zero credits and a render
line (engine, frames, machine). Code costs time, not credits; on a second machine it costs that machine's queue.

## 2. Choose the engine

| Engine | Use it for | Where it runs | Notes |
|---|---|---|---|
| Remotion | flat graphics, type, overlays, screens, flat pictures used as plates | this machine, `--gl=swangle` | the graphics pass is `film-graphics`; a full-frame Remotion picture is a piece here |
| Three.js | real-time 3D: sets, rigs, crowds, cameras, stylised light | headless Chromium on SwiftShader | deterministic by contract (section 3); renders natively at any size |
| Blender | real light, glass, reflections, a path-traced or Eevee look | a second machine, one job at a time under a lock | procedural Python, no downloaded assets (section 8) |
| HyperFrames (HeyGen, Apache 2.0) | HTML, CSS and JavaScript animation rendered to video | this machine only | **untested, Nov 2026**: no project has used it ([references/hyperframes.md](references/hyperframes.md)) |

- **One engine per film where possible.** Film 6 built the whole factory in Blender first: procedural Python,
  71 cameras, an overnight Eevee render of all 5,443 frames. The director's notes then asked for things that
  engine could not give cheaply (no realistic person, the operator in the real T-shirt, every screen facing the
  operator, screen content rendered separately), and the film moved to one Three.js engine that checks each of
  them in code. It also shares one renderer, car mesh and circuit with the film's playable racing game. The
  Blender work was not wasted: the camera fixes and set measurements carried over.
- **Eevee over Cycles when Blender is the plan.** Film 6's look test on the second machine: Cycles about 75 s per
  1080p frame, tuned Eevee at 24 samples about 3 to 10 s, the stills close. "That difference does not justify
  about 4-5x the time per frame."
- **The rule for real 3D.** Once a piece's idea, timing and look are agreed in code, real 3D (light, glass,
  reflections, a 3D camera) goes to Blender; flat graphics, type and compositing stay in code. Film 5 is the
  stated exception: its look (flat-shaded polygons, no shadow maps, no antialiasing) is the opposite of real
  light, which is what Three.js does well and cheaply.
- Full comparison, costs per frame and when each engine failed: [references/engines.md](references/engines.md).

## 3. The determinism contract

1. **`renderFrame(f)` sets `t = f / 30`** (the project's fps) and draws the frame from `t`, the measured beat
   grid and data files. Live preview takes `t` from the audio clock; the render never does.
2. **Nothing reads the wall clock** (`Date.now`, `performance.now`, the animation-frame timestamp) **or calls an
   unseeded random.** Randomness is a seeded generator or a hash of an index and a seed: film 5 gave every
   crowd dancer a style, phase and scale hashed from its index, "so there are no clones and still no randomness".
3. **The same frame renders the same bytes**, whether reached from frame 0, from a later frame, or in a fresh
   browser. Film 5 proved it by rendering 4,135 reviewed frames a second time in reverse order: every PNG matched.
4. **State does not leak between frames.** Anything a frame sets (a pose, a material, a parent) is set again
   from `t` on every frame. Film 5's ticket bug: nothing parented the prop to whoever held it, each set moved its
   own copy, and it reset at every cut.
5. **Wait for fonts and assets before frame 0**, or the first frame paints in a fallback font and its hash
   changes (film 5 builds its rigs after `document.fonts.ready`).
6. **Sort ties by an authored rule.** Film 5's custom draw order (authored layer, then depth, then object id)
   replaced Three.js ties broken by material ids that depended on which set had opened first. Only a byte-for-byte
   check finds this kind of bug.

**Gate (a condition of G8, `film-project`):** a code piece enters the rough cut only after two renders of its sample frames are
byte-identical and no frame of its range is missing or invalid:

```bash
python3 scripts/frame_hashes.py compare 10-code/out/<piece>-proof-forward 10-code/out/<piece>-proof-reverse
python3 scripts/frame_hashes.py missing 10-code/out/<piece>-v01/frames --from <in> --to <out> --size 1920x1080
python3 scripts/frame_hashes.py manifest 10-code/out/<piece>-v01/frames --size 1920x1080
```

The last line writes the piece's determinism record, `10-code/<piece>/frames-v01.sha256.json` (tracked).

Skeleton of a deterministic Three.js renderer: [templates/render-frame.mjs.tmpl](templates/render-frame.mjs.tmpl).
Detail and the bugs that taught each rule: [references/determinism.md](references/determinism.md).

## 4. Rendering safely

- **Software GL.** Headless Chromium with SwiftShader (`--use-angle=swiftshader --enable-unsafe-swiftshader`;
  Remotion's equivalent is `--gl=swangle`). The desktop GPU crashed sessions under bursty WebGL load; software
  rendering is also identical every time.
- **Few pages.** At most 3 or 4 browser pages on one machine. Film 5 shared four page slots between the master,
  the Shorts and QA through `flock` locks; film 6 rendered with 1 to 3 pages and kept one free for screen plates.
- **The shared render lock and a memory cap** from `film-workflows` (its `scripts/capped.sh` and the render
  slot). A second render of the same piece cannot start while one holds the lock.
- **Resume from validated PNGs.** Each frame is written to a temporary name and renamed; a saved frame is reused
  only if its bytes match its recorded SHA-256 (film 5 wrote the digest last, so a PNG left by an interrupted run
  is adopted only when a fresh render proves it). `frame_hashes.py missing` prints the resume list.
- **Every frame hashed.** A ledger of per-frame SHA-256 sits beside every encode; a new edition reuses an old
  frame only when its source fingerprint and hash both match.
- **Fingerprint the inputs.** Film 5 hashed the frame sources and the renderer version; film 6 hashed source,
  data, slot media and the master WAV into an "edition". A render that sees its inputs change mid-run stops.
- **A version name is never overwritten.** The renderer refuses an existing output (film 5: "File exists. Choose
  a new version"). A watched cut is the only way back to it.
- **Check every frame written.** A Blender run once wrote 17 black frames with exit code 0. Scan for black,
  missing layers and wrong sizes before encoding.

Commands, flags and the encode line: [references/rendering.md](references/rendering.md).

## 5. Mixed media

- **Footage slots.** Generated or real footage plays in a coded scene through a data file, one row per slot:
  id, shot, screen, setup, film frame in and out (from the master in milliseconds, checked), the take path, the
  source in-point and speed, the still, the proof clip, a reject reason. The renderer resolves each slot by a
  fixed fallback chain and records which source it used: **take, then labelled proof clip, then labelled
  still**; a rejected take shows a labelled placeholder; a slot may be an intentional still. Film 6 had 23 slots
  and refused to encode while any slot was unaccounted for or a lip decision was pending. The slot file is data
  the piece reads: `src/pieces/<piece>/data/footage-slots.json`, its paths relative to the repository root
  (takes from `09-takes/<supplier>/out/`, stills from `08-frames/out/current/`).
- **Screens are separate layers.** Every screen's content is rendered on its own, on the master clock, so a new
  take or a redrawn terminal does not re-open a shot. Film 6's layer manifest: "Master frame IN inclusive, OUT
  exclusive. Place file frame 0 at masterInFrame", with a fingerprint per track.
- **Audits that fail the render.** Film 6 checked every one of 5,443 frames and failed the render if any screen
  turned more than 25 degrees from the operator's eye; it also checked collision envelopes for furniture and
  actors (cameras had been placed inside a shell, a head and a wall). Film 5's geometry audit tested
  5,039,445 pairs of parts in v8. **Check what the audit does not cover**: film 5's v7 audit passed while all
  three of the director's notes were in sets it never tested.

Template: [templates/footage-slots.json.tmpl](templates/footage-slots.json.tmpl). Detail:
[references/mixed-media.md](references/mixed-media.md).

## 6. Build and review

- **Codex builds, in `src/pieces/<piece>/`**, and renders only into `10-code/out/<piece>-vNN/`. Claude writes
  the build brief (`06-production/tasks/CODEX-BUILD-BRIEF.md`: fixed facts, do-not-touch list, layout, build
  order, acceptance checks per step), the piece's `10-code/<piece>/SPEC.md`, and reviews; Claude reads but does
  not edit the build folder. Codex runs on
  the director's subscription; the brief carries no dollar figure. Shape:
  [references/codex-build-brief.md](references/codex-build-brief.md); template:
  [templates/codex-build-brief.md](templates/codex-build-brief.md).
- **Make the whole film render first.** Film 5's skeleton drew every unbuilt shot as a coloured placeholder card
  with its id and time, so all 4,941 frames rendered from day one. Then build the hardest slice end to end (film
  5: Chorus 1, which used the bar, all four agents, the band and the reverse angle), then one set at a time.
- **Claude reviews by frame, by measurement and by cause.** Decode every frame of the cut, run automated passes
  (one-frame pops, overlaps, black frames), read contact sheets, then single frames. A note is a frame range, a
  measured cause in the scene's own units, and a proposed number: "Opus's mark (2.0, 0, -.77) is 3 cm from belt
  B's centre line". Fix the class, not the instance: one unparented ticket in ten shots is one bug.
- **Review items as data** (`10-code/<piece>/review-items.json`, with the prose review in
  `10-code/<piece>/review.md`). Each item: id, priority, title, status, reason, shots, key frames. The next version's
  proof page shows the key frames of the old and new render side by side, each frame verified against its ledger
  before it is published. Template: [templates/review-items.json.tmpl](templates/review-items.json.tmpl); the page
  is `film-books`.
- **Seed the set from the blockout.** When the film or piece is Three.js and its places were blocked out
  (`film-blockout`), start from the blockout scene instead of measuring again: the location file
  (`06-production/blockouts/<L##>/<L##>.json`, metres, x east, y north) gives the walls, openings and furniture by
  id, and `cameras.json` gives the shot cameras the director approved. Dressed assets replace the grey boxes by id;
  keep the one coordinate frame, so a note on the blockout page and a note on the render name the same numbers. Add
  `in`, `out` and keyed moves in the piece's own data (`src/pieces/<piece>/data/`), never in `cameras.json`. The
  blockout's SwiftShader renders are for review; determinism and native 4K stay here. Untested on a code film as of
  30 Nov 2026 (film 5 was built before the blockout skill).
- **Existing pieces must not change.** When a new pass adds pieces, render proof frames of existing ones before
  and after and compare hashes (film 6's 3D pass v5 brief made this rule 3).

## 7. Resolution

- **Review at the cut's working size.** Everything is first made at 720p in the director's process; a code piece
  in a mixed film renders at the cut's size so it cuts against the takes. Film 5, all code, reviewed at
  1920x1080; film 6 cut at 1920x1080 with 720p band takes.
- **Native 3840x2160 for the master.** Never upscale a code piece: render it again at 4K. Film 5 rendered
  natively with a pixel scale of 2 over its 1920x1080 design; every look effect sized in pixels (scan lines,
  bloom, a chroma offset) is multiplied by the scale, so the 4K frame is the same picture with more detail.
  Encode with BT.709 tags written into the stream and the container, and check them with ffprobe.
- **Interleaved code segments in a mixed film** render natively at 4K from the same edit data as the 720p cut;
  only the generated picture is upscaled (`film-finish`, untested for a mixed film, Nov 2026).
- Hand-off to `film-finish`: the 4K frames (`10-code/out/<piece>-4k-vNN/frames/`), their manifest
  (`10-code/<piece>/frames-4k-vNN.sha256.json`), the encode and its checks. Detail:
  [references/native-4k.md](references/native-4k.md).

## 8. Blender on a second machine

A procedural Python script builds every set, camera and per-frame state (`apply_state(f)`: nothing reads the
clock); no downloaded assets, no generation. The job runs on the second machine through a shared one-job lock,
after waiting for any other Blender process (another project shares the machine; a waiting job that polled
without holding the lock never found a gap). Frames are written to a temporary name and renamed, existing frames
are skipped, so a killed job resumes with the same command; a progress line per frame records shot and seconds.
Frames are pulled back into `10-code/out/<piece>-vNN/frames/` as often as wanted, a partial set is encoded under
a `-partial-N` name, contact sheets
show the first, middle and last frame of every shot, and a review page shows paused players with no autoplay.

The rule: once a piece's idea, timing and look are agreed, real 3D goes to Blender; export the approved timing
from the code version as data so the motion does not change. Lessons (joined meshes lost their UV maps and the
screens went flat; lettering mirror-written on a plane seen from behind): [references/blender.md](references/blender.md).
Lock and run rules: [templates/blender-job.md](templates/blender-job.md).

## 9. CGI effects for the motion pass

A hologram, a glow, a particle burst or a 3D object added to a generated shot is rendered here as an **alpha
layer on the film clock** and handed to `film-graphics` to composite, like the overlay. Film 7 plans one: shot
H170, "Use the clean plate and composite the hologram in code", and its Flow prompt keeps the air above the
fingertip empty ("No hologram, figure, trail, glow, sparks or outline in the generated footage").

- Ask the take for a clean plate and trackable references; never ask the video model for the effect.
- Render the layer with alpha (PNG with alpha, or ProRes 4444) into `10-code/out/<piece>-vNN/`, file frame 0 at
  the layer's film frame in, exact frame count, at the cut's size for review and natively at 4K for the master.
- Track the plate first if the effect must follow the picture (`film-graphics`, tracking); light the effect from
  the shot's sources.
- Checks before handing over: frame count, alpha present on every frame, the layer present on every frame where
  it should be (renders can drop a layer), determinism by `frame_hashes.py compare`.
- **Optional, untested (Nov 2026):** an animatable character built in code from an approved reference sheet,
  for a hologram or a cameo. The idea is credited to Claire Vo's How I AI episode of 30 Nov 2026, where a
  front-view mascot sheet was turned into a fully animatable pixel system. No text of hers is used. Try it on one
  piece and record the result.

## Spending and approvals

Code rows bill nothing. Codex build tasks run on the director's subscription with no dollar figure. HyperFrames'
online features (sign-in, share links, cloud or Lambda render, hosted models) are not used without the director's
yes. A Blender job on the second machine goes through its lock and never runs two at once.

## Files in this skill

| Path | Read it when |
|---|---|
| `references/engines.md` | choosing an engine; costs per frame; the Blender to Three.js move |
| `references/determinism.md` | writing or reviewing a renderer; a frame that changes between runs |
| `references/rendering.md` | running a render: pages, locks, resume, ledgers, the encode |
| `references/mixed-media.md` | footage slots, screen layers, audits |
| `references/blender.md` | running Blender on a second machine |
| `references/hyperframes.md` | someone proposes HyperFrames; the one-piece trial |
| `references/native-4k.md` | the master render and its checks |
| `references/codex-build-brief.md` | writing the brief Codex builds from |
| `references/real-people.md` | footage of real people in a slot or on a screen |
| `templates/render-frame.mjs.tmpl` | starting a deterministic Three.js renderer |
| `templates/footage-slots.json.tmpl` | slots for footage in a coded scene |
| `templates/codex-build-brief.md` | the build brief |
| `templates/review-items.json.tmpl` | review notes as data |
| `templates/blender-job.md` | the lock and run rules for the second machine |
| `scripts/frame_hashes.py` | manifest, verify, resume list, determinism compare (`--help`) |

## Related skills

`film-blockout` (location scenes and approved cameras that can seed a coded set), `film-motion` (the method choice; take plan rows with supplier `code`), `film-graphics` (Remotion, the overlay,
compositing CGI layers, tracking), `film-conform` (code pieces as edit sources), `film-finish` (the 4K master,
the upscale of generated picture), `film-workflows` (render slot, memory cap, Codex as builder), `film-books`
(proof pages, review pages), `film-director` (checkpoints C7 to C9), `film-project` (the gates; G8 needs every
code piece to pass the determinism check).
