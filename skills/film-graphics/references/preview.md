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
mkdir -p 11-cut/out/base-v01-frames
ffmpeg -i 11-cut/out/my-film-base-v01.mp4 -start_number 0 -fps_mode passthrough -q:v 3 11-cut/out/base-v01-frames/f%05d.jpg
export BASE_FRAMES=11-cut/out/base-v01-frames
```

One JPEG per film frame, zero-based, five digits, in a git-ignored `out/` folder of `11-cut/` named after the base
it was split from. Stills, sheets and strips go in `11-cut/motion/out/` (the `OUT` below), never at the project
root. Make them again whenever the picture changes; a stale folder
gives confident, wrong previews. A finished cut split the same way works with the sheet tools too.

## 3. Many stills from one bundle

```bash
node scripts/stills.mjs OUT 660 2611 5714-5725 --entry=src/index.ts --id=FilmVfx [--scale=N] [--props=JSON] [--root=PROJECT]
```

`remotion still` bundles the project again for every frame; this bundles once, opens one browser and renders back
to back (the test bundle for this skill took 33 s; each still after it is a fraction of that). Ranges include both
ends. Files are `OUT/fNNNNN.png`. It starts Chromium with the scale forced, as `remotion still` does, so the
pixels match a real render, and passes the `disable-partial-raster` flag (`references/layer-contract.md`).
`--passes=over,light` renders once per pass name with `{"pass": name}` added to the props.

It renders on Chromium's software renderer (`--gl=swangle`) by default. Leave that alone: stills are what agents
fire most often, and bursts of GPU stills from several agents ended a whole desktop session (`traps.md`,
"Rendering"). Give one run many frames instead of starting one run per frame, and take a render slot
(`film-workflows`) when other agents are working. `--gl=angle-egl` is for one watched check of a composition that
needs the GPU.

## 4. Stills over the delivered picture

```bash
scripts/preview.sh OUT 660 2611 3595-3600 --entry=src/index.ts --id=FilmVfx --props='{"picture":false}' --scale=0.6666666666666666
scripts/preview.sh OUT 208-232 --entry=src/vfx/dev/hud.entry.tsx --scale=0.6666666666666666        # one layer's bench
```

Everything after `OUT` goes to `stills.mjs`; the transparent PNGs land in `OUT/overlay/` and each is laid over its
base frame as `OUT/fNNNNN.jpg`. The overlay and the base frames must be the same size: `--scale` is base width
divided by canvas width (2/3 for a 1920 canvas over 1280 frames; 1 over an upscale split into frames). The script
refuses a size mismatch, a missing base frame, and a failed render (it never composites stills from an older run).
`LIGHT=1` composites two passes as film 2 did.

## 5. Sheets, strips and a grid

```bash
scripts/sheet.sh A B STEP OUT.jpg [COLS=4] [W=426]            # frames A to B-1, every STEP-th, each labelled with its film frame
BASE_FRAMES=OUT scripts/sheet.sh 1450 1463 1 strip.jpg 7 640   # consecutive preview stills as one strip
CROP=480:300:0:380 BASE_FRAMES=OUT scripts/sheet.sh 1451 1464 1 strip.jpg 7 480     # only a region: a press, a seal, a word rising
scripts/grid.sh F OUT.jpg [X Y W H ...]                        # one frame with a labelled pixel grid and optional boxes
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
FRAMES=600-760 BASE=11-cut/out/my-film-base-v01.mp4 ID=FilmVfx WORK=~/.cache/my-film-scratch/test scripts/export-cut.sh test   # .../test/preview.mp4
```

Renders only that range, composites it as the export would, keeps the base's sound for those frames, and writes
nothing into `11-cut/out/`. Use it for motion, sync to the music, and mattes. Checked when this skill was
written: the clip's first frame is the cut's frame of that number.

## 8. The director

Send pictures, not descriptions: a contact sheet or numbered stills with the question and a default
(`film-books`). Open nothing that plays unless asked, and never autoplay; list the path of a preview clip instead.
Embedded caption tracks do not show in every browser player: say so when captions matter.
