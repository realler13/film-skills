---
name: film-stills
description: Produces a film's still images with an image model, usually by briefing Codex, in steps 5 and 6 of the director's process. Covers sheet rounds after gate G4 (cast turnarounds, a measuring sheet, props, sets with four wall views), Claude's full-size review rounds (SHA-256 integrity, side rules, PASS, FIX or REDO verdicts, a paste-ready Codex prompt), fix and follow-up rounds, the action pass, checkpoint C5, then first frames in batches of about 12 and checkpoint C6. Also the attachment order (place, blockout guide render, cast, look, props) and the camera gate, the still prompt, last frames as edits, one-change repairs, the strict hands-and-props check and file checks on every round. Use when asked to 'run the sheet round', 'review the Codex round', 'write the fix round', 'make the set sheets', 'action pass', 'make the first frames', 'write the Codex task', 'fix this still', 'make a last frame', 'check the hands', or 'the prop is wrong'.
---

# Film stills

Every generated take starts from a still, and a take can only be as good as its first frame: a fault in the still is
in every frame of every take made from it. This skill makes the stills: the reference sheets of cast, props and sets,
then the first frames (and last frames where needed). It does not write the bibles or the sheet prompts' source text
(`film-characters`), it does not set up the project or its gates (`film-project`), and it does not animate anything
(`film-motion`, `film-flow`, `film-seedance`).

**Standing rule (director, 11 Dec 2026, every project): the director makes the images himself in Google Flow.**
Claude writes the Flow cards (copy buttons, run order, attachments in order, save-as names) and reviews the
downloads. No image is generated through the Higgsfield MCP or any other MCP or connector; Higgsfield is used only
for video, and only for a job the director asked for and approved. Where this skill says an agent generates a
still, read it as a card the director runs in Flow. See the repository's `DECISIONS.md`.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `07-sheets/`
(`tasks/CODEX-TASK-rNN.md`, `tasks/jobs.json`, `prompts/<id>.md`, `picks.json`, `log.md`, `reviews/SHEETS-rNN.md`,
`reviews/FIX-LOG.md`, `out/`) and `08-frames/` (`tasks/CODEX-TASK-bNN.md`, `tasks/jobs-bNN.json`,
`prompts/<ID>-start.md` and `<ID>-end.md`, `picks.json`, `log.md`, `reviews/FRAMES-bNN.md`, `reviews/FIX-LOG.md`,
`out/`), and into the sheet fields of `06-production/catalog.json` and the still fields of
`06-production/shot-inputs.json`; never create new top-level folders; run check_layout.py before reporting done.
A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

**Blockouts.** Every place with a blockout (`06-production/blockouts/<L##>/`, built by `film-blockout`) has one
camera per shot that the director approves on the interactive locations page before any still of it is made. For
those shots: run the camera gate before the batch (`film-project/scripts/check_gates.py <project> --before-frames
<ids>`, which runs `check_cameras.py`); attach in the order place sheet, guide render, cast, look, props; paste the
layout lines that `codex_lines.py` writes to `08-frames/prompts/<ID>-blockout.md` (camera, each person's place,
facing and side, props for the setup), never retyped; and judge the still against the approved blockout: **a still
that disagrees with it is a REDO**, whatever else is right in it.

In the director's process (30 Nov 2026) these are steps 5 and 6: **Codex generates every character sheet, prop and
location; Claude checks; back and forth, with the bibles updated where the director decides; only then the first
frames.** Codex draws, Claude reviews and writes every prompt for the next round, the director decides.

Film 7 is the template for the rounds: 41 active cast sheets, 66 props, 30 sets with four wall views each,
twelve review stops over two days, an action pass, first frames in batches. Film 2 ("Please Approve") is the worked
example for prompts and edits; films 3 and 4 for the strict hands-and-props check. Wherever a character's name, hair
or wardrobe appears below it is an example, never a default. The prompt order is adapted from the Claudia MCP's
`build_prompt` tool and the Claudia kit (MIT, claudia.gallery).

Terms, all defined in `film-characters`: the **canon** is the character's fixed written description, whose
**identity text** is pasted into prompts and never reworded; the **cast sheet** (turnaround) and **look sheet** are
the reference images; the **bibles** hold every character, place and prop in words; the **never-list** is what no
image may show. A **round** is one batch of work for the drawing agent; a **pick** is the file chosen for an item; a
**try** is any output. A **take** is one generated clip.

