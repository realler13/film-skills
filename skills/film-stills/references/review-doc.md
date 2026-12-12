# The review document

Every Claude review of a stills round has the same shape, so the director can read any of them in the same order and
the next round can start from its last block. The shape is film 7's: ten review documents and Codex prompts
over two days, from the bibles review to the batch 01 check. Fill-in version: `templates/review-round.md.tmpl`.

## Contents

1. The twelve review stops of film 7
2. The shape, section by section
3. Verdict words
4. The side rules
5. Crops
6. Repair wording
7. What may move on
8. The paste-ready prompt
9. A de-named excerpt

## 1. The twelve review stops of film 7

In order, 29 and 30 November 2026. Not every stop is an image review; the list is the rhythm a film of this size
needs between the written book and the video step.

| # | Stop | What was checked | Verdict words | Result |
|---|---|---|---|---|
| 1 | Shot list verified | the plan's text, by its checker script | pass/fail | all checks pass |
| 2 | Bibles review | 266 sheets, plates and stills at full size, about 410 crops, against treatment, shot list and book | PASS / FIX / REDO | 89 PASS, 110 FIX, 67 REDO; 22 contradictions in the written book; a table of missing sheets |
| 3 | First-frame review | 85 frames against their shot row, inputs, video prompt and book, with an "on screen against book" check per character, prop and place | PASS / FIX / REDO | 32 FIX, 32 REDO; decisions the director has to make first |
| 4 | Page check | links, anchors, images, autoplay, page weight, renders at two widths | findings | owned by `film-books` |
| 5 | Fix round prompt | the director's four decisions, then the steps book, sheets, first frames, action pass, pages | (a Codex prompt) | sent |
| 6 | Action pass | the director's change of story, as data | (a Codex prompt) | sent |
| 7 | Step 1 check | the book against the 22 contradictions and the missing list | resolved / not | all resolved in text; stale wording left in the shot list |
| 8 | Step 2 sheets check | 53 corrected sheets, SHA-256 against the picks file | fixed / not | the key prop drawn on the wrong hand; a mirrored side panel |
| 9 | Step 2 approval check | 10 approval sheets and a 9-item fix list | APPROVE / FIX / REDO | 7 of 10 and 8 of 9 pass; a hold list |
| 10 | Follow-up prompt | the director's decisions, the fixes, first frames for approved-only shots | (a Codex prompt) | sent |
| 11 | Name note | a rename through the builders, not by hand | (a Codex note) | sent |
| 12 | Batch 01 check | 5 repaired sheets (pixel diff against the kept previous files) and 11 first frames | GO / FIX / REDO | 13 GO, 6 FIX, 2 REDO; release and hold lists; the next prompt |

Stop 4 belongs to `film-books`. The review of the written book (a G4 item in `film-project`) comes before stop 2 in a
new film, so that stop 2 judges pictures and not text.

## 2. The shape, section by section

Where it is saved: `07-sheets/reviews/SHEETS-rNN.md` for sheets and `08-frames/reviews/FRAMES-bNN.md` for first
frames, crops in `07-sheets/out/crops-rNN/` or `08-frames/out/crops-bNN/` (not committed, as every `out/` is). A
review subagent writes only its one report into the `reviews/` folder of the stage it judges. Gates G5 and G6
(`film-project`) look for `SHEETS*.md` and `FRAMES*.md` in those folders.

1. **Title** with the stage and the date.
2. **What was read, against what.** One paragraph: "Read-only check of ...", exactly which files were opened at full
   size, which documents they were judged against, where the crops are, "I edited or deleted no images", and "the
   maker's claims were not taken on trust".
3. **File integrity.** Every file against the SHA-256 in its picks file; byte-identical files named; files rewritten
   after their registration named. Run `scripts/check_round.py` and paste its result in words.
4. **Rules used.** The verdict words of this stop and what each means; the side rules (section 4); "hands and props
   faults are REDO, never fine for video".
5. **Verdict in one line**, then a summary table: `# | Item | Verdict | One-line reason`, and the counts.
6. **Per-item sections or tables**: `Item | Verdict | Faults (where, crop name) | Repair`. The repair is the exact
   one-change edit wording or the remake prompt.
7. **Counts** by group (cast, extras, props, interior sets, exterior sets, plates, shot stills).
8. **What may move on** (section 7).
9. **The paste-ready prompt** for the next round, in one fenced block (section 8).

Reviews in film 7 also checked, where relevant: that the hold list of the previous prompt was respected (nothing held
was made), that every job followed the attachment order and never used the measuring sheet, that no frame has a
border, and the output size and any enlargement.

## 3. Verdict words

Use the vocabulary of the stop, and define it at the top of the document:

| Stop | Words | Meaning |
|---|---|---|
| Bibles and shots reviews | PASS / FIX / REDO | usable as it is / one targeted edit, wording given / remake, prompt given |
| Approval of sheets | APPROVE / FIX / REDO | the director can approve it / one edit first / remake |
| A batch of first frames | GO / FIX / REDO | can move on / an edit first / remake or edit the faulty element |

REDO on a hand or a prop does not always mean a whole new image: it means the element is remade or edited before the
image is used. A FIX may be marked with its kind: FIX (plate), FIX (resolution), FIX (decision) when the director must
choose between two sheets. Hand and prop faults are always REDO.

## 4. The side rules

Written in every review, because the maker and the reviewer both got them wrong once:

