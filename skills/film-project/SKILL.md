---
name: film-project
description: Defines and checks what creating a film project means. The full pre-production package (song, treatment, research, cue sheet, shot list, cast and props, character and location bibles, a catalog and model book, per-shot inputs, the pages) exists and passes its gate before any image, video or song credit is spent beyond the approved Suno round. Owns the folder standard every agent must work under (numbered-v1, 00-brief to 15-buffer, checked by check_layout.py). Gives the package with who writes each file, stage gates G0 to G13 tied to the director's checkpoints, naming and ids, single sources of truth, decisions, and scripts that create the numbered tree, check the layout, gates and shot list, build the model book and resolve attachments. Use for 'start a new film', 'create the project', 'set up the folders', 'where does this file go', 'check the folder structure', 'what documents do we need before generating', 'is the project ready to generate', 'which gate are we at'.
---

# Film project

Creating a project for a film means one thing: the full document and data set exists, at the depth of film 7
film 7, and passes its gate **before** any image, video or song credit is spent beyond the approved Suno round.
Folders are the easy part. This skill says what the package is, who writes each file, what each gate checks, how
files and ids are named, and how the package stays consistent while it grows. It ships the templates and the
scripts that check it.

The method comes from film 7 (steps 1 to 7 of the director's process done on 29 and 30 Nov 2026: song, treatment,
shot list of 90 shots, full books, two review rounds, first frames batch 01; Flow priced, not run), with film 5
"A Pint or Two" for the code-only variant and films 1 to 4 for the stages after the takes. Films are worked
examples; every rule is written for any film.

Paths such as `scripts/`, `templates/` and `references/` are relative to this skill's folder. The scripts need
Python 3, standard library only; each has `--help`, writes beside its target and renames into place, and never
overwrites a hand-edited file. Where there is no shell, read them as reference code.

## 1. What a project is: the package

Writer is who writes the file: Codex (with the director, for words and story), Claude, a builder script, or the
director's decision. "Generated" files are never edited by hand.

| File | Purpose | Writer | Hand or generated |
|---|---|---|---|
| `00-brief/brief.md` | the director's ask, verbatim, dated | the director | hand |
| `DECISIONS.md` | every checkpoint answer and spending yes, verbatim, dated | the director's decisions, recorded by Claude | hand |
| `project.json` | gate state, budget per supplier, resolution plan, hashes, `layout`, `paths` | film-project | hand data |
| `AGENTS.md`, `CLAUDE.md`, `LAYOUT.md`, `HANDOFF.md` | rules for every agent; Claude's manual; the folder standard; where the work stands | Claude (`LAYOUT.md` from `templates/layout.json`) | hand |
| `01-song/SONG.md` | lyrics, the exact Suno style field, rounds, the pick | Codex with the director | hand |
| `02-treatment/treatment.md` | the story before the master; later passes `03-review/treatment-vNN.md` | Codex with the director, then Claude's suggestions | hand |
| `05-research/RESEARCH.md` | every fact, reference and real clip with its source | Codex, then Claude's subject research | hand |
| `03-review/analysis/CUES.md` | the master's hash, samples, frame math, sung lines tagged `[S]` or `[W]`, listening checks | Codex or Claude | hand |
| `06-production/SHOT-LIST-BRIEF.md` | the brief the shot list is written from; a self-contained copy goes to `checkpoints/handoff-<to>-YYYYMMDD/` | Codex or Claude | hand |
| `06-production/SHOT-LIST.md` | the edit and shoot plan on the master's clock | Claude | hand, checked by script |
| `06-production/pages/shot-list.html` | the plan as a page with a paused player | film-books builder | generated |
| `06-production/CAST-AND-PROPS.md` | briefs for every sheet to make, mapped to shots | Codex, edited by Claude | hand |
| `06-production/cast/`, `06-production/locations/` | one bible file per role and per set group; `SCALE.md`; `props.md` | Codex (film-characters templates) | hand |
| `06-production/catalog.json` | every cast, look, prop, set and graphics entry | Codex, edited when decisions land | hand data |
| `06-production/MODEL-BOOK.md` | the written dimensions and view bible | `scripts/build_model_book.py` | generated |
| `06-production/blockouts/<L##>/` | every location as a measured three.js grey box: `<L##>.json` geometry, `cameras.json` one camera per shot (every film with locations) | Claude, with film-blockout | hand data |
| `06-production/pages/locations.html` | the interactive camera review: the director moves and approves each shot's camera | film-blockout `build_page.py` | generated |
| `06-production/shot-inputs.json` | one row per shot: setup, set, wall, cast, props, still prompt, post note, `take` | film-project, film-stills, film-motion | hand data |
| `06-production/pages/PRODUCTION.html`, `spaces.html` | the production page with one card per shot; sets and scale | film-books builders | generated |
| `06-production/reviews/BOOK-REVIEW.md` | Claude's read of the written book for contradictions and gaps | Claude | hand |
| the project story file | plain-language story of the project, grown as work happens | Claude | hand |

