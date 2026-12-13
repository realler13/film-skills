# Keeping the package consistent

How film 7 kept 137 book entries, 90 shots and twelve review stops in agreement, and the rules the faults left.

## 1. One source per kind of fact

Use `film-project` section 5 for file ownership and `references/package.md` for the outputs.
Reconcile the shot frames with `SHOT-LIST.md` and the master hash with `CUES.md`. Keep research
in `RESEARCH.md`. A second hand-maintained copy can diverge from the pages.

## 2. Generated files are never edited by hand

- `MODEL-BOOK.md`, every page in a `pages/` folder and the take book say so on their first line.
  `build_model_book.py --check` and the G4 check fail a book that differs from its catalog.
- A change goes into the source, then the builder runs, then the outputs are grepped for the old wording. Film 7's
  name change went into each builder's source, then a rebuild; the handoff noted the change.
- A builder that writes back into a hand-edited file is a trap: a builder on film 7 would have overwritten
  the shot list with old actions, and the action pass forbade running it. Mark such a builder "do not re-run" in
  `CLAUDE.md` traps.
- Check for old names, actions and pronouns. Four cards still named a sheet removed from the inputs.

## 3. Every image is hashed

- Each catalog entry records its sheet's `sha256`; each shot row records its first frame's `still.sha256`; each
  batch's `picks.json` records the pick and every try.
- Use `film-stills/references/rounds.md` for preserving prior picks before replacement.
- Hashing caught what looking did not: every `-pick2` file byte-identical to its base, two plates that were one file
  under two names, seven plates rewritten after the plates listed as their replacements.

## 4. The prompt a reviewer reads is the prompt the director pastes

Build review text and cards from the same final prompt. Check its full length. A shared tail
pushed 43 of 90 prompts beyond one film's 140-word limit. Use `film-flow` section 2 or
`film-seedance` section 3 for the supplier's prompt rules.

## 5. The book wins by default

Follow `film-characters` section 4 for a mismatch. A director chose to keep the pictured lobby.
The book had to change first or a rebuild would have restored the rejected version.

## 6. Recording decisions

- See `film-project` section 6 for the decision record.
- **In every task brief**: a block "THE DIRECTOR'S DECISIONS (<date>)", numbered, stated to override the reports
  below it.
- **In a fix round**: `07-sheets/reviews/FIX-LOG.md` (frames: `08-frames/reviews/FIX-LOG.md`) with a numbered table answering each finding in one line, then
  a dated section per step.
- **In the data**: inline with the date ("the young man of the paired sheet (director's decision, 29 Nov)").
- **Retired, never deleted**: `"retired": true` in the catalog; a retired setup keeps its row; `"pending": true`
  until a sheet exists.
- **In the shot list**: `### Timing departures from the treatment` and a section per later pass with a per-shot
  change table.
- **In commits**: one decision per subject where possible.
- **In the project story file**: rewritten when something stops being true.

## 7. Scripts hold the rules

| Rule | Script |
|---|---|
| timing, coverage, the film's story rules | `scripts/check_shot_list.py` with `03-review/analysis/shot-list-rules.json` |
| file placement and media exceptions (layout section 8) | `scripts/check_layout.py` (run at every gate) |
| what may be attached, in what order, and what a prompt may say | `scripts/attachments.py` |
| links, articles, walls, cards, hashes, gates | `scripts/check_gates.py` |
| the book matches the catalog | `scripts/build_model_book.py --check` |

Put film-specific rules in the rules JSON or catalog flags. A copied checker can drift.

## 8. Faults worth checking before a rebuild

- Compare hands in the actual pose. A raised palm and hanging hand put a cuff on different
  sides, and mirrored panels swapped badges. Check national and signal flags, camera layouts
  and grille badges for unplanned real-world likenesses.
- A wall view that draws something the text does not say is copied into every frame made from it: check
  each wall against its bible before it anchors a shot.
- Check repairs at full size. A crop enlarged about 3x passed as a fresh frame and patches left seams.
- Check prompt wording against the reference view. “Windows on the right” rotated a room.
  A length ratio distorted a light bar. Use the measured view. Repeat the season and weather check
  against one global rule after every change.
- Resolve competing sheets with `film-characters` section 4. One character existed as two faces and about
  20 stills followed one or the other. One object, one sheet: a helmet prop sheet and the cast sheets
  disagreed and were attached together; retire or reconcile one before attaching. Keep rulers out with `neverAttach` because
  the markings returned as letters.
