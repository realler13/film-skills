# Mixed media: footage inside code, code inside footage

Two directions. Footage can play inside a coded scene (film 6's band tape on the factory's CRT televisions), and
code can sit inside a generated film (a designed piece, a full-frame coded shot, a CGI layer over a take). Both
need the same three things: a data file that says what plays where, layers that can be redrawn alone, and audits
that stop the render when a rule is broken.

## Footage slots

One row per placement of footage in the coded scene. Film 6 had 23. Fields used there:

| Field | Meaning |
|---|---|
| `id` | the slot (`CRT-01`, `B-01`) |
| `shot` | the coded shot it plays in |
| `screen` | the screen it plays on (`TV-A`) or `fullframe` |
| `setup` | the shot of the generated material (the setup id in the stills and take plan) |
| `masterInMs`, `masterOutMs` | where it plays on the master, in milliseconds |
| `frameIn`, `frameOut` | the same on the film clock; the renderer checks `round(ms x 0.03)` equals them |
| `clipPath`, `take` | the chosen take and its number |
| `takeInSeconds`, `speed`, `sourceFps` | where the take is entered, its speed, its native rate |
| `stillPath` | the approved still: the fallback |
| `proofPath` | a labelled proof clip, if one exists |
| `lipErrorMs` | for sung takes, the worst measured lip error after placement (`film-takes`) |
| `rejectReason` | why the take is not used; the slot then shows a labelled placeholder |
| `freezeStill` | the slot is an intentional still |
| `glass`, `zoom`, `cropX`, `screenTrack` | how the picture sits on the screen |

**The fallback chain**, resolved per slot by the renderer and recorded in the render's footage report:

1. `freezeStill` set: the still, status "intentional still".
2. `rejectReason` set: the still, status "labelled placeholder".
3. The take exists on disk: the take, status "take".
4. A proof clip exists: the proof, status "labelled proof".
5. Otherwise: the still, status "labelled still".

A labelled source carries a visible label in review renders, so nobody mistakes a stand-in for the pick.

**Refuse to encode** a final version while a slot is unaccounted for, a lip decision is pending ("Awaiting lip
decision"), or a sung take has no measured lip error within two frames or a speed outside 0.9 to 1.15 (film 6's
rules for version 2 onward). The render report lists, per slot: status, source used, its SHA-256, take, in-point,
speed and lip error.

The slot file is data the piece reads, `src/pieces/<piece>/data/footage-slots.json`; the render report goes beside
the render in `10-code/out/<piece>-vNN/`. Template:
[../templates/footage-slots.json.tmpl](../templates/footage-slots.json.tmpl).

## Screens as layers

- **Each screen's content is its own picture** on the master clock, painted by its own function or rendered as its
  own plate, so a new take or a redrawn terminal never re-opens a shot. Film 6's Blender build did it with one
  emissive plane per screen whose PNG was switched per frame; its Three.js build exported independent plates.
