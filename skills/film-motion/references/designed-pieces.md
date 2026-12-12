# Designed pieces: the evidence

The rules of section 3a of the skill, with the versions, numbers and notes that produced them. All come from the
motion package of a documentary in production in November 2026: eighteen code-drawn pieces (title, a television
set for archive, article rebuilds, quote cards, name tags, infographics and others), built in Remotion in 16:9 and
9:16, reviewed by two directors on one page. Paths are relative to that project and are given so a claim can be
traced; the project's files are not part of this skill.

## The set stays still, one object moves

A code-drawn television and recorder in which 4:3 archive plays. Frame counts at 24000/1001 fps.

| Version | What moved | The director |
|---|---|---|
| v2 to v4 | a 3D to 2.5D camera move, a 1 % drift of the background, a camera move on the eject, the cassette (16 frames) | "what buggs me with the tv is that the whole thing moves and there's this strange line" |
| v4 r2 | one camera move kept, drift and eject move removed; cassette 24 frames, power 2.5 ease-out | "vhs is good, but still too [f]ast" |
| v4 r3 | cassette travel 48 or 60 frames (ease-out, cubic), camera ease-in-out over the same frames, an 8-frame seated beat before the picture | chose 48 ("2x slower") |
| v4 r4 | no side wall, the set raised 36 px off the bottom edge | "let's not move tv, let it just stay on the shelf and the vhs be the moving element" |
| v4 r5 | camera locked from frame 0; the cassette slides in and pushes into the slot (48), seated beat (8), the clip (143), eject (36, was 14) | final |

Source: `motion/03-archive-tv/README.md` and `v4-r2/` to `v4-r5/NOTES.md`; `DECISIONS.md`, 2026-11-29 (two
entries, the second superseding the first).

- **True proportions.** The cassette was 372 x 36 px (10.3:1): "now it looks like a cartridge, not a vhs". A real
  one is 187 x 103 x 25 mm; the entering face is the 187 x 25 mm spine, 7.48:1; redrawn at 372 x 50 px (7.44:1).
- **The stray slab and line.** The slab was the set's hard offset shadow on the bright background, drawn since v2
  and never asked for; the line was a shelf plane. Both removed in r2. They showed most against the bright back.
- **The label from data.** In the colour of the background's rings, written per clip by a function of the beat id
  and the credit's year ("ARCHIVE 37", a ticked SP box, "1992"); readable while the tape goes in.
- **Edge distance.** "move it a bit higher, it's too close to the frame edge in the bottom": 113 px clear at 1080.
- **The archive picture fills the tube's shape** (a cover scale cut by the tube's outline, about 94 % of the
  picture visible) and is never treated: no scan lines, no grain (`RULES.md`, 2026-11-25 and 2026-11-28).

## Pace as numbers

- **An article lift** (camera eases to a passage, the words lift out): the director called the first lift "too
  fast moving". Largest scale step per frame: v2 4.9 %, v4 2.5 % (his answer: "a bit faster"), v5 3.3 %, two
  thirds of v2. Each version's table of frames and top speeds is what made the notes
  answerable (`motion/05-article-rebuilds/v5/NOTES.md`, 2026-11-28).
- **A title, slower.** "Everything happens too fast": 90 frames became 136 by a time map from the approved
  version's frames; a flicker stayed hashed on the output frame so it did not freeze into steps; one ease was
  re-timed by hand (`motion/01-title/v9/NOTES.md`, 2026-11-28).
- **A new version is a new folder, new constants and a new composition id.** The earlier version's numbers never
  change, so "go back to v4's timing" is one prop and an old clip stays a record of what was shown.

## The hole, the floating faces, the veil

A magazine cover rebuilt as a traced "negative" whose real picture develops in. The production's rule: traced
frames never draw a real person's face.

| Version | What the frame showed | Verdict |
|---|---|---|
| v4 | the untraced face as a video-black hole, about 230 x 290 px, for about 2.5 s | a verifier: it "reads less like a negative than like a redaction" |
| v5 | the real faces shown from frame 0, the rest black | "the three faces floating alone on black read worse than the hole did" |
| v5 r2 | one even veil over the whole cover, faces included, about 30 % from frame 0 (measured 30.5 % and 30.7 %) | the director: yes |

Source: `motion/05-article-rebuilds/v5/NOTES.md`; the project story file, lessons, 2026-11-28.

## Real 3D in a path tracer

A neon title: glass tubes, gas that emits light, reflections, a camera push. Five versions in a browser 3D library
under a software renderer were slow and flat. Once the director liked a version's timing ("the video was actually
cool"), the tube paths and per-frame levels were exported from the code and the same film was rebuilt in Blender
(Cycles on a second machine's GPU, about 7 to 36 s a frame). The camera matched to 0 px.

- **Check every frame written.** The first run wrote 17 frames entirely black with exit code 0; a black-frame scan
  found them and a resume re-rendered only those.
- **Measure on the renderer's frames, not the encode.** Thin red lines measured 3 to 4.6 % uneven in the H.264
  file and 0.3 to 0.6 % in the source frames: 4:2:0 chroma, not the render.
- One job at a time on the render machine, behind a lock.
- Running Blender and other code-made pictures (determinism, resume, frame checks, native 4K): `film-code`.

Source: `motion/01-title/v8/NOTES.md`, 2026-11-27; the project's `CLAUDE.md` ("once we align on what needs to be
done"); `DECISIONS.md`, 2026-11-27.

## Sound from the object's own sources

The title's first sound was thirteen generated effect takes. A director: "Now it sounds like radio waves." The
replacement was synthesized so that nothing in it can behave like a radio: every tone a fixed harmonic of mains
hum, no sweep, glide or tremolo, everything that moves made of noise, a buzz that drops out in whole cycles, a
relay clunk on the sample where the layer dies. Only one paid take, a bus passing, was kept. When a complaint is about
character, find the property that causes it and design that property out (`motion/01-title/v9/NOTES.md`,
2026-11-28).

## Review as clips

The title's look development went to the director as stills ("film after your pick"); one option sat unseen. "I'm
not able to check anything if it's not moving, I can't approve stills for a moving thing." Since then every option
is a clip in both aspects, at 720p first if full size is slow, with sound where it has sound (`DECISIONS.md`,
2026-11-27).
