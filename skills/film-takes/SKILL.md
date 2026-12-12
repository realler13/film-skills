---
name: film-takes
description: Reviews generated or inherited video takes and turns the review into data the edit and the next generation round read. Ingests downloads by first frame (copy, never move, names from the take plan, takes.json), records verdicts with the clean seconds of each take so the cut build stops outside them, keeps the regeneration loop (regen lists citing a note or verdict, stills AWAITING REPAIR until remade), runs strict frame-by-frame reviews, separates stems, builds the word table and measures lip sync, written as a lip check table for the cut review page. Use when asked to 'review the takes', 'ingest the downloads', 'match the downloads to shots', 'which take is best', 'what needs regenerating', 'write the regen list', 'is the lip sync right', 'build the lip table', 'sync this take to the song', 'separate the vocals', 'get word timings', or 'check the cut for faults'.
---

# film-takes

Decide which take goes in each shot, which frames of it, and where it sits against the
sound, with evidence a second person could check. A take is one generated (or shot, or
inherited) clip; a review ends in data the edit can apply.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`09-takes/` (takes, verdicts, regen lists, picks, take reviews, kept sheets), `12-notes/` (the lip check
tables and their mouth strips in `12-notes/out/`), `01-song/out/stems/` (whole-song stems) and
`03-review/analysis/` (the word table); never create new top-level folders; run check_layout.py before
reporting done.

Three habits run through everything here:

- **Look at pictures, cite frames.** Reviewers read contact sheets and full-size frames,
  and every finding names frame numbers. "Frame numbers, not adjectives."
- **Measure sync, then look.** A recogniser's word times, the lips against the vocal stem,
  and a sync path each fail somewhere. The lips against the stem decide.
- **The verdict is data, checked in code.** An empty review is a failure, never a pass.
  A rule a script enforces holds; a rule in a log does not.

## The files this skill owns

film-takes is the only writer of these; other skills read them and never edit them by hand
(`references/data-files.md`).

| File | Holds | Read by |
|---|---|---|
| `09-takes/takes.json` | every take on disk: shot, name, downloaded name, SHA-256, seconds, the first-frame match | film-books, film-conform |
| `09-takes/verdicts.json` | per take: verdict and the clean seconds (`windows`) | film-conform's build, film-books |
| `09-takes/regen-NN.json` | the clips to generate again, each citing a note id or a verdict | film-flow cards, film-seedance, generate-now page (film-books) |
| `12-notes/lip-table-vNN.json` | per sung segment: take, speed, residual, verdict, mouth strip | film-books' cut review page |

The take plan (what to generate, how long, how many) is the `take` object in each row of
`06-production/shot-inputs.json`, owned by film-motion. This skill reads it, never writes it.

Worked examples come from music videos: film 2 "Please Approve" (Veo and Seedance takes,
five regeneration rounds), film 3 "Five Percent (Still Mine)" (204 takes, coverage reported
in seconds), film 4 (186 takes read frame by frame by four reviewers
after the director rejected ten stills at sight; a regeneration list that drove the page the
director generated from), film 6 (band takes matched by first frame, verdicts
with clean seconds that the cut plan enforced, a lip table on the review page) and the
Claudia films (claudia.gallery; an open, fictional character). They are examples, not
assumptions: the method is for any character and any film, including a documentary's
reconstructions and interviews.

Frame numbers count from 0. Ranges are `[in, out)` with out exclusive. A film frame is on
the film's clock, a source frame on a take's own.

## Scope and neighbours

| Need | Skill |
|---|---|
| What to generate, how long, how many, in budget (the take plan) | film-motion |
| Cut the chosen takes in, retime, crop, checkpoints, export; the cut plan | film-conform |
| Flow cards and generate-now.json from the regen list | film-flow |
| Pages: sheets the director decides from, generate-now page, cut review page | film-books |
| Write the new prompt for a rejected take | film-flow, film-seedance, film-stills |
| Make a sung take from the vocal stem; vocal windows; the shot book and the kit | film-seedance |
| Frozen stretches, repeated frames, joins: the whole-film motion audit | film-motion |
| Orchestration, scratch, memory caps, resume, handoff | film-workflows |
| Words on screen and caption files from the word table | film-text |
| Character rules and drift checks | film-characters |
| Speech transcripts with speakers; finding a moment in footage | `transcript`, `shotfinder` (installed) |

