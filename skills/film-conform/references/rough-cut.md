# The rough cut, the labelled cut and the notes loop

Step 9's first half and the data side of step 10 of the director's process: everything is made at 720p, the
takes, code pieces and archive are put in order as data, the cut is rendered frame-exact against the untouched
master, a labelled copy goes beside the clean one, and each round of notes is answered in a file the review page
reads. The motion pass (**film-graphics**) starts only after the director accepts the rough cut at C8
(**film-director**).

Worked examples: film 3 "Five Percent (Still Mine)" wrote the first edit-decisions renderer of this kind (ffmpeg
only, a clean and a labelled export); film 4 took its pattern (102 segments, 3,955 frames at
24 fps, versions up to v3k); film 6 (5,443 frames at 30 fps, 1920x1080, cut data for versions v3 to v4d,
response files for v3f to v3k). Film 1 "Arch, by the Way" was cut from plates by a Python and ffmpeg
pipeline (sections 3 and 4 of SKILL.md).

## 1. 720p first

Every take, plate, code piece and cut is made at 1280x720 until the director approves the final cut. Nothing is
upscaled before C10; the upscale and the 4K conform are **film-finish**.

| Film | Size of takes and cuts | What happened at the end |
|---|---|---|
| 1 Arch, by the Way | 1280x720 at 30 fps | upscaled to 1920x1080 after approval (Topaz) |
| 2 Please Approve | 1280x720 at 24 fps | upscaled after approval |
| 3 Five Percent | 1280x720 at 24 fps | upscaled after approval |
| film 4 | 1280x720 at 24 fps (its renderer refuses any other size) | upscaled to 3840x2160 after approval |
| 5 A Pint or Two (code only) | **exception**: review cuts at 1920x1080 at 30 fps | master rendered natively at 3840x2160 (a pixel scale of 2, not an upscale) |
| film 6 (mixed, mostly code) | **exception**: cut at 1920x1080 at 30 fps; the band takes are 1280x720 at 24 fps, scaled up in the cut | no upscale yet (Nov 2026) |

Why: a 720p cut renders in minutes, so the director can see the whole film early and often; generated takes were
planned at 720p (film 7's Flow plan priced Omni Flash 1.2 at 720p, 3 credits per generated second; November 2026,
re-check before spending); and an upscale is billed once, on the picture that is final. Record any exception in the project's
`CLAUDE.md` with its reason, as film 6's is recorded here.

## 2. The rough cut is a named stage

The rough cut is the first whole film: every slot of the shot list in song order, from the kept takes, the code
pieces as they exist, the archive, and a dark slate for every gap that is still open. It is data first
(`templates/edit-decisions.json.tmpl`), rendered by ffmpeg, checked, labelled, and shown.

**The edit-decisions file.** One file per film, `11-cut/edit-decisions.json`, edited by hand (film 6 generated it from a plan script; the plan
script is then the hand-edited source). Top level: `film`, `cut`, `version`, `export`, `fps`, `size`, `master`
and its SHA-256, `duration`, `frames`, the beat `grid`, `note` (one line per version, newest first, naming the
notes it answers), an `archive` table, an `open` table of gaps, and `segments`.

Each segment: `n` (1 upward, in order), `in` and `out` in master seconds (the segments tile the master with no
gap), `section`, `cutIn` (cue, beat, half-beat, start or free), `lyric` (the line under way, as sung), `reason`
(why this source, this window, at this point; the note id it answers), and one `source`:

| kind | Fields | What it is |
|---|---|---|
| `take` | `file`, `clip`, `take`, `in`, `out`, `speed` (1 unless said; film 4 allowed 0.8 to 1.25 and required the reason to mention any other speed) | a kept take from `09-takes/<supplier>/out/` |
| `freeze` | `file`, `clip`, `take`, `at` | one frame of a take held |
| `archive` | `archive` (an id in the archive table), `in`, `out`, optional `drawCredit`, `creditAt` | real material, with its credit and its sources-log id |
| `code` | `piece`, `version`, `file`, `in`, optional `fallback` | a rendered code piece from **film-code** (Three.js, Blender, Remotion as picture); the fallback is a source of another kind used while the piece is missing (film 6: a proof clip, then a still or a card) |
| `slate` | `open` (an id in the open table) | a dark card for a gap still open; film 4's ground was #12110E, "dark, and not the black of a lost frame" |
| `black` | none | black: a beat the motion pass fills, named in the reason |

Optional on a source:

- `rect: [x, y, w, h]`: a reframe. That window of the source's own pixels is cropped and scaled to the frame.
  It must have the frame's shape. Film 4, note 13 on v2: "punched in 1.36x (rect 220,0 942x530) so the silver
  salver that slides in at the lower left is out of frame." A reframe softens the picture; say so in the reason.
- `credit`, `creditAt`: words drawn small at the lower left, or where the station's own graphics are not. Film 4
  drew an archive clip's credit from its archive entry (`drawCredit`), and gave a held set whose glass plays
  someone else's tape that tape's credit.
