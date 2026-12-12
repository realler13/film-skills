# Naming and IDs

Every id is stable: once a file, prompt or review names it, it is never renumbered or renamed. Film 7's rule, stated
in its Codex note on a name change: no shot id or image file is ever renamed.

Every path on this page is in the folder standard `numbered-v1` (`layout.md`, sections 2 and 6). File and folder
names are lower-case kebab with no spaces and no non-ASCII characters (`check_layout.py` fails them), except the
upper-case names agents look for by name (README, AGENTS, CLAUDE, LAYOUT, HANDOFF, DECISIONS, MEDIA, SONG,
SHOT-LIST, CAST-AND-PROPS, MODEL-BOOK, BIBLE, SPEC, PLAN, FORMATS, FINAL, PRODUCTION-JOURNAL, CODEX-TASK-*,
FLOW-TASK, BOOK-REVIEW, SHEETS-*, FRAMES-*, TAKES-*, NOTES-*, CHECK-*, QC-*, FIX-LOG) and ids. Supplier downloads
keep the supplier's own name in `09-takes/<supplier>/out/raw/`.

## Shots

- `S010`, `S020` ... in steps of ten, in film order. Any letter prefix works (film 7 used `H010` to `H860`); keep one
  per film.
- A shot added later takes a free number between its neighbours (film 7's action pass added `H445`, `H513`,
  `H516`, `H593`, `H596`), so nothing moves. `check_shot_list.py` lists these as inserts.
- A cut shot keeps its id in the history; its frames go to its neighbours. Do not reuse its number.

## Setups

- `SU01`, `SU02` ... one per camera setup. A repeat is written `SU04 (repeat of S070)` in the shot table.
- A retired setup keeps its row in the setups table, marked "Retired (was ...)". The checker fails a shot that
  still uses it.

## Catalog ids

| Kind | Form | Examples (film 7) |
|---|---|---|
| Principal cast | `C01` to `C0N` | `C01` the idol; `C03-Y` an age variant |
| Measuring sheet | the next `C` number, `neverAttach` | `C06` paired height study |
| Extras | `X<group>-<n>`, or a letter for a crowd | `X06-1`; `X05-A`; a group lineup is the bare group id `X07` |
| Look sheets | `<cast id>-L<n>` | (film 7 had none: each turnaround carried its look) |
| Props | short upper-case mnemonics | `CUFF`, `POD`, `KBD` |
| Owner variant | `-<owner letter>` | `PHONE-S` (scientist), `PHONE-R` (negotiator) |
| State variant | its own entry with a suffix | `PIVOT-P` (display turned to portrait), `STICKS-J` (joined) |
| Sets | short upper-case mnemonics | `SERVER`, `WORK`, `SECHALL`, `GATEN` |
| Location bible groups | `L01` to `L0N`, one file each | `06-production/locations/02-union-lab.md` |
| Graphics layers | upper case | `HEAD`, `PANELS`, `RAIN` |

## Set wall views

`07-sheets/out/walls/<SET>-<N|E|S|W>.webp`, named by the direction the lens looks, from set centre. A set
sheet is 2 by 2 in reading order: North, East, South, West. Every prompt and review names the view the same way
("camera looks north"), so a reviewer can say "the lever is on the wrong side".

## Tries, picks and history

Counters are two digits, zero-padded, and only go up: tries `-rNN`, takes `-tNN`, versions `-vNN`, batches `bNN`,
rounds `regen-NN`. A pick is a row in the stage's `picks.json` (`PICKS.csv` for takes); a convenience name is a hard
link a tool makes, never a copy and never a move.

| What | Name |
|---|---|
| A sheet try | `07-sheets/out/tries/<id>-rNN.png` |
| The picked sheet | `07-sheets/out/<group>/<id>.png` (hard link; groups cast, looks, props, sets, walls, measure) |
| A replaced sheet | `07-sheets/out/prior/` keyed by its SHA-256 |
| A first-frame try | `08-frames/out/bNN/tries/<ID>-start-rNN.png` (end frames `<ID>-end-rNN.png`) |
| The current first frame | `08-frames/out/current/<ID>-start.png` (hard link to the pick) |
| A replaced first frame | `08-frames/out/pre/<ID>-pre-<pass>.png` (`-pre-action`, `-pre-step3`) |
| A take as downloaded | `09-takes/<supplier>/out/raw/<the supplier's file name>` |
| A take by id | `09-takes/<supplier>/out/<ID>-tNN.mp4` (hard link made by the ingest tool; mapping in `09-takes/takes.json`) |
| A cut | `11-cut/out/<slug>-rough-vNN.mp4`, `<slug>-cut-vNN.mp4`, `<slug>-base-vNN.mp4`; record `11-cut/cut-vNN.json` |
| A master | `13-final/master/out/<slug>-4k-master-vNN.mov`, `<slug>-4k-upload-vNN.mp4` |
| A Short | `14-shorts/out/<slug>-short-NN-<name>-9x16-vNN.mp4` |

A name someone has watched is never reused: the next version takes the next number.

Never `-pick2` copies: in film 7 every `*-pick2.png` was byte-identical to its base, so it looked like an alternative
and was not one. `attachments.py` refuses any `-pick2.` file.

## Reviews and prompts

Reviews go in the `reviews/` folder of the stage they judge, Codex tasks in that stage's `tasks/`, prompts in its
`prompts/`.

| What | Name |
|---|---|
| Claude's review of the written book | `06-production/reviews/BOOK-REVIEW.md` |
| Claude's sheet reviews | `07-sheets/reviews/SHEETS-rNN.md` (G5 looks for `SHEETS*.md`) |
| Claude's first-frame checks | `08-frames/reviews/FRAMES-bNN.md` (G6 looks for `FRAMES*.md`) |
| Fix rounds | `07-sheets/reviews/FIX-LOG.md`, `08-frames/reviews/FIX-LOG.md` |
| Take reviews | `09-takes/reviews/TAKES-rNN.md` |
| A Codex task | `07-sheets/tasks/CODEX-TASK-rNN.md`, `08-frames/tasks/CODEX-TASK-bNN.md`, `06-production/tasks/CODEX-TASK-<name>.md` |
| A sheet or still prompt | `07-sheets/prompts/<id>.md`, `08-frames/prompts/<ID>-start.md` ("Repair rNN" sections appended) |
| A video prompt | `09-takes/<supplier>/prompts/<ID>.md` |
| Crops behind a verdict | `07-sheets/out/crops-rNN/<group>_<item>_<detail>.jpg` (git-ignored) |
| The director's notes on a cut | `12-notes/NOTES-vNN.md`; Claude's checks `12-notes/CHECK-vNN.md` |

Film 7 named its folder `review-claude/` and its checks `<STAGE>-CHECK.md`; the standard puts each review in the
judged stage's `reviews/`, where the gate checker finds it.

## Story names and prompt names

A character has a story name (in the treatment, the bibles, the catalog `name`, the pages) and is described by look
in every image and video prompt. Names come back as lettering on the picture. `attachments.py` fails any prompt that
contains a cast or look entry's story name, or a measuring sheet's id. An entry whose name is generic and safe can
set `"nameInPrompts": true`.

## Frames and time

Frames zero-based at the project fps; OUT exclusive; master timecode from 00:00:00:00 as `HH:MM:SS:FF`; frame 0 is
sample 0 of the master. Each cut is tagged M (on a measured landmark, with its source `[S]` or `[W]`) or E
(editorial).