## The order of work

1. **Intake**: match takes to shots by first frame, copy under the plan's names, `takes.json`.
2. **Sheets and scan**: a strip per take, a sheet per shot, the cut finder.
3. **Review**: reviewers by natural group, the verdict computed in code, one cross-checker;
   the result merged into `verdicts.json` with clean seconds.
4. **Regenerate**: `regen-NN.json` for what failed; the loop runs until every slot is covered.
5. **Sound** (sung or spoken shots): stem, level check, line and word table.
6. **Sync**: three measurements.
7. **Place**: a segment per shot inside its window, alternates recorded, handed to
   film-conform; its build checks the windows. The lip table for each cut version.

Script, template and reference paths below are relative to this skill's folder (when
installed, `~/.claude/skills/film-takes/`). Three scripts carry a `uv` header for their
packages; without `uv`, install the packages named in the Files table and run them with
`python3`.

Put scratch (sheets, extracted frames, stems) on disk outside the project, never in a
RAM-backed `/tmp`; copy into the project only the review files a later session needs
(reports in `09-takes/reviews/`, sheet images in `09-takes/out/sheets/`). Read
the film projects, do not write into them, until the director has seen the result.

## 1. Intake: match takes to shots by first frame

A take made from a start frame begins on it, so frame 0 says which shot it is, whatever the
site or the director named the file.

```bash
python3 scripts/ingest_takes.py --inputs 06-production/shot-inputs.json --takes-dir 09-takes/flow/out \
        --superseded 08-frames/out/pre --round 3 09-takes/flow/out/raw/            # report only
python3 scripts/ingest_takes.py ... --apply                                        # copy and record
```

- **Method** (film 6): frame 0 and every still converted to RGB, scaled to 48x27, score =
  1 minus the normalised RMS difference; the runner-up is the best still of another shot.
  Film 6's 53 takes: weakest winning match 0.9789, every winner at least 0.1395 ahead.
  Below 0.97 or less than 0.05 ahead (working defaults) the take is flagged LOOK and not
  copied until a person has looked and passed `--assign`.
- **Copy, never move.** The download folder (`09-takes/<supplier>/out/raw/`, the supplier's own file
  names) is never touched. Copies (or hard links, with `--link`) go through a `.part`
  file, no name is overwritten, and a take already recorded by SHA-256 is skipped.
- **Names from the take plan**: `<shot>-tNN.mp4` in `09-takes/<supplier>/out/`, NN
  continuing from that shot's takes on disk (an older film's `-take<N>` names count too):
  the save names film-flow prints on its cards.
  The record goes to `09-takes/takes.json`. The picture decides the shot, not
  the name the file arrived with.
- **Superseded starts**: pass the replaced stills with `--superseded` (`08-frames/out/pre/`,
  the frames before each repair pass). A take that matches
  one was made from the old frame: reported, never copied. State the result as a sentence:
  "no take was made from a superseded start frame". A take whose first frame matches
  nothing was made without its start frame (another cast, another room): rejected whatever
  it shows. Takes missing from a download mean a refusal or a failed job: ask.
- `scripts/match_takes.py` (96x54 correlation, film 2: real matches 0.996 to 0.999) reports
  only. Use one method per film so scores compare. Details: `references/data-files.md`
  section 2, `references/review.md` section 1.

**The match sees only frame 0.** It cannot see what the model adds during the motion
(hands, a second remote, crew). Every take is still read as frames.

## 2. Sheets and the usable window

