# Build brief for {{film or piece}}, pass {{N}}

<!-- Save in 06-production/tasks/CODEX-BUILD-BRIEF.md or CODEX-BUILD-BRIEF-passNN.md.
     Fill every placeholder and delete unused examples. Paths are relative to the film root.
     Include the lead's render handoff so a builder without browser access can finish the code. -->

**Builder** {{role and source folder}}. **Reviewer** {{role}}. **Lead** {{role responsible for browser
commands, screenshots and proofs outside the Codex sandbox}}. Give the lead the commands below.
The builder runs only checks that do not start a browser. Every render, still and determinism re-render below
is a lead step: the builder writes the command and hands it over. Record any unrun check in the handoff.

Build {{what}} as a deterministic {{Three.js | Remotion | Blender Python}} picture rendered to a {{fps}} fps review
MP4. The plan is `06-production/SHOT-LIST.md` ({{shotCount}} shots, look spec at its top). Read this brief, then the look
spec and the shots you are building.

## Fixed facts

- **Picture:** {{1280x720 | 1920x1080}} for review, {{fps}} fps, **{{N}} frames** ({{0}}-{{N-1}}). Frame *n* shows
  master time *t = n / {{fps}}*. The master render is native 3840x2160 (pixel scale {{2 | 3}}); every effect sized
  in pixels is multiplied by the scale.
- **Sound:** `01-song/media/{{master}}.wav` ({{rate}} Hz, {{channels}}, {{seconds}} s). Pad or trim at mux time only;
  never write to the WAV.
- **Clock:** master seconds in the shot list are authoritative; frame numbers are {{round(t x fps)}}; IN
  inclusive, OUT exclusive.
- **What is code:** {{everything | these shots}}. {{No image or video generation, no live action, no external
  textures}}. Footage plays only through
  `src/pieces/{{piece}}/data/footage-slots.json`.
- **Fonts:** `public/fonts/{{font files}}` (read-only).
- **Look:** {{one paragraph: shading, palette, light, post pass, what is forbidden}}.
- **Machine:** {{OS, architecture}}, working Chromium {{version}}, ffmpeg {{version}}, node {{version}}. Render headless on
  SwiftShader (`--use-angle=swiftshader --enable-unsafe-swiftshader`), one page, under the shared
  render lock.

## Do not touch

{{List: storyboard, plan files, audio, artwork, other folders}}. You may read them. All new work goes in
`src/pieces/{{piece}}/`; frames and review MP4s go only to `10-code/out/{{piece}}-vNN/`. Never create a top-level
folder or write in another stage folder. Never commit rendered frames, MP4s or `node_modules`; if a commit is authorised, stage only the named files. Other writers share this tree.

## Layout to create for a browser piece

```text
src/pieces/{{piece}}/
  package.json        # exact versions, pinned
  .gitignore          # node_modules/ (renders never land here: they go to 10-code/out/)
  index.html          # live preview: scrub bar, play with the WAV, shot id overlay
  render.html         # headless page: window.renderFrame(n) -> Promise; window.frameInfo = {frame, id}
  src/clock.js        # frameToTime, timeToFrame, beatAt(t), barPhase(t) from data/beats.json
  src/timeline.js     # shotAt(n); shot-local progress p = (t - in) / (out - in)
  src/film.js         # createFilm(canvas, {timeline, beats, pixelScale}) -> {renderAt(n)}
  src/...             # one module per set, rig, prop, screen painter; shots/placeholder.js
  data/beats.json     # generated from 03-review/analysis/beats.json (never hand-edited)
  data/timeline.json  # generated from 06-production/SHOT-LIST.md (never hand-edited)
  tools/              # beats, timeline, render, stills, check
  HANDOFF.md          # what is built, the last render, the next step
```

**Determinism rule:** nothing reads wall-clock time or `Math.random()`. Every animation, pose,
screen painter and post effect is a pure function of master time *t* (and the beat grid). Live preview and render
share the same film code; live mode takes *t* from the audio clock. Fonts and assets are loaded before frame 0.
Draw-order ties are broken by an authored rule.

## Step 1: data first

{{Commands for beats and timeline.}} **Check:** {{shotCount}} shots; first IN 0, last OUT {{seconds}}; each OUT equals the
next IN; frames [0, {{N}}) contiguous, no empty shot; {{settings}} present. Expected table at the end of this brief.

## Step 2: renderer skeleton

Every shot renders as a placeholder card (setting colour, shot id, title, *t*), so the whole film renders now.
**Check:** {{N}} frames at {{fps}}/1, duration {{s}}, audio from 0 (exact: decode a PCM mux and compare its hash
with the WAV's); stills at frames {{list}} show ids {{list}}.

## Step 3: the hardest slice end to end, {{shots}} (frames {{in}}-{{out}})

Why this slice: {{it proves the look and every rig at once}}. Build order inside it: {{palette and materials, set,
rigs, props, shots with camera presets exactly as written}}.

**Acceptance stills** (the build's own `src/pieces/{{piece}}/tools/stills {{frames}}`): {{frame: what must be visible}}. Every still: {{look checks}}.
Render the slice twice: PNG hashes identical. Then render the whole film with the slice built.

## Step 4 onward

{{Sets in order}}. After each set: stills at each built shot's IN and middle frame, the timeline check, a
whole-film render.

## Lead render commands for a review MP4

```bash
{{install}}
{{data commands}}
{{check}}
{{stills}}
{{render --from 0 --to N --workers 1 --out 10-code/out/{{piece}}-v01/{{piece}}-review-v01.mp4}}
```

Name each review MP4 with a new version number; never overwrite one that has been watched. The renderer refuses an
existing name, writes every frame to a temporary name and renames it, keeps a per-frame SHA-256 ledger beside the
MP4, and resumes from validated frames. Keep `src/pieces/{{piece}}/HANDOFF.md`: what is built, the last render,
the next step.

## Checks to implement in `src/pieces/{{piece}}/tools/check`

1. Timeline: {{shotCount}} shots, contiguous in seconds and frames, no empty shot.
2. Render: {{N}} frames at {{fps}}/1, {{size}}, audio {{s}}, both streams start at 0.
3. Sync: the frame at each story beat's IN shows that shot.
4. Determinism (lead, `--browser`): a re-render of a range, in reverse order in a fresh browser, gives identical PNG
   hashes. `tools/check` without `--browser` runs only the checks that start no browser.
5. Content: only bundled, listed assets; the WAV only at the mux.
6. Lost context: the render registers a capture-phase `webglcontextlost` listener on `window` as an init script and
   fails the frame it happened on (`film-code/references/rendering.md`, “Lost WebGL contexts”).
7. {{Film rules: all-set collisions, sightlines, frozen poses, prop transfers, slot accounting}}.

## For a later pass (delete for a first build)

- New ids only; never edit, reuse or overwrite an existing entry, file or render.
- Existing ids must render the same pixels: proof frames of {{list}} before and after, hashes compared.
- Handles: {{30}} frames head and tail; action from local frame {{30}}; each clip's cue is the song time of that
  frame. Key actions at the local frames given; report any change and why.
- Physical constraints: {{numbers}}; add every new object to the geometry audit.
- Proof first at reduced size, judge "must read" items at full size, then encode.
- Priority: {{clips the cut waits for}} first, as a batch.

## Expected timeline

| ID | IN s | OUT s | IN f | OUT f | Setting | Beat |
|---|---|---|---|---|---|---|
| {{01.1}} | {{0.000}} | {{...}} | {{0}} | {{...}} | {{...}} | {{...}} |