The scripts need a shell with Python (and `uv` for the contact sheet); on claude.ai they are reference code and the
method in the text still applies.

## The order of work

1. **Gate G4 has passed**: `film-project`'s `scripts/check_gates.py --require G4`. The written package exists (bibles,
   catalog with every entry `pending`, shot rows with attachments in order), Claude has reviewed the written book for
   contradictions and missing entries, and the director has decided faces, casting and look. **No sheet before G4.**
2. **Round 1, the sheets**, in this order: the leads, the measuring sheet, the other cast, props, sets (each set as
   four wall views). A first pass of reference sheets.
3. **Claude's review round**: every sheet at full size against the bibles. Verdicts PASS, FIX, REDO.
4. **Codex fix round**: the book first, then every REDO remade and every FIX applied, from the review's own prompt.
5. **Check of the fix round, then a follow-up round** for what is still wrong, with the director's new decisions.
6. **The action pass**, when the first frames need actions the sheets do not cover yet: new sheets and new or changed
   shot rows, written once as data (film 7: 18 new sheets, 21 shot rows, 5 new shot IDs).
7. **Director checkpoint C5**: the sheets approved on the production page (`06-production/pages/PRODUCTION.html`), the answer recorded in `DECISIONS.md`.
8. **First frames in batches** of about 12, only for shots whose sheets passed (`check_gates.py --require G5`); the
   rest on a named hold list.
9. **Claude's batch review** (GO, FIX, REDO), repairs.
10. **Director checkpoint C6**: the board of first frames, batch by batch or once when every shot is done.

Steps 3 to 6 repeat until the sheets pass. Each step ends at a stop: nothing is made from an image that has not been
reviewed. The full description of every round, with film 7's numbers, is `references/rounds.md`.

**Why the books come first.** In film 7 the books were partly written after a first image pass, and the first review
found the early pictures' faults copied into every later image: the lead's band on the wrong wrist, a scientist with
two faces, a flipped door, two seasons, rain before the rain scene. A wall view that draws something the text does not
say is copied into every frame made from it. Fix it as text first.

**The book wins by default.** A sheet or still that departs from its bible is FIX or REDO. Only when the director
decides the picture is better (dated, in `DECISIONS.md`) is the book rewritten first, then the dependent prompts
rebuilt from data (`film-characters`). Film 7 kept one set as built and changed the book to match. This is a different
rule from "the image model follows the sheet over the text", which `film-characters` keeps under its own heading.

## Sheet rounds

The sheet prompt shapes (cast turnaround with four full-length views, three expressions and a detail; prop turnaround
on grey with every electronic surface blank; set sheet as four views, one per direction the lens looks; measuring
sheet) live in `film-characters` beside the bibles they paste from. This skill runs them:

- **One sheet per catalog entry.** One object per prop sheet. One set sheet per set, saved also as four wall files
  named by the direction the lens looks (`07-sheets/out/walls/<SET>-<N|E|S|W>.webp`). Each try is
  `07-sheets/out/tries/<id>-rNN.png`, the pick's convenience name `07-sheets/out/<group>/<id>.png` (groups: cast,
  looks, props, sets, walls, measure), the prompt `07-sheets/prompts/<id>.md`.
- **The measuring sheet is never an input.** Its ruler and numbers come back as lettering.
- **Look sheets** where a character changes costume; film 7 had none because each turnaround carried its one look.
- **A catalog entry** loses `pending` when its file exists; an entry that leaves the film is marked `retired`, never
  deleted. This skill writes the sheet's path and hash into the catalog; `film-characters` owns the entries.
- **Every job is appended to the job log** (`07-sheets/tasks/jobs.json`) when it is made: output, attachments in
  order, prompt.

## Review rounds

A reviewer who did not make the images opens every file at full size and judges it against the bibles and the
director's decisions, never against the maker's notes. Claude runs these on Opus, with Opus skeptics trying to
overturn each PASS and REDO and Fable giving the round's verdict (models: see film-workflows references/model-split.md). In film 7 the maker's own check passed a prop drawn on the wrong hand, and the first review
missed a mirrored side panel that the second found.