```bash
python3 scripts/take_sheets.py strip TAKE.mp4 <scratch>/sheets/TAKE.jpg [--used IN:OUT]
python3 scripts/take_sheets.py shots table.json <scratch>/sheets/ --takes-dir 09-takes/flow/out/ --spares
python3 scripts/take_sheets.py strip TAKE.mp4 <scratch>/mouth.jpg --from 40 --to 70 --every 1 --crop X,Y,W,H --cols 10
python3 scripts/usable_window.py 09-takes/flow/out/*.mp4 --json <scratch>/windows.json
```

- A **strip per take**, tiles labelled with source frame numbers.
- A **sheet per shot** when a cut exists: the still, the plate as cut with film frame
  numbers, then each take with **used frames lit** and the rest dimmed. `--spares` adds a
  strip for every unused take.
- **Faces enlarged**: `--crop` with `--every 1` for a face, a mouth, a hand, a screen. One
  lineup of the character's face across all shots shows identity drift at a glance.
- The **cut finder**: a cut is a frame whose difference from the last passes
  max(12 levels, 5 x the take's median) at 96x54 grey. Models cut to their references,
  reset to the first pose or park on the last frame, unasked. It gives candidates; it does
  not see a slow morph.
- **Never the take's first two frames** (the first is the input still, sharper than what
  follows). End the window before the first wrong frame.

"A sheet nobody opened is not a review." Full detail: `references/review.md` section 2.

## 3. The seven failure classes and the verdict

Check every take for: (1) story logic, (2) geography and continuity with the neighbours,
(3) the character (identity marks, age, wardrobe, the same face), (4) other people,
(5) AI artifacts (morphing, fingers, garbled text, baked-in cuts, physics, logos),
(6) what the edit would do to it (speed, crop), (7) for sung or spoken shots, the mouth on
the words. Judge against the story and the board, not against the take's own prompt.

Per take: **USE**, **PART** (only inside its window), **ALT** (a usable alternate) or
**FAIL**, with the usable window in source frames and what goes wrong after it. Per shot:
the chosen take and its segment, or a re-roll that quotes the exact text to change.

```json
{"id": "20", "film": [735, 796], "sung": false,
 "takes": [{"take": "a.mp4", "verdict": "USE", "window": [[2, 192]],
            "issues": [{"what": "streak faint in profile", "frames": "src 120-140", "kind": "character", "severity": "minor"}]}],
 "chosen": "a.mp4",
 "segment": {"inFrame": 24, "outFrame": 85, "frames": 61, "speed": 1.0},
 "reroll": null, "notes": "film = src + 711"}
```

Schema: `templates/verdict.schema.json`. All shapes, with the cross-checker's final list:
`references/verdict-shapes.md`.

### Verdicts as data, with the clean seconds

Each round is merged into the project's `09-takes/verdicts.json`
(`templates/take-verdicts.json.tmpl`): per take the verdict, the clean `windows` in the
take's own seconds `[in, out)`, the seconds, why, the faults with their seconds, and how it
was checked. Film 6's third download had 27 wordless takes: 7 clean, 12 usable only in
part, 8 rejected. With that many partial takes the clean seconds must be data:

```bash
python3 scripts/check_windows.py 09-takes/verdicts.json 11-cut/cut-v04.json --take-fps 24
```

film-conform's build runs it and **stops when a segment reaches outside a window**, uses a
FAIL take or a take with no verdict (film 6's plan refused to build a band take cut outside
its checked windows). Film 6's words KEEP, PARTIAL and REJECT read as USE, PART and FAIL.
`references/data-files.md` sections 3 and 4.

## 4. Reviewers, a cross-checker, and the verdict in code

- **Reviewers in parallel by natural group** (a place, a look, the sung shots), so each
  sees its shots' neighbours. Brief: `templates/review-brief.md`. Give them the numbers
  already measured; they confirm or overturn with frames.
- **A fresh-eyes reviewer who has not read the prompts** looks at the cut as a viewer
  would and lists faults separately from choices for the director.
- **The verdict is computed in code**, not taken from a reviewer's summary:

  ```bash
  python3 scripts/check_verdicts.py 09-takes/reviews/r03-*.json --shots 20 47 48 --out 09-takes/reviews/r03-computed.json
  ```

  It fails an empty review, an uncovered shot, an issue without frames, a segment outside
  its window or not the shot's length, and a speed outside the band.
