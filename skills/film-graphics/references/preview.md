# Looking before exporting

Contents: 1 the rule · 2 the base frames · 3 stills from one bundle · 4 stills over the picture · 5 sheets, strips
and a grid · 6 what to look at · 7 a preview clip · 8 the director.

## 1. The rule

**Judge layout only over the delivered picture.** Remotion Studio and `remotion still` on the full composition show
the plates. On film 1 the plates carried a canvas offset the base film did not, four takes were reframed in the
base film, and the ending was a different clip: every mark sat 7 px off in Studio and was simply wrong in four
shots. Studio is for playing with sound, not for judging position.

## 2. The base frames

```bash
export BASE_FRAMES="$SCRATCH/base-v01-frames"
bash "$SKILLS/film-conform/scripts/base_frames.sh" 11-cut/out/my-film-base-v01.mp4 "$BASE_FRAMES"
```

Use a new folder per edit (`film-conform` §7). The script checks frame count and records
the hash. A stale folder made previews look correct over the wrong cut. Allow about 500 MB
for 5,847 frames at 1280x720. The sheet tools can also read a finished cut split the same way.
Keep stills, sheets and strips in `11-cut/motion/out/` (`OUT` below).

## 3. Many stills from one bundle

```bash
bash "$GRAPHICS/scripts/graphics.sh" stills OUT 660 2611 5714-5725 --entry=src/index.ts --id=FilmVfx [--scale=N] [--props=JSON] [--root=PROJECT]
```

`remotion still` bundles the project again for every frame; this bundles once, opens one browser and renders back
to back (the test bundle for this skill took 33 s; each still after it is a fraction of that). Ranges include both
ends. Files are `OUT/fNNNNN.png`. It starts Chromium with the scale forced, as `remotion still` does, so the
pixels match a real render, and passes the `disable-partial-raster` flag (`references/layer-contract.md`).
`--passes=over,light` renders once per pass name with `{"pass": name}` added to the props.

Have the lead collect many stills in one job. See `traps.md` under Rendering for the crash
that motivated the software backend and `film-workflows` §7 for the shared slot.

## 4. Stills over the delivered picture

```bash
bash "$GRAPHICS/scripts/preview.sh" OUT 660 2611 3595-3600 --entry=src/index.ts --id=FilmVfx --props='{"picture":false}' --scale=0.6666666666666666
bash "$GRAPHICS/scripts/preview.sh" OUT 208-232 --entry=src/vfx/dev/layer.entry.tsx --id=Dev --scale=0.6666666666666666        # one layer's bench
```

Everything after `OUT` goes to `stills.mjs`; the transparent PNGs land in `OUT/overlay/` and each is laid over its
base frame as `OUT/fNNNNN.jpg`. The overlay and the base frames must be the same size: `--scale` is base width
divided by canvas width (2/3 for a 1920 canvas over 1280 frames; 1 over an upscale split into frames). The script
refuses a size mismatch, a missing base frame, and a failed render (it never composites stills from an older run).
`LIGHT=1` composites two passes as film 2 did.

## 5. Sheets, strips and a grid

```bash
bash "$GRAPHICS/scripts/sheet.sh" A B STEP OUT.jpg [COLS=4] [W=426]            # frames A to B-1, every STEP-th, each labelled with its film frame
BASE_FRAMES=OUT bash "$GRAPHICS/scripts/sheet.sh" 1450 1463 1 strip.jpg 7 640   # consecutive preview stills as one strip
CROP=480:300:0:380 BASE_FRAMES=OUT bash "$GRAPHICS/scripts/sheet.sh" 1451 1464 1 strip.jpg 7 480     # only a region: a press, a seal, a word rising
bash "$GRAPHICS/scripts/grid.sh" F OUT.jpg [X Y W H ...]                        # one frame with a labelled pixel grid and optional boxes
ffmpeg -start_number 5712 -i OUT/overlay/f%05d.png -vf "crop=820:180:240:478,tile=2x6" -frames:v 1 strip.png   # the same by hand
```

**To read motion from stills, tile consecutive frames into a strip.** A press from two frames before to ten after,
tiled, reads at a glance; twelve separate files do not.

## 6. What to look at

- the first and last frame of every element;
- every phase of its motion (arrive, settle, type on, hold, leave);
- a bright frame and a dark one (film 1: a white car and a dark pub);
- every cut the element is near: nothing flashes on the tail of the outgoing shot;
- the edges of an opaque screen that replaces picture: if the overlay is misaligned, the old picture shows there;
- words against faces, hands and marks (`film-text` owns the placement rules);
- anything that follows a moving edge (a matte), in motion as well as on stills.

A useful habit from film 1's lyric layer: a review mode that stamps each still with a chip naming the frame, the
row's id and its placement, with data slips in red, and a way to try a variant data file without touching the
project's own (`PHRASES=FILE`).

"Iterate until the stills look finished, not merely correct."

## 7. A preview clip

```bash
FRAMES=600-760 BASE=11-cut/out/my-film-base-v01.mp4 ID=FilmVfx WORK="$SCRATCH/test" bash "$GRAPHICS/scripts/export-cut.sh" test   # .../test/preview.mp4
```

Renders only that range, composites it as the export would, keeps the base's sound for those frames, and writes
nothing into `11-cut/out/`. Use it for motion, sync to the music, and mattes. Checked when this skill was
written: the clip's first frame is the cut's frame of that number.

## 8. The director

Use `film-books` §§3-6 for a paused clip with the question, recommendation and controls
beside the relevant picture. Keep failed attempts in the log. Check caption visibility on the
actual player. Some players omit embedded tracks.