- `label`: the labelled copy's words for this source, when the computed id would mislead.
- `outsideWindow: "why"`: a take used outside its listed clean window (below).
- `stillSha256`, `codeVersion`: carried into `iterations.json` (section 6).

**Check it before rendering.** `scripts/check_edit.py 11-cut/edit-decisions.json --root . --grid
03-review/analysis/beats.json --picks 09-takes/PICKS.csv`. It refuses a gap or an overlap, a missing reason or section, an unknown kind, a speed outside the
range or not mentioned, a source out point that does not match `in + frames * speed / fps`, a `rect` of the wrong
shape, a missing file, a cut off the grid, and a take segment outside its clean window in film-takes' `PICKS.csv`
(clip, take, in, out in take seconds; **film-takes** writes it from the verdicts). Film 4's renderer ran these
checks on every render; its `--check` wrote nothing.

**Cuts on the grid.** Every cut lands on a measured beat, a half-beat or a cue. Film 6's builder snapped each cut
to the nearest of its director cues, then the beat grid (measured with librosa and extended by hand at the
slowing tail, about 0.655 s a beat), then the half-beats, within 0.021 s, and stopped with "not on the grid"
otherwise; its plan was written in approximate seconds and snapped within 0.17 s. Film 4 cut on the tracked bar
lines of its song analysis. A cut time becomes a frame as `floor(seconds * fps + 0.5)` (both films); captions keep
their own `ceil` rule (`references/clocks.md`).

**Rendering.** Films 3, 4 and 6 each wrote their own renderer for this file; `scripts/render_cut.py` in this skill
renders the shots-and-plates form instead. A renderer for edit decisions, as those films built it:

1. Conform every source to the cut's size and frame rate: takes as they are, real material scaled and boxed, never
   stretched (film 4); scale to cover and crop (film 6). Apply `rect` first. Colour to BT.709 limited range.
2. Encode each segment on its own to an intermediate of exactly its frame count, and count the decoded frames
   (film 4 refused a segment with the wrong count). Three segments at a time was the cap on both films.
3. Join the segments without re-encoding (film 4 wrote an ffconcat list with each segment's exact duration; film 6
   a plain concat list).
