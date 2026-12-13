# Worked example: film 1

A music video of 5,847 frames at 30 fps (3:14.9), a 1920x1080 canvas over 1280x720 plates made from takes
generated at 24 fps. Everything below belongs to that film and is here to show the method at full size. Nothing in
it is an assumption about your project. Versions and prices are dated November 2026.

## The shape of the project

- **Picture pipeline** (Python and ffmpeg): 73 downloaded takes conformed to 53 plates; a film is an opener, the
  plates and a closing clip. The approved picture was frozen, with a hash manifest of its 58 media files.
- **Graphics** (Remotion 4.0.545, React 19.3.1, TypeScript 5.9.3; hand-written React and SVG) in `src/vfx/`:
  `film.ts`, the theme constants, `fonts.ts`, `PlateSpace.tsx`, one mount file, one folder per layer, `dev/` benches,
  `tools/`.
- **Clocks**: film frames 0 to 5846; the song started at film frame 57, so layers inside the song's sequence took
  `clock={57}` and film-level layers `clock={0}`.

## The layers

| Layer | What it draws | Data |
|---|---|---|
| screens | two opaque scenes that replace baked graphics in two shots | none |
| tracking | three precise "catches" (a headlamp, a glass being lifted, a belt latch) | one track per gesture, shot-local, with event frames |
| picks | about 75 tracked boxes with labels, tags, live readouts, counters, one big-number panel | a generated list of 83 entries; one track per box |
| sung words, hooks | owned by `film-text` | word-timed cards |
| titles | opening title, end title and credit, a source tag for the closing clip | constants |
| HUD | three chips along the top, a ticker of dated facts along the bottom, a bar and beat stamp | facts with sources; a beat grid measured from the soundtrack |

Zones in plate pixels: top chips at y 30 to 57; ticker band y 656 to 720; safe area x 64 to 1216, y 75 to 636.
The HUD ran over film [208, 5676). Three type voices: a display face for what is sung, a mono face in capitals for
what the machine sees, a block alphabet for hooks and counts. One accent colour as a function of the film frame.

Switches: `screens`, `tracking`, `picks`, `lyrics`, `hooks`, `titles`, `openingTitle`, `hud`, then `ticker`,
`counters`, `workspaces` and `picksLevel` (`"full"` or `"lite"`). Four compositions from one component: the full
film, the lighter cut, picture only, graphics only.

## The cuts

| Cut | Size | What |
|---|---|---|
| v1, v2 | 1280x720 | a quieter first pass: sung words, three catches, two screens, titles |
| v3, v3-lite | 1920x1080 | the full pass over the upscaled base; lite is the same build with the ticker and the counters off and 30 of the 83 pick entries kept |
| v4, v4-lite | 1920x1080 | v3 over a base that ends on another closing clip |

Each cut shipped the film, `-overlay.mov`, `-captions.en.vtt` and `-cut.json`, and its source was kept in a
checkpoint folder. A full export took about ten minutes and 4 GB of scratch.

## The base films

1. The approved picture carried a canvas offset (7 px and 1 px at 720p) and four letterboxed takes.
2. A script re-conformed the picture from the frozen plates in about a minute without the offset and with the four
   takes scaled up, importing the pipeline's code read-only and writing only into a work folder; with the same
   ffmpeg a second run gave the same bytes. It matched the approved film at 44 dB or better on every frame
   (median 48 dB), which is encoder noise.
3. All picks were tracked on that corrected base.
4. It was upscaled to 1920x1080 (41 credits; ProRes 422 HQ, 6.2 GB), checked frame for frame (same count, median
   shift 0.15 px, 1,265 repeats intact, luma 1.44 codes low), and its audio rejoined by packet copy.
5. The overlay was rendered at scale 1 over it, with the level shift undone by a base filter.

## Tools it had (the scripts in this skill are their generalised forms)

`stills.mjs`, `preview.sh`, `sheet.sh`, `grid.sh`, `export-cut.sh`; `track.py` and `retrim.py`; a picks
checker; per-gesture measuring scripts with `verify`, `corners` and `jitter` checks; a text shaper for type
metrics; an audio analysis script for the beat grid (the tempo drifted from about 123 to 129 BPM, so beats are
where they fall, not a fixed grid); an upscale script and its checker; a script that builds a base film with
another ending.

## How it was reviewed

Every proposed pick was tracked and its wording checked against the frames by a second agent. A mask check found
43 overlaps between words and picks; all were cleared. Twelve readers went through the film frame by frame and
second readers tried to refute each finding: 7 must-fix and 28 should-fix findings were confirmed and fixed. A
table of picture faults (frames, shot, severity, the cheapest fix without new footage) went to the director and
was not applied, because it needed an edit decision.

## What it would do differently

Generate the shot map; share constants between the pipeline and the graphics; have no transform on the root; make
the export refuse an existing name; use version control for source.