`references/package.md` gives each document's structure, taken from film 7 with its content removed, and the depth
benchmark: 90 shots on 178.8 s, 41 active cast sheets, 66 props, 30 sets with 4 views each, 11 graphics layers.
That is a reference, not a quota; `check_gates.py` prints the project's counts beside it.

## 2. Stage gates G0 to G13

A gate is files on disk plus a check. A checkpoint is the director's answer in `DECISIONS.md` (film-director owns
C1 to C12 and how to ask them). Gates G1 to G12 need their checkpoint; G0 and G13 have none. A gate passes only when
every earlier gate has passed.

| Gate | Stage | Must exist | Check | Checkpoint |
|---|---|---|---|---|
| G0 | Brief | `00-brief/brief.md`, `AGENTS.md`, `CLAUDE.md`, `LAYOUT.md`, `DECISIONS.md`, `project.json` | not templates; hashes listed match | none |
| G1 | Words and first treatment | `01-song/SONG.md`, `02-treatment/treatment.md` | the Suno yes recorded after C1, before any song | C1 |
| G2 | Song picked by ear | the master WAV in `01-song/media/` | SHA-256 equals `project.json` | C2 |
| G3 | Scenario, research, shot list | `05-research/RESEARCH.md`, `03-review/analysis/CUES.md`, `06-production/SHOT-LIST.md` | `check_shot_list.py` passes; CUES prints the hash | C3 |
| **G4** | **The package** | in `06-production/`: the books, catalog, model book, shot inputs, the blockouts, the pages, `reviews/BOOK-REVIEW.md` | the package check; every set with shots blocked out or marked `noBlockout`; faces, casting and look decided; a current skills map (`check_skills.py`) | C4 |
| G5 | Sheets, props, sets | `07-sheets/reviews/SHEETS*.md` | nothing pending; every sheet and wall view on disk and hashed | C5 |
| G6 | First frames | `08-frames/reviews/FRAMES*.md` | every planned frame at the stills size, hashed; `08-frames/picks.json` matches; the camera gate passes | C6 |
| G7 | Take plan and budget | `take` in every row | each credit-billed supplier has its yes with a number | C7 |
| G8 | Rough cut at cut size | `11-cut/edit-decisions.json`, a rough cut in `11-cut/out/` | every code piece passed film-code's determinism check | C8 |
| G9 | Motion pass, review rounds | `12-notes/iterations.json` | written by film-conform at every build | C9 |
| G10 | Upscale and master | the master in `13-final/master/out/` | hash matches; the Topaz yes before the job | C10 |
| G11 | Final package | in `13-final/`: `FINAL.md`, `PRODUCTION-JOURNAL.md`, recipe and journal PDFs in `recipe/`, `launch/publish.json` | present | C11 |
| G12 | Shorts plan | `14-shorts/shorts.json`, `14-shorts/FORMATS.md` | present | C12 |
| G13 | Posting | `14-shorts/shorts.json` | every post a Buffer draft or the director's own; Claude posts nothing | none |

Every gate also runs `scripts/check_layout.py`: while the folder standard has a violation, no gate passes.

**G4 is the line.** No generation before the package passes. Every generating tool calls
`python3 scripts/check_gates.py <project> --require G4` and stops on exit 1. The package check folds in film 7's
model-book check: every local link and anchor resolves, every catalog entry has its article and the book is current,
every set has four wall descriptions, every shot has a card on the production page and a row with the shot list's
frames and a post note, the attachment rules hold, and every set with shots is in a blockout (film-blockout) or
carries `"noBlockout": "<reason>"`, with `pages/locations.html` built.

