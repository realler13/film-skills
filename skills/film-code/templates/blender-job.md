# Blender job rules: {{project}} on the second machine

<!-- Paste into the brief or the project's handoff file. Never write the machine's host name, user, IP address or
     home paths into a skill or a brief: say "the second machine" and keep connection details in the director's
     own notes. -->

## Before a job

- Idea, timing and look of the piece are agreed in code and the director has seen it move. The approved timing is
  exported from the code version as data (`src/pieces/{{piece}}/data/timing.json`) and the scene reads it.
- The scene is one procedural Python file (`src/pieces/{{piece}}/scene.py`) plus data
  (`src/pieces/{{piece}}/data/shots.json`; screen PNGs in `10-code/out/{{piece}}-screens/`, since media outside
  `out/` and `media/` fails the layout check). No downloaded assets, no generation. Copy them to the job
  folder on the second machine with rsync. Paths on that machine are relative to its job folder; everything that
  comes back follows film-project's layout.
- A look test first: a few stills in the candidate engines at full size, with times per frame. Choose Eevee unless
  a still shows what only Cycles can do.

## The lock

- **One Blender job at a time on the second machine.** Other projects render there too.
- Every job runs through the machine's shared lock wrapper with this project's tag: `{{lock-wrapper}} {{tag}} ...`.
- Inside that lock, the run script waits until no other Blender process is running
  (`pgrep -x Blender`, polling every 2 s), then starts Blender. Match the process name on that machine. Keep the lock until exit.
- Keep the machine awake for the job (the platform's keep-awake command wraps the run).
- One log per job (`logs/{{LOGNAME}}.log`), ending with the exit code.

## Project commands to fill in

Use the project wrapper inside the lock. The ranges in this example include the last index.

```bash
{{run-script}} {{LOGNAME}} --mode render --engine eevee --samples 24 --frames {{0-N}} --out {{film/eevee}}
{{run-script}} {{LOGNAME}} --mode stills --engine eevee --frames {{620,900,3600}} --out {{out/stills}}
{{run-script}} {{LOGNAME}} --mode build --blend {{scene.blend}}
```

Blender is started headless with factory settings (`-b --factory-startup -P {{scene.py}} -- ARGS`).

## During and after

- `--mode render` writes `OUT/frames/fNNNNN.png` through a temporary name and a rename, reuses only frames with matching hashes and input fingerprints,
  and appends one JSON line per frame (frame, shot, seconds) to `OUT/progress.jsonl`. A killed job resumes with the
  same line.
- Pull frames back into `10-code/out/{{piece}}-vNN/frames/` as often as wanted (`rsync`, excluding temporary
  names). Encode only frames contiguous from 0;
  a partial set gets `-partial-NNNNN` in its name, with the audio cut to the picture; an existing name is never overwritten; the master WAV is muxed,
  never edited.
- Check every pulled frame: valid PNG, right size, not black
  (`python3 "$SKILLS/film-code/scripts/frame_hashes.py" missing 10-code/out/{{piece}}-vNN/frames --from 0 --to {{count}} --size WxH`, with the exclusive end, then a
  black-frame scan). Exit code 0 is not
  proof: one run wrote 17 black frames and exited 0.
- Contact sheets (first, middle, last frame of every shot, in `10-code/out/{{piece}}-vNN/sheets/`) and a paused review page in `10-code/pages/`. The lead handles pages and playback under `film-director` section 3.
- Hash the frames into a manifest before they become an edit source
  (`python3 "$SKILLS/film-code/scripts/frame_hashes.py" manifest 10-code/out/{{piece}}-vNN/frames --size WxH`, which writes
  `10-code/{{piece}}/frames-vNN.sha256.json`).

For a paid render farm or add-on follow `film-director` section 4 before booking.
