# The take data: what film-takes writes and who reads it

Contents: 1. Ownership · 2. takes.json (intake) · 3. verdicts.json (clean seconds) · 4. The window stop ·
5. The regeneration loop · 6. The lip check table · 7. Lettering in motion

Worked examples: film 4 (186 Flow takes, a regeneration list driving the page the
director generated from, a caution file with a redo time); film 6 (53 band takes matched by
first frame, a verdict file with clean seconds that the cut plan enforced, a lip fit per sung take and a lip
table on the review page). Dates are November 2026.

## 1. Ownership

One writer per file. film-takes is the only writer of these four; other skills read them and never edit
them by hand.

| File | Written by | Read by | Template |
|---|---|---|---|
| `09-takes/takes.json` | `scripts/ingest_takes.py` | film-books, film-conform (film-flow numbers new save names from the take files on disk) | (shape in section 2) |
| `09-takes/verdicts.json` | the merged takes review | film-conform (`check_windows.py` in the build), film-books, film-flow | `templates/take-verdicts.json.tmpl` |
| `09-takes/regen-NN.json` | the takes review, then `regen_state.py --write` | film-flow `make_flow_cards.py --regen`, film-seedance | `templates/regen-N.json.tmpl` |
| `12-notes/lip-table-vNN.json` | the lip check of a cut version | film-books (cut review page) | `templates/lip-table.json.tmpl` |

The take plan (what to generate, how long, how many) is the `take` object of each row of
`06-production/shot-inputs.json`, owned by film-motion. film-takes reads it for save names and for the planned
length; it never writes it. `09-takes/generate-now.json` is written by film-flow (Flow rows) and film-seedance (its
rows) from the regen list; film-books only renders it. The cut and the edit decisions are film-conform's.

Paths are the project layout of film-project (`references/layout.md`, numbered-v1): takes in `09-takes/`,
the lip tables in `12-notes/`, the take plan in `06-production/`, the start frames in `08-frames/out/`. An
older film maps its own folders in its `LAYOUT.md` "Deviations"; the scripts take every path as an argument.

## 2. takes.json: intake by first frame

A take made from a start frame begins on that frame, so its frame 0 says which shot it belongs to, whatever
the site or the director named the file.

```bash
python3 scripts/ingest_takes.py --inputs 06-production/shot-inputs.json --takes-dir 09-takes/flow/out \
        --superseded 08-frames/out/pre --round 3 09-takes/flow/out/raw/     # report only
python3 scripts/ingest_takes.py ... --apply                                    # copy and record
```

- **Method** (film 6): frame 0 and every reference still, converted to RGB and scaled to 48x27 bilinear;
  score = 1 minus the RMS difference over 255. The runner-up is the best still of a different shot. Film 6's
  first download: 53 takes, the weakest winning match 0.9789, every winner at least 0.1395 ahead of the
  nearest other setup. Its third download: 27 takes, all 0.9869 or better.
- **Thresholds** are working defaults, not measurements: below 0.97, or less than 0.05 ahead, the take is
  flagged LOOK and not copied. A person looks at frame 0 beside the candidates and passes
  `--assign MEMBER=SHOT`; the record keeps `"assigned": true`.
- **Superseded starts**: give the replaced stills with `--superseded`. A take that matches one of them was
  made from the old frame: it is reported, never copied, and the sentence for the review is "no take was made
  from a superseded start frame" or the list of those that were.
