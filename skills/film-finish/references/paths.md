# Which path for each element of the picture

A finished film is made of three kinds of picture. Each reaches the master size its own way, and all of them are
placed by the same edit data that made the approved cut (`film-conform`), so the master has exactly the approved
cut's frames.

| Element | Path to the master size | Skill | Run on |
|---|---|---|---|
| Generated picture (takes, moved stills, archive) | Topaz upscale of the base film, then the check | this skill | films 1 to 4 |
| Code-made picture (Three.js, Blender, Remotion as picture, HyperFrames) | rendered again at the master size | `film-code` | film 5 (all code, 3840x2160) |
| Graphics overlay (HUD, words, tracked marks, screens) | rendered again at the master size over the upscaled base | `film-graphics` | films 1 and 3 (1080p) |

Upscale only what was generated. A code-made frame is cheaper and sharper rendered again, and an upscaler bills
for every frame it is sent.

## 1. Generated picture only, graphics on top (films 1 and 3)

1. Build the base film at the working size with no graphics, `11-cut/out/<slug>-base-vNN.mp4` (film 1: `conform-base.py`, which also dropped a
   canvas offset; film 3: the 720p base with its final mix).
2. Upscale it into `13-final/master/out/` (`references/upscale.md`), check it, rejoin the sound.
3. Render the overlay with alpha at the master size and lay it over the upscale, with the base filter from this
   film's check (`film-graphics/references/export.md`: `SCALE=1`, `BASE_FILTER`).
4. Check the result against the approved cut (`references/master.md`).

Film 1 rendered its overlay in about ten minutes per cut at 1920x1080; film 3's overlay was 4,599 RGBA PNGs,
1.1 GB, in nine ranges, every frame compared with the 720p overlay on a 160x90 grid so no layer was dropped.

## 2. Picture and graphics upscaled together (film 4)

Film 4 sent its graphics preview v8, picture and graphics already composited, to Topaz at 3840x2160 as one job
(132 credits).

| | Upscale the base, re-render graphics (films 1, 3) | Upscale picture and graphics together (film 4) |
|---|---|---|
| Type and lines | drawn natively at the master size: sharp | enlarged by the model: softer, and a model may re-draw letters |
| Work | an overlay render at full size, a base filter, a canvas offset to agree on | one job and one check |
| Data | tracks and positions stay in plate pixels and stay valid | nothing to re-render |
| Credits | the same frames are sent either way | the same |
| Risk | an overlay that disagrees with its base (offset, filter) | baked graphics cannot be changed after the upscale without a new job |

Default: upscale the base and re-render the graphics. Choose film 4's path only when the director accepts softer
type for a simpler finish, and record that in `FINAL.md`.

## 3. All code (film 5)

No upscale. The approved review cut was rendered again at 3840x2160 (`pixelScale` 2 over a 1920x1080 design),
every frame hashed, then encoded once with BT.709 written in, and verified frame by frame against the approved
cut (`film-code/references/native-4k.md`). This skill takes over at the master checks and the recipe.

## 4. Mixed film with full-frame code segments (film 6 shape; untested, Nov 2026)

Film 6 is about 82% code with generated band takes on screens, cut at 1920x1080; it has no upscale yet. The plan:

1. **Upscale only the generated picture.** Build a reel of the generated segments as they are used in the
   approved cut, in film order, each with 6 frames of handles on both sides (film 2's patch shape,
   `references/upscale.md` section 8), and a JSON map from each reel frame to its film frame (the reel in
   `13-final/master/out/`, the map in `13-final/master/`). Send the reel as
   one job. Code segments are not in the reel, so Topaz bills nothing for them. (Sending the whole base with the
   code segments black also works but pays for the black frames.)
2. **Render the code segments natively at 3840x2160** from the same edit data (`film-code`), with their frame
   manifests.
3. **Render the graphics overlay natively** at 3840x2160 (`film-graphics`).
4. **Conform at 4K** into `13-final/master/out/` from the same edit data: reel frames placed by the map (handles dropped), code frames placed
   by film frame, overlay on top.
5. **Check**: frame count equal to the approved cut; each segment boundary on the same film frame as in the cut;
   sample frames of each kind compared with the approved cut at a small size (`references/master.md`); the
   upscale check on the reel against its own source reel.

Where generated footage plays inside a code-made screen (film 6's band tape on CRTs), the footage is a texture of
the code render: upscale that footage as a reel too, or feed the code render the 720p footage and accept it as a
screen at screen size. Decide per film with the director at C10 and record it. Try the whole path on one segment
first and record the result here.

## 5. Sizes

- Working size: 1280x720 (films 1 to 4 and the director's process); film 6 cuts at 1920x1080; film 5 designed at
  1920x1080.
- Master size: 3840x2160 for YouTube and X from November 2026; films 1 to 3 were delivered at 1920x1080 before
  that rule.
- From 1280x720 the factor to 4K is 3; every pixel-sized effect in code is multiplied by the same factor
  (`film-code/references/native-4k.md`).
