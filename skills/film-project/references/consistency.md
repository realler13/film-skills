# Keeping the package consistent

How film 7 kept 137 book entries, 90 shots and twelve review stops in agreement, and the rules the faults left.

## 1. One source per kind of fact

| Fact | The one source | Outputs built from it |
|---|---|---|
| every cast, look, prop, set, graphics layer | `06-production/catalog.json` | `06-production/MODEL-BOOK.md`, the book section of `pages/PRODUCTION.html`, `pages/spaces.html` |
| every shot's frames, attachments, still prompt, post note, take plan | `06-production/shot-inputs.json` | the production page cards, the take book, the generate-now page |
| the shot plan and its timing | `06-production/SHOT-LIST.md` (frames must equal the rows above; the gate checks) | `06-production/pages/shot-list.html` |
| the master's clock | `03-review/analysis/CUES.md` and the WAV's hash | the shot list checker |
| decisions | `DECISIONS.md` | the director's-decisions block of every Codex prompt |
| research | `05-research/RESEARCH.md` | nothing else; there is no research JSON |

Markdown and HTML pages are outputs. The ownership of each data file across skills (who writes which field) is in
the table of `SKILL.md` section 5.

## 2. Generated files are never edited by hand

- `MODEL-BOOK.md`, every page in a `pages/` folder and the take book say so on their first line.
  `build_model_book.py --check` and the G4 check fail a book that differs from its catalog.
- A change goes into the source, then the builder runs, then the outputs are grepped for the old wording. Film 7's
  name change went into each builder's source, then a rebuild; a separate Codex note said so.
- A builder that writes back into a hand-edited file is a trap: film 7's `publish_pass.py` would have overwritten
  the shot list with old actions, and the action pass forbade running it. Mark such a builder "do not re-run" in
  `CLAUDE.md` traps.
- Stale text after a decision is the common fault: the shot list kept "green negotiator phone", a pronoun the book
  had dropped, and "armed" after the book changed; four shot cards still named a sheet that was no longer an input.

## 3. Every image is hashed

- Each catalog entry records its sheet's `sha256`; each shot row records its first frame's `still.sha256`; each
  batch's `picks.json` records the pick and every try.
- A replaced pick is moved aside (to `prior/` by digest, or `still-tries/<ID>-pre-<pass>.png`) before the new one
  lands. Never overwrite a pick.
- Hashing caught what looking did not: every `-pick2` file byte-identical to its base, two plates that were one file
  under two names, seven plates rewritten after the plates listed as their replacements.

## 4. The prompt a reviewer reads is the prompt Codex pastes

One list writes both the Markdown a reviewer reads and the JSON the image agent uses (film 7's action pass wrote
`ACTION-PASS.md`, the sheet jobs and the shot rows from one script, and failed any video prompt outside 60 to 140
words). The take book quotes the row's prompt word for word. A reviewer never retypes a prompt.

## 5. The book wins by default

A picture that departs from the bible is FIX or REDO. Only when the director decides the picture is better, with a
dated decision, does the book change, and it changes first; the prompts and images follow by rebuild. Film 7 kept
one lobby set as built and changed the book to match (director's decision, 30 Nov). A separate rule, not to be
confused with this one: the image model follows the sheet over the text, so a wrong detail is fixed on the sheet
(film-characters).

## 6. Recording decisions

- **DECISIONS.md**: dated, verbatim, one row per answer; a later row supersedes, nothing is edited. The checkpoint
  column lets `check_gates.py` see C1 to C12.
- **In every Codex prompt**: a block "THE DIRECTOR'S DECISIONS (<date>)", numbered, stated to override the reports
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
| every file in its stage folder, media only in `out/` and `media/` | `scripts/check_layout.py` (run at every gate) |
| what may be attached, in what order, and what a prompt may say | `scripts/attachments.py` |
| links, articles, walls, cards, hashes, gates | `scripts/check_gates.py` |
| the book matches the catalog | `scripts/build_model_book.py --check` |

Film 7 had the same split (`verify-shot-list.py`, `attachment_rules.py`, `model-book/check.py`,
`make_action_pass.py`), written per film. These are the generic forms; film-specific rules go in the rules JSON or
the catalog flags, not in a copy of the script.
