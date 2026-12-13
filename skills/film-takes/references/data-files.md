# The take data: what film-takes writes and who reads it

## 1. Ownership

One writer per file. film-takes is the only writer of these four; other skills read them and never edit
them by hand.

| File | Written by | Read by | Template |
|---|---|---|---|
| `09-takes/takes.json` | `scripts/ingest_takes.py` | film-books (film-flow numbers new take names from the take files on disk) | (shape in section 2) |
| `09-takes/verdicts.json` | the merged takes review | film-conform (`check_windows.py` in the build), film-books | `templates/take-verdicts.json.tmpl` |
| `09-takes/regen-NN.json` | the takes review, then `regen_state.py --write` | film-flow `make_flow_cards.py --regen`, film-seedance | `templates/regen-N.json.tmpl` |
| `12-notes/lip-table-vNN.json` | the lip check of a cut version | film-books (cut review page) | `templates/lip-table.json.tmpl` |

Read `film-motion/references/take-plan.md` for the shot rows; film-takes reads them and never writes them. The supplier tools build
`09-takes/generate-now.json` from the selected rows. The lead uses `film-books` to present them.

## 2. takes.json: intake by first frame

For start-frame jobs use the preview command in SKILL.md section 1. Compare expected jobs
with actual downloads. Log the date, card, supplier job, filenames, the second the action lands, the second
the picture stops moving and failures in `09-takes/log.md`. Investigate missing files, refusals and wrong attachments before ordering
more. If inspection confirms the wrong start or cast, reject it.

For ingredients, verify the run record, subject, place, action, camera and screen sides against
the guide. A shared room or face cannot identify a shot. Pass only that download with an explicit
assignment, first without `--apply`. `takes.json` records `method: ingredients` and no match score.

