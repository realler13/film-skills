# Blender on a second machine

Real light, glass and reflections render in Blender, headless, on a machine that is not the desktop. Film 6 built
its whole factory this way (Blender 5.3, Eevee, an overnight render of 5,443 frames) before moving to Three.js; a
documentary's neon title used Cycles on the second machine's GPU. Host names, users and paths of that machine
never go into a skill or a brief: say "the second machine".

Choose the engine with [the comparison](engines.md#blender). The following commands describe the
November 2026 job interface. Confirm the installed Blender flags and the project's own script.

## The scene is a script

- **One procedural Python file builds everything**: sets, materials, lights, one camera per shot, and the
  per-frame state of everything that moves (`apply_state(f)`: nothing reads the clock). No downloaded assets, no
  generation. For this project script use `blender -b --factory-startup -P scene.py -- ARGS` so user preferences never change a
  render.
- **Modes**: `build` (save a .blend with keyed cameras and shot markers, for looking around), `stills` (named
  frames), `render` (a frame range). Engines: `workbench` for an animatic (film 6: about 0.1 s a frame at half
  size), `eevee`, `cycles`. Arguments for samples, size percentage, frame ranges (`0-5442`, `501-885,1631-1710`)
  and the output folder.
- **The shot table is data**, extracted from the shot list by a script that only reads it (film 6: ID, in and out
  in milliseconds and frames, cue, set, camera text).
- **Coordinates from code.** If the piece started in Three.js, convert its metres (Y up) to Blender as
  (x, y, z) to (x, -z, y), and match the lens: set `sensor_fit = 'VERTICAL'` and `sensor_height = 24`, then `lens = 12 / tan(radians(fov) / 2)`
  gives the same vertical field of view as the `PerspectiveCamera` fov (Blender's default AUTO fit uses the width). Export the approved timing from the code version as data so the
  move does not change the motion (the neon title's camera matched to 0 px).
- **Screens are image planes** whose PNG is switched per frame from a screen-state table, so a screen is redrawn
  without touching the 3D shot. In film 6 the emission alone left the room dark. An area light per monitor helped
  stand in for screen spill.
- **No face in any reflection** where the film's rule says so: hide those objects from glossy rays (Cycles
  `visible_glossy = False`) and from light probes (Eevee).

## Running a job

Use the [job template](../templates/blender-job.md) for locks, run modes, pulling partial frames, checks
and handoff. On 27 Nov 2026 another project ran jobs back to back. A waiting job polling every 30 seconds
without the shared lock never saw a gap. Acquire the lock first and keep it until the job exits.

For a partial pull, compare available consecutive frames with the shot list. Put first, middle and last
frames of each shot in one row labelled with ID, range and cue, twelve rows to a sheet. Mark missing frames
in red on the internal sheet. Adjacent rows expose a cut landing a frame early. A partial render stays a
labelled review copy until every required frame passes `film-code` section 3.

## Lessons (film 6 and the neon title)

| What happened | Rule |
|---|---|
| Joining every static object into one mesh per set (about 1,500 objects to 750) threw away UV maps; two screens rendered as flat colour | an optimisation that changes data gets a before-and-after picture; keep each screen's UVs through a join |
| A sign came out mirror-written, and a hanging tag had reversed letters around 1:20: planes seen from the back | check every piece of lettering from the camera that films it |
| Camera positions written before the sets existed sat inside a car shell, inside a head, and outside a room too shallow to hold them | give furniture and actors collision envelopes and check cameras against them |
| Glowing bars covered the ruler's numerals, the one thing the shot existed to show | place each effect against what the shot is for, and check the still at full size |
| Thin red lines measured 3 to 4.6% uneven in the H.264 file and 0.3 to 0.6% in the source frames | measure on the renderer's frames, not the 4:2:0 encode |
| The Blender build met the shot list, then the director's notes asked for things it could not give cheaply | the engine is chosen against the director's notes; carry the knowledge over when you switch |
