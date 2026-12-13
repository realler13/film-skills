# Designed pieces

A title, a television for archive footage and a quote lifted off a page were among 18
coded pieces reviewed in both aspects. Keep source in `src/pieces/<piece>/`, specs and
reviews in `10-code/<piece>/` and renders in `10-code/out/<piece>-vNN/`.

## One object moves

On a 4:3 archive insert, camera travel, background drift and cassette movement together
made the whole television seem to move. Lock the set and camera from frame 0 and move the
cassette. At 24000/1001 fps an insertion over 16 frames went unnoticed and 24 was still
too fast. The accepted sequence used 48 frames in, 8 seated, 143 of picture and 36 out.
The first 14-frame exit looked like a blink.

- Check proportions from the object. A 372 × 36 px tape looked like a cartridge. The
  187 × 25 mm spine suggested 7.48:1, so it became 372 × 50 px.
- Inspect the brightest background and account for every shape. A hard offset shadow
  looked like a slab and a shelf plane like a stray line for three versions. Remove both.
  Check edge clearance too. This set needed 113 px below it at 1080.
- Set the label from each clip's beat id and credit year so reusing the object cannot
  leave a previous date. Read it in motion. Check the tube mask against the original.
  It kept about 94% of the image. See [documentary motion](documentary-motion.md#interviews-and-footage).

## Pace as numbers

Ease a moving object out into its rest. Ease a camera in and out. Log the maximum
step per frame. On an article lift 4.9% scale change was too fast and 2.5% too slow.
The next version used 3.3%.

Stretch approved motion with a time map. A 90-frame title became 136 frames this way.
Keep flicker keyed to the output frame so it does not repeat in steps. Adjust only
eases that still feel wrong. Give each version its own folder, constants and composition
id so a request for an earlier timing can be met exactly.

## The hole, the floating faces, the veil

A traced cover excluded real faces. The empty 230 × 290 px area looked like a redaction
for 2.5 s. Showing faces alone on black looked worse. The accepted version put the
whole real cover under the drawing at about 30% from frame 0. Read the entire image
after excluding a detail.

## Light and sound

- Five attempts at browser-rendered neon were flat and slow. Export the agreed tube
  paths, per-frame levels and camera to a path tracer for glass and reflections.
  Keep flat type and compositing in code. For locks and resume see `film-code` sections 4 and 8.
- Inspect source frames. A successful run wrote 17 black frames and needed a selective
  rerender. Thin red lines varied by 3 to 4.6% in H.264 but only 0.3 to 0.6% in the
  originals because of 4:2:0 colour sampling.
- A drifting hum sounded like radio. Use fixed mains harmonics (no sweep, glide or tremolo), noise for moving
  parts, buzz dropouts in whole cycles and a relay clunk on the exact sample where power cuts. Only a passing bus
  survived from the generated effects. When a complaint is about character, find the property that causes it
  and design that property out.

## Review as clips

A director could not judge the timing from stills. Show each viable option playing in
both aspects with sound where applicable. Start at 720p if rendering takes time.
Use `film-director` section 3 for the review page.