- **The manifest** (film 6's `layers.json`; in the layout `src/pieces/<piece>/data/layers.json`): `fps`, a
  `clock` line ("Master frame IN inclusive, OUT exclusive.
  Place file frame 0 at masterInFrame."), and one track per layer: id, screen, `masterInFrame`,
  `masterOutFrame`, frames, size, pixel format, file, the slots it carries with their status, and a fingerprint.
  Each plate is validated with ffprobe: 30/1, exact size, exact frame count, start 0.
- **A layer lives for its whole time on set**, not only its hero close-up: fixed screens can be seen through glass
  and in cutaways (film 6 kept plant and booth screens for their full on-set range).
- **Live textures and plates share source frames.** Decode moving footage to numbered PNGs once and read those in
  both the live preview and the render, so a seek shows the same source frame in both.
- **Reflections are layers too.** Film 6 rendered the watch crystal's reflection of the moving line with its own
  camera as a separate 79-frame plate, so it could be composited and re-timed alone.

## Audits that fail the render

Rules that matter are checked by code on every frame, not written in the shot list:

- **Sightlines.** Film 6: for every one of 5,443 frames, the angle between each screen's normal and the direction
  to the operator's eye; any value over 25 degrees throws ("faces N degrees away at frame F"). The report keeps the
  peak per screen.
- **Collision envelopes.** Furniture and actors get solid envelopes and the render verifies them (film 6, after
  cameras turned out to sit inside a car shell, a head and outside a too-shallow room). Film 5 v8 tested 5,039,445
  pairs of parts across all six sets.
- **Edit boundaries.** The render checks that the shot at every cut is the one the edit data names, and that every
  slot starts and stops on its frames (film 6: "All 71 edit boundaries and 5,443 geometry states passed").
- **Coverage of the audit itself.** Film 5's v7 audit passed while all three of the director's notes on v7 were in
  sets it never tested; v8 covered all six. List what each audit covers in its output, and add a set to the audit
  when it is built, not when a note arrives.

## Code inside a generated film

- **The take plan says which shots are code** (`film-motion`, supplier `code`, with a render line). Their frames
  (`10-code/out/<piece>-vNN/`) enter the cut as edit sources (`film-conform`) after the determinism gate.
- **Clocks.** A code piece cut into a film is rendered on the film clock: file frame 0 is the piece's film frame in,
  so the beat grid and lyric cues line up without offsets. Editorial clips rendered to order can carry handles:
  film 6's code clips had a 30-frame head handle and a 30-frame tail handle, the action starting at local frame 30,
  and a cue (the song time of frame 30) so beat pulses land on real beats.
- **One look across sources.** Generated takes on screens get their screen treatment (glass, bloom, interlace, a
  tracking tear) in code, at the scene's own light level, never baked into the take.
- **Lettering in 3D.** Check every piece of text from the camera that films it: film 6's Blender build had a sign
  mirror-written and a hanging tag with reversed letters, both planes seen from behind.
- **Count shots by what the viewer sees.** Several takes or renders of one gesture are one shot to an audience
  (film 6's note "even if it's different takes, too many times").
- **Real people.** Research footage of real people placed in a slot follows
  [real-people.md](real-people.md): nothing goes in the film until its rights are cleared, and film 6 marked every
  such clip "Research reference only. Publication rights unverified."

## Photoreal sets in Three.js: a short checklist

A coded set that cuts against generated takes has to read as the same world. None of our films has shipped a
photoreal Three.js set yet (December 2026); these are the checks to run before the first review render. Idea
from MengTo/Skills, written in our terms.

1. **One known dimension.** Pick one real size in the set (a door 2.0 m high, a table 0.75 m) and build
   everything to that scale in metres. Wrong scale shows first in depth of field, light falloff and camera speed.
2. **Colour spaces right.** Colour textures (albedo, emissive, screen pictures) are tagged sRGB; data maps
   (normal, roughness, metalness, ambient occlusion) stay linear. One wrong tag makes a surface washed out or too
   dark, and no grading fixes it evenly.
3. **Exposure set once, on a neutral surface.** Choose the tone mapping and exposure so a grey or white surface in
   the set reads at a measured value, write both in the set's data, and never adjust them by eye per shot.
4. **Look through the locked camera at delivery size.** Judge the set only through the shot's camera, at the size
   it will be delivered (review size for the cut, 3840x2160 for the master, [native-4k.md](native-4k.md)), next to
   a frame of the take it cuts against. A set that looks right in an orbit view can be wrong in the shot.
5. **A first-person camera is a function of time.** Head bob, sway and steps are computed from `t`, never
   integrated from controls or deltas ([determinism.md](determinism.md) rule 4).
6. **Everything the light needs is bundled.** Environment maps and HDR files are local files loaded before frame
   0, never fetched at render time ([rendering.md](rendering.md#the-browser)).
