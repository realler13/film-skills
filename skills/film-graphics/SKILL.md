---
name: film-graphics
description: "Builds the motion pass of a film once the rough cut is approved: a code-drawn Remotion overlay (titles, HUD, tracked labels, lower thirds, cameos), screen fill-ins with real footage set into generated screens, video effects, CGI layers rendered by film-code and composited on the film clock, and bleep and bar on real footage. Covers the spec from the graphics register, layers in plate pixels placed by spans, box and quad tracking, data to generator to checker to layer, checks inside the build loop, stills over the delivered picture, and export as an alpha overlay over a base film. Use when asked to 'start the motion pass', 'add motion graphics', 'build the HUD', 'track a label onto this object', 'add lower thirds', 'do the screen fill-ins', 'put real footage on her phone', 'composite the CGI layer', 'bleep and bar this word', 'export the graphics', or 'add a mascot cameo'."
---

# film-graphics

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `11-cut/motion/` (the spec, reviews, stills in `out/`), `11-cut/out/` (base frames, cuts, overlays) and `11-cut/cut-vNN.json`, `src/vfx/` (layers and `data/`), `tools/vfx/` (copies of its scripts) and `public/vfx/` (hard links only); never create new top-level folders; run check_layout.py before reporting done.

**Before inventing a compositing, keying or tracking method, use the screens pipeline in `scripts/screens/`**
(mattes, glass fits, wall tracks, the composite, the checkers; usage in `references/screens.md` section 10). It
solved film 4's walls of sets. **Never a colour or luma key on glass**: it cannot tell dark hair or a black remote
from dark glass. A problem it does not cover is checked against earlier films first, then brought to the director.

The motion pass as engineering: how to draw titles, labels, tracked marks, replaced screens, effects and a HUD in
code, lay CGI layers in, check all of it against the real picture, and export it without ever touching that picture.

What it does not hold: the words themselves (sung words, captions, lower thirds, credits and the rules for type
are `film-text`); the design competition that produces the spec (`film-ideation`); the picture cut and its
revisions (`film-conform`); the choice of how a shot moves (`film-motion`); code-made pictures and CGI renders
(`film-code`); the upscale and the 4K master (`film-finish`); vertical rendering (`film-shorts`).

The method comes from music videos made in November 2026, used as labelled worked examples: **film 1** (about
75 tracked marks, a HUD, replaced screens, a re-render over an upscaled base:
[references/worked-example-film1.md](references/worked-example-film1.md)), **film 2** (two render passes,
quad-tracked screens, a generated shot map: [references/worked-example-film2.md](references/worked-example-film2.md))
and **film 3** (real news footage set into the televisions and phones of generated shots, number cards, an overlay
rendered in ranges, an upscale at 24 fps: [references/screens.md](references/screens.md)).
Their numbers are examples, never assumptions about your film. Versions are dated November 2026 (React 19.3.1,
TypeScript 5.9.3, ffmpeg n9.1): re-check them. Remotion pins differ per project (December 2026): the finished
Claudia v1 films stay on 4.0.545, a documentary project is on 4.0.547, and 4.0.549 (7 Dec 2026) is the latest, the pin for a
new film. Upgrade only at a clean break, by the procedure in `film-code/references/engines.md` (Remotion).

Terms: a **plate** is a take conformed to its shot's exact length; the **base film** is the finished picture with
its sound and no graphics; the **overlay** is the graphics alone on a transparent canvas; a **cut** is the base
film with an overlay laid over it; a **layer** is one React component that draws one kind of graphic; a **track**
is a file of per-frame coordinates measured from the picture. Frames are zero-based; out points are exclusive.

