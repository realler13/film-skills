# Rounds: sheet rounds, review rounds, fix and follow-up rounds, the action pass, first-frame batches

How the images of steps 5 and 6 of the director's process are made: Codex draws every sheet, prop and set, Claude
checks each round at full size, the books are updated where the director decides, and only then are the first frames
made. The worked example is film 7, the template film, read from its project files on 30 November 2026.
Counts are film 7's and are a reference for depth, not a quota. Film 7 predates the folder standard; every path below
is its home in the standard (`film-project`, `references/layout.md`), with film 7's own name in brackets where it
helps to find the old files. Sheet rounds work in `07-sheets/`, first frames in `08-frames/`; never a new top-level
folder.

## Contents

1. Before round 1: the gate
2. Round 1: the sheets
3. The review round
4. The fix round
5. The follow-up round
6. The action pass
7. Director checkpoint C5
8. First frames in batches
9. Director checkpoint C6
10. Picks, tries, prior files and the job log
11. Scope and spending
12. Film 7 in numbers

## 1. Before round 1: the gate

No sheet is drawn before gate G4 has passed (`film-project`: `check_gates.py --require G4`). G4 means the written
package exists and has been checked: treatment, research, cues, shot list, the character, location and props bibles
(`film-characters`), the catalog with every cast, prop, set and graphics entry marked `pending`, and the shot rows
with their attachments in order. G4 also holds two items that are not image rounds:

- Claude's review of the **written** book for contradictions and missing entries, before any image exists.
- The director's decisions on faces, casting and look, recorded with their date.

Why this order: in film 7 the books were partly written after a first image pass, and the first review found the
faults of those early pictures copied into every later one (the cuff on the wrong wrist, the scientist with two
faces, a flipped door, a second season, rain too early). Film 7's first image review also listed 22 contradictions
inside the written book itself. Both are cheaper to fix as text.

## 2. Round 1: the sheets

Codex makes one sheet per catalog entry, in this order:

1. **The leads.** Every later image inherits them.
2. **The measuring sheet**: the leads side by side on one baseline, hands open and empty, for heights only. It is
   **never attached** to a still: its ruler and numbers come back as lettering (film 7's first measuring sheet also
   had a ruler that skipped 70). The ruler is added and registered by script, not generated.
3. **The other cast**: extras by group, each with its own sheet; a group lineup as its own sheet; an age variant as its
   own entry.
4. **Props**: one object per sheet, turnaround on grey, all electronic surfaces blank.
5. **Sets**: one sheet per set with four wall views, one per direction the lens looks (north, east, south, west),
   saved also as four wall files (`07-sheets/out/walls/<SET>-<N|E|S|W>.webp`). Film 7: 30 sets, 124 wall files.
   Where the place has a blockout (`06-production/blockouts/<L##>/`, plan views approved by the director), the set
   sheet follows its plan (`film-blockout`).

The sheet prompt shapes (cast turnaround, prop turnaround, set sheet, measuring sheet) live in `film-characters`,
with the bibles they are pasted from. Each sheet prompt is pasted as written (one file per sheet in
`07-sheets/prompts/<id>.md`), the round's task is `07-sheets/tasks/CODEX-TASK-rNN.md`, and each job is appended to the
job log (section 10). A catalog entry loses `pending` only when its file exists; an entry that leaves the film is marked
`retired`, never deleted.

**Look sheets.** Film 7 had none: each cast turnaround carried its one look (four full-length views, three
expressions, one detail). A character who changes costume needs a look sheet per outfit (the older films made them).

The round ends with a **stop**: Claude reviews before anything is made from these sheets.

## 3. The review round

A reviewer who did not make the images opens every file at full size, crops every doubtful spot, and judges it
against the books and the director's decisions, not against the maker's notes. Claude does this on Opus
(see film-workflows references/model-split.md: frame checks on Opus, the round's verdict on Fable). The maker's claims are read and not trusted: in film 7
Codex's own check passed a cuff drawn on a right hand because it applied the hanging-hand side rule to a raised palm.

Before reading a single picture, run the file checks (`scripts/check_round.py`, section "Checks before a round is
accepted" in SKILL.md). Then write the review document in the fixed shape (`references/review-doc.md`,
`templates/review-round.md.tmpl`). Film 7's first review covered 266 sheets, plates and stills with about 410 crops:
89 PASS, 110 FIX, 67 REDO, plus a table of missing sheets.

The verdict on a sheet that departs from its bible is FIX or REDO: **the book wins by default**. Only when the
director decides the picture is better is the book changed first, with the date, and the prompts that depend on it
rebuilt from data (`film-characters`). Film 7: the security lobby was drawn as a square room of about 5 m against
the book's long corridor; the director kept the picture, the book was rewritten to match, and one edit followed.

## 4. The fix round

The review ends with a paste-ready Codex prompt; the fix round is what Codex does with it
(`templates/codex-fix-round.md.tmpl`). Its shape, from film 7's first fix round:

1. **Read first**, in full: the review documents, where the crops are.
2. **The director's decisions**, numbered and dated. They override the reports where the two differ.
3. **Steps in order, each finished, logged and reported before the next**: the book (resolve every contradiction,
   add every missing entry), the sheets (every REDO remade, every FIX applied, starting with those that shots depend
   on), the first frames that already exist, the action pass if one is coming, then the pages and the take book
   rebuilt by their builders.
4. **House rules**: one change per edit, keep the tries, log each with its SHA-256, check at full size before
   replacing a file, no names in image prompts, commit text and code by name (never the images, never `git add -A`),
   "the stills run on the director's subscription, no cost limit".

Codex reports at the end of each step in the stage's log, `07-sheets/log.md` (film 7: `fix-round/LOG.md`, a
decisions table and one section per step); Claude keeps the list of one-change fixes in
`07-sheets/reviews/FIX-LOG.md`. Film 7's fix round published 142 images (102 cast, prop and set references, 19 camera backdrops,
16 action-pass references, 5 face crops) with 230 source and revision images in its stills log.