- **One cross-checker** (`templates/crosscheck-brief.md`) checks coverage, looks at every
  chosen take at full size, re-looks at every reported fault, samples the takes passed as
  clean, checks continuity across the groups, and writes the one project file
  (`09-takes/reviews/rNN-takes.json`). Tie-break:
  lips on the sound beat framing that matches the still.
- Evidence rules for everyone: do not report what you cannot point to on a frame; do not
  soften; compare honestly with the take in the cut, and say so if the new one is worse.
- The director decides from pictures (film-books). Reviewers find faults; the director
  decides what matters (reviewers once scored 6 to 7.5 a cut the director called perfect).

### The strict review of every take

Use it for the first full batch of a film and whenever the director has rejected
something reviews passed. `references/strict-review.md`.

- **Independent**: reviewers who made neither the stills nor the prompts, by group, on a
  different model from the builder where possible (film-workflows).
- **Every take, read as frames, never played**: each start and end still at full size with
  crops of each hand, worn mark and prop; each take as a strip plus full-size frames
  around every action.
- **The standard is written at the top of the brief and of the merged file**, ending
  "'Fine for video' is not a verdict." Hands and props by the six-step check of
  film-stills; in motion: no morphing, no popping objects, no changing faces, no extra
  people or hands, mouths as the film's rule says.
- **One merged file** (`09-takes/reviews/TAKES-rNN.md`) that may overrule a reviewer where the frame on disk says otherwise,
  in a section of its own ("Where this file overrules a reviewer"), and that says why
  earlier reviews passed what failed now.
- **It states its limits**: "a kept window was not checked frame by frame in every case,
  so watch each pick once at the edit."

Its outputs are files the next steps read:

| Output | What it is |
|---|---|
| `09-takes/PICKS.csv` | clip, take, in, out (take seconds), note; the first row of a clip is the pick, later rows are spares (`templates/PICKS.csv`) |
| `09-takes/verdicts.json` | per take: verdict and clean seconds; the build checks the cut against it |
| `09-takes/regen-NN.json` | per clip: reason, why, the clause to add, and the note id or verdict it cites; it drives the generate-now page (section 4a) |
| a paste for the stills agent | the stills to redo first, in film order (film-stills) |
| the director's call | small faults in kept takes, each with what fixing it would cost; not on the regeneration list |
| short windows | picks whose usable window is shorter than their slot, with the stopgap |
| no take | clips with nothing usable, and why |

**Coverage is a number.** Seconds of generated picture planned, seconds covered by a
kept take, and the holes listed with the stopgap in hand. Film 3: 92% after round 1,
98.7% after the next. A percentage of clips hides a long hole.

**After three failed rounds, change the plan, not the clause**: a start frame that is
already mid-action, an end frame to land on, another clip covering the slot, or dropping
the idea. The decision is the director's; bring the options.

Run it as a workflow with enforced result shapes: film-workflows. The round in full, and
what cross-checkers caught that reviewers missed: `references/review.md` sections 4 to 7.

## 4a. The regeneration loop

`09-takes/regen-NN.json` (`templates/regen-N.json.tmpl`) is the list of clips to generate again;
the highest NN is current. While it exists, the generate-now page shows only its clips: film-flow's
`make_flow_cards.py --regen` (and film-seedance for its rows) writes `09-takes/generate-now.json` from
it and film-books renders that page, computing nothing (film 4 worked this way).