Paths here (`scripts/`, `templates/`, `references/`) are relative to this skill's folder; every other path is
in the film project, in the numbered layout of `film-project` (`references/layout.md`): the spec and its reviews in
`11-cut/motion/`, the base frames, cuts and overlays in `11-cut/out/`, layer code and its data in `src/vfx/` and
`src/vfx/data/`, the shot data in `06-production/`. Call a script where the skill is installed (for example
`~/.claude/skills/film-graphics/scripts/preview.sh`), or copy it into the project's `tools/vfx/` so the film
keeps the exact tools its cuts were made with. Run them from the Remotion project root. They need a shell with
Node (and the project's Remotion), ffmpeg, Python 3 and `uv`. Where there is no shell, as on claude.ai, read them
as reference code: the method still applies.

## 0. The motion pass: when it starts and what it covers

Step 9 of the director's process: everything is first made at 720p; when the full film is cut and the director
accepts the rough cut at C8 (`film-conform` builds it, `film-director` records the answer), the motion pass starts.
Not before: graphics built on a cut that then changes are tracked, timed and checked again.

- **What it covers**: motion graphics and type on picture (with `film-text`), screen fill-ins (section 5), video
  effects drawn in code (grain, glows, wipes, beat stamps), CGI layers rendered by `film-code` (section 10),
  cameos (section 13), and the bleep and bar on real footage (section 12).
- **Where it starts**: from the graphics register in `06-production/catalog.json` (`graphics`: `id`, `name` for what is
  drawn, `placement`) and each shot's `post` note in `06-production/shot-inputs.json`, both planned before any generation
  (`film-project`, gate G4). Every register entry becomes a layer or a written decision to drop it; a layer with no
  entry is added to the register first.
- **Built and tested at 720p.** Layers draw in plate pixels (section 3), so the same code renders at any size.
  The pass is reviewed over the 720p cut on the review page (`film-books`; C9 rounds; graphics notes come back here
  by kind). When the cut is final, `film-finish` upscales the generated picture and this overlay is **re-rendered
  natively at the master size** over the upscaled base, never upscaled with it (film 4 upscaled picture and
  graphics together; films 1 and 3 re-rendered, which keeps type sharp).

## 1. Two layers that never touch

The picture and the graphics are separate tracks made by separate tools.

- **The picture pipeline** (ffmpeg and scripts, `film-conform`) conforms takes to plates and assembles the base film.
- **The graphics overlay** (Remotion: hand-written React and SVG; Remotion supplies only the frame clock and the
  renderer) is rendered as PNG frames with alpha and laid over the base film with ffmpeg. The base film's audio
  packets are copied, never re-encoded.

Why it pays: the picture can be frozen, with hashes on file, while the graphics are revised any number of times;
every cut ships the overlay alone, so an editor can lay it over the base in any program; a lighter cut is a set of
switches, not a second build.

The trap that follows: anything drawn in React is absent from a film the picture pipeline builds, and that
pipeline's own verifier cannot notice. **Decide which tool owns each pixel** and write it in the spec.

## 2. Write the spec first

No layer is built before a written spec exists. Its first table is the graphics register and the `post` notes
(section 0). `film-ideation` runs the design (several designers, a judge who writes the final spec); this skill
needs the result at build precision. Write it as `11-cut/motion/SPEC.md`, starting from
[templates/SPEC.md.tmpl](templates/SPEC.md.tmpl); the outline and the reasons are in
[references/spec-outline.md](references/spec-outline.md). The ground rules every spec states:

1. **One clock.** Zero-based film frames at the delivery frame rate, out points exclusive; composition frame N is
   film frame N. Seconds convert with `ceil`, not `round`.
2. **One space.** Layers draw in plate pixels; type is drawn at delivery size, never scaled up.
3. **The picture is never touched.** List the frozen folders. New code and assets go in the graphics folders only.
4. **Deterministic.** Every pixel is a pure function of the frame (section 4).
5. **Zones** in plate pixels, a **safe area**, and what each zone may hold.
6. **At most three type voices**, each a shipped, freely licensed font, and one file of colour tokens.
7. **Motion as frame counts**, measured from a reference at the delivery frame rate ("a box arrives 25% oversized
   and settles in 5 frames"). Take a reference's grammar, never its content, wording, typeface or jokes.
8. **Nothing crosses a cut** unless its data row says so.
9. **What a take must leave clean.** Per shot that carries a graphic: the minimum size on screen of the surface or
   object, the largest angle, which corners must be visible, where fingers may touch and on which frames, which
   third of the frame must stay calm, where the face must sit. This table goes to `film-stills` and to the take
   reviews in `film-takes`, so shots are framed for the graphics before they are generated. (Film 2: when stills
   missed the minimums, the interface was scaled down.)
10. **Restraint.** Faces, working hands and screens stay legible. Every fact on screen is checked against a
    primary source and keeps its source beside it in the data (`film-ideation` owns fact checks).
11. **Owners.** One owner per layer folder; shared files are read-only for layer authors.

## 3. Architecture

Detail and code: [references/architecture.md](references/architecture.md). The templates compile as given
(checked with `tsc` and a real render).

```
src/vfx/
  film.ts          the clock, the sizes, the zones, the motion helpers      templates/film.ts
  theme.ts         colour tokens and the type voices
  fonts.ts         shipped fonts, loaded and awaited                         templates/fonts.ts
  PlateSpace.tsx   children draw in plate pixels at any canvas size          templates/PlateSpace.tsx
  spans.tsx        FilmSpan, ShotSpan, shotRange                             templates/spans.tsx
  FilmVfx.tsx      the one file that mounts the layers; the switches         templates/FilmVfx.tsx
  <layer>/         one folder per layer, one owner each
  data/            hand data, generated data, tracks/, the shot map
  dev/<layer>.entry.tsx   one bench per layer                                templates/layer.entry.tsx
tools/vfx/         copies of this skill's scripts (trackers, checkers, preview, export)
11-cut/motion/     SPEC.md, reviews/ (check reports), out/ (stills, sheets, track sheets; git-ignored)
11-cut/out/        base frames, base films, cuts, overlays (git-ignored)
```

- **A scaling wrapper.** `PlateSpace` is one absolutely positioned box of plate size, scaled by
  `canvas width / plate width`. Every coordinate in every data file is then a pixel of the picture it was
  measured on, whatever the delivery size.
- **Spans.** `FilmSpan {name, filmIn, filmOut, clock}` is a named `Sequence` over film frames; `ShotSpan` is the
  same over one shot. Inside a span `useCurrentFrame()` counts from the span's first frame.
- **A clock prop per layer.** `useCurrentFrame()` means different things depending on where a component is
  mounted. Each layer therefore takes `clock`: the film frame at which its parent's frame 0 falls (0 at the root
  of a film-clock composition).
- **Zones and the safe area are constants** in `film.ts`, so layers and checkers agree.
- **Switches are props, not forks.** One component backs several compositions: picture with every layer, the
  graphics alone (transparent, no audio: the one the export renders), a lighter cut. Every layer is a boolean prop,
  on by default; a level prop (`"full"` or `"lite"`) filters data rows marked for the lighter cut.
- **The shot map is generated from the edit**, or is the edit's own file. Never a hand-typed copy: on film 1 moving
  a shot moved the plates and not the graphics.
- **Shared constants are shared.** Film 1 repeated the film length, the fade and the background colour in seven
  files.

## 4. The layer contract

Full text: [references/layer-contract.md](references/layer-contract.md).

- Signature `React.FC<{clock: number}>`; the layer places itself with spans and is mounted only by the
  integrator's file.
- **A pure function of the frame**: no `Math.random()` (use Remotion's `random(seed)` or a hash), no `Date`, no
  state, no effects that measure the DOM, no `backdrop-filter` (the overlay renders alone, with nothing behind it).
- **Fonts shipped and awaited**: only font files in the project, loaded under their own family names, with the
  render held (`delayRender` / `continueRender`) until they are usable.
- **Measured text metrics are constants.** Where a layout needs text widths, measure them offline with the shaper
  the browser uses and paste the numbers in, with a check that says when they are stale.
- **Colour and type from one file.** No glows, shadows, blur or gradients on type unless the spec says so; a
  plain dark under-stroke so type reads on a bright picture.
- **Timing lives in data.** A track or a data row carries the event frames a component reads, so retiming a
  gesture is a data change.
- **One dev entry per layer** ([templates/layer.entry.tsx](templates/layer.entry.tsx)): a composition `Dev` on a
  transparent film-clock canvas drawing only that layer. Another author's half-written file cannot break your
  bundle, and a still from the bench lays straight over the delivered picture.
- Errors in files you do not own are reported, not fixed.

## 5. Tracking

Full method: [references/tracking.md](references/tracking.md).

| Kind | Shape per frame | For | Tool |
|---|---|---|---|
| Box | `[x, y, w, h]` | a label on a thing, a face box, a mark | `scripts/track.py` |
| Point | a small box; use its centre | a tag's anchor, a fingertip | `scripts/track.py` |
| Quad | four corners, order stated | replacing or drawing on a screen or any flat surface | method in the reference (not packaged) |

```bash
# the delivered picture as one JPEG per film frame (film-conform's base_frames.sh does this and records the film's hash)
F=11-cut/out/base-v01-frames; mkdir -p $F
ffmpeg -i 11-cut/out/my-film-base-v01.mp4 -start_number 0 -fps_mode passthrough -q:v 3 $F/f%05d.jpg
BASE_FRAMES=$F scripts/grid.sh 684 11-cut/motion/out/grid-684.jpg 914 408 263 302    # read a key box off a pixel grid; check it
uv run --script scripts/track.py s07-wheel --frames $F --in 681 --out 739 \
    --key 684:914,408,263,302 --key 738:640,380,300,330 --outdir src/vfx/data/tracks --debug 11-cut/motion/out/tracks
python3 scripts/retrim.py s07-wheel --frames $F --tracks src/vfx/data/tracks --bottom 636   # cut a box off at a line
```

- **Keys, with forward and backward blending.** Give a key box wherever the answer is known. The track is pinned
  to every key; between two keys a forward track from the earlier one is blended with a backward track from the
  later one, so drift cannot build up. (The default smoothing then runs over the result, so a box can sit a
  fraction of a pixel off its key, more where the motion is erratic; `--smooth 0` keeps the keys exact.)
- **Hold still on repeated frames.** Footage at 24 fps conformed to 30 fps by repetition repeats every fifth
  frame. A correct track holds its sample on a repeat, and smoothing runs over distinct frames only. Never smooth
  the repeats away.
- **A track never spans a cut**, and is valid only on the picture it was measured on. A re-conformed or re-cut
  shot goes on a re-track list; `track.py` records a hash of its frames and `check_tracks.mjs --frames` fails a
  stale track.
- **Tracks are tool output.** Never edit one by hand: change the keys and run the tool. Each file carries the
  command that made it.
- **Three checks**: enlarged sheets by eye (`--debug` writes the box on the frames and the box contents frame
  after frame: a good track holds the target still in every crop); a jitter figure against an independent motion
  estimate (film 1's best track: 0.12 px rms in x, 0.05 in y); a rebuild that comes out identical (film 2: 22 of
  24 tracks re-made at 0.00 px after a tracker fix). A rebuild is not finished until someone has looked at the
  sheets.

### Screen fill-ins: real footage on generated screens

Stills and takes leave every screen blank; real footage (a news clip, a meme, a comment thread) or a real interface
is set into the glass here. The method and its checks are in [references/screens.md](references/screens.md); the
rules that matter most:

- **Two treatments.** An **insert** lies on the take's glass by a quad track, with the glass's own gain, so glow and
  reflections survive. A **covered** screen replaces the glass at full alpha, clipped by its outline, 1 px past its
  glow, cover-cropped to its proportions.
- **What stands in front is kept by a model's matte on every frame, never by a colour key**: film 4's keyed pass
  bled through dark hair, a black remote and a dark jacket. The tools are `scripts/screens/` (BiRefNet mattes on the
  CPU, glass fits, wall tracks, `comp-screens.py`, the QC tools); formats in `references/screens-tools.md`.
- **"Screens need to feel whole screen space"** (the director): the picture fills the visible glass in the set's
  perspective, carried by a flat homography, never bent into the bow. Measure whether a camera is locked.
- **The checkers run over every frame of the export** and must be able to fail; the director watches by playing,
  so a three-frame bleed is a fault.
- **Real news plays on a set, never full frame**, whole, with its own graphics; tags sit beside the glass, never in
  it. **Real software is shown from the real thing** where the product exists (`references/screens.md`, 5e).
- Every screen moment has a row on the screens board (`film-books`) with its source and credit; source rules are
  `film-director`'s, and a real person's clip follows [references/real-people.md](references/real-people.md).
- **Lettered props** are inventoried, tracked, rendered alone and matted back (`references/tracking.md`, 7a).

## 6. Data to generator to checker to layer

Full text and the worked example: [references/data-pipeline.md](references/data-pipeline.md).

```
hand data (one row per mark: what, where, when)        tracks/ID.json (track.py only)
            |                                                   |
        a generator script                                      |
            |                                                   |
   generated list (never hand-edited)  -->  a checker  -->  the layer
```

- A layer fixes motion and type; a data row only says what, where and when.
- **Generated files are never hand-edited.** Change the input and run the writer. Where a generated file also
  holds hand-set fields, the writer's header says who owns which field and keeps them.
- **A checker shares no code with the writer it checks.** Errors are rows the layer cannot draw; warnings are
  rows that will draw but are probably not meant. `scripts/check_tracks.mjs` is the checker for tracked marks:
  ```bash
  node scripts/check_tracks.mjs src/vfx/data/picks.json --tracks=src/vfx/data/tracks \
      --shots=src/vfx/data/shot-map.json --size=1280x720 --safe=64,75,1216,636 --frames=11-cut/out/base-v01-frames
  ```
- **Rows anchor to clips, not frames.** A row names a clip, an archive id, a card id or seconds of the sound, and
  a generated shot map resolves it to film frames: "never type a film frame into a row". Film 1 stored absolute
  film frames, which every re-cut invalidated; film 3's rows survived eight edits.
- A lighter cut is the same list filtered by a flag on each row (film 1: 30 of 83 entries).
- Shapes: [templates/track.schema.json](templates/track.schema.json),
  [templates/picks.schema.json](templates/picks.schema.json).

## 7. Look before exporting

Full text: [references/preview.md](references/preview.md). The rule: **judge layout only over the delivered
picture.** Studio and a still of the full composition show the plates, which may differ from the base film (film
1: a canvas offset, four reframed takes, another ending).

```bash
export BASE_FRAMES=11-cut/out/base-v01-frames            # the base film as fNNNNN.jpg (section 5)
O=11-cut/motion/out                                       # stills and sheets: git-ignored, beside the spec
node scripts/stills.mjs $O/titles 432 440 5714-5725 --entry=src/vfx/dev/titles.entry.tsx   # many stills, one bundle, --gl=swangle
scripts/preview.sh $O/hud 660 2611 3595-3600 --entry=src/vfx/dev/hud.entry.tsx --scale=0.6666666666666666
scripts/sheet.sh 639 739 6 $O/shot07.jpg                  # a contact sheet, each tile labelled with its frame
CROP=480:300:0:380 BASE_FRAMES=$O/hud scripts/sheet.sh 1451 1464 1 $O/strip.jpg 7 480      # a strip, to read motion
scripts/grid.sh 620 $O/grid-620.jpg                       # one frame with a pixel grid
```

Before a full-size render, **look at stills at the master's size**: render a handful of frames at delivery scale
over a plain enlargement of the base as a stand-in for the upscale. Type that was fine at 720p can sit a pixel off
or crawl unevenly at 1080p.

Look at the first and last frame of every element, every phase of its motion, and a bright frame as well as a
dark one. Read the JPEGs yourself and show them to the director (`film-books`: pictures, not descriptions).
Iterate until the stills look finished, not merely correct. Mattes and anything that follows a moving edge need a
look in motion as well: `FRAMES=600-760 ... scripts/export-cut.sh test` writes a preview clip and nothing else.

**Anything that moves is shown to the director as a playing clip**, in every aspect it will ship in and with its
sound; stills are the builder's checks (`film-motion`, section 3a).

## 8. Export

Full text: [references/export.md](references/export.md).

```bash
BASE=11-cut/out/my-film-base-v01.mp4 ID=FilmVfx PREFIX=my-film \
CHECK='npm run check && node tools/vfx/check_tracks.mjs src/vfx/data/picks.json --tracks=src/vfx/data/tracks' \
WORK=~/.cache/my-film-scratch/cut-v01 scripts/export-cut.sh cut-v01
```

- Renders the graphics-only composition as PNGs with alpha, composites them over the base in 4:4:4, encodes
  H.264, copies the base's audio packets.
- Writes four files under a **new name** in `11-cut/out/` (`my-film-cut-v01.mp4` and its siblings), plus the
  record `11-cut/cut-v01.json`, tracked: the film, `-overlay.mov` (ProRes 4444 with alpha), `-captions.en.vtt` when
  a caption file is given (`film-text` makes and validates it with `make_vtt.mjs` and `validate_vtt.mjs`; the
  track is off until selected) and `-cut.json`
  (base, base SHA-256, entry, composition, props, scale, base filter, frames, the check that ran).
- **It refuses an existing name.** Never export over a name someone has watched: the earlier cut is the only way
  back.
- **The base and the overlay must agree about any canvas offset or reframing.** The composite is at 0,0 and
  nothing checks it. Film 1's plates carried an undocumented 11 px by 2 px shift; an overlay rendered with it over
  a base made without it put every mark 7 px off.
- Snapshot the source as exported (a `checkpoints/before-<change>-YYYYMMDD/` folder or a git tag) and keep it with
  the cut.
- **A whole-film overlay render can run out of memory: render in ranges.** Film 3's was killed at an 8 GB cap as
  the browser's video cache grew. What worked: ranges rendered into one folder as `fNNNNN.png` by film frame, each
  run with `--offthreadvideo-cache-size-in-bytes=1000000000 --concurrency=1`, then one composite with `REUSE=1`;
  where two ranges overlapped, the frames matched exactly. After a fix, re-render only the changed range into a
  copy of the last export's PNGs.
- **Check the rendered PNGs, not only the data**: every tag, card and credits frame that should exist is really
  there, as a script that gates the export (sections 9 and 11).
- Lighter cut: the same line with more props and the next name (`cut-v01-lite`).

## 9. Checks inside the build loop

Checks run on every change while a layer is built, not only at the review stops: one command runs every data check
(film 4: `npm run check:data`), before every still you look at and as the export's `CHECK`.

- **Types and data**: `npm run check` (TypeScript), `check_tracks.mjs` (section 6), the generators' own `--check`.
- **The reading audit.** Every string of ours burned into the picture (cards, lower thirds, tags, credits) is on
  screen at least `max(24, 12 + 2.2 x characters)` frames, a floor film 4 set at 24 fps; under it the string
  **fails unless its row carries a waiver**, and a waiver stays unsigned until a person writes a name and date in
  it (`--strict` fails unsigned waivers, the state required before export). Sung lines are reported, not failed:
  they are heard as well as read. The holds come from the project's own data (a generated strings file), never
  typed into the audit:
  ```bash
  python3 scripts/reading_audit.py src/vfx/data/strings.json --report 11-cut/motion/reviews/reading-audit.json [--strict]
  ```
  At another frame rate the script scales the floor by fps / 24 (untested, Nov 2026). The type rules themselves are
  `film-text`'s.
- **Layers present**: `scripts/check_layer_frames.py` on any CGI layer or partial render (section 10).
- **Dead time and one-frame pops** (December 2026; no script here yet, ideas from huashu-motion and onetake,
  written in our own words). Measured on the rendered PNGs of the layer, and on the composite over the delivered
  picture, by the change between each frame and the next. *Dead time*: a stretch where nothing in the layer moves
  or changes for longer than the spec allows (about 3 s is a sensible default), unless the spec names the hold as
  meant; a held card that is being read is not dead time. Before a shot or piece exits, let its motion settle for
  30 to 45 frames rather than cutting on a moving element. *One-frame pop*: a frame unlike both its neighbours
  while the neighbours match each other, or an element whose alpha appears or vanishes for a single frame. The
  usual causes are an off-by-one in a sequence's start or length, the seam between two render ranges, or a
  stale frame from a render worker. Until a script exists, look at a sheet of the frames around every element's
  first and last frame and every range seam (section 7, `scripts/sheet.sh`). A flagged frame is looked at before
  it is called a fault: a cut on the beat is meant to change in one frame.
- **Legibility**: the reading audit proves time on screen, not that a string reads. **film-text** owns the rule
  (its reading floor: classes, minimum sizes at 720p, waivers) and its check frames; here, look at stills of every
  string over the delivered picture, on a bright and a dark frame and at phone size, before export.
- **Hidden words**: `scripts/check_hidden_words.py` (section 12).
- **Provenance labels**: section 14. **Look**: stills over the delivered picture after each change (section 7).

## 10. CGI layers from code

Real 3D (glass, light, reflections; the director's example is a hologram) is rendered by `film-code` in Three.js
or Blender once idea, timing and look are agreed, and arrives here as a layer to composite. Flat graphics stay in
Remotion.

- **The handover**: PNGs with alpha named `fNNNNN.png` by **film frame**, or one ProRes 4444 file with alpha whose
  first frame is a stated film frame, at the size of the canvas it will be laid on (720p while the cut is reviewed;
  the master size at the end, rendered natively by `film-code`). Timing comes from the same edit data and beat
  file as the overlay, exported as data so approved motion never changes.
- **Composited like the overlay**: over the base film at 0,0, below or above the Remotion overlay as the spec's
  paint order says, never baked into the base. A layer that must sit behind something in the picture needs a matte,
  as screens do (`references/screens.md`, 2a).
- **Checks before it enters a cut**, as a script, not by eye:
  ```bash
  python3 scripts/check_layer_frames.py 10-code/out/holo-v01 --range 2400-2520 --present 2410-2500 --region 500,120,300,420
  ```
  frame count equal to the range; alpha present in the pixel format (a layer without alpha covers the picture);
  the layer drawn on every frame where it must be. **Renders can drop a layer on a frame** (section 11): run it after
  every partial or range render and re-render the frames it names. `film-code`'s determinism and frame-hash check
  must also have passed before the piece enters the rough cut.
- Look at it over the delivered picture like any layer (section 7), on a bright and a dark frame, and in motion.

## 11. Versions and heavy renders

- **Pin exact versions** in `package.json` for `remotion`, `@remotion/cli` and every other `@remotion/*` package:
  they must all be the same version. Pin Python tools through `uv` inline headers when a rebuild must be identical.
- **Heavy renders run under a memory cap and off RAM-backed scratch.** Film 2 lost a session when one job held
  25 GB of frames while scratch sat in a RAM-backed `/tmp`. On Linux:
  `systemd-run --user --scope -p MemoryMax=12G <command>`; set `WORK` to a folder on disk. Tools read frames one
  at a time. `film-workflows` owns the rest (keeping the machine awake, resuming, handoff files).
- **Render on the software renderer, a few at a time.** Pass `--gl=swangle` to every `remotion render` and
  `remotion still` (the scripts here do it by default) unless a composition really needs the GPU; use
  `--gl=angle-egl` only for a one-off check, never in a batch. Every render takes the shared render slot
  (`film-workflows`), two at most on one machine. *Learned after film 4:* several agents fired GPU still renders
  in bursts, the desktop's GPU driver timed out, and the whole graphical session went down with every running
  job in it. Details and the kernel-log watch: [references/traps.md](references/traps.md), "Rendering".
- **Render cost** (film 2): more browser tabs made heavy frames slower; two halves in separate runs at
  `CONCURRENCY=1`, joined with `REUSE=1`, and a blur bounded to its box cut a full render from about 6 h 15 min to
  1 h 35 min (`references/export.md`).
- **A render can silently drop a layer.** Film 1: 2 of about 1,650 PNG frames at concurrency 6 came out without a
  whole layer (the HUD), both among the first frames of a `--frames` range; a re-render gave the right frame. A
  script gates the export (`scripts/check_layer_frames.py` over a band that is always drawn; film 3's read the PNGs
  for every tag, card and credits frame and compared the 1080p overlay with the 720p one on a 160 x 90 grid).
- **Motion in whole output pixels at the delivery size.** A crawl of 7 plate pixels a frame is 10.5 pixels at
  1080p, and neighbouring lines moved 10 and 11 px on the same frame. Give moving layers a `grid` prop (1.5 for
  720p plates delivered at 1080p) and snap positions to it, so every line moves together. The same rule covers a
  ticker's step.
- The traps, each with the film it came from: [references/traps.md](references/traps.md).

## 12. Bleep and bar on real footage

To hide a word a person says on camera (a teaser that hides a result, a swear word), bleep it on the sound **and**
cover the mouth with a black bar on every frame it is spoken, so it can be neither heard nor lip-read. The bar is
drawn through two points tracked with `scripts/track.py` (the mouth corners, or the eyes), so it follows the head's
tilt; the bleep comes from the word's own times measured on the audio (`film-takes`), plus padding.
**Only on footage the director owns or has cleared.** `scripts/check_hidden_words.py` fails any hidden word without
both a bleep and a bar over its whole span. Untested on a film (Nov 2026). Full method and the ffmpeg line:
[references/bleep-and-bar.md](references/bleep-and-bar.md). Idea credit: Claire Vo, How I AI, 30 Nov 2026.

## 13. Cameos and small animated details

A cameo is a small original SVG character that appears five or six times on the beat, with a little arc (peeks
in, takes part, reacts at the big gag, waves goodbye). Rules first: original drawing, smallest character in frame,
never on a face or text, readable at a glance (about 130 px wide at 1080p, 2 s per moment). One component with poses
as numbers, a moments table that lands **on** the beat, lit from the shot. A fan cameo of someone else's character
needs an original drawing, no logo and a not-affiliated plus fan-art credit. Full method, with the first round's
mistakes: [references/cameos.md](references/cameos.md); templates in `templates/cameo/`.

## 14. Labels for generated and reconstructed shots

A documentary may show real people, and generated material beside real material. The rules (owned by
`film-director`; consent by `film-characters`): no likeness of a real person without their consent; generated or
reconstructed material is labelled on screen or in the credits; generated footage is never presented as archive;
generated characters stay clearly fictional or consented.

The graphics pass makes the label rule mechanical. The shot data has a **provenance column**; the label layer is
drawn from it ([templates/provenance-label.tsx](templates/provenance-label.tsx)), so a generated or reconstructed
shot cannot reach an export without its label: a row with no label stops the render with the shot named. Run
`film-director`'s provenance check (`check_provenance.py 06-production/shots.json --root .`) as part of `CHECK` before
every export. Wording and type are `film-text`'s.

Also from the films: a real person's clip keeps a source tag on screen (event, session, timecode) and a source
record on file; such a clip stays out of promos, where on its own it reads as an endorsement that was never
given. Never add period grain, date stamps or channel logos to generated material.

## 15. Upscale and the master

The upscale of the generated picture, its frame-for-frame check, the luma correction and the 4K master are
`film-finish`. This skill's part: keep every coordinate in plate pixels and re-render the overlay natively at the
master size over the upscaled base (section 0), with the base filter from that film's own check
(`references/export.md`).

## 16. Vertical promos and Shorts

Vertical renders of the film (9:16 promos, Shorts cut from the film) are `film-shorts`
(`film-shorts/references/render-vertical.md`). Pieces made for an editor are built in every delivery aspect from
the first version (section 17); the plan, texts, schedule and delivery are `film-shorts` too.

## 17. A package of pieces for an editor's cut

When the graphics are a kit an editor drops into a cut (titles, name tags, quote cards, sets for archive,
infographics), a documentary's package of eighteen pieces left these rules (in full, with the numbers:
[references/editor-package.md](references/editor-package.md)):

- **"Settled" means built for every slot, not an approved look.** Keep a slot inventory from the editor's timeline
  and report by slot: when the looks of one package were "settled", 24 of 403 slots were built.
- **Every piece in every delivery aspect from the first version** (16:9 and 9:16).
- **One folder per piece** with its status, the director's notes verbatim and a folder per version; a new version is
  new constants and a new composition id.
- **A visual beside a quote is about what the quote says**, keyed to the frame where the word is said; no real
  person is drawn. **Nothing generic**: a type system of the film's own, picked before any piece is rebuilt in it.
- **Make a layout rule true by construction, then prove it** (clip, then render with and without and subtract).
- **Real 3D goes to `film-code`** (section 10); flat type and compositing stay in Remotion.
- **The pieces reach an outside editor inside a working edit**, rendered at the master size with handles from
  real source time and the clean source on a disabled track under each composite, never as slices of our render
  (director, 8 Dec 2026; `film-conform`, `references/cut-editors.md`).

## Files in this skill

| Path | Read it when |
|---|---|
| `references/spec-outline.md` | writing or reviewing the build spec |
| `references/architecture.md` | setting up `src/vfx/`, compositions, clocks, paint order, two passes |
| `references/layer-contract.md` | writing a layer or briefing a layer author |
| `references/tracking.md` | anything must follow the picture: boxes, points, quads, checks |
| `references/data-pipeline.md` | adding a data-driven layer, a generator or a checker |
| `references/preview.md` | checking stills and motion over the delivered picture |
| `references/export.md` | exporting a cut, a lighter cut or a preview; changing an ending |
| `references/screens.md` | screen fill-ins: real footage or a real interface on a television, phone or monitor; blank lit screens; section 10 runs the tools |
| `references/screens-tools.md` | setting up `scripts/screens/`: packages, model weights, project options, the plan and file formats |
| `references/bleep-and-bar.md` | hiding a spoken word in real footage: tracked mouth bar, bleep, the check |
| `references/cameos.md` | adding a small character or animated detail that appears on the beat (a mascot cameo) |
| `references/editor-package.md` | building a kit of pieces for an editor's timeline |
| `references/traps.md` | before a risky change; when something sits a few pixels off |
| `references/real-people.md` | a real person's clip or likeness is on screen or hidden |
| `references/worked-example-film1.md`, `-film2.md` | you want the concrete numbers and file layout |
| `templates/` | `SPEC.md.tmpl`, `film.ts`, `fonts.ts`, `PlateSpace.tsx`, `spans.tsx`, `FilmVfx.tsx`, `layer.entry.tsx`, `provenance-label.tsx`, `track.schema.json`, `picks.schema.json`, `cameo/Character.tsx`, `cameo/moments.tsx` |
| `scripts/` | `stills.mjs`, `preview.sh`, `sheet.sh`, `grid.sh`, `export-cut.sh`, `track.py`, `retrim.py`, `check_tracks.mjs`, `reading_audit.py`, `check_layer_frames.py`, `check_hidden_words.py` (each has `--help`); `screens/` the screens pipeline (`make-mattes.py`, `fit-glass.py`, `fit-region.py`, `fit-free.py`, `snap-glass.py`, `track-wall.py`, `comp-screens.py`, `qc-geom.py`, `qc-bleed.py`, `qc-lk.py`, `qc-report.py`; libraries `screenkit.py`, `qckit.py`) |

## Related skills

`film-conform` (the rough cut approved at C8 that the motion pass starts from; the base film and its frames),
`film-code` (CGI layers and code-made pictures, their determinism check), `film-finish` (the upscale, the luma
correction, the 4K master this overlay is re-rendered for), `film-shorts` (vertical renders, Shorts, the
real-footage branch that uses bleep and bar), `film-books` (the review page and the screens board), `film-project`
(the graphics register and `post` notes), `film-text` (every word on screen and the type rules), `film-takes` (word
times), `film-motion` (how a shot moves; designed pieces), `film-director` (checkpoints, spending, real material),
`film-workflows` (render slot, memory caps, agents).