**The check after the fix round** is a review round again, smaller: every corrected sheet against the hash in its
picks file and against the fault it was meant to fix. Film 7's check of 53 corrected sheets found that most were
fixed and that the two sheets carrying the film's key prop were still wrong (the band on a right hand; a mirrored side
panel). Side panels are where mirror faults hide: check each profile against the side rule, not against the front.

## 5. The follow-up round

What is left after the fix-round check goes into a short follow-up: the director's new decisions, a numbered list of
one-change edits with their exact wording, an optional list, then **what may start now** and **what is held**
(film 7: first frames for every shot that used only approved sheets, with a named hold list of shots waiting for a
sheet). The follow-up ends with two stop-and-report points: after the fixes (with the new SHA-256 of each file) and
after the first batch of first frames.

A decision that renames something (film 7 gave the lead a name on 30 Nov) goes through the **builders**: change the
source of each generated document and rebuild; never hand-edit a generated file, never rename a shot ID or an image
file, and keep every name out of image and video prompts.

## 6. The action pass

A plan change written as data. When the director changes what happens in a stretch of the film after the book and
sheets exist, Claude writes one data source, read by a generator in `tools/`, that generates three outputs
(`templates/action-pass.md.tmpl`), all in `07-sheets/tasks/` (stills of the pass in `07-sheets/out/action-pass/`):

- the pass document, `CODEX-TASK-action-<name>.md`: the paste-ready message for Codex, what changed and why, every
  new sheet prompt, every shot with its still and video prompts and post note;
- the new sheet jobs, `action-<name>-sheets.json`, in the job-log shape;
- the new and changed shot rows, `action-<name>-shot-rows.json`, in the shot-inputs shape (merged into
  `06-production/shot-inputs.json`).

Film 7's action pass: 18 new sheet jobs (a remake, a redo of the measuring sheet, a lineup, four guards, 8 props,
3 sets), 21 shot rows, of which 5 were new shot IDs slotted between existing ones (H445, H513, H516, H593, H596), so
nothing was renumbered. The film went from 85 to 90 shots without moving a lyric. The canon text is held as constants
in the generator and pasted word for word; the generator refuses a video prompt outside 60 to 140 words.

The pass message names what Codex must not do (film 7: write over a pick without moving it first; generate any
letter, word, number or glyph; put a weapon in a hand; run the video tool; touch the WAV; re-run a builder that would
write old text back into the shot list). The pass is merged into the shot data by Codex, keeping each old prompt in
the row's history, and the pages are rebuilt.

## 7. Director checkpoint C5

After the action-pass sheets and the last fixes, the director approves the sheets on the production page (film 7:
ten approval sheets shown together). Claude's approval check reads APPROVE, FIX or REDO per sheet. The answer is
recorded verbatim in `DECISIONS.md` (`film-director`). Film 7: 7 of 10 approval sheets and 8 of 9 listed fixes passed;
the rest went into the follow-up.

After C5, ask the director to approve the scope of the first-frame rounds (which shots, about how many outputs).
Where places have blockouts, the director's camera review on the locations page (`film-blockout`) comes here too,
before the first batch of those places.

## 8. First frames in batches

