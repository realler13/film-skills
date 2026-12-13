---
name: film-code
description: Build a whole film, a coded shot, a mixed scene or a CGI layer with Three.js, Blender or Remotion. Use for engine choice, a build brief, a deterministic renderer, PNG frame hashes, screen inserts, geometry checks, a resumable render or a native 4K master. Includes an optional HyperFrames trial. Covers stage 8 and the code effects in stage 9.
---

# Video made in code

**Folders:** Follow `film-project` section 3. Write specs and proofs in `10-code/<piece>/`, source and
data in `src/pieces/<piece>/`, renders in `10-code/out/<piece>-vNN/` and the build brief in
`06-production/tasks/`. Read the stage README and run the layout check before reporting completion.
Run commands from the film root with `SKILLS` set to the directory containing the film skill folders.

## 1. Scope and handoff

For a whole film follow `film-project/references/gates.md`, “Variants”. For a single shot use the
`code` supplier with zero generation credits and a render line listing engine, frame range and machine
(`film-motion` section 2). Count render time separately. Get prior approval for paid resources
(`film-director` section 4). Use recorded or generated material only through the approved slots in section 5.

The lead writes `10-code/<piece>/SPEC.md` and the brief. Assign one builder per source folder and a separate
reviewer. Name the exact files each may change. Keep approved plans, artwork and audio read-only.
A builder should be able to work from the brief without access to the conversation.

**Browser work, checked 12 Dec 2026.** The lead runs browser renders, screenshots and page checks.
Never launch a browser in a Codex sandbox, including headless Chromium through a test or render command.
Hand the lead the command, input version, expected frames and checks. The builder can run data checks,
inspect existing files and compare hashes without a browser.

## 2. Choose the engine

Read [Engines](references/engines.md) for the choice, timings and safe Remotion upgrade procedure.
Start with one representative frame and compare cost against the detail that survives in the actual shot.
A whole factory had to change engines once its screens needed independent layers.

- Remotion handles flat pictures, interfaces and type. For the overlay use `film-graphics` sections 1 to 4.
- Three.js suits stylised sets, rigs, crowds and shared browser geometry.
- Use Blender for light, glass and reflections when the comparison warrants it. See section 8.
- For HTML animation, use [the HyperFrames trial](references/hyperframes.md) before committing to it.

## 3. Prove the picture repeats

Implement [the determinism contract](references/determinism.md) before building the first set.
Frame `f` is drawn at `(in + f) / fps` (`in` is 0 for a whole film, the piece's film in-point inside a cut) from
fixed data and seeded choices. The clock, build order and previous
frame must not change the picture. Use `templates/render-frame.mjs.tmpl` as a Three.js starting point.

Before the rough cut, check a forward and fresh reverse sample and the full range. Example for 480 frames
at review size, with separate sample folders and file frame 0 at the piece's start.

```bash
hashes="$SKILLS/film-code/scripts/frame_hashes.py"
frames=10-code/out/intro-v01/frames
record=10-code/intro/frames-v01.sha256.json
python3 "$hashes" compare 10-code/out/intro-proof-forward 10-code/out/intro-proof-reverse --size 1280x720
python3 "$hashes" missing "$frames" --from 0 --to 480 --size 1280x720
python3 "$hashes" manifest "$frames" --size 1280x720
python3 "$hashes" verify "$frames" "$record" --size 1280x720
```

Stop on any failure. Record the expected sample and frame count, results and source fingerprint beside
the manifest. Set `project.json` → `codePieces[]` → `determinismCheck` to the tracked proof path for each ID.
The gate checker tests that the record exists. It cannot compare the pixels. See [The gate](references/determinism.md#the-gate)
if an engine cannot reproduce its frames. Never mark a failed comparison as passed.

## 4. Render and resume

Follow [Rendering safely](references/rendering.md) from the first proof through the encode.
Use software GL, the shared slot, a per-piece lock and a memory cap. Bursts of GPU work crashed a desktop.
Check one difficult frame before a full run. Resume only validated frames with matching fingerprints.
A successful exit once hid 17 black frames. Scan for missing layers and black frames before encoding.

## 5. Mixed media

Use [Footage slots](references/mixed-media.md#footage-slots) and `templates/footage-slots.json.tmpl`.
Keep screen content on separate tracks on the film clock. Check the slot report before encoding.
A replacement take should change only the shots using it. For real material read
[the four rules](references/real-people.md#the-four-rules) and `film-director` section 6.

## 6. Build and review

1. Plan staging with the director. Show who is where, each interaction, why it happens and the
   camera per section. A blockout with improvised action left guests frozen and bodies passing through furniture.
2. Where a blockout exists, use the approved location geometry and cameras by ID (`film-blockout` section 5).
   Keep its metres and axes. Dress objects by ID and put animation times and keyed moves in the piece data.
   Editing the approved camera file would make later notes refer to a different view. Untested on a code film
   as of 30 Nov 2026 (film 5 was built before the blockout skill).
3. Fill [the build brief](templates/codex-build-brief.md) using [the build order](references/codex-build-brief.md).
   Render the full timeline with placeholders, then prove the hardest sequence before building other sets.
4. Decode every frame. Scan for one-frame jumps, overlaps, frozen characters, black frames and missing layers.
   Check [audit coverage](references/mixed-media.md#audits-that-fail-the-render), contact sheets and full-size
   frames. Watch the whole cut. A character disappearing during an instrument change passed still checks.
5. Write `review.md` and `review-items.json` in the piece folder using `templates/review-items.json.tmpl`.
   Give each issue frames, a measured cause, a proposed change and a test. Fix shared state once. One loose
   ticket across ten shots was one ownership bug. The reviewer leaves source changes to the builder.
6. Verify proof frames against each version's hashes. Show reviewed versions side by side with the decision
   next to the picture. Use `film-director` section 3 and `film-books/references/pagekit.md`, “Checks”.
   Keep rejected takes in logs. A percentage or an unopened contact sheet cannot settle a visual choice.

## 7. Native 4K

After C10 render code again at 3840x2160 from the approved edit. For scale, BT.709, media checks and
handoff to `film-finish` see [Native 4K](references/native-4k.md). Upscaling a flattened cut would also
enlarge the graphics and soften the text.

## 8. Blender on a second machine

Use [Blender](references/blender.md) and `templates/blender-job.md`. Transfer approved timing as data.
A local render slot cannot protect a shared second machine. Take its lock before waiting on Blender.

## 9. Prepare a clean plate

For an effect over footage, reserve empty space and trackable landmarks in the prompt. For example,
leave the air above a pointing finger empty. A generated glow would be baked into the plate and could
not follow a revised cue. Track the source first (`film-graphics` section 5).

## 10. Hand off the CGI layer

Render the effect with the scene's lighting and alpha, as PNG frames or ProRes 4444.
Name PNG frames `fNNNNN.png` by film frame in the folder you hand over (`check_layer_frames.py` reads them
that way); a ProRes 4444 file starts at the layer's film in-point. Supply the exact count, review size and later native 4K.
Check alpha on every frame, visible coverage where expected and the section 3 proof before handing
the layer to `film-graphics` section 10. For a character cameo, try a rig from an approved front view
on one piece first and record the result (untested idea from How I AI, 30 Nov 2026).

## Dependencies

`scripts/frame_hashes.py` needs only `python3`. The renders need Node.js with `three` and `playwright-core`
(or `puppeteer-core`) and a working Chromium, ffmpeg with libx264 and AAC, and `flock` (util-linux);
Blender work needs Blender and `rsync` on the second machine.