**The skills sweep, before G4 and after every material change.** The skills are written so that nothing gets
redone and no tokens are burned reinventing solved problems; the sweep makes every film use them. When the
treatment, scenario, shot list or any written plan is being finalised, before any generation or build, the lead:
(1) runs `scripts/check_skills.py` (every routed skill installed, matching its source, its named scripts present);
(2) maps every shot, element and stage (lip sync, screens, windows, code pieces, cards and text, props, sets, cut,
review, finish, launch) to a skill, the tool or reference that covers it, and the agent that loads it, in
`06-production/skills-map.json`; (3) lists every gap as "no skill: new method", searched for first in earlier
films' repositories and the skills, and brought to the director for a yes; (4) runs `check_skills.py --map .
--record`, which stamps the map and writes `SKILLS-MAP.md`. G4 fails without a current map, in every variant; a
changed treatment or shot list makes it stale. Procedure and format: `references/skills-sweep.md`.

**The camera gate, before each first-frame batch.** `check_gates.py <project> --before-frames <ids>` exits 1
unless G0 to G5 pass and film-blockout's `check_cameras.py` passes for those shots: each has a camera the director
approved on the locations page, unchanged since, with a fresh guide render. G6 runs the same check over every
shot. Step 8 (code pieces) has no gate of its own: a piece enters
the rough cut only after its determinism check, which is part of G8.

Spending: a yes comes before the spend, never at the review of what was made. Suno's yes comes right after C1. Codex
sheet and still rounds run on the director's subscription with no dollar figure; the director approves their scope.
Flow and Seedance need a yes with a number at C7, Topaz at C10. Details and the variant tables:
`references/gates.md`.

## 3. The folder standard (HARD RULE)

Every film uses the folder standard `numbered-v1`, set by the director on 30 Nov 2026: "we need to have the folder
structure and any other agent should go and work under that structure." **Every agent (Claude, Codex, Gemini,
review subagents, post writers) works only inside this structure:**

1. **Never invent a top-level folder** and never leave a loose file at the root. The root holds `AGENTS.md`,
   `CLAUDE.md`, `LAYOUT.md`, `README.md`, `HANDOFF.md`, `DECISIONS.md`, `project.json`, `MEDIA.md`, the project
   story file, `.gitignore`, `.env` and the Remotion machine files; nothing else.
2. **Put each file in the folder of its stage.** From stage 4 on, folder number = stage number + 2.
3. **Read the folder's `README.md` before writing.** If it does not name you or the kind of file, stop and ask the
   director, or write the question in `HANDOFF.md`.
4. **Media only in `out/` (made for the film) or `media/` (received as is)**, git-ignored at any depth; nothing in
   them is overwritten, renamed or deleted. Code in `src/`, scripts in `tools/`, generated pages in `pages/`.
5. **Check before finishing:** `python3 scripts/check_layout.py <film>` exits 1 on any violation (a folder or file
   outside the standard, a missing stage folder or README, media, pages or code in the wrong place, spaces or
   non-ASCII in names). Fix it before saying the work is done. `check_gates.py` runs it at every gate.

```text
<film>/
  AGENTS.md  CLAUDE.md (starts with @AGENTS.md)  LAYOUT.md  README.md  HANDOFF.md  DECISIONS.md  project.json
  MEDIA.md  <the project story file>  .gitignore  .env  (package.json, tsconfig.json, remotion.config.ts)
  00-brief/       before stage 1: brief.md, FIRST-CONVERSATION.md
  01-song/        stage 2: SONG.md, lyrics.md, master.json, auditions/, history/, media/ (the master), out/stems/
  02-treatment/   stage 1: treatment.md (fixed at C1), words/, history/
  03-review/      stage 3: review-memo.md, treatment-vNN.md, analysis/ (CUES.md, shot-list-rules.json), pages/
  04-archive/     library: SOURCES.md, sources.csv, <source-id>/{cue.md, media/}, consent/
  05-research/    library: RESEARCH.md, reports/, notes/, facts/
  06-production/  stage 4: SHOT-LIST-BRIEF.md, SHOT-LIST.md, shots.json, catalog.json, shot-inputs.json,
                  CAST-AND-PROPS.md, MODEL-BOOK.md, cast/, locations/, continuity/, blockouts/, model-book/,
                  tasks/, reviews/, pages/
  07-sheets/      stage 5: tasks/, prompts/, picks.json, log.md, reviews/, out/
  08-frames/      stage 6: tasks/, prompts/, picks.json, log.md, reviews/, out/
  09-takes/       stage 7: generate-now.json, regen-NN.json, takes.json, verdicts.json, PICKS.csv, log.md,
                  reviews/, <supplier>/{prompts/, sync/, media/, out/raw/, out/}
  10-code/        stage 8: <piece>/{SPEC.md, review.md, frames-vNN.sha256.json}, out/
  11-cut/         stage 9: edit-decisions.json, cut-vNN.json, sound/, motion/, out/
  12-notes/       stage 10: NOTES-vNN.md, response-vNN.json, CHECK-vNN.md, iterations.json, pages/, out/
  13-final/       stage 11: FINAL.md, PRODUCTION-JOURNAL.md, master/, recipe/, launch/, wiki/, pages/
  14-shorts/      stage 12: PLAN.md, shorts.json, FORMATS.md, texts/, media/, out/, pages/
  15-buffer/      stage 13: posts.json, texts/, links.json
  src/  public/  tools/  checkpoints/   machinery: code, Remotion's static folder, scripts, snapshots
