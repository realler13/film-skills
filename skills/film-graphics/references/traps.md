# Traps

Each one cost time on one of the two films. The film is named so you can weigh it; the rule is generic.

Contents: picture and overlay disagree · where you look · names and files · data that goes stale · rendering ·
layout and paint · tools · people.

## The picture and the overlay disagree

- **A canvas offset nobody documented (film 1).** The root composition carried `translate: '11px 2px'` in canvas
  pixels. The picture pipeline read that literal out of the source text and baked it into every approved film
  (7 px of black on the left and a dark row on top at 720p). Later a corrected base was made without it. From then
  on an overlay and its base had to agree, and the export, which composites at 0,0, checked nothing. Rule: no
  transform on the root; if one exists, make it a prop, record it in every cut's json, and preview over the base
  you will export over.
- **A parser that reads a constant out of source text (film 1).** Renaming the component raised an error;
  writing the shift as `transform:` silently gave (0, 0). Put shared numbers in a data file both sides import.
- **Reframed takes (film 1).** The corrected base scaled up four letterboxed takes that no composition scaled.
  Marks tracked on the base were wrong over the plates in exactly those shots.
- **Baked graphics (film 1).** Screens baked into plates by the picture pipeline do not change when the component
  they came from changes. The overlay covered them with opaque scenes; when the overlay is misaligned the old
  plate shows along the edge.
- **React layers missing from pipeline films (film 1).** A film assembled by the picture pipeline contains nothing
  drawn in React, and the pipeline's verifier cannot notice, because it rebuilds its reference from the same
  plates. Decide which tool owns each pixel.
- **A base filter that belongs to another base.** The levels line that corrects one upscale is wrong on any other
  picture, and nothing checks it.

## Where you look

- **Studio is not the delivered picture (film 1).** Studio and a still of the full composition showed the plates:
  with the offset, without the reframed takes, with the old ending. Judge only with stills over the base film's
  frames.
- **A stale frames folder.** Base frames made before the edit changed give confident, wrong previews and tracks.
  Film 2's trackers compared the first and last frame of their range with the video and refused a stale folder.
- **Stills hide motion faults.** A finger matte that looked fine on stills cut a finger off in motion (film 2).
  Strips and a preview clip for anything that follows a moving edge.

## Names and files

- **Fixed output names (film 1).** Package scripts and pipeline defaults wrote fixed file names, two of which were
  names of approved films. A tool that replaces by rename leaves the approved film under its other names while
  that one name silently becomes a different film. Always pass an explicit new output name; make tools refuse an
  existing one.
- **Hard links (both films).** Most media had several names (film 1: 826 names over 211 files). Writing *into* an
  existing path (`cp new old`, `ffmpeg -y old`, opening it for writing) rewrites every name at once, the "frozen"
  copies included. Write a new file beside the target and rename it into place. Find every name of a file with
  `find . -samefile FILE`. Copy trees only with tools that keep hard links (`cp -a`, `rsync -aH`). A public-folder
  link to the base film (for promos) is such a name: never write to it.
- **No version control (both films).** Snapshot folders were the only undo: copy the source before a risky change
  and after each export, never including the file that holds keys. Prefer git for source plus hash manifests for
  media, and still keep the source as exported for each cut.
- **RAM-backed scratch.** `/tmp` was memory-backed on the films' machine: fine for small intermediates, but
  nothing a cut depends on may stay there, and a large render there counts against memory (film 2 lost a session:
  25 GB of frames in one job plus 8 GB of scratch in RAM). Scratch on disk; heavy jobs under a memory cap.
- **Look-alikes in searches.** Snapshot folders hold old copies of source and data. Exclude them when searching.

## Data that goes stale

- **A hand-typed shot map (film 1).** Moving a shot in the edit moved the plates and not the graphics; every card,
  cue and track held absolute film frames too. Generate the shot map; give it a `--check`.
- **Tracks outlive their picture.** A shot-local track dies when the shot is re-conformed; a film-frame track is
  valid only over the base it was measured on. Record a hash of the frames in the track and check it.