4. Add the master WAV in a second pass as AAC (film 4 320k, film 6 256k), picture copied. **The master file is never edited.** Film 4 laid
   two named effects stems over it at render time (`stems` in the edit, each with its time and gain; its mix ended
   in ffmpeg's `alimiter` at 0.98); film 6's master was "untouched and is the only sound".
5. Verify: codec, size, frame count, every packet timestamp at exactly N/fps, the audio's rate and channels equal
   to the master's, and its decoded length within two AAC blocks (2,048 samples) of the master's.
6. Publish under the export name only if the name is free (film 4 linked the file into place, which fails on an
   existing name), then write the labelled copy (section 3).

Run heavy renders one at a time under the shared render lock with a memory cap (**film-workflows**); scratch goes
on disk, not in a RAM-backed temp folder.

**Never replaces an export.** A new build needs a new `version` and `export` in the edit. Film 4: "Exports are
never overwritten: give the edit a new version and export name." Film 6's build script printed "exists, not
overwriting" and stopped.

**Show it in two steps (C8).** First a 20 to 40 s excerpt rendered labelled and without sound from the same edit
(film 4's `--preview START END`), then the whole cut. One film was rejected for its look after the whole film was
built (**film-director**). The director's "accept" at C8 opens the motion pass; until then graphics, screens and
effects wait, except rough stand-ins named as such (film 4 laid a rough screens pass in its cut from v2, "a
stand-in for the final set layer").

## 3. The labelled cut

Every version is delivered twice: `11-cut/out/<export>.mp4` (clean) and `11-cut/out/<export>-labelled.mp4`. The labelled
copy burns into every frame:

- the segment number;
- the source: clip and take, archive id, code piece and version, SLATE or BLACK, FREEZE with its frame;
- the source in and out seconds, and the speed when it is not 1;
- the lyric under way;
- the master time and the film frame number (top right).

`scripts/label_cut.py CLEAN.mp4 EDIT.json OUT.mp4` does this with ffmpeg drawtext from the edit file
(`--offset-frames F` for an excerpt that starts at film frame F; `--lines EDIT.json` prints the labels only).

Why it matters: the director names moments by what he sees. Film 6's notes read "[v4-img184: #44 BP-07-take1 at
1:05.03, "Super plus C! Super plus V!"] use the frames where they actually move"; film 4's read "K032 (img101):
the card's lettering sits too high". A note that cites a segment number and a take id maps to one row of the edit
without guessing. Film 6 burned a 78-pixel bar, two lines at 27 px plus the clock; film 4 used a subtitle layer at
17 px top left plus a timecode box top right. A graphics preview is labelled the same way (**film-director**: "needs
the graphics preview LABELLED to review it").

The labelled copy is for notes only. It is never a base film, never uploaded, and never fed to a tracker.

## 4. Version names

- A version name (`<slug>-rough-vNN`; film 6's were `v3k`, `v4b`) is spent the first time a file is written under it, because exports are never
  replaced. Film 6's lesson: its build script wrote straight to the export name, "so a first build with a mistake
  burns the version name". **Build to a scratch name first** (a work folder on disk), look at the per-second or
  contact sheets, then build under the version name.
- Film 6 gave variants of one version a suffix (`v4c` with ending A, `v4cB` with ending B). The folder standard
  counts only up in two digits, so a variant takes the next number and its `note` says what it varies.
- The version counts picture cuts the director sees. Take rounds and song recordings are other counters
  (`references/revisions.md`).
- Each version's `note` line in the edit says what it answers ("v3g answers the director's notes on v3f").

## 5. Reuse

`check_edit.py` counts, per source file, how many segments use it and how many use the same moment (overlapping
source seconds). Film 6's rule, shown red on its review page: a file at most 3 times, a moment at most twice. It
was reported, not enforced (in v4c one code clip was used 5 times), and the director's note on v4b was about it:
"too much of Vic pushing mic to the public ... not like on repeat". v4c kept two of the eight. Read the warnings
before showing a cut; `--reuse-json` writes the table for the review page (**film-books**).

## 6. iterations.json

At every version build, `check_edit.py 11-cut/edit-decisions.json --root . --iterations 12-notes/iterations.json` appends one block: the
version, the export, the edit's SHA-256, the date, and per segment its kind, source id, file and file SHA-256, plus
the still's SHA-256 and the code version when the source carries them (`templates/iterations.json.tmpl`). Append
only; a repeat of the same version with the same edit adds nothing. This skill is the only writer. The cut review
page reads it to show each shot's history beside its frame (**film-books**).

## 7. The notes loop as data

1. **The notes file.** `12-notes/NOTES-vNN.md`, where `vNN` is the version he watched: his words verbatim, typos
   included, numbered in his order, each with the screenshot he attached saved in
   `12-notes/out/vNN-imgNN.png` and the label it shows (segment, source, time, lyric). A later message is a new
   dated section ("On v4b (29 Nov, evening), verbatim"). Nothing in it is ever edited. The layout names it the
   director's file: when his notes come in a message, ask before saving them there.
2. **The diagnosis**, when a note needs one: `references/notes-round.md` (frames read at full size, the smallest
   fix that will hold).
3. **The response file.** `12-notes/response-vNN.json` (`templates/response.json.tmpl`), written with the next
   version: one row per note line with `note`, `said`, `at`, `screenshot`, `kind`, `status`, `routedTo`,
   `changed`, `checked`, then `notClean` and `notChecked`.
   - `kind` is one of edit, still, take, code, graphics, text, and `routedTo` names where the work went: an edit
     change here; a new or repaired still (**film-stills**); a regeneration list item citing the note id
     (**film-takes**); a code piece (**film-code**); the motion pass (**film-graphics**); words (**film-text**).
     This is the director's step 10: regenerate stills, add footage or regenerate code.
   - `status` is FIXED, PARTLY FIXED, SEEN (a choice for him, nothing changed) or OPEN (waits on the route).
   - `checked` says how: which frames were looked at and at what size, which export diff, who checked. Film 6's
     answer to a note on doubled wheels: "I stepped the take frame by frame (source frames 5-22) ... all 20 shot
     frames checked at 384 px, one board, no doubled wheels".
4. **Corrections are appended, never edited.** A row once shown stays as it was; a change is a new row with the
   same `note` and `corrects`, and its date.
5. The cut review page shows the cut (clean and labelled), his words and the answer per line, and a jump to each
   moment (**film-books**, which renders and computes nothing). Film 6 built a review page per version that read
   its response file (`12-notes/response-vNN.json` in the standard layout).

Film 6 kept its response rows as `[note, status, text]`; the shape here splits the text into what changed and how it
was checked, and adds the kind and route, so a page can sort open notes by the stage that owns them.

## 8. Hand-offs

| To | When | What it gets |
|---|---|---|
| **film-code** | a slot is a code piece, or a note is of kind code | the slot's seconds, the cut's size and frame rate, the piece id; the piece comes back as a `code` source with a version, after its determinism and frame-hash check passes (a condition of G8) |
| **film-graphics** | after "accept" at C8 | the accepted clean cut as the base film, the edit file, the base frames, the graphics register and post notes |
| **film-finish** | after "final" at C10 | the same edit-decisions file: the 4K conform reads it (generated picture upscaled, code segments rendered natively), and its frame count must equal the approved cut's |
| **film-books** | every version | the clean and labelled films in `11-cut/out/`, the response file, `12-notes/iterations.json`, the reuse table |