```

`scripts/init_project.py <folder> --title "..." --slug <slug>` builds this tree from `templates/layout.json`, with a
`README.md` in every folder (what goes there, who writes it, what is never done there, when the stage is done), and
writes every document into its stage folder; it refuses a folder that is not empty (`--fill` adds only what is
missing). Scripts find files through `project.json` `paths` (`scripts/film_layout.py`), never through literals. An
existing film moves only when the director picks it; until then its `LAYOUT.md` lists each kept older folder under
"Deviations", which `check_layout.py` accepts. `references/layout.md` is the full standard: every folder's purpose,
who may write where, naming, git, variants, the flat-to-numbered map and the open points. There is no take-plan
file: the take plan is the `take` object of each shot row.

## 4. Naming and ids

- **Shots** `S010`, `S020` ... in steps of ten; a later shot takes a free number between (`S015`); no id is ever
  renumbered or renamed (film 7 added five shots this way in its action pass).
- **Setups** `SU01` ...; a repeat is `SU04 (repeat of S070)`; a retired setup keeps its row.
- **Catalog**: `C01` principals, the next `C` number for a measuring sheet, `X<group>-<n>` extras, `<cast>-L<n>`
  looks, short upper-case mnemonics for props and sets, `-S`/`-R` style owner suffixes (`PHONE-S`), state variants as
  their own entries (`PIVOT-P`), `L01` location groups, upper-case graphics layers.
- **Set views** `07-sheets/out/walls/<SET>-<N|E|S|W>.webp`, named by the direction the lens looks.
- **Tries and history**: `07-sheets/out/tries/<id>-rNN.png`, `08-frames/out/bNN/tries/<ID>-start-rNN.png`,
  `08-frames/out/pre/<ID>-pre-<pass>.png`, `07-sheets/out/prior/` by digest; takes
  `09-takes/<supplier>/out/<ID>-tNN.mp4`, all kept. Counters are two digits and only go up.
- **Reviews** in the judged stage's `reviews/`: `06-production/reviews/BOOK-REVIEW.md`,
  `07-sheets/reviews/SHEETS-rNN.md`, `08-frames/reviews/FRAMES-bNN.md`, `09-takes/reviews/TAKES-rNN.md`; Codex tasks in that stage's `tasks/`.
- **Story names** live in documents and the catalog, never in a prompt: people are described by look, because names
  come back as lettering. `attachments.py` enforces it.

Full table with film 7's examples: `references/naming.md`.

## 5. Single sources of truth

`06-production/catalog.json` holds every entry; `06-production/shot-inputs.json` holds every shot's inputs. Markdown and
HTML are outputs. Generated files are never edited by hand; a rename goes into the source and the builders, then a
rebuild, then a grep. Every image is hashed (sheet `sha256` in the catalog, `still.sha256` in the row, every try in
the stage's `picks.json`), and a replaced pick is kept by digest. The prompt a reviewer reads is the prompt the image agent
pastes: one list writes both.

One writer skill per data file:

| File | Written by | Read by |
|---|---|---|
| `01-song/SONG.md`, `02-treatment/treatment.md`, `05-research/RESEARCH.md`, `03-review/analysis/CUES.md` | film-ideation (templates here) | film-project, film-text, film-books |
| `06-production/SHOT-LIST.md` | film-ideation (Claude, step 3); checked here by `check_shot_list.py` | film-project, film-books |
| `06-production/catalog.json` | film-characters (entries), film-stills (sheet paths, hashes) | film-project, film-books, film-graphics (graphics register) |
| `06-production/shot-inputs.json` | film-project (rows), film-stills (still fields), film-motion (the `take` object) | film-flow, film-seedance, film-books, film-conform |
| `project.json` | film-project | every gate and budget check |
| `09-takes/` takes, verdicts, regen lists | film-takes | film-flow, film-books, film-conform |
| `11-cut/` edit data, `12-notes/iterations.json` | film-conform | film-books, film-finish |

How film 7 held this together, and where it slipped: `references/consistency.md`.

## 6. Recording decisions

- `DECISIONS.md`: dated, verbatim, one row per answer, a column naming the checkpoint (`C4`) or topic ("Suno",
  "faces"). A later row supersedes; nothing is edited. `check_gates.py` reads it.
- Every Codex prompt opens with "THE DIRECTOR'S DECISIONS (<date>)", numbered, stated to override the reports.
- A fix round keeps `07-sheets/reviews/FIX-LOG.md` (frames: `08-frames/reviews/FIX-LOG.md`): a numbered table answering each finding in one line, then a
  dated section per step.
- Data carries dated notes inline ("director's decision, 29 Nov").
- Retired flags, never deletes: `"retired": true`, `"pending": true` until a sheet exists; retired setups keep
  their row.

## 7. The project story file

A plain-language file the director names (`--story-file`; default `PROJECT-STORY.md`), grown as work happens: what
the project is and for whom, how it is made, why each tool and what was rejected, what broke and how it was fixed,
lessons. Rewrite a line when it stops being true. No keys or private details. In a public repository it is
git-ignored (`--public`) and stays local.

## 8. Git and media

Git holds code, data, documents and checksum manifests; every image, sound and video is ignored
(`templates/gitignore.tmpl`: `**/out/`, `**/media/` and the extension list). `MEDIA.md` says where each media group lives, its size and its manifest.
`checkpoints/` is the undo for media; git is not. Commit text and code by name: never `git add -A`, never
force-add media, never commit `.env`. Writes go beside the target and are renamed into place (hard links share
bytes).

## 9. Variants

- **Code-only film** (`--code-only`; film 5). `07-sheets`, `08-frames` and `09-takes` hold only a README. A Codex
  build brief (`06-production/tasks/CODEX-BUILD-BRIEF.md`: fixed facts, do-not-touch
  list, layout, steps with expected counts, review renders under new names, acceptance checks including a
  determinism re-render) replaces sheets and stills. G5 to G7 become: build brief and data, first sequence built and
  reviewed, full build with every piece's determinism record. Code renders natively at the master size, so G10 has
  no Topaz spend.
- **Documentary** (`--documentary`). Shot data with provenance per shot in `06-production/shots.json`
  (`templates/shots.json.tmpl`), sources in `04-archive/`, consent records in `04-archive/consent/`; G5 to G7 apply only to reconstruction or generated shots. Rules:
  film-director/references/documentary.md.

## 10. Lessons from film 7, as rules

1. **Write the books before any image.** Sheets and plates made before the book settled passed their faults to every
   later image (the cuff on the wrong wrist, a set with two looks, a door flipped, the season changing). A wall view
   that draws something the text does not say is copied into every frame made from it.
2. **Decide the faces before any frame.** One character existed as two faces; about 20 stills followed one or the
   other until the director chose. Faces, casting and look are a G4 decision.
3. **Name hands by side, and use the rule for the pose.** A raised palm and a hanging hand read differently; the
   cuff landed on a right hand in both media. Mirrored side panels move badges and buttoning.
4. **A measuring sheet is never an input.** Its ruler and numbers come back as lettering (`neverAttach`).
5. **No names in prompts.** Story names come back as lettering.
6. **Hash everything.** Every `-pick2` copy was byte-identical to its base; two plates were one file under two names.
7. **Check the reviewer's own wording.** A remake prompt said "windows on the right" and rotated a room; a prompt
   sized a light bar "three times as long" and forced the wrong shape. Point at the reference view; do not size by
   ratio.
8. **A crop is not a new frame.** Two frames were crops enlarged about 3x (FIX, resolution); repair patches left
   seams.
9. **One object, one sheet.** A helmet prop sheet and the guard cast sheets disagreed and were attached together;
   the director made the cast sheets canon. Retire or reconcile the other before attaching.
10. **Watch for real-world look-alikes**: a national flag badge, a signal-flag square, phone camera islands, car
    grille badges.
11. **Weather and season drift**: one global line in the book and a check in every review.
12. **Change the source, rebuild, then grep the outputs** for stale wording.
13. **Mark builders that undo work** "do not re-run".
14. **Hold prompt length by script**: a shared tail pushed 43 of 90 video prompts over 140 words.
15. **Check the pages**: links, anchors, no autoplay, page weight (film-books).

## Files in this skill

| File | Read it when |
|---|---|
| `references/package.md` | writing any package document; the depth benchmark |
| `references/gates.md` | asking where the project stands; before any spend |
| `references/layout.md` | the folder standard in full; setting up a project, writing its AGENTS.md and CLAUDE.md, choosing a variant, moving an old film |
| `references/naming.md` | naming a shot, entry, view, try, take or review |
| `references/skills-sweep.md` | finalising the written material; mapping the film to the skills; a part no skill covers |
| `references/consistency.md` | changing the catalog or a decision; a page disagrees with the data |
| `templates/layout.json` | the standard as data: folders, purposes, writers, paths, subfolders, file-type rules |
| `templates/` | `AGENTS.md.tmpl`, `CLAUDE.md.tmpl`, `LAYOUT.md.tmpl` (generated by `scripts/layout_md.py`), `HANDOFF.md.tmpl`, `DECISIONS.md.tmpl`, `project.json.tmpl`, `SONG.md.tmpl`, `TREATMENT.md.tmpl`, `RESEARCH.md.tmpl`, `CUES.md.tmpl`, `shot-list-brief.md.tmpl`, `shot-list-rules.json.tmpl`, `SHOT-LIST.md.tmpl`, `CAST-AND-PROPS.md.tmpl`, `catalog.json.tmpl`, `shot-inputs.json.tmpl`, `shots.json.tmpl`, `MEDIA.md.tmpl`, `gitignore.tmpl`, `PROJECT-STORY.md.tmpl` |
| `scripts/init_project.py` | creating the numbered tree, the folder READMEs and the documents (`--code-only`, `--documentary`, `--public`, `--fill`) |
| `scripts/check_layout.py` | before finishing any task; exit 1 on a layout violation |
| `scripts/film_layout.py` | where a file lives (`film_layout.py . shotInputs`); the path library the other scripts use |
| `scripts/layout_md.py` | after changing `templates/layout.json`: rebuilds `templates/LAYOUT.md.tmpl` (`--check`) |
| `scripts/check_gates.py` | which gate, what the director owes; `--require G4` before generating; `--before-frames <ids>` before a first-frame batch |
| `scripts/check_skills.py` | the skills sweep: the skills intact; `--map . --record` the film's skills map before G4 and after every material change |
| `scripts/check_shot_list.py` | after every change to the shot list or cues |
| `scripts/build_model_book.py` | after every catalog change; `--check` for staleness |
| `scripts/attachments.py` | building or checking each shot's inputs in the fixed order |

The bible templates (character, location, props, scale) are in film-characters:
film-characters/templates/character-bible.md.tmpl, film-characters/templates/location-bible.md.tmpl,
film-characters/templates/props-bible.md.tmpl, film-characters/templates/SCALE.md.tmpl.

## Related skills

- `film-director`: the pipeline, the checkpoints C1 to C12, the first conversation, spending.
- `film-ideation`: G1 to G3 (lyrics and treatment with Codex, Suno, the WAV handoff, research, the shot list).
- `film-characters`: the bibles and their templates; the catalog's entries.
- `film-blockout`: the locations as measured grey boxes, the camera review page, the camera gate (G4, before G6).
- `film-stills`: sheets and first frames (G5, G6); the hashes in the catalog and rows.
- `film-motion`: the take plan, the `take` object's schema (G7).
- `film-books`: every page built from this package and the page check.
- `film-conform`: the rough cut and iterations (G8, G9).
- `film-code`: code pieces and their determinism check (G8; the code-only variant).
- `film-finish`: upscale, master, recipe and journal (G10, G11).
- `film-shorts`: the Shorts plan and posting as drafts (G12, G13).