- A profile facing **picture left** shows the person's **left** side; facing picture right, their **right** side.
  Test it: stand facing east with the camera to your south; it sees your right side, and you face picture right.
  Film 7's reviews had this backwards until 30 Nov 2026 (film-blockout references/lessons.md). Where the shot has
  a blockout, take the side from its `layout.json` words, not from memory.
- A **raised** open hand, palm to the camera, thumb on picture right, is a **right** hand.
- A **hanging** hand, palm forward, thumb on picture right, is a **left** hand.
- In a front view, a mark on the person's left wrist is on **picture right**.

Film 7: the maker applied the hanging-hand rule to a raised palm and drew the band on a right hand on the prop sheet;
the lead's own cast sheet carried the band on the wrong wrist in one profile, and the first review missed it too.
Mirrored side panels are the usual cause. Mirroring a panel is safe only where nothing sided shows (no badge,
buttoning, tie, pocket or worn mark).

## 5. Crops

- One crop per doubtful spot, named `<group>_<item>_<detail>` and kept beside the review, not committed.
- At sensible zoom: 1.5x to 2x of the source pixels for a sheet; enough to show the fault, never a blow-up so large
  that it invents one. Measure with numbers where you can (pixel heights, a sampled colour against the book's value).
- For a repair, compare against the kept previous file pixel by pixel and say how large the changed area is (film 7:
  "only a 31 x 69 px area changed").

## 6. Repair wording

- One change per edit, ending "change nothing else".
- Point at a reference view, not a ratio: "exactly as it appears in the side view of the escort sheet", not "three
  times as long". In film 7 the reviewer's own "three times as long" forced a light bar into the wrong orientation,
  and a remake wording that put windows on the wrong wall rotated a room.
- **Re-read your own wording against the bible before sending it.** A reviewer's repair wording is a prompt and can be
  wrong.
- Name hands and sides by picture side and by anatomy together.
- Never ask for a name, a word or a number to be drawn.

## 7. What may move on

Four lists, each with shot IDs:

- **Released**, because their sheets are fixed and checked.
- **Released with a condition** (a decision to be made, or an attachment to leave out for now).
- **Still held**, each with the sheet or fix that blocks it.
- **May go to video now**, and **not yet**.

## 8. The paste-ready prompt

One fenced block the director pastes whole into Codex (`templates/codex-fix-round.md.tmpl`):

1. The project and the review it answers; what passed ("13 items pass; do only the items below").
2. The house rules: one change per edit, keep the tries, log each with its SHA-256, check at full size against the
   sheet before replacing a file, no names in any image prompt, "the stills run on the director's subscription, no
   cost limit", commit text and code by name, never the images, never `git add -A`.
3. **THE DIRECTOR'S DECISIONS** with their date. They override the review where the two differ.
4. Numbered fixes: the file, which view, what to attach, the exact edit wording in quotes, and a "Check:" line.
5. The next stage: what to make, in what order, the rules repeated (attachment order, picture sides, blank screens,
   nothing wet before the scene, one season), the hold list, what is already passed and must not be remade.
6. The stop-and-report point and what the report must contain (the SHA-256 of each file, a table of shots with what
   was checked and PASS or HELD).

## 9. A de-named excerpt

From film 7's batch 01 check (30 Nov 2026), reduced. The lead's name is replaced, and the file names are given as
they would be under the folder standard.

> **File integrity.** All five sheets and all eleven shot picks, plus the insert plate, match the SHA-256 values in
> their picks file. `08-frames/out/current/H596-start.png` and `08-frames/out/current/H320-start.png` are the same
> bytes (`5cd661b2...`).
>
> **Rules used.** A fault in a hand or a prop is REDO, never "fine for video". REDO means the element must be remade
> or edited before the still is used. It does not always mean a whole new image. FIX covers set, plate, resolution and
> book faults. GO means it can move on.

| # | Item | Verdict | One-line reason |
|---|---|---|---|
| S1 | X06-3 rear holster | **GO** | Closed black holster on picture right; only a 31 x 69 px area changed |
| S2a | GATEN van roof bars | **REDO (prop)** | The bars now run lengthwise along each roof. On the escort sheet the bar runs across the roof, so a side view shows it end-on and short |
| S6 | HELMET sheet against the guard cast sheets | **FIX (decision)** | The two sheets show different helmets, and both are attached together in three shots |
| F1 | H010 | **REDO (prop)** | The phone has no earpiece slot and has four side buttons. The phone sheet has the slot and no buttons |
| F3 | H270 | **GO** | The lead drawn; band on picture right; hands sound; panes blank |
| F5 | H330 | **FIX (resolution)** | Correct crop of H320, but the source area is 656 x 369 px blown up 2.93x |
| F6 | H340 | **FIX (plate)** | Hands, face and helmet are good. The hand-repair patch leaves a hard rectangular seam in the wall tiles |
| F10 | H596 | **GO** | Byte-identical reuse of H320, which is exactly what its shot row asks for |

> **Counts: 13 GO, 6 FIX, 2 REDO.**
>
> **HOLD list respected.** None of the twelve held shots was made.
>
> **Attachment order.** Every job puts the place first, then the cast sheet, then the earlier try (where there is
> one), then the props. The measuring sheet was not used.

The helmet row is the rule "two sheets of one object are never attached together" found in practice: the director
made the guard cast sheets canon and the prop sheet was edited to match.