- **Constants repeated, not shared (film 1).** The film length, the fade length and the background colour lived in
  seven files in two languages.
- **A generated file edited by hand** is lost on the next run of its writer.
- **A waiver that outlives its reason.** Tie every reviewed exception to the exact values it was reviewed with.

## Rendering

- **GPU renders in bursts took the desktop down (after film 4, 2026-11-25).** Several agents at once were
  rendering stills and short clips through headless Chromium on the machine's GPU (an Apple-silicon laptop running
  Linux, the Asahi driver), dozens of renders a minute. The kernel log filled with GPU timeout lines, then
  "Failed to invalidate GPU context", and the whole graphical session ended: every terminal, every agent and
  every running workflow with it. Rules since:
  - **`--gl=swangle` on every render and still** (Chromium's software renderer), unless a composition really needs
    the GPU (WebGL, a heavy shader). `scripts/export-cut.sh` (`GL`) and `scripts/stills.mjs` (`--gl`) default to it.
    Layers of text, boxes, SVG and video frames do not need the GPU; expect a software render to be slower and
    budget for it instead of switching back.
  - **`--gl=angle-egl` (the GPU) only for a one-off check**, one render, watched. Never in a batch, a loop or an
    agent's brief.
  - **Cap how many renders run at once**: one shared lock, two slots at most (the render-slot script in
    `film-workflows`). Many stills go through one `stills.mjs` run (one browser), not one command per frame.
  - **Watch the kernel log during any GPU render**: `journalctl -k -f | grep -i -E "gpu|timeout"`. At the first
    burst of GPU timeout lines, kill the render jobs at once (`pkill -f "remotion (render|still)"`, then the
    headless browsers they started, by process id: never the director's own browser). Once "Failed to invalidate GPU context" appears it is too late to save the session.
  - A driver on another machine fails in its own words; the rule is the same wherever the desktop and the renders
    share one GPU.
- **Frames that differ between two runs (film 2).** Chromium's partial raster left a few antialiased edge pixels
  from an earlier paint. Render with the `disable-partial-raster` flag everywhere, previews included.
- **Opaque and transparent frames in one sequence (film 1).** Remotion writes a fully opaque frame as RGB and the
  rest as RGBA; an ffmpeg filter graph that re-initialises at the switch drops the overlay for two frames. Use
  `-reinit_filter 0` on the inputs.
- **Frame-number padding.** Remotion pads sequence file names to the width of the largest frame number: a range
  rendered alone has other names than the same frames in a full render. Rename to a fixed width.
- **More tabs, slower render (film 2).** Tabs share one GPU process. For heavy frames use one tab per browser and
  several browsers (two at most, each in a render slot, on the software renderer: see the first trap here).
- **A filter over the whole frame** when only a small box needs it (film 2: four times the render time).
- **Mixed package versions.** Every `@remotion/*` package must be the same exact version as `remotion`.
- **Two Node versions on the PATH (film 1).** A step that imports a `.ts` file needed the newer one and failed
  with `ERR_UNKNOWN_FILE_EXTENSION` under the older. Say which Node the tools need.
- **Fallback fonts.** A frame captured before a font loads is set in another face. Hold the render until fonts are
  ready; never name a system font (the same name resolves to different files on different machines).

## Layout and paint

- **Sub-pixel scrolling (film 1).** A ticker moves a whole number of *output* pixels per frame only at the
  delivery size its step was set for (2/3 of a plate pixel at 1920x1080). At another size it shimmers until the
  step is changed.
- **Layers outside the fade (film 1).** The end fade wrapped only the plates; every graphics layer sat outside it
  and did not fade.
- **Paint order.** A film-level HUD paints over everything, opaque replacement screens included; anything inside a
  section's sequence is hidden under an opaque opener painted above it.
- **Light under an opaque element (film 2)** is hidden when the light pass is blended first and the over pass laid
  on top.
- **A mark across a cut** flashes on the wrong picture for its fade. End it on the cut.

## Tools

- **A paid job submitted twice.** Keep the job record; resume, never restart (`film-finish`).
- **Scripts that do their work at import** (film 1 had two, with no main guard): do not import a script to inspect
  it.
- **A caption track that is on by default.** ffmpeg's MP4 muxer enables the first subtitle track whatever it is
  told; clear the flag (`scripts/export-cut.sh` does).
- **A sidecar caption file a player auto-loads** because it shares the film's basename. Give it another.

## People

- A real person's clip is shown with a source tag and kept with a source record; it stays out of promos.
- A real logo or brand that a generated take invented is surfaced to the director, not decided by the production
  (film 2 found one on a vehicle).
- A generated or reconstructed shot without its label must fail the build, not rely on someone remembering.

## From film 3

- **Out of memory on a whole-film overlay render.** The browser's video cache grows until a memory cap kills the
  job. Render in ranges with a cache limit and concurrency 1, into one PNG folder by film frame, then composite
  once (`references/export.md`).
- **Uneven motion at delivery size.** Positions computed in plate pixels land on half output pixels when the
  delivery is 1.5 times the plate; neighbouring lines then round differently. Snap moving layers to a `grid`.
- **A dropped layer is silent.** Gate the export on a script that reads the rendered PNGs for every element that
  should be there.
- **Another film's undo filter.** Each upscale has its own level shift; take the filter from that film's report.
- **Typed film frames.** Rows that name clips and seconds survive a re-cut; rows that hold film frames do not.
- **An export script that does not take the render lock itself** must be wrapped by the caller, or two heavy
  renders run at once (`film-workflows`).
- **A glass check from another edit.** A changed edit has a new hash; a cover row needs a pass for this edit.
- **No type under a blur in the software renderer.** With `--gl=swangle`, Chromium draws no text inside an element
  that has a CSS `filter: blur()`. Film 3 softened its screens that way, so a render lost the words of the news
  cards on its televisions and phones: empty bands, no error, and the overlay check did not look for them. Look at
  a card before any render, or switch the blur off (the Shorts did).

## From film 4

- **A key on dark glass.** A colour or luma key cannot tell hair, a black remote or a dark jacket from the glass;
  use a model's matte (`references/screens.md`, 2a).
- **A wildcard in the answers file.** One `"*"` answer makes a strict QC run pass by construction; answer by
  segment and frames (`references/screens.md`, 4).
- **A "locked" shot that moves.** Measure every planned lock-off before taking a median quad.
- **A builder's FIXED.** A fix claimed in a check file was not in the export (one character on a wall was still
  two). Check the claim on the export's frames.
- **Graphics measured on one edit.** Placements and prop tracks draw nothing (or the wrong thing) on another edit
  until they are re-keyed and re-measured.

## From film 8

- **The glass fitter on a small LCD.** `fit-glass.py --fit` put an 85 px tall LCD 14 to 18 px off, three times out of
  three; a dark strip of the plate's own LCD showed beside the tape. Read the sides on a 4x crop and type them in
  (`references/screens.md`, 5f).
- **A contact sheet labels tiles, not frames.** `drawtext=text='%{n}'` after `select` prints the output index. A
  press was drawn five frames early because a tile number was read as a take frame. Print the real frame
  (`%{eif\:n*STEP+FIRST\:d}`) or write "take N" on the sheet.
- **A code tape with a dark ground cropped as a letterbox.** comp-screens read a bank terminal's green-black and a
  night city as black bars and zoomed the content 1.6x. Set `"bars": false` on code tapes.
- **qc-bleed witness B on a screen with glare.** It compares the plate under the tape with a clean model of the
  glass; a glare highlight, or a clock rocking in motion blur, flags every frame (65 of 72; 96 of 96) with no bleed.
  Open each flagged crop; answer it by segment and frames; never raise a threshold to quiet it.
- **A lights-out that keeps a window lit keeps lit whoever stands in front of it.** Subtract a person matte from the
  window's mask.
- **A take with cuts inside.** Generated takes can hold hard cuts and whip pans (film 8's crew take: cuts at 72 and
  144). Find them (mean absolute frame difference over about 30 at 160 x 90) before choosing a window for a code
  effect or a track.