- **Copy, never move.** The download folder (`09-takes/<supplier>/out/raw/`, the supplier's own names) is
  never touched; `--link` makes each take a hard link of its download instead of a copy, as the standard's
  `<ID>-tNN.mp4` links are. Copies are written to a `.part` name and
  renamed into place; an existing name is never overwritten; a take whose SHA-256 is already recorded is
  skipped, so running the script twice is safe.
- **Names from the take plan**: `<shot>-tNN.mp4` in `09-takes/<supplier>/out/`, NN continuing from the takes
  of that shot already on disk (an older film's `<shot>-take<N>.mp4` names are counted too). These are the
  save names film-flow prints on its cards (`--prefix` and `--pad` set a prefix and the digits). The match decides the shot, not the name the file arrived with.
- **Each entry**: shot, file, member (the downloaded file's base name, never a path), SHA-256, bytes,
  seconds, round, date, and the match (reference, score, runner-up, margin).

The older correlation matcher (`scripts/match_takes.py`, 96x54, mean removed) reports only and writes no
copies; film 2's real matches scored 0.996 to 0.999 on it. Use one method per film so scores compare.

## 3. verdicts.json: verdicts as data with clean seconds

Film 6 had 27 wordless band takes in its third download: 7 kept whole, 12 usable only in part, 8 rejected.
With that many partial takes, a verdict in a log is not enough; the clean seconds have to be data a script
can read.

```json
"S040-t02": {"shot": "S040", "verdict": "PART", "windows": [[0.25, 2.5], [3.25, 7.9]], "seconds": 8.04,
               "why": "Clean to 2.5 s. At 2.75-3.0 s the mic cable runs into his hip and jumps hands.",
               "faults": [{"what": "cable through the hip", "seconds": [2.5, 3.25], "kind": "props", "redo": false}],
               "checkedBy": "frame check at 4 fps, full size", "round": 3, "date": "2026-11-29"}
```

- Keyed by the take's name in takes.json. Windows in the take's own seconds, `[in, out)`.
- Verdict words: USE, PART, ALT, FAIL (this skill). Film 6 wrote KEEP, PARTIAL and REJECT;
  `check_windows.py` reads those as USE, PART and FAIL.
- **Never the first frames.** Film 6's windows start at 0.25 s or later; the frame-based rule of this skill is never
  the first two frames.
- **A window ends before the first wrong frame**, and the `why` says what goes wrong after it, so nobody
  stretches it later. Film 6 also cut windows short where a frame could not be confirmed ("could not be
  confirmed, so the take is used from 1.5 s") and where lips parted in a film with no singing in that shot.
- **Hands and props are never "fine for video".** A hand or prop fault ends the window. With no window left
  the take is FAIL and its clip goes on the regen list (`redo: true` on the fault). A small fault inside a
  kept window that the director accepts is recorded as his call with its cost, not as a pass.
- **How it was checked** is part of the entry (`checkedBy`). Film 6: every take read at 4 frames per second at
  full size by Opus checkers, plus the lead's own look at 2 fps sheets and at crops of every
  reported fault.
- One file per project, merged from each round. A new round replaces an entry and moves the old one into
  `history`. The per-round reviewer files (frames, `templates/verdict.schema.json`) and `PICKS.csv` stay as
  they are; verdicts.json is the merged, current state.

## 4. The window stop: the cut cannot reach outside the clean seconds

```bash
python3 scripts/check_windows.py 09-takes/verdicts.json 11-cut/cut-v04.json --take-fps 24
```

Film 6's cut plan loaded its verdict file and refused to build when a band take was cut outside its checked
windows, with a message of the form "<setup> take <N>: <in>-<out> is outside the checked windows [...]". A rule a
script enforces holds where a rule in a log does not.

`check_windows.py` is that rule for any cut file: for every segment whose source is a judged take it computes
the take seconds used (in-point plus film length times speed) and fails when they do not sit inside one
window, when the take is FAIL, when the segment runs past the take's end (`--edge 0.04` keeps film 6's margin),
or when a take segment has no verdict at all. It reads the common field names (see `--help`). film-conform's
build calls it before rendering and stops on exit 1.

## 5. The regeneration loop

```
takes review ──> verdicts.json ──> regen-NN.json ─> film-flow make_flow_cards.py --regen ──> generate-now.json
     ^                                  |                 (film-seedance: its rows)              |
     |                       regen_state.py                                       film-books renders the page
     └──────── ingest_takes.py <── downloads <── the director generates only what the page lists
```

- **regen-NN.json** (`09-takes/`) lists, per clip: `reason` (take-failed, no-take, new-still, new-still-ok), `why`, `add`
  (one clause appended to the prompt, naming what must stay fixed), `takes`, `length`, `wait`, and the
  **citation**: `note` (the note id from film-conform's response file, `12-notes/response-vNN.json`) or `verdict` (the take verdict it comes
  from). A clip that cites neither fails the check, so the review page can always show why a take was
  regenerated.
- **While a regen list exists, the generate-now page shows only its clips** (film 4: the page the director
  worked from showed only the clips to run, with the kept takes collapsed below). The highest N is current.
- **AWAITING REPAIR.** When the takes review fails a still (the fault is in the start frame, so every take
  inherits it), the clip is `new-still` and the file records `redoAt`, the time of that review. The still is
  AWAITING REPAIR until its file on disk is newer than `redoAt`; then it is REMADE, NOT RE-CHECKED until
  Claude has looked at it at full size and set `new-still-ok`. Only then does the clip run. Film 4's caution
  file held this rule; its redo time was set by takes review 1 on 25 Nov 2026 and moved forward by the check
  of the remade stills the same day (18 passed, 13 failed and waited for the next stills paste).
- `regen_state.py` prints each clip's state and with `--write` sets `state` and `wait`. Run it before
  film-flow builds the cards.
- **A take leaves the list when it is kept**: its clip gets a verdict with a window and a PICKS row, and is
  taken out of the next regen file. A clip the director drops goes under `dropped`, with what covers its slot.
- **After three failed rounds, change the plan, not the clause** (`references/strict-review.md` section 6).
  Film 4 dropped ten failing clips onto their kept neighbours "to move on" (25 Nov 2026), each listed under
  `dropped` with the kept clips that play its seconds; its last two clips without a take stayed on the list as
  drop candidates, each with a weak cover from its own failed take.

## 6. The lip check table

One row per sung segment of a cut version, written as JSON so film-books' cut review page can show it.

| Field | What | Source |
|---|---|---|
| `segment` | the cut's segment id | film-conform's cut |
| `master` | the segment's film seconds `[in, out)` | the cut |
| `take` | the take name | takes.json |
| `inSeconds`, `speed` | the placement; speed in the band 0.90 to 1.15 | the fit |
| `residualMs` | the worst residual of the fit, in milliseconds | the fit |
| `missed` | pins the take did not make (a seal that never closed) | the fit |
| `verdict` | pass, marginal, fail, not judged | by eye on the strip |
| `strip` | the mouth strip image in `12-notes/out/`, relative to the table | `take_sheets.py strip --crop` on the cut |
| `note` | what was seen, in words, with times | the judge |

```bash
python3 scripts/lip_table.py fit <scratch>/pins.json --out <scratch>/lipfit.json   # speed, in-point, worst residual
python3 scripts/lip_table.py check 12-notes/lip-table-v04.json --cut 11-cut/cut-v04.json
```

- **The fit** (film 6): pins are syllable events of the line at their master times (vowel nuclei and the seals
  of m, b and p); the take-side events were found from a phonetic guide on the take's audio and refined on a
  mouth-opening track (a seal is a minimum of the mouth aperture measure at or under 0.027). One in-point and one speed
  from 0.90 to 1.15 (one segment 0.90 to 1.10) minimise the worst residual; a missing seal is a failed pin.
  `lip_table.py fit` does that search from measured times; measuring the events is section 8 of SKILL.md.
- **The verdict is by eye, not by number.** Film 6's review page showed, per sung segment, a strip of every
  2nd frame of the cut cropped to the mouth, with the master time, the word sung and the stem's waveform, and
  the verdict was given on it: closed lips on b, m and p, open on open vowels, still when nothing is sung. The
  residual stayed in the table "for reference". A take with a small residual can still read wrong, and the
  director judges what he sees.
- **Every sung segment has a row.** `check --cut` fails a sung segment (one with `sync` or `"sung": true`)
  that has no row, a judged row without a residual or a strip, and a speed outside the band.
- The notes say what was seen, with times: "M of 'me' shut 32.0-32.3 on the hum then opens on the ee; B of
  'everybody' about 1 to 2 frames late." A note that says "looks fine" is not a check.

## 7. Lettering in motion

Lettering survives image-to-video only when it is big in frame. Film 6's lead wore a cap with four letters.
In the wide of the whole band the cap was about 30 px across in a 1280x720 frame, and the video model wrote
a garble on it for all eight seconds; the close takes, where the cap was about 200 px across, held the word. So:

- The still is not the proof: a still can show correct lettering that the take loses from its second frame.
  Read lettering on crops of the take, not of the start frame.
- When lettering matters, plan the shot close enough that it is large (film-motion, film-stills), or cover
  it, or add it in post (film-graphics). Film 6's log named two ways to re-roll the wide: from a still where
  the patch is larger, or with the clause "the cap lettering stays exactly" plus the letters and four outputs.
  Which one worked is not recorded.
- Treat any lettering the take invents (a generated subtitle across a singer, lettering appearing on a plain
  shirt) as a fault that ends the window. Film 6 found both.
