# Which path for each element of the picture

Use the locked edit from `film-conform` section 2. Plan the layers, job count and time before C10.
Films 1 to 3 delivered 1920x1080. The studio master is now 3840x2160. From 1280x720 that is 3x,
from 1920x1080 it is 2x. Scale pixel-sized effects with the design.

## 1. Generated base with graphics

1. Correct the canvas offset, conform and reframe before measuring any tracks.
   Keep `11-cut/out/<slug>-base-vNN.mp4` clean of overlays.
2. Use `references/upscale.md` for the generated video and its own level correction.
3. Render graphics with alpha at master size over the corrected base, including every title,
   word, mark, mask and screen. Use `film-graphics/references/export.md` for `BASE_FILTER`
   and the native overlay. Preserve the tracking data in plate pixels.
4. Verify against the approved cut. Film 3 compared all 4,599 overlay frames in nine ranges
   at 160x90 to catch missing layers. See `references/master.md` section 4.

## 2. Why the composite stays local

Film 4 sent one composited preview. A model can soften lines or replace letters, and changing
one baked graphic can require a new job. The director rejected that shortcut on film 7.
Even an all-graphics shot with a generated background needs the separate background plate.

## 3. All code

Render again from the approved sources. Use `film-code/references/native-4k.md` for scale,
frame hashes and comparison. Film 5 used `pixelScale` 2, then encoded once with BT.709 tags.
Proceed directly to `references/master.md`.

## 4. Mixed film and screens (untested, Nov 2026)

1. Test one representative segment under the same approval rules. Extract only clean generated
   plates. Footage used as a texture inside a code-made screen is either upscaled as a reel too or fed to
   the code render at 720p and accepted at screen size: decide per film with the director at C10 and record
   it. Resolve missing clean sources with the director. Never pay to enlarge black placeholders.
2. Assemble a reel in film order under `13-final/master/out/` with six neighbouring frames at
   each end where available (the patch method in `references/upscale.md` section 8). Record
   every reel frame, source, handle and destination in a JSON map in `13-final/master/`.
3. Verify the returned reel against the source reel. Drop handles, restore textures and place
   each frame by its map. Render full-frame code and overlays natively as above.
4. Compare every composite frame to the lock. Check boundaries, timing, contents of screens,
   frame count and the sound from the approved film. A reel's clock is local to that reel.