```bash
python3 scripts/ingest_takes.py --inputs 06-production/shot-inputs.json --takes-dir 09-takes/flow/out \
  --assign "download.mp4=S080" 09-takes/flow/out/raw/download.mp4 --apply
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
- Keep supplier names in `09-takes/<supplier>/out/raw/`; never ask the director to rename a download.
  Ingest copies by default through a `.part` file and a rename. Use `--link` for a hard link on the same filesystem. Never edit
  a linked take in place because that would change the download too. Existing names are
  protected. A repeated SHA-256 is skipped on reruns.
- **Names from the take plan**: `<shot>-tNN.mp4` in `09-takes/<supplier>/out/`, NN continuing from the takes
  of that shot already on disk (an older film's `<shot>-take<N>.mp4` names are counted too). Use these as internal names (`--prefix` and `--pad` set a prefix and the digits). Keep the supplier name in `member`.
- **Each entry**: shot, file, member (the downloaded file's base name, never a path), SHA-256, bytes,
  seconds, round, date, and the match (reference, score, runner-up, margin or manual assignment).

Use one scoring method per comparison. For correlation scores see `review.md` section 1.

## 3. verdicts.json: verdicts as data with clean seconds

Film 6 had 27 wordless band takes in its third download: 7 kept whole, 12 usable only in part, 8 rejected.
With that many partial takes, a verdict in a log is not enough; the clean seconds have to be data a script
can read.

Use [the verdict template](../templates/take-verdicts.json.tmpl). Key by the take name
without extension in `takes.json`. Convert frame endpoints at the take's measured fps.
For verdict names and old aliases see `verdict-shapes.md` section 1. Keep the first two frames
of a generated start out of exposed windows. Film 6 left 0.25 s because a sharp input still can
pop against the softer take.

- **A window ends before the first wrong frame**, and the `why` says what goes wrong after it, so nobody
  stretches it later. Film 6 also cut windows short where a frame could not be confirmed ("could not be
  confirmed, so the take is used from 1.5 s") and where lips parted in a film with no singing in that shot.
- **Hands and props are never "fine for video".** A hand or prop fault ends the window. With no window left
  the take is FAIL and its clip goes on the regen list (`redo: true` on the fault). A small fault inside a
  kept window that the director accepts is recorded as his call with its cost, not as a pass.
- **How it was checked** is part of the entry (`checkedBy`). Film 6: every take read at 4 frames per second at
  full size by independent reviewers, plus the lead's own look at 2 fps sheets and at crops of every
  reported fault.
- One file per project, merged from each round. A new round replaces an entry and moves the old one into
  `history`. The per-round reviewer files (frames, `templates/verdict.schema.json`) and `PICKS.csv` stay as
  they are; verdicts.json is the merged, current state.

## 4. The window stop: the cut cannot reach outside the clean seconds

Run the command in SKILL.md section 3. `edit-decisions.json` is in seconds; add `--take-fps` with the measured
take rate only for a frame-based `selects.json` (check groups of like rate separately). Film 6 stopped a bad band edit this way.

- In `11-cut/edit-decisions.json` the outer `in/out` place the segment on the film.
  Check `source.in` plus the film frame count at speed and any declared `source.out`.
  Rounding the film boundaries can take the edit a frame beyond the written end.
  A freeze samples `source.at`. The exclusive end of a clean interval is already outside it.
- For `11-cut/selects.json` pass `--take-fps` to read `inFrame/outFrame`. For other shapes
  see `scripts/check_windows.py --help`. Use `--only` to identify nonstandard filenames.
- A missing verdict for a take, FAIL, an overrun or a range spanning two windows stops the
  build. `--edge 0.04` reserves film 6's end margin in seconds. Check the reported segment
  count against the cut. Code, archive and cards can legitimately have no take verdict.

## 5. The regeneration loop

- **regen-NN.json** (`09-takes/`) lists, per clip: `reason` (take-failed, no-take, new-still, new-still-ok), `why`, `add`
  (one clause appended to the prompt, naming what must stay fixed), `takes`, `length`, `wait`, and the
  **citation**: `note` (the note id from film-conform's response file, `12-notes/response-vNN.json`) or `verdict` (the take verdict it comes
  from). A clip that cites neither fails the check, so the generate-now page can always show why a take is
  regenerated.
- Use the highest numbered list. While it exists the generate-now page shows only its clips, kept takes
  collapsed below (film 4). After `regen_state.py --write`, send READY items only.
  Give `film-flow/scripts/make_flow_cards.py` that file with `--regen`. For Seedance select
  the corresponding shot rows for `film-seedance/scripts/build_web_pack.py --plan`. That
  flag reads a shot plan, not a regeneration file. Verify the final ids and waits after merging.
  A Seedance retry needs a lip-sync reason. A costly reshoot once left the same window hidden.
- For `new-still` give `film-stills` a repair card. The director runs it in Google Flow
  with Nano Banana 3 (checked 12 Dec 2026). No image jobs through MCP or connectors.
- **AWAITING REPAIR.** When the takes review fails a still (the fault is in the start frame, so every take
  inherits it), the clip is `new-still` and the file records `redoAt`, the time of that review. The still is
  AWAITING REPAIR until its file on disk is newer than `redoAt`; then it is REMADE, NOT RE-CHECKED until
  a reviewer has looked at it at full size and set `new-still-ok`. Only then does the clip run. Film 4's caution
  file held this rule; its redo time was set by takes review 1 on 25 Nov 2026 and moved forward by the check
  of the remade stills the same day (18 passed, 13 failed and waited for another card).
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
| `segment` | the cut's segment `id` or `n` | film-conform's cut |
| `master` | the segment's film seconds `[in, out)` | the cut |
| `take` | the take name | takes.json |
| `inSeconds`, `speed` | the placement; speed in the band 0.90 to 1.15 | the fit |
| `residualMs` | the worst residual of the fit, in milliseconds | the fit |
| `missed` | pins the take did not make (a seal that never closed) | the fit |
| `verdict` | pass, marginal, fail, not judged | by eye on the strip |
| `strip` | the mouth strip image in `12-notes/out/`, relative to the table | `take_sheets.py strip --crop` on the cut |
| `note` | what was seen, in words, with times | the judge |

```bash
python3 scripts/lip_table.py fit "$SCRATCH"/pins.json --out "$SCRATCH"/lipfit.json   # speed, in-point, worst residual
python3 scripts/lip_table.py check 12-notes/lip-table-v04.json --cut 11-cut/edit-decisions.json
```

- **The fit** (film 6): pins are syllable events of the line at their master times (vowel nuclei and the seals
  of m, b and p); the take-side events were found from a phonetic guide on the take's audio and refined on a
  mouth-opening track (a seal is a minimum of the mouth aperture measure at or under 0.027). One in-point and one speed
  from 0.90 to 1.15 (one segment 0.90 to 1.10) minimise the worst residual; a missing seal is a failed pin.
  `lip_table.py fit` does that search from measured times; measure the events as in `lip-sync.md` section 2.
- **The verdict is by eye, not by number.** Film 6's review page showed, per sung segment, a strip of every
  2nd frame of the cut cropped to the mouth, annotated with the master time, the word sung and the stem's waveform, and
  the verdict was given on it: closed lips on b, m and p, open on open vowels, still when nothing is sung. The
  residual stayed in the table "for reference". A take with a small residual can still read wrong, and the
  director judges what he sees.
- **Every sung segment has a row.** `check --cut` fails a sung segment (one with `sync` or `"sung": true`)
  that has no row, a judged row without a residual or a strip, and a speed outside the band. `--require-pass` also rejects fail and not judged.
  `fit` needs two measured events. Check its error fields before using a result.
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
