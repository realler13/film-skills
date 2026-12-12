# The build brief: how Claude briefs Codex to build a coded film

In films 5 and 6 Codex built and rendered the code; Claude wrote the paper side (shot list, character bible,
measured data, the build brief) and reviewed every cut by frame. The brief is what made that split work: film 5's
brief (under 200 lines) asked Codex for a first pass of the whole film in one night. This is its shape, with the content taken
out. The fillable version is [../templates/codex-build-brief.md](../templates/codex-build-brief.md); the filled
brief is `06-production/tasks/CODEX-BUILD-BRIEF.md` (a later pass beside it as `CODEX-BUILD-BRIEF-passNN.md`).

## Principles

- **Self-contained.** The brief names the plan files to read and says everything else itself. Codex should not
  need the conversation.
- **Fixed facts first**, as numbers: size, fps, frame count, the frame-to-time rule, the audio file and how it is
  muxed (never written to), the clock rules (in inclusive, out exclusive, how frames are rounded), what is code and
  what is not, the fonts, the look in one paragraph, the machine (architecture, browser path, ffmpeg, node) and its
  limits (software GL, at most N pages).
- **Do not touch.** The approved storyboard, the audio, the artwork, the plan files: read-only. All new work goes in
  one exclusive folder, `src/pieces/<piece>/` (the layout of film-project), and renders go only to
  `10-code/out/<piece>-vNN/`. Codex never creates a top-level folder. Never commit frames, MP4s or
  `node_modules`.
- **The layout to create**, as a tree with one comment per file: package file with exact versions, the live
  preview page, the headless render page exposing `window.renderFrame(n)`, the clock and timeline modules, one
  module per set, rig, prop and screen, the placeholder, the data folder, the tools (beats, timeline, render,
  stills, check).
- **The determinism rule in one sentence**, word for word: nothing reads wall-clock time or `Math.random()` without
  a seed; every animation, pose, screen painter and post effect is a pure function of master time and the beat
  grid; live preview and render share the same film code.
- **Build order with a check after each step**:
  1. Data first (beats, timeline), with the expected counts (film 5: 66 shots, about 454 beats, contiguous frames
     0 to 4,941) and the expected table pasted in, so the parse can be checked line by line.
  2. A renderer skeleton in which every unbuilt shot is a placeholder card (setting colour, shot id, title, time),
     so the whole film renders from step 2; check frame count, rate, duration, audio from 0, and a still at five
     named frames showing the right ids.
  3. **The hardest slice end to end** (film 5: one chorus, which used one set, every lead, the band, the hero prop
     and the reverse angle), with acceptance stills at named frames, each with what must be visible, a determinism
     re-render of the slice, then a whole-film render with the slice built.
  4. The rest, one set at a time, in a stated order; after each set: stills at each built shot's in and middle
     frame, the timeline check, a whole-film render.
- **Acceptance checks as a script** (`check`): data contiguity and counts; media (frames, rate, size, durations,
  start 0); sync (the frame at each beat's in point shows that shot); determinism (re-render a range, identical PNG
  hashes); content rules (no runtime assets other than the fonts; the WAV only at the mux).
- **Versions and handoff.** Every review encode gets a new version number and is never overwritten. Codex keeps a
  short handoff file in its build folder (`src/pieces/<piece>/HANDOFF.md`: what is built, the last render, the
  next step) and, from the second pass on, adds a section
  per pass to its own notes file.
- **Money.** Codex runs on the director's subscription: the brief carries no dollar estimate, cap or stop line.

## Later passes

A pass brief (film 6's 3D pass v5: 18 new clips) adds rules that protect what exists:

- **New ids only**; never edit or reuse an existing entry, file name or version.
- **Never overwrite** a render, poster, still, track or proof; the render tool keeps refusing to replace.
- **Existing ids must render the same pixels**: render proof frames of a named list of existing clips before and
  after the change and compare their hashes (`scripts/frame_hashes.py compare`). Route new ids through a `base`
  field rather than adding them to tables that existing ids read.
- **Handles and cues**: each clip has a head and a tail handle (film 6: 30 frames each, action from local frame
  30) and a cue, the song time of its first action frame, so beat pulses land on measured beats. Key actions are
  given as local frames computed from the beat grid; Codex keeps them or reports the frame it used and why.
- **Physical constraints** stated as numbers (contact, gaps in millimetres, nothing floats unless the shot is about
  it) and added to the per-frame geometry audit for every new object.
- **The look** names the established files and clips to match; no new logos or brand names.
- **Judge at full size**: anything that "must read" is checked on a full-size frame, not the reduced proof.
- **Proof first, then encode**, each clip in the gallery with its poster and its start, middle and end stills.
- **Priority**: the clips the cut is waiting for go first, delivered as a batch before the rest.
- **Git**: commit code and data by name; never media; never `git add -A` (Codex and Claude share the working tree).

## What Claude does after the build

Review by frame, by measurement and by cause (`SKILL.md` section 6): decode every frame, run automated passes,
read contact sheets, then single frames; write each note with its frames, a measured cause in scene units and a
proposed number; keep the notes as data in `10-code/<piece>/review-items.json`
([../templates/review-items.json.tmpl](../templates/review-items.json.tmpl));
verify the fixes on the next version by frame. Claude reads the build folder and does not edit it.