- Every clip cites **why**: `note` (the note id in film-conform's response file, `12-notes/response-vNN.json`) or
  `verdict` (the take verdict). The review page shows the reason beside the new take.
- Reasons: `take-failed` and `no-take` run now; `new-still` waits; `new-still-ok` runs.
- **A still the takes review failed is AWAITING REPAIR** until its file on disk is newer
  than the recorded redo time (`redoAt`, the time of that review); then it is REMADE, NOT
  RE-CHECKED until Claude has looked at it at full size and set `new-still-ok` (film 4's
  caution file; 25 Nov 2026: of 31 remade stills 18 passed and 13 waited for the next paste).

```bash
python3 scripts/regen_state.py 09-takes/ --inputs 06-production/shot-inputs.json --write
```

- A kept take takes its clip off the next list. A clip the director drops goes under
  `dropped` with what covers its slot. New downloads come back through intake (section 1).
- **Hands and props on a take are REDO**, never "fine for video": the window ends before
  the fault, and a take with no window left puts its clip on the list.

`references/data-files.md` section 5.

## 5. An inherited cut: what needs regenerating

When a cut already exists, build a shots table, a sheet per shot and per spare take, a
face lineup and a sync measurement of the sung shots; review every shot on the seven
classes; catalogue the spares; merge into one decisions file (`keep`, `edit`,
`regenerate`, `new`) in `09-takes/reviews/`. Do the edit-only fixes first: they are free and change what still
needs regenerating. Method, shapes and what film 2's review found:
`references/inherited-cut.md`.

## 6. Stems

Use the source's own stem export when there is one. Otherwise:

```bash
scripts/separate_stems.sh 01-song/media/MASTER.wav 01-song/out/stems/demucs-YYYYMMDD   # Demucs htdemucs, then a level check
python3 scripts/stem_level.py 01-song/out/stems/demucs-YYYYMMDD/htdemucs/MASTER/vocals.wav   # exits 1 when silent
```

- The script pins torch and torchaudio 2.5.1: on an ARM Linux machine a newer torch wrote
  all-zero stems (November 2026; re-check).
- **Always measure a stem's level. A stem can be silent with exit code 0**, and nothing
  downstream notices by itself.

**Voice lines sit in the singer's rests.** When speech is laid over a song (a real clip's
own words from a screen, a short generated announcer line), find the rests by measurement
on the vocal stem: slide a window in 10 ms steps and take its loudest 100 ms; a place is a
rest when that stays under a limit (film 3 used -36 dB). Put the line there, through an EQ
that suits its source in the story (a television speaker). A paid voice tool is quoted and
waits for a yes like any other spend; generated voices are modelled on no one.

Details, reading the level, documentary uses: `references/stems.md`.

## 7. The line and word table

```bash
uv run --script scripts/word_times.py STEMS/vocals.wav 03-review/analysis/lyrics-lines.txt \
        03-review/analysis/words.json --fps 24 --fixes 03-review/analysis/line-fixes.json
```

- `STEMS` is the stem folder above; `lyrics-lines.txt` is the sung lines of `01-song/lyrics.md`, one per
  line, with no headings.
- **Words from the recogniser are labels only.** After a pause it puts the next word
  early (0.2 to 2 s recorded); on short hooks it is simply wrong.
- **Onsets come from the stem** (the strongest onset near each label); line starts and
  ends from the stem's level.
- **A hand-fix file on top** (`templates/line-fixes.json.tmpl`), each entry with its
  evidence; the tool refuses a stale fix.
- A word the tool did not hear stays empty until someone measures it. Do not guess.
- Shots name lines, never times, so a new master re-times everything by rebuilding the table.

`references/line-table.md`; the kit's fuller line table: `references/kit-sync.md`.

## 8. Sync at three levels

| Level | Tool | Trust it for | It fails on |
|---|---|---|---|
| 1. Word onsets | `scripts/take_sync.py` | ranking takes, a first in-point, "this model sings too slowly" | **short hooks**, first words after a pause |
| 2. Lip closures against the stem | mouth strip + `stem_level.py --frames` | **the decision** | hidden or tiny mouths |
| 3. A sync path with a cost | the kit's `sync align`, `sync check` | takes generated from the stem, phrase by phrase | sound the model invented |

- Level 2: the lips are shut on every **b, m and p** and part on the burst; compare the
  frame with the stem's dip. Accepted: every event within about 3 frames at 24 fps (film
  2); the kit's check passes at a median within 0.09 s. **Tested on English only.**
