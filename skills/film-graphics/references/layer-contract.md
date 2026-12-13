# The layer contract

Give this page to anyone, person or agent, who writes a layer.

## The contract

1. **Signature.** `export const MyLayer: React.FC<{clock: number}>`. `clock` is the film frame at which your
   parent's frame 0 falls; pass it on to every span.
2. **Place yourself with spans.** `<FilmSpan name filmIn filmOut clock>` or `<ShotSpan name shot clock>`. Inside,
   `useCurrentFrame()` counts from the span's first frame. Never compute visibility from the global frame by hand.
3. **Draw in plate pixels.** Your parent is `PlateSpace`. Positions come from the zones in `film.ts`, from a track,
   or from a data row.
4. **A pure function of the frame.** Any frame must render alone, out of order, on any worker.
   - no `Math.random()`: use `random(seed)` from `remotion`, or a hash of the row's id;
   - no `Date`, no `useState`, no `useEffect` that changes what is drawn, no measuring the DOM;
   - no `backdrop-filter` and nothing else that needs pixels behind you: the overlay renders alone;
   - no CSS transitions or animations: compute the value from the frame (`ramp`, `easeOut` in `film.ts`).
5. **Fonts.** Only the families `fonts.ts` loads. Call `loadVfxFonts()` at the top of your dev entry. Never name a
   system font: it resolves differently on another machine.
6. **Colour and type** only from the shared theme constants in `film.ts`. One accent; data never names a colour (film 1: the accent was a
   function of the film frame, `accentAt(frame)`, so one change moved the whole film).
7. **Text widths are constants.** If a layout depends on how wide a string is, measure it offline with the shaper
   the browser uses (film 1: HarfBuzz through a small script that prints constants to paste in, and a `--check`
   mode that says when they are stale). Do not measure in the browser.
8. **Timing comes from data.** Read event frames from the track or the data row (`firstFrame`, `exitFrame`,
   `contact`), so a new take changes a file and not your component.
9. **Nothing crosses a cut** unless the row says so. Leave by fading over a few frames, or end on the cut.
10. **Bad data stops the render** with a message that names the row. Validate when the module loads.
11. **Stay in your folder.** Shared files are read-only: if one needs a change, say so in your result. Errors in
    files you do not own are reported, not fixed.

## The dev entry

`templates/layer.entry.tsx`. One file per layer in `src/vfx/dev/`, registering one composition named `Dev`:

- canvas size, film frame rate, film length, transparent, drawing only your layer inside `<PlateSpace>` with
  `clock={0}`: frame N is film frame N, so `scripts/preview.sh` can lay a still over the delivered picture;
- or, for a layer tied to one plate, as long as the shot with the plate underneath
  (`<OffthreadVideo muted src={staticFile(...)}/>`): frame N is the shot-local frame;
- its header comment says what frame 0 is and gives the preview command;
- its props are switches for before and after pairs.

## Checking your own work

```bash
BASE_FRAMES="$SCRATCH/base-v01-frames" bash "$GRAPHICS/scripts/preview.sh" 11-cut/motion/out/layer 208-232 2611 \
    --entry=src/vfx/dev/layer.entry.tsx --id=Dev --scale="$SCALE"
npx --no-install tsc --noEmit
```

Look at the first and last frame of every element, every phase of its motion, and a bright frame as well as a dark
one. Tile consecutive frames into a strip to read motion (`references/preview.md`). Iterate until the stills look
finished, not merely correct.

**The history check** (from the Claudia films' published method; adapted from the Claudia kit, MIT,
claudia.gallery): render frame B fresh, and again straight after frame A; if any pixel differs, some state is
leaking between frames. Rendering a span in order, shuffled and reversed found traps a single order hid. Film 2
found a second cause: Chromium's partial raster can leave a few antialiased edge pixels from an earlier paint (up
to 55 levels on about 80 pixels in its test), cured by the `disable-partial-raster` flag, which
`scripts/stills.mjs` and `scripts/export-cut.sh` pass by default.

## Motion vocabulary (film 1's, as an example of the precision wanted)

- A box arrives 25% oversized and settles onto its target in 5 frames (ease-out); a 1 px outline at 35% opacity
  with brighter 2 px corner brackets about 12% of the shorter side long.
- A label types on from the first frame at about two characters a frame, and its chip grows with the text.
- A tag: 6 frames after the box a small ring appears on the target, a 1 px leader grows from it over 5 frames, and
  the chip pops at its far end in 2.
- Everything leaves by fading over 4 frames, or simply ends on a cut.
- A ticker moves at constant speed, never easing, by a whole number of output pixels per frame (see
  `references/traps.md`).

Write your own film's list in its spec; these belong to that film's reference.
