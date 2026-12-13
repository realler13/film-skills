# Determinism: frame f is always the same picture

A code-made frame is a pure function of its frame number. Everything else in this skill (resuming a render,
re-rendering one frame after a fix, testing whether machines agree, a review note that points at frame
1990 and is still true tomorrow) depends on it.

## The contract

```text
renderFrame(f):
  t = f / fps                      # fps of the film clock, 30 in films 5 and 6
  state = scene(t, beats, data)    # every pose, camera, screen and effect from t and data only
  draw(state)                      # into a canvas of the requested size
  return { frame: f, id: shotAt(f).id }   # metadata the renderer checks
```

1. **Time comes only from `f`.** Never `Date.now()`, `performance.now()`, the `requestAnimationFrame` timestamp, a
   `THREE.Clock`, an animation mixer advanced by a delta, or a video element's `currentTime` during a render. The
   live preview may take `t` from the audio element; the render path never does.
2. **Randomness is seeded.** Use a small seeded generator (film 5 used a linear congruential generator per crowd
   layout, with fixed seeds per layout) or a hash of `(index, seed)`. `Math.random()` is banned in the render path.
3. **The beat grid is data.** Measure beats once from the WAV into a JSON file (film 5: librosa, 454 beats at
   167.86 BPM) and read it; never detect beats at render time. Bar position zero is the real downbeat, measured
   (film 5's tracker numbered beats from wherever it started; the kick energy said the downbeat was beat 3).
4. **Seeking works from anywhere.** Frame 3140 is the same whether the renderer arrives from frame 0, from 4000 or
   in a fresh browser. So nothing accumulates across frames: no physics integrated step by step, no particles
   advanced by a delta, no state left on an object by the previous frame. A simulation that must integrate is
   baked once into data (positions per frame) and read back.
5. **Shot-local progress is derived, not stored.** `p = (t - in) / (out - in)` from the timeline data.
6. **Inputs are ready before frame 0.** Fonts (`document.fonts.ready`), textures painted from canvases, footage
   frames decoded to numbered PNGs. Film 5 builds its rigs after the fonts load; otherwise the first frame paints
   in a fallback font and its hash changes. Film 6's preview server indexes each moving source into numbered PNG
   frames with FFmpeg on first use, so a live texture and an encoded plate show the same source frame on a seek.
7. **Ties are broken by an authored rule.** Film 5 replaced Three.js's default opaque sort: ties had been broken by
   material ids handed out globally, which depended on which set the editor opened first, so two touching faces
   resolved one way after a cold seek and the other way after a warm one. The custom sort uses authored layers,
   then depth, then a stable authored object ID.
8. **The renderer is fixed.** Same browser build, same GL backend (SwiftShader), same canvas size and device scale
   factor 1, antialiasing setting written down. Film 5's 4K render fingerprinted the Chromium version and backend
   and refused to continue if they changed.
9. **Sub-frame times are fixed too.** A piece with motion blur draws frame `f` from N captures at
   `t_k = (f + 0.5 x k / N) / fps`. N, the shutter and the averaging rule are data in the manifest, never chosen at
   render time ([rendering.md](rendering.md#motion-blur-optional)).

## Pages we did not write

Rule 1 is easy in our own code: `renderFrame(f)` reads `f`. A page we did not write (a chart library, an HTML
widget, someone else's designed page, a CSS animation) reads the clock on its own. To film it, give it a clock
that moves only when the renderer says so. Idea from MengTo/Skills (December 2026), written in our terms; its
recorder writes JPEG, ours writes PNG.

- **Install the clock before the page runs**: an init script (Puppeteer `evaluateOnNewDocument`, Playwright
  `addInitScript`) that replaces every time source with one virtual time `T`, in milliseconds:
  - `Date`, `Date.now()` and `performance.now()` return a fixed start plus `T`;
  - `requestAnimationFrame` queues callbacks and runs them only when the renderer steps, with `T` as the
    timestamp;
  - `setTimeout` and `setInterval` fire in order when `T` passes their due time, never on the real clock;
  - `Math.random` is a seeded generator (rule 2).
- **Step, settle, capture.** For frame `f`: set `T = f / fps x 1000`; run the timers due by `T`; run the queued
  animation frames once; pause every CSS and Web Animation (`document.getAnimations()`) and set its
  `currentTime` to `T`; pause every `<video>`, set its `currentTime` to the clip time and wait for `seeked`; wait
  for `document.fonts.ready` and image decodes; then capture a PNG at the canvas size.
- **What it does not reach**: workers, audio worklets, cross-origin iframes and anything that reads time on a
  server. Look for them in the page first; if one drives the picture, the page cannot be filmed this way.
- **Third-party pages often keep state.** Run the reverse-order proof below. If it fails because the page
  accumulates state, reset it and replay from the start for each sample, or bake its state into data.
  If neither works, use [The gate](#the-gate).

## Frame clocks

- **Cut frames round, the frame clock floors.** Film 5: shot in and out points are `round(t x 30)` from master
  seconds; `timeToFrame` floors with a tiny epsilon because frame n shows time n/30. Mixing the two moves a cut by
  a frame. Write which one each file uses.
- **A whole number of frames.** A song of 164.680 s is 4,940.4 frames at 30 fps; film 5 made 4,941 frames and
  padded 20 ms of silence at mux time only. Film 6's WAV ends 31.3 ms inside its last frame and the rule was never
  to pad or resample the audio to fit the grid. Never write to the master WAV.
- **30 fps and 48 kHz give 1,600 samples per frame**, so every frame boundary is a whole sample. Film 5 chose 30
  fps over the storyboard's 24 partly for that.

## Proving it

- **Render twice, compare bytes.** A sample of frames (every shot's in and middle frame, the frames named in
  review notes) is rendered, then rendered again in a new browser in reverse order. Reverse order exercises
  seeking and finds state leaking from one frame to the next. Film 5 v8 re-rendered 4,135 reviewed frames this
  way; every PNG matched. Film 6 compared independent seeks in a fresh page with the saved native frames for a
  fixed list of sample frames plus the in, still and out frame of every shot and slot.
- `python3 "$SKILLS/film-code/scripts/frame_hashes.py" compare A B` reports the non-deterministic frames by number.
- **A mismatch is a bug, never noise.** Find the input that differs. The usual causes, in the order found: an
  unseeded random, an accumulating state, a font or texture not ready, an unstable sort, a time read from the
  clock, a different canvas size.

## The gate

Use the commands in `film-code` section 3. Compare the sample filenames with the planned list. Two identical
but incomplete samples can pass a comparison. Check the full expected range, dimensions, hashes and count.
Attach the command results and fingerprint to the proof. A renderer exit code alone proves none of these.

If a pinned renderer still cannot repeat, report the mismatch and ask the director about treating the
result as a frozen plate. Keep it out of the deterministic route. If approved, hash and freeze the one
complete render, record the exception and use only those bytes. Any rerender is a new version.
Byte-identical Blender reruns were unverified in the November 2026 record. Test samples before a full job.

## Bugs that taught the rules (film 5)

| Bug | Cause | Rule |
|---|---|---|
| the ticket floated, passed through bodies and appeared from nowhere in 10 of its 13 shots | nothing parented the prop to its holder; each set moved its own copy toward a position, and its pose reset at every cut | one shared state function per prop, `ticketState(t)`, that names its owner; hand-offs by reparenting |
| a dancer's board snapped about 20 degrees in one frame at a dance cue | the switch between two motion clips had no blend | crossfade between clips over a few frames |
| two faces resolved differently after a cold seek | draw-order ties broken by global material ids | authored sort order |
| first frame in a fallback font | rigs built before fonts loaded | wait for `document.fonts.ready` |