- Level 3 cost bands: 0.05 to 0.2 a clean copy; 0.2 to 0.4 re-sung, look at it; above
  that it sang something else. Sync is a path, not one offset: takes return 0.6 s early to
  0.4 s late, phrase by phrase.
- A take that sings slower than the song is not fixed by speed (learned on sung shots:
  Veo sang hooks 1.6 to 2x slow; a take generated from the vocal stem fixes it:
  film-seedance).
- Finish by eye with the song laid over. Open a video for the director only when asked.

### The lip check table

For each cut version, one row per sung segment in `12-notes/lip-table-vNN.json`
(`templates/lip-table.json.tmpl`): segment, master seconds, take, in-point, speed (0.90 to
1.15), worst residual in ms, missed pins, **verdict by eye** (pass, marginal, fail, not
judged), the mouth strip (in `12-notes/out/`) and a note with times. film-books' cut review page shows it.

```bash
python3 scripts/lip_table.py fit <scratch>/pins.json --out <scratch>/lipfit.json   # one in-point, one speed, worst residual
python3 scripts/lip_table.py check 12-notes/lip-table-v04.json --cut 11-cut/cut-v04.json
```

The fit (film 6): syllable events of the line (vowel nuclei, seals of m, b, p) at master
times against the same events on the take; the speed in the band with the smallest worst
residual; a missing seal is a failed pin. The verdict is given on a strip of every 2nd
frame of the cut cropped to the mouth, with master time, word and the stem's waveform; the
residual stays beside it for reference. The check fails a sung segment with no row.

`references/lip-sync.md`, `references/data-files.md` section 6.

## 9. Placing the take

- **Sung takes stay at 1.0x** while the mouth forms words; 0.9 to 1.15x was film 2's outer
  tolerance. Gestures land by moving the in-point, never by retiming. Nothing below 1.0x
  if it can be avoided: frames repeat or smear.
- **Plain copy versus map segments**: if a plain 1.0x copy stays within about one frame of
  the sync map on every film frame, use it and say so; else one speed near the map's
  average; map segments last; never follow a map below 1.0x.
- **Knots for long holds**: pin a take the measurement misread (a held note, a pause the
  song does not have) to its window at 1x with hand knots.
- Verify by running the edit's own filter chain on the take and listing the source frames
  that come out. Record the frame mapping ("film = src + 711") and the alternates.

`references/placement.md`. Applying the segment is film-conform. **Sung takes are placed by the director**, not
by these numbers alone: the lag is the starting position on the lip-sync timeline
(film-conform `references/lipsync-timeline.md`), a sync score is a hint and never a gate, and a placed take is locked.
**Review in motion.** A review of tracked, keyed or composited material watches short clips at speed or
frame-difference strips, never single frames; a defect count is never the headline (film-conform, section 5).

## 10. Other checks before a take is used

- **Logos and brands**: list them for the director; do not decide them.
- **Age and identity drift** along the take; a face too small in frame will not hold.
- **Hands and props**: the six-step check of film-stills at full size on the chosen
  frames: count, name the hand, follow the arm, the gesture, the worn mark, the prop
  against its sheet. A fault is REDO or a shorter window, never a note.
- **Lettering survives image-to-video only when it is big in frame.** Film 6: a cap about
  30 px across in a 1280x720 wide was garbled for eight seconds; about 200 px across in the
  close takes it held. Read lettering on crops of the take, not of the still; plan
  lettering large, or add it in post (film-graphics). Invented lettering (a generated subtitle
  across a singer, lettering on a plain shirt) ends the window. `references/data-files.md` section 7.
- **Flash and strobe**: a photosensitivity check on the cut (more than 3 flashes in any
  second fails, after WCAG 2.3.1): `references/kit-sync.md`.
- Whole-film motion (freezes, repeats): film-motion.

## Real people

A documentary may depict real people. These rules hold in every review:

- No likeness of a real person without their consent. A take that resembles a real person
  nobody asked for is a finding for the director, like a logo.
