# Blender on a second machine

Real light, glass and reflections render in Blender, headless, on a machine that is not the desktop. Film 6 built
its whole factory this way (Blender 5.3, Eevee, an overnight render of 5,443 frames) before moving to Three.js; a
documentary's neon title used Cycles on the second machine's GPU. Host names, users and paths of that machine
never go into a skill or a brief: say "the second machine".

## When

Once a piece's idea, timing and look are agreed in code (the director has seen it move), and the piece needs what
Blender does and a browser does not: light that bounces, glass, reflections, volumes. Flat graphics, type and
compositing stay in code. A piece whose look test shows little difference stays where it is (film 6: Eevee and
Cycles stills close, Cycles about 75 s a 1080p frame against 3 to 10 s for Eevee at 24 samples).

## The scene is a script

- **One procedural Python file builds everything**: sets, materials, lights, one camera per shot, and the
  per-frame state of everything that moves (`apply_state(f)`: nothing reads the clock). No downloaded assets, no
  generation. Run it with `Blender -b --factory-startup -P scene.py -- ARGS` so user preferences never change a
  render.
- **Modes**: `build` (save a .blend with keyed cameras and shot markers, for looking around), `stills` (named
  frames), `render` (a frame range). Engines: `workbench` for an animatic (film 6: about 0.1 s a frame at half
  size), `eevee`, `cycles`. Arguments for samples, size percentage, frame ranges (`0-5442`, `501-885,1631-1710`)
  and the output folder.
- **The shot table is data**, extracted from the shot list by a script that only reads it (film 6: ID, in and out
  in milliseconds and frames, cue, set, camera text).
- **Coordinates from code.** If the piece started in Three.js, convert its metres (Y up) to Blender as
  (x, y, z) to (x, -z, y), and match the lens: a focal length on a 24 mm vertical gate gives the same vertical
  field of view as the `PerspectiveCamera` fov. Export the approved timing from the code version as data so the
  move does not change the motion (the neon title's camera matched to 0 px).
- **Screens are image planes** whose PNG is switched per frame from a screen-state table, so a screen is redrawn
  without touching the 3D shot. Eevee does not light from emission: film 6 added an area light per monitor to
  stand in for screen spill.
- **No face in any reflection** where the film's rule says so: hide those objects from glossy rays (Cycles
  `visible_glossy = False`) and from light probes (Eevee).

## Running a job

- **One Blender job at a time on the second machine**, through a shared lock that every project on that machine
  uses. The run wrapper takes the lock first, then waits (polling every 2 s) until no other Blender process is
  running, then starts, and writes a log per job with the exit code at the end. A job that waits by polling
  without holding the lock never gets a turn: on 27 Nov 2026 another project ran jobs back to back and a waiter
  polling every 30 s never found a gap.
- **Keep the machine awake** for the job's length (the wrapper runs under the platform's keep-awake command).
- **Resume by skipping.** `render` mode writes each frame to a temporary name and renames it, and skips frames
  that exist, so a killed job resumes with the same command line. One progress line per frame (shot, render
  seconds) goes to a JSON-lines file.
- **Check every frame.** A neon-title run wrote 17 frames entirely black with exit code 0; a black-frame scan found
  them and a resume re-rendered only those. Never trust the exit code alone.

Rules for the wrapper and the job, without host names: [../templates/blender-job.md](../templates/blender-job.md).

## Bringing frames back

- **Pull as often as you like** while the render runs, into `10-code/out/<piece>-vNN/frames/`: rsync fetches only
  new frames, skipping temporary names.
- **Encode what is contiguous from frame 0.** A partial set is encoded under `NAME-partial-NNNNN` with the audio cut
  to the picture; a complete set under the version name. An existing name is never overwritten (film 6's puller
  appended `-2`, `-3`). The master WAV is muxed, never edited.
- **Contact sheets**: one row per shot with its id, frames and cue, and its first, middle and last frame, twelve
  shots a sheet. The last frame of a shot and the first of the next sit one row apart, so a wrong cut shows as a
  row whose frames belong to its neighbour. A missing frame is drawn as a red box.
- **A review page** with paused players (no autoplay, `preload="metadata"`) for the animatic and the render, and
  one still per shot from the best render that has it. The page is `film-books`, in `10-code/pages/`.
- Hash the pulled frames (`scripts/frame_hashes.py manifest`, record in `10-code/<piece>/frames-vNN.sha256.json`)
  before they become an edit source.

## Lessons (film 6 and the neon title)

| What happened | Rule |
|---|---|
| Joining every static object into one mesh per set (about 1,500 objects to 750) threw away UV maps; two screens rendered as flat colour | an optimisation that changes data gets a before-and-after picture; keep each screen's UVs through a join |
| A sign came out mirror-written, and a hanging tag had reversed letters around 1:20: planes seen from the back | check every piece of lettering from the camera that films it |
| Camera positions written before the sets existed sat inside a car shell, inside a head, and outside a room too shallow to hold them | give furniture and actors collision envelopes and check cameras against them |
| Glowing bars covered the ruler's numerals, the one thing the shot existed to show | place each effect against what the shot is for, and check the still at full size |
| Thin red lines measured 3 to 4.6% uneven in the H.264 file and 0.3 to 0.6% in the source frames | measure on the renderer's frames, not the 4:2:0 encode |
| The Blender build met the shot list, then the director's notes asked for things it could not give cheaply | the engine is chosen against the director's notes; carry the knowledge over when you switch |