Save each sheet review as `07-sheets/reviews/SHEETS-rNN.md` and each first-frame review as
`08-frames/reviews/FRAMES-bNN.md`, with the crops in `07-sheets/out/crops-rNN/` or `08-frames/out/crops-bNN/`
(git-ignored, as every `out/` is): gates G5 and G6 in `film-project` look for `SHEETS*.md` and `FRAMES*.md` in those
`reviews/` folders. Film 7 kept its reviews in a folder of its own under other names; the standard ended that.

Film 7's twelve stops, in order: shot list verified; bibles review (266 items: 89 PASS, 110 FIX, 67 REDO, plus 22
contradictions in the book); first-frame review; page check (`film-books`); fix-round prompt; action pass; check of the
book step; check of the corrected sheets; approval check (APPROVE, FIX, REDO); follow-up prompt; name note; batch 01
check (13 GO, 6 FIX, 2 REDO). The table is in `references/review-doc.md`.

**Every review document has the same shape** (`references/review-doc.md`, `templates/review-round.md.tmpl`):

1. What was read and against what; "I edited or deleted no images"; "the maker's claims were not taken on trust".
2. **Integrity**: every file against the SHA-256 in its picks file; byte-identical files and files rewritten after
   registration named (`scripts/check_round.py`).
3. **Rules used**: the verdict words of this stop and the **side rules**, written out: a profile facing picture LEFT
   shows the person's LEFT side (facing picture right, their right side; film 7 had this backwards until 30 Nov
   2026); a raised palm with the thumb on picture right is a right hand; a hanging
   palm-forward hand with the thumb on picture right is a left hand. Hand and prop faults are REDO.
4. Verdict in one line, then a summary table `# | Item | Verdict | One-line reason` and the counts.
5. Per item: the fault in picture terms, a **crop at sensible zoom** (1.5x to 2x of the source pixels), and the
   **exact repair wording**: one change, "change nothing else", pointing at a reference view rather than a ratio.
6. **What may move on**: released, released with a condition, still held (with the sheet that blocks it), may go to
   video now, not yet.
7. A **paste-ready Codex prompt** in one fenced block, opening with a **director's-decisions block** (dated; it
   overrides the review), then numbered fixes, the next stage with the rules repeated, the hold list, and the
   stop-and-report point (`templates/codex-fix-round.md.tmpl`).

**Verdict words per stop**: PASS, FIX, REDO for the bibles and shots reviews; APPROVE, FIX, REDO for the approval of
sheets; GO, FIX, REDO for a batch of first frames. REDO on a hand or prop means the element is remade or edited before
the image is used, not always a whole new image.

## Checks before a round is accepted

Before a review reads a single picture, and again before any pick is used:

- **No byte-identical picks.** Film 7: every `-pick2` sheet was a copy of its base, so the "alternatives" were not
  alternatives; two plates were one file under two names. A deliberate reuse (a shot whose row asks for another
  shot's frame) is said in the row and allowed by name.
- **No missing files**: every pick, every try, every attachment a job names, every archived previous pick.
- **Nothing changed since it was reviewed**: each file's SHA-256 against the picks file, the jobs file's input hashes,
  and the hashes a review recorded.
- **Crops not blown up past the source.** Film 7: two frames cut from a wide were enlarged 2.93x and 3.33x (FIX);
  an output of 1672x941 enlarged 1.15x to 1920x1080 was fine.
- **Repair patches without seams.** Compare a repaired file with its kept previous version, pixel by pixel; look at
  the edge of the changed area with the contrast raised (film 7: a hand repair left a rectangular seam in wall tiles).
- **The reviewer's own repair wording re-read against the bible** before it is sent. Film 7: a remake wording put
  windows on the wrong wall and rotated a room; "three times as long" forced a light bar into the wrong orientation.
- **Two sheets of one object are never attached together.** Film 7's helmet prop sheet and the guard cast sheets
  showed different helmets and were both attached to three shots; the director made the cast sheets canon and the
  prop sheet was edited to match.

```bash
python3 scripts/check_round.py 08-frames/out/b01 --review 08-frames/reviews/FRAMES-b01.md --allow-dup H596
```

`check_round.py` walks a round folder and its picks file (and jobs file, when present; by default the stage's
`picks.json` and `tasks/jobs-<round>.json` or `tasks/jobs.json`, found from the round folder) and reports missing files,
changed hashes, byte-identical files, picks below a size floor (`--min`, default 1280x720) and enlargements past
`--max-scale`. A copy whose other names are all in `tries/`, `prior/`, `pre/` or a `-pre-` archive is a kept copy and is not
reported (`--all-dup` shows those too). The size floor suits frames; for a sheet round with small crops or odd sheet
sizes, set `--min` to what the round asked for. Exit 1 on any finding. Standard library only; `--help` gives both
picks shapes it reads. Seams, sides and wording are found by eye; the script only clears the ground.

## Picks, tries and the job log

- **Never overwrite a pick.** The previous pick is kept before the new one lands (`08-frames/out/pre/<ID>-pre-<pass>.png`;
  film 7 called it `still-tries/`) or kept by its digest (`07-sheets/out/prior/`). Every try is kept, numbered on
  from the last. Convenience names (`07-sheets/out/<group>/<id>.png`, `08-frames/out/current/<ID>-start.png`) are
  hard links a tool writes beside the target and renames into place.
- **One picks file per stage** (`07-sheets/picks.json`, `08-frames/picks.json`), updated each round: file, SHA-256,
  source try, archived previous pick, every try with its SHA-256, the visual check in words, the date and reviewer.
  It is the only record of a pick.
- **A job log** appended for every sheet and still job (`07-sheets/tasks/jobs.json`, `08-frames/tasks/jobs-bNN.json`;
  film 7: 186 jobs by 30 Nov). Codex's own notes of each round go in the stage's `log.md`.
- **A new round always uses new file names**; the earlier stills stay, because they are the only way back.
- Up to three tries; a try is the pick only if it passes every line of the check, never because it is "better than
  the old one". After three failed tries the item is HELD with the reason and the old pick stays.

## The action pass

A plan change as data: when the director changes what happens after the sheets exist, Claude writes **one data source
that generates three files**: the pass document with the paste-ready message for Codex
(`07-sheets/tasks/CODEX-TASK-action-<name>.md`), the new sheet jobs (`07-sheets/tasks/action-<name>-sheets.json`),
and the new and changed shot rows (`07-sheets/tasks/action-<name>-shot-rows.json`); the generator itself lives in
`tools/` (`templates/action-pass.md.tmpl`, `references/rounds.md` section 6). Its stills go to
`07-sheets/out/action-pass/`. New shots take IDs
between existing ones; nothing is renumbered. The canon text sits in the generator as constants pasted word for word.
The message names what Codex must not do, including any builder that would write old text back into a hand-edited
file. Film 7 grew from 85 to 90 shots this way without moving a lyric.

## First frames

- **Only for shots whose sheets passed**, in batches of about 12 (`b01`, `b02`, ...), each with its task
  (`08-frames/tasks/CODEX-TASK-bNN.md`), a jobs file (`08-frames/tasks/jobs-bNN.json`: attachments in order, prompt,
  the SHA-256 of every input), its rows in `08-frames/picks.json`, its section of `08-frames/log.md`, a contact sheet
  (`08-frames/out/bNN/contact-bNN.jpg`) and a gallery in `08-frames/pages/` (`film-books`). Tries are
  `08-frames/out/bNN/tries/<ID>-start-rNN.png`; the pick's convenience name is `08-frames/out/current/<ID>-start.png`
  (`<ID>-end.png` for an end frame); prompts are `08-frames/prompts/<ID>-start.md`.
- **The camera gate first**, for every shot whose place has a blockout: `check_gates.py <project> --before-frames
  <the batch's ids>` exits 0, and the pass is recorded in the batch task. A shot it blocks waits; it is never made
  "to see".
- **Attachments come from the shot data**, resolved by `film-project/scripts/attachments.py` in the fixed order: the
  place (the set's wall view), the guide render where the place has a blockout, the character sheet, the look sheet,
  then each prop. The blockout lines come from `codex_lines.py` (`08-frames/prompts/<ID>-blockout.md`). Never attached: the measuring
  sheet, a superseded sheet, a byte-identical alternate, a post proof, a sheet with a real flag or badge.
- **This skill writes the still fields** of each row of `shot-inputs.json` (the prompt, the pick, its hash, the status);
  `film-project` owns the rows and `film-motion` the `take` object.
- Codex checks every frame at full size before keeping it, then Claude's batch review, then C6.

### The first-frame prompt

> A cinematic film still: <framing, camera height in metres, what the lens looks toward>. <who and what, described by
> look, with the canon text pasted word for word>. The place follows the first image. <each attached object> is the
> one in the <n>th image. The picture fills the whole frame edge to edge. Shot on 35mm film, fine grain. No text, no
> letters, no logos.

Rules in every first-frame prompt, each from a film 7 fault:

- **Canon text pasted word for word**, from the bible; never paraphrased.
- **Every screen, panel and paper blank.** All lettering, numbers, feeds and interface are drawn in post
  (`film-graphics`).
- **Nothing wet before the scene says so**, and one season and one time of day for every exterior. Film 7 found wet
  glass and paving long before the rain frame, and winter trees beside summer leaves.
- **Hands named by picture side**, and every sided mark in picture terms (in a front view a mark on the left wrist is
  on picture right).
- **No names in prompts.** A story name comes back as lettering; describe each person by look.
- **Lips closed where there is no lip sync**; nobody mouths the song.
- No real flags, badges, grilles or product camera shapes.

The longer still prompt below (identity text, wardrobe text and the face-size rule) suits films with a performing
lead. Both shapes, a worked example and the rules learned from failures are in `references/prompt-shape.md`; fill-in
versions in `templates/still-prompt.md` and `templates/plate-prompt.md`.

## The still prompt (films with a performing lead)

One paragraph, in this order:

1. `A cinematic film still:` then the pose, **the framing with the face size**, the camera height, what is where.
2. `The place follows the first image.` (when a place is attached)
3. `<They are> the <person> on the reference sheet in the second image: the same face,` then **the identity text,
   once, word for word**.
4. `<They wear> exactly the outfit in the third image:` then **the look's wardrobe text, word for word**.
5. `One natural pose,` and the mood; the take follows the frame, so the mood is set here.
6. For a take that will sing or speak: `<Their> face is unblocked, nothing in front of <their> mouth, <their> lips
   closed or just parted.`
7. The light. The shot size. `The picture fills the whole frame edge to edge.` `Shot on 35mm film, fine grain.`
   `No text, no letters, no logos.`

The short list of rules (the long one, each with the still that taught it, is `references/prompt-shape.md` section 8):
identity text once, age as a number; sides in viewer terms; hands by picture side, the acting hand first; size by
placement in picture terms, never by a fraction; a clause the model ignores becomes a positive sentence beside the
thing it governs; a reference sheet lends its faults; face size is the main identity lever (eye corners at least
75 px apart at 1280x720); screens blank; a held device shows a real grip; one microphone per shot; camera height
written; every garment named; no designer, celebrity or character names.

Lint a prompt before a round (the Claudia MCP's `check_prompt` is one linter) and read each finding against the model
actually used.

## Attachment order, and what each image is for

| Position | Image | The prompt says |
|---|---|---|
| first | the place (a wall view, a set sheet, a plate) | "The place follows the first image." If it holds things that must not carry over: "nothing else comes from that picture". |
| second, with a blockout | the guide render of the shot's approved camera | the fixed guide sentence from `codex_lines.py`; the layout lines follow in words. Never the labelled card. |
| second | the character sheet | "the same face". Used only for face, hair and skin; its layout and background are not used. |
| third | the look sheet (when separate) | "exactly the outfit in the third image", then the wardrobe text. |
| then | each prop sheet | "The phone is the one in the fourth image:" then the prop's fixed text. |

With no place, the sheet moves to first and the ordinals change with it. An edit of an earlier try puts that try right
after the place (film 7). Attach the character sheet whenever the face may show, even small or from behind: a model
invents a face it has not been given. A reference is copied faithfully, **mistakes included**: fix the sheet first, or
overrule it in words.

Where the place has a blockout (`06-production/blockouts/<L##>/`), the guide render of the shot's camera goes right
after the place sheet and every later ordinal moves up by one; the prompt says what the guide is for ("the camera,
the walls and the positions follow the second image; nothing else comes from it") and gives the positions in words.
The rules, the fixed guide sentence and the per-shot lines are in `film-blockout` (references/codex-lines.md there).

## A last frame is an edit of the first

When a move must land somewhere, the last frame is made **from the shot's own first still** (attach it alone, keep
the camera, change only what the action changes). Two frames made separately do not share a camera, and a video
model joins them with a dissolve; it also morphs everything that differs, so an end frame changes one named thing.
**Never make an end frame from a failed start**; when a start is redone, its end is made again. A close-up of the
same moment is an edit of its wide. To continue an existing take, extract its frame instead of generating one:

```bash
ffmpeg -i TAKE.mp4 -vf "select=eq(n\,108)" -frames:v 1 08-frames/out/joins/S290-start.png   # source frame 108, counted from 0
```

Detail: `references/edits.md`, `templates/last-frame-prompt.md`.

## Repairs are one-change edits

A still that is nearly right is edited, not re-rolled: attach the still itself, name **one** change, list what stays,
end with "change nothing else" (`references/edits.md`, `templates/edit-prompt.md`):

> Edit this image and keep everything else exactly as it is: her face, hair, the streak on her right, the clip on her
> left, her clothes, the set, the light and the framing. Remove the thin headset microphone from her cheek and ear
> completely, so the stand microphone in front of her is her only microphone. Her lips are gently closed. The picture
> fills the whole frame edge to edge. No text, no letters, no logos.

The check for an edit is short: the one change happened and nothing else did (a pixel diff against the kept previous
file shows it). Never paint or patch a still by hand; fix the prompt or the input and make it again, then re-make
everything that was made from it.

## Checks, at full size

Every still at full size with enlarged crops of each hand, each sided mark and each prop (800 px across at the least;
a contact sheet is for the overview, never for the verdict). **Hands and props are never "fine for video"**: a hand
or prop fault is REDO. The six-step check, answered in the log for every try (`references/hands-and-props.md`):

1. **Count**: a thumb and four fingers on every hand; never more than two hands per person.
2. **Name the hand** from the thumb side and palm or back, by the side rules; check it against the prompt. In
   profile, facing picture left shows the LEFT side and facing picture right the RIGHT side; with a blockout, check
   it against the shot's `layout.json` words.
3. **Follow the arm** back to a body that can stand there; no limb passes into or through a solid object.
4. **The gesture**: would a person do it this way?
5. **The worn mark**: which wrist or digit, where, how many.
6. **The prop against its sheet**, side by side: outline first, then the parts. "Close" is wrong.

Where the place has a blockout, lay the still over its approved camera on the locations page (wipe, onion, blink):
walls and openings on the frame sides the guide shows, furniture distances, every person's place, side, facing and
hands, every prop where the setup puts it. Any disagreement is REDO.

Then identity against the sheet and adult beyond doubt; wardrobe word for word; framing as asked and a modesty check;
no lettering anywhere (keys, badges, vehicles, all four corners); no border; the size asked; continuity of every
recurring prop and hand; the shot's own checks. Before any take, a **props continuity check**: each prop cropped in
every still that shows it, beside its sheet; each difference FIX or NOTE (film 4: 19 fixes on 17 stills before a
credit was spent). The full list with the still that taught each line is `references/checks.md`.

**Scripts measure, a strong model looks.** Sizes, counts, hashes and enlargements by script (`check_round.py`,
`stills_status.py`); garment, side, hand and prop faults by eye, on Opus, at full size. Tolerances are
written before the round and are never stricter than their rule.

## The task file for a stills agent

A first round, or any round outside the review chain, starts from a task file that is complete on its own: what and
why, where everything is, the order, how each image is made (attachments in order, each prompt pasted as written, the
save path), the checks and the retry rule, a DO NOT list, what to return, the cost line, and the tables of items
(`references/task-file.md`, `templates/stills-task.md`). Later rounds are one paste block (`templates/round-paste.txt`)
or the prompt at the end of a review (`templates/codex-fix-round.md.tmpl`). "Pasted as written" has one exception:
when an image fails, the agent changes **a clause, not the prompt**, and logs the clause.

Never run a round through an MCP or connector image tool (`higgsfield-generate` included): the director runs the
cards in Google Flow and Claude reviews what he downloads (standing rule of 11 Dec 2026).

## What a round returns

1. The stage's `picks.json`, its `log.md` (per image: tool, tries, changed clause, what it shows, anything still
   wrong) and the job log entries in its `tasks/`.
2. A **labelled contact sheet** in the round's `out/`:
   `uv run --script scripts/contact_sheet.py 08-frames/out/b01/contact-b01.jpg 08-frames/out/b01/tries`.
3. The pages rebuilt by their builders (`film-books`; `06-production/pages/`, `07-sheets/pages/`, `08-frames/pages/`),
   so each item shows its new image beside the old, and their screenshots looked at (desktop and 390 px, light and
   dark).
4. `check_layout.py <film>` (`film-project`) run and clean.
5. A report at the stop the prompt names, with the SHA-256 of each file and what was checked.

The director decides from pictures: send the sheet and the page, not a description of them.

## Spending

- **Codex sheet and still rounds run on the director's subscription.** The task says "runs on the director's
  subscription, no cost limit" and carries no dollar estimate, cap or stop line (the director's rule since 29 Nov
  2026). What he approves is the **scope**, before the round: round 1 after C4 (which sheets, about how many), the
  first-frame batches after C5 (which shots, about how many outputs). Record both in `DECISIONS.md`.
- **A route billed per image** (an API, the kit with a paid model, a paid connector) needs an explicit yes with the
  count and the price before the first image. Dated note: about $0.13 a still at high quality for GPT Image 2.6 at
  list price (November 2026; re-check before quoting). With the kit, `--dry-run` first, then `--max-usd`
  (`references/kit-frames.md`).
- No video credit is spent in a stills round; the take plan and its yes are C7 (`film-motion`).

## Real people

A still is where a likeness is created, so the rules bite here first (full statement in `film-characters` and
`film-director`):

- **No likeness of a real person without their written consent** (or the estate's). No face sheet from photographs
  of a real person, and no such photograph attached, without it.
- **Never fabricate archive.** No generated "photograph", "document" or "newsreel frame" shown as record; no added
  grain, date stamps or channel marks to make one pass. A stand-in must look like, and be labelled as, an
  illustration or reconstruction, with a provenance value in the data (`film-text` draws the label from it).
- No real person's name, face or voice on an invented character; no celebrity names in prompts; no real flags or
  badges.
- Adults only, unmistakably; no sexualised framing. If a provider blocks a frame, stop and tell the director; never
  reword to get past a safety check.

## Files in this skill

| File | Read it when |
|---|---|
| `references/rounds.md` | running sheet rounds, the review and fix rounds, the follow-up, the action pass, first-frame batches; film 7's numbers |
| `references/review-doc.md` | writing a review: the twelve stops, the document shape, verdict words, side rules, crops, repair wording, a de-named excerpt |
| `references/task-file.md` | writing the task for a stills agent, first round or a repair round |
| `references/prompt-shape.md` | writing or reviewing a still prompt; film 7's first-frame shape; the rules learned from failures |
| `references/edits.md` | making a last frame, a close-up from a wide, or a repair |
| `references/checks.md` | checking stills, or a still keeps failing the same way |
| `references/hands-and-props.md` | every review of a still with a hand or a prop; the props continuity check |
| `references/kit-frames.md` | making stills from the command line with the Claudia kit, with a spending cap |
| `templates/review-round.md.tmpl` | the review document of any stop |
| `templates/codex-fix-round.md.tmpl` | the paste-ready prompt at the end of a review: fix round, follow-up, next batch |
| `templates/action-pass.md.tmpl` | the generated pass document of an action pass |
| `templates/` (older) | `stills-task.md`, `still-prompt.md`, `plate-prompt.md`, `last-frame-prompt.md`, `edit-prompt.md`, `stills-log.md`, `round-paste.txt` |
| `scripts/check_round.py` | file checks on a round: missing, changed, byte-identical, too small, blown up (`--help`) |
| `scripts/stills_status.py` | which stills of a data file exist, their size, what is missing (`--help`) |
| `scripts/contact_sheet.py` | a labelled grid of stills (`--help`; uv with Pillow) |

## Related skills

- `film-project`: the folder standard (`references/layout.md`, `check_layout.py`), the gates (G4 before any sheet),
  `check_gates.py` (with `--before-frames`), `attachments.py`, the catalog, the shot rows.
- `film-blockout`: the blockouts, the director's camera approval, `codex_lines.py` and the camera gate.
- `film-characters`: the canon, the bibles of characters, places and props, the sheet prompt templates, consent; the
  bibles are updated there after the director approves a change.
- `film-books`: the production page, the galleries of sheets and first frames, the page check.
- `film-workflows`: Codex as the drawing agent, Opus for stills checks, exclusive folders, the handoff file.
- `film-director`: checkpoints C5 and C6, `DECISIONS.md`, the routing of notes on stills.
- `film-motion`, `film-flow`, `film-seedance`: what happens to a first frame next.
- `film-takes`: reviewing the takes, which is where a weak still is found out.
- `film-graphics`: everything left blank in the stills (screens, lettering, rain) is drawn there.
- `film-flow`: the card format the director runs in Google Flow, for stills as for takes.