- Generated or reconstructed material is labelled on screen or in the credits. A review
  file records each take's `provenance` (generated, reconstructed, archive, shot; a field of
  the verdict schema), so the label can be made from data (film-text).
- Never fabricate archival footage presented as genuine. Do not pass a generated take as
  a match for an archive shot.
- Lip-syncing a real person's recorded voice to a generated or altered face is a likeness
  question: it needs that person's consent and a label. Generated characters stay clearly
  fictional or consented.

## Files in this skill

| File | Use |
|---|---|
| `references/data-files.md` | the four owned files, intake, clean seconds, the window stop, the regen loop, the lip table, lettering |
| `references/review.md` | intake, sheets, the seven classes, the review round, extra checks |
| `references/verdict-shapes.md` | every JSON shape, and the code check |
| `references/strict-review.md` | the independent review of every take; picks, the regeneration list, coverage |
| `references/inherited-cut.md` | reviewing a cut someone else made |
| `references/stems.md` | separation, the torch pin, the level check |
| `references/line-table.md` | word and line times; the fix file |
| `references/lip-sync.md` | the three measurements, tolerances, limits |
| `references/placement.md` | speed rules, plain copy or map, knots, in-points |
| `references/kit-sync.md` | the kit's `songmap` and `sync` commands, thresholds as recorded |
| `templates/review-brief.md`, `crosscheck-brief.md` | prompts for reviewers and the cross-checker |
| `templates/verdict.schema.json` | the enforced result shape |
| `templates/line-fixes.json.tmpl` | the hand-fix file |
| `templates/PICKS.csv` | the picks file's columns, with an example |
| `templates/take-verdicts.json.tmpl` | the project's verdict file with clean seconds |
| `templates/regen-N.json.tmpl` | a regeneration list (`09-takes/regen-NN.json`) with citations and the redo time |
| `templates/lip-table.json.tmpl` | the lip check table of one cut version |

| Script | Needs | Does |
|---|---|---|
| `scripts/ingest_takes.py` | ffmpeg | intake: match, copy under the plan's names, `09-takes/takes.json` |
| `scripts/check_windows.py` | Python only | stops a cut that reaches outside the clean seconds |
| `scripts/regen_state.py` | Python only | each regen clip's state; `--write` sets state and wait |
| `scripts/lip_table.py` | Python only | `fit` a speed and in-point to pins; `check` the lip table |
| `scripts/match_takes.py` | uv (numpy, Pillow), ffmpeg | takes to stills by first frame (report only) |
| `scripts/take_sheets.py` | ffmpeg | strips and shot sheets, used frames lit, crops |
| `scripts/usable_window.py` | ffmpeg | cuts, holds, candidate spans |
| `scripts/check_verdicts.py` | Python only | the verdict computed from review JSON |
| `scripts/separate_stems.sh` | uv, ffmpeg | Demucs with the torch pin, then the level check |
| `scripts/stem_level.py` | ffmpeg | silent-stem check, level profiles, phrases |
| `scripts/word_times.py` | uv (faster-whisper, numpy), ffmpeg | the line and word table |
| `scripts/take_sync.py` | uv (faster-whisper, numpy), ffmpeg | single-speed fit to word onsets |

Every script has `--help`, takes its paths as arguments and writes only where told.
Credits: the kit commands and several methods are adapted from the Claudia kit and guides
(MIT, claudia.gallery).

## Related skills

- film-motion: the take plan in `06-production/shot-inputs.json` (names, lengths, counts) that intake reads.
- film-flow, film-seedance: the cards and generate-now rows built from `09-takes/regen-NN.json`.
- film-conform: the cut plan; its build runs `check_windows.py`; the notes' response file
  whose ids regen items cite.
- film-books: the generate-now page and the cut review page (verdicts, lip table).
- film-stills: remade start frames and the hands-and-props check; film-characters: drift.
- film-workflows: reviewers, cross-checkers and long runs; film-text: words on screen.
- film-hook: measures where the voice sits on a vocal stem made with `separate_stems.sh`, to rescue a flat song.
