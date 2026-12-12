---
name: film-conform
description: "Turns kept takes, code pieces and archive into a cut and keeps every version honest: 720p first until the final, the rough cut as an edit-decisions file (take, freeze, archive, slate, black, code; reframes, credits) rendered frame-exact against the untouched master with cuts on beats or cues, a labelled cut for notes, version names, the notes loop as data (verbatim notes, a routed response file, iterations), plates of exact length, retiming, frozen revisions, export checks. Use for 'make the rough cut', 'cut the film together', 'labelled cut', 'answer the notes', 'replace shot 12 with the new take', 'retime this shot', 'render the cut', 'freeze this version', 'export the film', 'why did my old export change'."
---

# film-conform: from kept takes to a cut the director can answer

A take is whatever a video model, a camera or an archive gave you: any length, any frame rate, its own colour
tags. A **plate** is that take cut to the shot: exactly the shot's length, the film's size and frame rate, silent.
A **cut** is the sources end to end with the approved sound. This skill covers the data that says which frames of
which source fill which moment, the ffmpeg chain that makes plates and cuts, the rough cut and its labelled copy,
the notes loop as data, and the rules that keep an approved film from being changed by accident.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `11-cut/`
(`edit-decisions.json`, `selects.json`, `cut-vNN.json`, plates in `11-cut/out/plates/`, cuts and labelled cuts in
`11-cut/out/`), `12-notes/` (`response-vNN.json`, `iterations.json`, note screenshots in `12-notes/out/`; the
director's `NOTES-vNN.md` is his file, read and never edited), the `startFrame` column of `06-production/shots.json` and frozen-media manifests in
`checkpoints/`; it reads `09-takes/`, `10-code/out/`, `04-archive/` and the master in `01-song/media/`; never
create new top-level folders; run check_layout.py before reporting done.

In the director's process this is step 9's first half (everything at 720p, the rough cut, accepted at C8 before
the motion pass) and the data side of step 10 (each round of notes answered in a file the review page reads).

Where the lessons come from: **film 1** "Arch, by the Way" (53 shots, 30 fps, 5,847 frames, a Python and ffmpeg
pipeline, frozen as "R4"), **film 2** "Please Approve" (71 shots, 24 fps, five rounds of new takes in a day and a
half), **film 3** "Five Percent" (4,599 frames at 24 fps, its edit one data file rendered in code, eight rounds of
notes fixed mostly in the edit), **film 4** (a 102-segment edit-decisions file, clean and labelled
exports) and **film 6** (mixed media, cuts snapped to the beat grid, a response file for each of its v3f to v3k rounds). All
are examples, never assumptions: every rule here is written for any film or documentary.

Not here: choosing a take, clean windows and lip sync are **film-takes**; a move drawn in code on a still and
joining two takes with a dissolve are **film-motion**; code-made pieces are **film-code**; the motion pass (overlay,
screens, effects) is **film-graphics**; the upscale, the 4K conform, recipe and journal are **film-finish**; caption
files and words on screen are **film-text**; the cut review page is **film-books**; checkpoints C8 and C9, the notes
parse and the handoff file are **film-director**; the project layout and gates are **film-project**.

Paths such as `scripts/conform_take.py` and `references/clocks.md` are inside this skill's folder
(`~/.claude/skills/film-conform/` when installed for every session). Run a script as
`python3 <skill>/scripts/NAME.py` or `bash <skill>/scripts/NAME.sh` from the project folder; data and media
paths are the project's, in the standard layout (film-project `templates/layout.json`, `paths`). In a chat without a shell (claude.ai), use the templates and rules and hand the
commands to whoever runs them.

## The five things that go wrong

1. Two files disagree about where a shot starts. One table owns the start frames (section 2).
2. A plate is a frame short, and the whole film after it slides. A conform that cannot make the exact length
   publishes nothing (section 3).
3. A shot is slowed to fill its slot and nobody says so. Slow motion from a 24 fps take is repeated or invented
   frames; the conform prints which (section 3).
4. An "approved" film changes because a script wrote into a hard-linked file or a fixed output name
   (section 6).
5. A generated shot loses its label on the way through the edit (section 9).

## 0. The rough cut and the notes loop (steps 9 and 10)

Depth, sources and the renderer's steps: `references/rough-cut.md`.

**720p first.** Every take, plate, code piece and cut is made at 1280x720 until the director approves the final cut
(films 1 to 4). Exceptions are recorded in the project's `CLAUDE.md` with the reason: film 6 cut at 1920x1080
with 1280x720 band takes scaled up in the cut; film 5 (code only) reviewed at 1920x1080 and rendered natively at
3840x2160 for the master only. Nothing is upscaled before C10 (**film-finish**).

**The rough cut is data** (`templates/edit-decisions.json.tmpl`): segments that tile the master in master seconds,
each with a section, the lyric under way, a reason, and one source of kind `take`, `freeze`, `archive`, `slate`
(a dark card for an open gap), `black` (a beat the motion pass fills) or `code` (a **film-code** piece with its
version and a fallback). A source may carry `rect` (a reframe: a window of its own pixels in the frame's shape)
and a `credit`.

```
scripts/check_edit.py 11-cut/edit-decisions.json --root . --grid 03-review/analysis/beats.json --picks 09-takes/PICKS.csv
python3 <film-takes>/scripts/check_windows.py 09-takes/verdicts.json 11-cut/edit-decisions.json --take-fps 24
scripts/label_cut.py 11-cut/out/<slug>-rough-v04.mp4 11-cut/edit-decisions.json 11-cut/out/<slug>-rough-v04-labelled.mp4
```

- `check_edit.py` refuses gaps and overlaps, a missing reason, a speed outside 0.8 to 1.25 or not mentioned, a
  source out point that does not match, a `rect` of the wrong shape, a missing file, a cut off the grid, and a take
  used outside its clean window from **film-takes**' `PICKS.csv`. It warns on reuse (a file more than 3 times, a
  moment more than twice: film 6's rule).
- **film-takes**' `check_windows.py` stops the build (exit 1) when a segment reaches outside its take's clean
  seconds in `verdicts.json`, uses a FAIL take or uses a take with no verdict. Run it before every render.
- **Cuts land on measured beats, half-beats or cues** (film 6 snapped within 0.021 s and stopped otherwise).
- **Rendered with ffmpeg, frame-exact, against the untouched master WAV**: each segment to its exact frame count,
  joined without re-encoding, the master muxed in a second pass, then frame count, packet clock and audio length
  verified. The master file is never edited. Films 3, 4 and 6 each wrote this renderer for their project;
  `scripts/render_cut.py` here renders the shots-and-plates form (section 4).
- **Never replaces an export**, and every version is delivered twice: clean and labelled.
- **C8 in two steps**: a 20 to 40 s excerpt first (labelled, from the same edit), then the whole cut. "Accept"
  opens the motion pass; until then only rough stand-ins named as such.

**The labelled cut.** Every frame burns the segment number, the source (take or clip id, archive id, code piece and
version), the source in and out seconds and speed, the lyric, and the master time and frame number. The director's
notes then cite labels ("#44 BP-07-take1 at 1:05.03", film 6; "K032 (img101)", film 4), and each note maps to
one row of the edit. The labelled copy is for notes only: never a base film, never uploaded.

**Version names.** A version name is spent on its first write, because exports are never replaced. Build to a
scratch name in a work folder outside the project first, look at the sheets, then build under the version name (film 6: a first build
with a mistake "burns the version name"). Names follow the folder standard: `<slug>-rough-vNN.mp4`, then
`<slug>-cut-vNN.mp4`, two-digit counters that only go up; a variant (another ending) takes the next number and
its `note` says what it varies (film 6 used letter suffixes, `v4c` and `v4cB`).

**The notes loop as data.**

1. `12-notes/NOTES-vNN.md` (vNN: the version he watched): his words as given, numbered, each with its
   screenshot in `12-notes/out/vNN-imgNN.png` and the label it shows. It is the director's file: if his notes
   arrive in a message, ask before saving them there verbatim; never edit it; a later message is a new dated
   section. A note made by clicking on the frame of the cut review page (**film-books**, to build) arrives with
   its time code, film frame, segment and the point as x,y (`12-notes/clicks-vNN.json` beside the notes). Before
   changing anything for such a note, look at that frame at full size and at a crop around the point at 2 to 3x,
   and say what is there; the point is where he looked, not always the cause. Carry the point into the
   response's `at`.
2. The diagnosis where needed (`references/notes-round.md`), then the fix, as data where possible.
3. `12-notes/response-vNN.json` (`templates/response.json.tmpl`) with the next version: per note line `note`,
   `said`, `at`, `kind` (edit, still, take, code, graphics, text), `status` (FIXED, PARTLY FIXED, SEEN, OPEN),
   `routedTo` (the regen list, task or piece that carries it), `changed`, `checked`; then `notClean` and
   `notChecked`. A take note goes on **film-takes**' regeneration list citing the note id; a still note to
   **film-stills**; a code note to **film-code**; a graphics note to **film-graphics**; words to **film-text**.
4. Corrections are appended as new rows with `corrects`, never edited into a row already shown.
5. `check_edit.py ... --iterations 12-notes/iterations.json` at every version build appends what each segment showed (file
   and its SHA-256, still SHA-256 and code version when recorded). This skill is the only writer of
   `iterations.json`, the edit, the cut records and the response files; **film-books**' cut review page reads them
   and computes nothing.

**The lip-sync checkpoint** (`references/lipsync-timeline.md`). Right after the sung takes land, and before any cut
is built around the singing, the director places them in a Kdenlive lip-sync timeline: the master, the dry vocal
waveform, and every take full length on its own track at its measured lag (`scripts/lipsync_timeline.py`, opened
with `scripts/open_lipsync_editor.sh`, read back with `scripts/lipsync_readback.py`). Placed takes are **locked**:
the cut builder never removes, trims or replaces them, and a review row on a placed take becomes a note for him.
The measured lag and the sync scores are **hints, never gates**. Any tool that drops material lists what it
dropped, with seconds, on the review page. Film 8: 24 takes, 107 s of singing; the automatic sync filter left
3.4 s in the cut; in Kdenlive the director kept 19 takes, 60.9 s, sliding most a median of +17 frames later than
the measured lag. Whether the lag correction has the wrong sign or is only too small is unresolved. To drag and
trim a whole cut, the frame-EDL round trips through Kdenlive or Remotion Studio are in `references/cut-editors.md`;
Remotion Studio cannot drag prop-timed clips and a double-click opens the code, so takes are placed in Kdenlive.

**Hand-offs.** To an outside editor (Premiere, DaVinci Resolve, Kdenlive): a **working edit** on the real source
files with handles and source links, never a sliced render; our renders go to them only as review copies
(director, 8 Dec 2026; `references/cut-editors.md`, last two sections). To **film-code**: a slot's seconds, size
and frame rate; the piece returns as a `code` source only after its determinism and frame-hash check passes (a condition of G8). To **film-graphics**: the accepted clean cut
as base film, the edit, base frames. To **film-finish**: the same edit-decisions file, which the 4K conform reads;
its frame count must equal the approved cut's.

## 1. One clock, written into every data file

State the convention once and repeat it in the `_about` or `note` of every data file:

> Frames are zero-based at N fps. Out points are exclusive. Seconds become frames with `ceil`.

| Clock | What it counts | Who uses it |
|---|---|---|
| Film frame | frame 0 is the first frame of the delivered film | cuts, captions, graphics data, base frames |
| Sound frame | film frame minus the frame the song or programme sound starts at | shot starts, lyric and word times |
| Shot-local frame | film frame minus the shot's start | plates, tracks measured on a plate |
| Source frame | frame number inside one take, at the take's own frame rate | in and out points in the selects file |

- If the picture starts with the sound, film and sound clocks are the same clock: say so. Film 1 had an opener
  before the song, so its song frame was film frame minus 57; that one number lived in one data file.
- `ceil`, not `round`: a caption that starts at `s` seconds first shows on film frame `ceil(fps * s) + offset`,
  so nothing appears before its sound (film 1's rule). Film 2's cut script rounded to the nearest frame instead.
  Either works; mixing them puts a word a frame early in one tool and a frame late in another.
- Detail, worked numbers and the traps: `references/clocks.md`.

## 2. The data: two hand-edited files, everything else generated

| File | Holds | Rule |
|---|---|---|
| **shots file** (`06-production/shots.json`, `templates/shots.json.tmpl`) | one row per shot in film order: `id`, `startFrame`, what it is, `provenance` | Only `startFrame` is authoritative. A shot's length is the next start minus its own; the last shot ends at `totalFrames`. |
| **selects file** (`11-cut/selects.json`, `templates/selects.json.tmpl`) | per shot: `onScreen`, `note`, and `segments` (take file, `inFrame`, `outFrame`, `frames`, optional `crop`) | Speed is derived, never typed: source seconds used over film seconds filled. Segments add up to the shot's length or the conform refuses. |

- Titles and prompts in the shots file are the plan. What is really on screen goes in the selects file's
  `onScreen` and `note` (film 1 retitled 21 of 53 shots this way; a reader of the plan alone was misled).
- The `note` records why (the cue the cut lands on, what the in-point avoids) and, for a derived source such as
  a joined take, the exact command that rebuilds it.
- Everything a script writes (plates, cuts, shot maps, review pages, check reports) is **generated**: list it
  as generated in the project's `CLAUDE.md`, and never edit it by hand. Change the input and run the writer.
- A shot map for the graphics (`{id, filmIn, filmOut, plate}`) must be generated from the shots file or checked
  against it. Film 1's was a hand-made snapshot: moving a start moved the plates and not the graphics.
- **Repair keys make a fix cheap.** Film 3's edit data gave each segment, besides the take and `in`: `speed`;
  `zoom` and `zoomCentre` (a punch-in); `plate` on a freeze (a repaired still shown in place of the take's frame,
  saved as a new file, never over the take; the check fails if the file is missing); `delogo` `[x, y, w, h]` (a
  small stray object painted out). A director's note then becomes a changed number and a rebuild, not a new take
  (**film-motion**, the edit ladder; **film-director**, `references/fix-in-the-edit.md`).
- Shapes, both films' variants, the repair keys and the checks: `references/data-files.md`.

## 3. The conform: take to plate

```
scripts/conform_take.py TAKE OUT.mp4 --in 25 --out 64 --frames 37 --size 1280x720 --fps 24 [--crop X,Y,W,H]
scripts/conform_take.py --selects 11-cut/selects.json --takes 09-takes/flow/out --plates 11-cut/out/plates \
    --shots 06-production/shots.json [--shot 12]
scripts/check_plate.py --shots 06-production/shots.json --plates 11-cut/out/plates
```

The chain, per segment (film 2's, generalised; the exact filters are in `references/conform-chain.md`):

1. **Trim** by source frame numbers, out exclusive.
2. **Crop**, only to a box of the plate's shape. A take is cropped, never stretched.
3. **Scale with a colour conversion** to BT.709 limited range, and tag the plate BT.709. Model downloads are
   often tagged SMPTE 170M; an untagged or mis-tagged plate looks washed out in some players.
4. **Retime** only if the lengths differ (table below).
5. **Cut to exactly `frames`**, concatenate the shot's segments, encode silent at high quality (x264 CRF 13).
6. **Count the decoded frames.** Wrong length: refuse, publish nothing.
7. **Write beside the final name, then rename** (section 6).

What retiming does to the picture. `conform_take.py` prints the row that applied, and `--dry-run` prints it
without writing:

| Speed (source seconds / film seconds) | What the conform does | What the viewer sees |
|---|---|---|
| 1.0, same frame rate | nothing: frame for frame | the take |
| 1.0, 24 fps take in a 30 fps film | resamples | every fifth frame repeats the one before (48 source frames become 60, 12 of them repeats) |
| 0.84 to 1.0 | repeats frames | small stutters: 57 frames stretched to 61 is 4 repeats |
| below 0.84 (and at least 4 source frames) | motion-interpolates at twice the frame rate, then resamples | invented in-between frames; may smear on hands, hair and mouths |
| 1.0 to about 1.25 | drops frames | usually invisible |
| above 1.25, above 1.5 | drops frames | fast-forward starts to show; obvious on a singing or speaking face |

Rules that came out of film 2's rounds:

- **Never slow below 1x without saying what it costs.** Write the speed and the repeat count or "interpolated"
  in the selects note and tell the director. The 0.84 threshold is that film's house rule, not a law.
- By its third round the house rule was: gesture shots at 1.0x; sung shots between 0.9x and 1.15x; one 0.505x
  shot stayed in, labelled "a stop-gap outside the rule". Lip-synced takes are placed by measurement
  (**film-takes**), not stretched to fit.
- **Skip the first two frames of an image-to-video take** (`inFrame` 2 or later) unless the pop is wanted:
  frame 0 is the input still, sharper than what follows. The claudia.gallery method never shows them, and
  film 2's reviews took the same default.
- A crop hides a fault at the price of softness (one crop scaled 1072x603 back up to 1280x720).
- Repeated frames matter downstream: a track measured on a plate must hold still on a repeated frame
  (**film-graphics**), and a motion scan reports them as stops (**film-motion**).
- Re-conforming a shot invalidates everything measured on its plate (tracks, mattes, picks). Say which shots
  changed in the handoff file.
- Never interpolate, retime or re-frame a real archive clip shown as record without saying so in the note:
  interpolation invents pixels (**film-motion** has the list of methods that do).

## 4. The cut: plates plus sound

```
scripts/render_cut.py --shots 06-production/shots.json --plates 11-cut/out/plates --sound 01-song/media/MASTER.wav --check
scripts/render_cut.py --shots 06-production/shots.json --plates 11-cut/out/plates --sound 01-song/media/MASTER.wav \
    --out 11-cut/out/<slug>-rough-vNN.mp4 --record 11-cut/cut-vNN.json \
    [--fade-out A:B] [--fade-color '#090a10'] [--captions FILE.vtt] [--stills STILLS]
```

- `--check` validates the timeline, every plate (length, size, rate) and the sound's length, and writes nothing.
  Run it after every edit to the data.
- The full run encodes each shot on its own, joins them without re-encoding, stamps frame N at exactly N/fps,
  adds the sound in a second pass, checks the result, and writes the film plus its cut record (`--record`,
  `11-cut/cut-vNN.json` in the standard so git tracks it; without it, `<name>-cut.json` beside the film).
- **Fades** are applied on the film's clock, so a fade that spans a cut stays continuous. A fade made here
  covers only the plates: a graphics layer added later sits outside it and does not fade (a film 1 trap).
- **A still fallback is explicit.** With `--stills`, a shot with no plate plays its still with a slow push drawn
  in code, and the run lists those shots; the cut record marks them `still-move`. Without `--stills`, a missing
  plate stops the run. A push on a real photograph is honest (every pixel is the photograph); a push on a
  generated still is still generated. See **film-motion** for moves.
- **Changing a few shots of a long, approved film** without re-encoding the rest is a packet-copy pickup:
  copy the untouched packets, re-encode only the listed frame ranges out to the next keyframe, keep the sound
  packets. Film 1 made its R4 that way. It needs a master built for it (no B-frames, a keyframe at every shot):
  `references/cut-and-pickups.md`.
- A cut placed by a sync map rather than by plates (every film frame is the take's frame at the mapped time) is
  the adapted kit's `cut` stage: `references/kit-cut.md`.

## 5. Verify, and know what the check cannot see

Checks that are cheap and worth running every time:

- `check_plate.py` before the cut; `render_cut.py --check`; after a render, the frame count and every packet
  timestamp (the cut script does both).
- **Unchanged shots are identical.** After cutting new takes in, compare the new cut with the previous one over
  the shots that did not change; the difference must be 0. Film 2's review confirmed this each round.
- **Every frame against a model rebuilt from the same inputs.** Film 1's verifier decoded the film and the
  plates at 192x108, rebuilt each frame (plate, fade, caption state) and allowed a mean RGB error of 8.0 per
  frame; the approved film peaked at 1.714. It also checked the packet clock and the sound.

- **Verify an export by what changed.** After a fix, state and prove the difference from the last export: which
  film frames differ ("only film 4530 to 4598 differ"), by a per-frame comparison (PSNR or frame hashes) over the
  whole film; and that the sound decodes to the same samples (the same SHA-256 of the decoded audio). A fix that
  moved frames it did not mean to is caught here.
- **A black-region scan on every deliverable**, promos and vertical cuts included:

  ```
  scripts/black_region_scan.py 11-cut/out/<slug>-cut-vNN.mp4 [--allow 4239:4599] [--every 1]
  ```

  It reads every frame small and reports runs where the whole frame, a half or a quadrant is near black. A set of
  vertical promos was once delivered with the picture in the top half and black below, and a QC agent had passed
  them. A deliberate dark span (a fade, an end screen) is allowed by naming its frame range.

**Review in motion.** Any review of tracked, keyed or composited material watches motion: short clips at speed,
frame-difference strips or a stabilised overlay, never single frames. Film 8's still-frame review passed a porthole
sky that jittered, a dialog that swam inside its screen and a window "ball" that bounced; the director saw all
three in one playback. A defect count is never the headline (film 8's fell from 348 to 17 high rows while the cut
was still not shareable): the headline is whether the cut plays clean at speed, watched before it goes to him.

What such a check cannot see: anything the model does not contain. Film 1's verifier rebuilt its reference from
the same plates and caption images the film was made from, so a layer drawn elsewhere (in React) was missing
from both and the check passed. A wrong plate that is the right length also passes. Checks prove the assembly;
people looking at sheets prove the picture (**film-takes**, **film-books**). Delivery checks (flashes, seams,
faces at 100%) are in `references/export.md`.

## 6. Safety: an approved film must stay the film that was approved

- **Hard links.** Media often has several names (plates shared with a renderer's folder, exports, checkpoints).
  Writing *into* an existing path (`cp new old`, `ffmpeg -y old`, opening it for writing) changes every name at
  once, frozen copies included. `scripts/names_of.sh FILE ROOT` lists the names; it exits 3 when there are
  several.
- **Write beside, then rename.** A rename changes one name only. Every script here does it. The reverse trap:
  after a rename the other names still hold the old bytes until whoever owns them links them again.
- **Fixed output names.** A script or `npm` target that always writes `11-cut/out/film.mp4` silently replaces a
  film someone approved. Pass an explicit new name every time; `render_cut.py` refuses an existing one.
- **A new name per export.** Never export over a name someone has watched: the earlier cut is the only way back.
- **A checkpoint before every change to the edit** (**film-director**: `checkpoint.sh`), named for what is
  about to happen.
- **Freeze what is approved** with a hash manifest: `scripts/freeze.sh make checkpoints/before-graphics-YYYYMMDD/SHA256SUMS-media 11-cut/out/plates 01-song/media 11-cut/out/<slug>-cut-v04.mp4`,
  and `scripts/freeze.sh verify MANIFEST` before and after later passes.
- **Scratch on disk.** Work folders go on a real disk, not a RAM-backed temp folder; nothing a cut depends on
  may live only in scratch.

- **Name per export, tag per approval.** With git, tag the commit of each approved preview. The final is the same
  edit under its final name: compare the two cut records key by key and list every difference (there should be
  none but the name, or exactly the change the director asked for). Export scripts refuse an existing name.
- **After any change to the edit, rebuild in a fixed order**: the shot map, the base film, the base frames, the
  tracks measured on them, then the checks. A renamed edit has a new hash and needs the same. Skipping a step leaves
  graphics measured on a picture that no longer exists.

All of it, with the incidents: `references/safe-writes.md`. Revisions and aliases: `references/revisions.md`.

## 7. Base frames

```
scripts/base_frames.sh 11-cut/out/<slug>-cut-v05.mp4 ~/.cache/<slug>-scratch/base-frames-v05
```

One JPEG per film frame, `f00000.jpg` upward, written with `-fps_mode passthrough` so no frame is dropped or
repeated. Sheets, trackers, graphics previews, motion scans and lyric placement all read this folder
(**film-books**, **film-graphics**, **film-motion**, **film-text**), so they agree with each other about what
frame 660 is.

- Make it again whenever the cut changes, one folder per revision. The script refuses a non-empty folder and
  writes `base-frames.json` (film name, SHA-256, frame count) so a stale folder can be told from a current one.
- Film 1's folder was about 500 MB for 5,847 frames at 1280x720. Keep it on disk, outside the project.
- Tools read frames one at a time. A job that loads a whole film of frames into memory ended a film 2 session
  (**film-workflows**).

## 8. Final export

The picture with sound leaves this skill as `11-cut/out/<slug>-cut-vNN.mp4` plus its record `11-cut/cut-vNN.json`. If a graphics pass
follows, that film is its **base**, and the delivered film is exported by **film-graphics**; the upscale and the
4K master are **film-finish**.

- **Encode.** H.264, yuv420p, tagged BT.709 limited range, `+faststart`. Film 2's cut: x264 preset fast,
  CRF 15, AAC 320k. Plates one step better (CRF 13) because they are encoded again.
- **Sound.** The approved sound goes on unchanged by default. If it must be levelled for a platform, use one
  plain gain toward -14 LUFS with the peak kept under -1 dBFS and no compressor or limiter
  (`--target-lufs -14`; the kit's rule). When the peak stops the gain short, the script says so; a louder
  master is the director's decision.
- **Captions.** A caption file is attached as a track that is off until the viewer selects it
  (`--captions`). ffmpeg's MP4 muxer marks the first subtitle track as shown by default whatever
  `-disposition` says; `render_cut.py` clears that bit itself. Building and validating the file is **film-text**.
- **The cut record** (`templates/cut.json.tmpl`): the cut's name, the shots file and sound with SHA-256, each
  shot's film range, source, hash and provenance, the encode, the ffmpeg version. Anyone can tell later what
  a file was made from.
- **A silent end screen for the platform**, if the director wants end-screen elements: after the sound ends the
  film holds about 15 s (a video platform's end screen took 5 to 20 s in November 2026; re-check). The last shot
  darkens over about a second to a near-black plate with a faint glow or grain, "so it doesn't read as a dropout"
  (film 3 raised the glow from 7% to 15% for that reason). No buttons or logos are drawn: the platform draws its
  own. Captions end with the sound; the black-region scan allows the span by name. Credits may crawl in the middle
  third, leaving the sides for the platform's elements (**film-text**). `references/export.md`.
- Loudness, the graphics export as film 2's tools README describes it (not run on that film when these skills
  were written), and delivery checks: `references/export.md`.

## 9. Provenance survives the conform

A documentary mixes archive, interview, photographs moved in code, generated b-roll and reconstruction. The
shots file carries a `provenance` value per shot (**film-director** defines the values and checks them). The
conform must not lose it:

- `render_cut.py` copies each shot's `provenance` and `label` into the cut record with its film range, and
  names the shots that have none. The label layer and the generated-material cue sheet read that record
  (**film-text**, **film-director**).
- A plate keeps what its take carried. Do not crop out or cover a visible watermark on generated material to
  pass it off as camera footage, and do not strip provenance metadata on purpose. Re-encoding does not
  preserve embedded credentials, which is one more reason the label lives in the film's own data.
- No likeness of a real person without their consent; generated or reconstructed material is labelled on
  screen or in credits; generated footage is never presented as archive; generated characters stay clearly
  fictional or consented. When an edit decision would blur any of these (a reconstruction cut between two
  archive clips with no label, a retimed archive clip), stop and ask the director.
- Archive clips enter the edit with their source id from the sources log (the installed **archive-footage**
  skill writes it; **shotfinder** and **transcript** find the moment inside a long clip).

## Worked example: replace shot 12 with a new take

1. Checkpoint the edit data (**film-director**): `checkpoint.sh before-cut-v03-s12 11-cut/edit-decisions.json 11-cut/selects.json 06-production/shots.json`
   (it adds the date: `checkpoints/before-cut-v03-s12-YYYYMMDD/`).
2. The new take arrives in `09-takes/<supplier>/out/raw/`; **film-takes**' ingest tool links it as
   `09-takes/<supplier>/out/<ID>-tNN.mp4` and records it in `09-takes/takes.json`.
3. Find the window and, for a sung take, the placement (**film-takes**). Edit shot 12's `segments` in the
   selects file; write the reason and the speed in `note`.
4. `conform_take.py --selects 11-cut/selects.json --takes 09-takes/flow/out --plates 11-cut/out/plates
   --shots 06-production/shots.json --shot 12 --dry-run`,
   read what it would do to motion, then run it with `--replace`.
5. `check_plate.py --shots 06-production/shots.json --plates 11-cut/out/plates`, then `render_cut.py ... --check`.
6. `render_cut.py ... --out 11-cut/out/<slug>-cut-v03.mp4 --record 11-cut/cut-v03.json` (a new name;
   `<slug>-cut-v02.mp4` stays).
7. Confirm the unchanged shots are identical between `<slug>-cut-v02.mp4` and `<slug>-cut-v03.mp4`
   (`scripts/diff_exports.py`); make a new base-frames
   folder; send the director a sheet of shot 12 as cut (**film-books**), not a description.
8. Note in the handoff file: shot 12 re-conformed, tracks on it are stale, which checkpoint came before.

## Files in this skill

| Path | Use |
|---|---|
| `scripts/conform_take.py` | One segment, or whole shots from a selects file, to plates of exact length. `--dry-run` prints what each segment does to motion. |
| `scripts/check_plate.py` | Every plate against the shots file: length, size, rate, format, silence; the timeline itself. |
| `scripts/render_cut.py` | Plates plus sound to a film and its cut record; `--check` validates only. |
| `scripts/base_frames.sh` | A film as `fNNNNN.jpg`, counted and recorded. |
| `scripts/names_of.sh` | Every hard-linked name of a file. |
| `scripts/freeze.sh` | `make`, `verify`, `list` for a SHA-256 manifest of frozen media. |
| `scripts/black_region_scan.py` | Runs of frames where the frame, a half or a quadrant is near black; exits 1 unless each run is allowed. |
| `scripts/diff_exports.py` | Which frames differ between two exports of one film, and whether the decoded sound is the same. |
| `scripts/check_edit.py` | An edit-decisions file: tiling, kinds, speeds, reframes, the beat grid, clean windows, reuse; `--iterations` appends the build. |
| `scripts/label_cut.py` | The labelled copy of a cut from its edit file (ffmpeg drawtext); `--lines` prints the labels. |
| `templates/edit-decisions.json.tmpl`, `response.json.tmpl`, `iterations.json.tmpl` | The rough cut, the answer to a round of notes, the per-version record the review page reads. |
| `references/rough-cut.md` | 720p first, the rough cut, the labelled cut, version names, reuse, iterations, the notes loop, hand-offs. |
| `templates/shots.json.tmpl`, `selects.json.tmpl`, `cut.json.tmpl`, `SHA256SUMS-note.md` | Data shapes and the note that goes beside a manifest. |
| `references/clocks.md`, `data-files.md`, `conform-chain.md`, `cut-and-pickups.md`, `revisions.md`, `safe-writes.md`, `export.md`, `kit-cut.md` | Detail, one topic each. |
| `scripts/lipsync_timeline.py`, `open_lipsync_editor.sh`, `lipsync_readback.py` | The lip-sync checkpoint: every sung take on its own Kdenlive track at its lag; the director's placement read back as locked data (`references/lipsync-timeline.md`). |
| `scripts/edl_to_kdenlive.py`, `kdenlive_to_edl.py`, `edl_to_remotion.py`, `remotion_to_edl.py`, `open_cut_editor.sh`, `edl_roundtrip.py`; `templates/cut-editor/` | A frame EDL out to Kdenlive or Remotion Studio and back, digit for digit; OpenTimelineIO to Resolve (untested) and the working-edit hand-over to an outside editor (`references/cut-editors.md`). |
| `references/notes-round.md` | The director has notes on a cut: the diagnosis file, the rebuild order, verifying by what changed. |

All scripts need only the standard library, `ffmpeg` and `ffprobe` (the shell ones also `find` and `sha256sum`); each has `--help`.
They were run with Python 3.14 and ffmpeg n9.1 (November 2026). `check_edit.py` and `label_cut.py` were tested on a
generated colour-bars clip with a five-segment edit (whole film and an excerpt with `--offset-frames`), not yet on a
project. `conform_take.py` was checked against one real plate of
film 2: the decoded frames were identical. The lip-sync and cut-editor scripts (standard library, ffprobe; `melt` for an optional load check) were
tested on film 8's data in Dec 2026: both round trips at 0 differences, and the read-back of the director's saved
lip-sync project gave 19 of 24 takes kept, 60.9 s, median slide +17 frames.

## Related skills

| Skill | Why |
|---|---|
| film-director | C8 (rough cut, excerpt first) and C9 (cut review rounds); the notes parse; the handoff file and checkpoints |
| film-project | the project layout, the gates (G8 needs the accepted rough cut and passed code pieces) |
| film-takes | kept takes, clean windows in `PICKS.csv`, the regeneration list that take notes go to |
| film-stills | still notes: a new or repaired first frame |
| film-code | code pieces as `code` sources, native renders for the 4K conform |
| film-motion | moves on stills, joins with a dissolve, the edit ladder |
| film-graphics | the motion pass over the accepted cut |
| film-text | captions, lyric timing, credits wording |
| film-books | the cut review page (clean and labelled cut, notes and answers, iterations, reuse), contact sheets |
| film-finish | the final lock, upscale and 4K conform from the same edit file |
| film-workflows | the render lock, scratch on disk, independent checkers |