- **Only for shots whose sheets passed** and, where the place has a blockout, whose camera the director approved.
  Every other shot is on a hold list, named with the sheet or the camera that blocks it. Before each batch:
  `film-project/scripts/check_gates.py <project> --before-frames <ids>` (it runs film-blockout's `check_cameras.py`);
  record the pass in the batch task.
- **Batches of about 12** (`b01`, `b02`, ...; film 7: `batch-01`, `batch-02`), each with its task
  (`08-frames/tasks/CODEX-TASK-bNN.md`), its jobs file (`08-frames/tasks/jobs-bNN.json`: attachments in order and
  prompt per shot, the SHA-256 of every input), its rows in `08-frames/picks.json`, its section of `08-frames/log.md`,
  a contact sheet (`08-frames/out/bNN/contact-bNN.jpg`) and a gallery in `08-frames/pages/`. Tries go to
  `08-frames/out/bNN/tries/<ID>-start-rNN.png`, the pick's hard link to `08-frames/out/current/<ID>-start.png`.
- **Attachments come from the shot data**, resolved by `film-project/scripts/attachments.py` in the fixed order
  place, guide render (where the place has a blockout), character sheet, look sheet, props. The guide comes with the
  fixed guide sentence, and the prompt pastes the layout lines and the setup's prop coordinates from
  `08-frames/prompts/<ID>-blockout.md` (`codex_lines.py --write`), never retyped. Shots that share a camera are made
  in the order `codex_lines.py` gives ("Make after").
  Never attach the measuring sheet, a superseded sheet, a byte-identical alternate, a post proof, or two sheets of one
  object that disagree.
- The prompt shape is in SKILL.md ("The first-frame prompt").
- **The batch check includes the blockout.** A still that disagrees with its approved blockout (a wall or opening on
  the wrong side, a person in another place or facing, the wrong side to camera, a prop off its setup position) is
  REDO, whatever else is right in it.
- **A frame of another frame.** A close-up cut from a wide is an edit or a crop of the wide. A crop enlarged far past
  its source is a FIX (film 7: two crops enlarged 2.93x and 3.33x; an output of 1672x941 enlarged 1.15x to 1920x1080
  was fine).
- **A reused frame** (a shot whose row asks for another shot's still) is a deliberate byte-identical copy: say so in
  the row, and pass it to the duplicate check as allowed.
- Codex checks every frame itself at full size before keeping it, redoes what fails, and after three failed tries
  keeps the best, marks the shot HELD with the reason, and moves on.

Film 7, batch 01: 11 timed shots and 1 insert plate, 17 still outputs. Claude's batch check: 13 GO, 6 FIX, 2 REDO, a
release list, a hold list, and the next Codex prompt. On 30 Nov the director chose to review the film once with every
shot done, so the prompt after batch 01 asked for all remaining first frames in batches of about 12 without stopping
between them, then one report and a rebuilt page.

## 9. Director checkpoint C6

The board of first frames: the director reviews them on the production page or the gallery, batch by batch or once
when every shot is done (his choice, recorded in `DECISIONS.md`). Claude's batch check comes first; the director
decides from the pictures. A shot moves to the video step (`film-motion`) only with a GO from Claude and the
director's yes.

## 10. Picks, tries, prior files and the job log

- **Never overwrite a pick.** Before a new pick lands, the old file is kept under a name that says why
  (`08-frames/out/pre/<ID>-pre-<pass>.png`; film 7: `still-tries/`) or by its digest (`07-sheets/out/prior/`). Hard links make this sharper: writing
  into an existing path rewrites every name of that file.
- **Every try is kept**, numbered on from the last try on disk.
- **The picks file** of each stage (`07-sheets/picks.json`, `08-frames/picks.json`), updated every round, records, for each item: the file, its SHA-256, the source try, the archived previous
  pick, every try with its SHA-256, and the visual check in words. A pick is installed by a script that keeps the
  previous file under its digest.
- **The job log** (`07-sheets/tasks/jobs.json` and `08-frames/tasks/jobs-bNN.json`; film 7: `generation.json`, 186
  jobs by 30 Nov) gets one entry per sheet or still job when it is made: the output, the attachments in order, the prompt. It is appended, never rewritten.
- **The catalog** records each sheet's path and hash once it is approved (`film-project` owns the catalog's shape;
  this skill writes the sheet fields).

## 11. Scope and spending

Codex sheet and still rounds run on the director's subscription. Their task files say "runs on the director's
subscription, no cost limit" and carry no dollar estimate, cap or stop line (the director's standing rule since 29 Nov
2026). What the director approves is the **scope**, before the round: round 1 after G4 and C4, the first-frame batches
after C5. A route that bills per image (an API, a paid kit run, a paid connector) needs an explicit yes with a number
before the first image; see "Spending" in SKILL.md and `references/kit-frames.md`.

## 12. Film 7 in numbers (30 Nov 2026)

| Item | Count |
|---|---|
| Shots | 90 (85 before the action pass) |
| Cast sheets | 46 entries: 41 active, 5 retired |
| Props | 67 entries: 66 active, 1 retired |
| Sets | 31 entries: 30 active, 1 retired; 4 views each, 124 wall files |
| First-pass reference sheets | 28 |
| Sheet and still jobs logged | 186 |
| Bibles review | 266 items: 89 PASS, 110 FIX, 67 REDO; 22 contradictions in the written book |
| First-frame review (before the fix round) | 85 frames: 32 FIX, 32 REDO |
| Fix round | 142 published images, 230 images in its stills log |
| Action pass | 18 new sheet jobs, 21 shot rows, 5 new shot IDs |
| Approval check | 7 of 10 sheets, 8 of 9 fixes pass |
| Batch 01 | 11 shots and 1 insert plate, 17 outputs; 13 GO, 6 FIX, 2 REDO |
