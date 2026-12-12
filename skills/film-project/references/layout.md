# Layout: the film folder standard and the operating manual

This page is the folder standard for every film (`numbered-v1`, set by the director on 30 Nov 2026). Any agent
that works in a film repository works under it. The same content, as data, is `templates/layout.json`.

The director's words: "I want a good structure and it should be in the rules as well: we need to have the folder
structure and any other agent should go and work under that structure." The model is the layout of films 3 and 4
(`00-brief` to `06-production`), which this standard keeps exactly and extends with one folder per later stage.

**This is a hard rule.** Every agent works only inside this structure, never invents a top-level folder, puts
each file in its stage folder, and runs `scripts/check_layout.py <film>` before saying its work is finished; it
exits 1 on any violation. `check_gates.py` runs it at every gate.

**Status, 30 Nov 2026.** film-project's scripts follow the standard: `init_project.py` builds the numbered tree
from `templates/layout.json` with a README in every folder, `AGENTS.md`, `CLAUDE.md` and `LAYOUT.md`;
`check_layout.py` checks it; `check_gates.py`, `check_shot_list.py`, `build_model_book.py` and `attachments.py` find
every file through `scripts/film_layout.py` (`project.json` `paths` over the standard's map). The other skills'
scripts and texts still name flat paths (section 11 lists them).

## 1. Five rules any agent can apply without reading further

1. **Numbers are stages, plain words are machinery, capitals at the root are the files everyone reads.** A
   numbered folder holds the work of one stage. `src/`, `public/`, `tools/` and `checkpoints/` serve every stage.
2. **From stage 4 on, folder number = stage number + 2.** Stage 7 (takes) is `09-takes/`, stage 11 (final) is
   `13-final/`. Stages 1 to 3 use the director's own folders `02-treatment`, `01-song` and `03-review`;
   `04-archive` and `05-research` are libraries that stage 3 opens and later stages add to.
3. **Every stage folder uses the same small set of names**: `README.md`, `log.md`, `picks.json`, `prompts/`,
   `tasks/`, `reviews/`, `pages/`, `out/`, `media/`. An agent that knows one stage folder knows them all.
4. **Media lives only in folders named `out/` (made for this film) or `media/` (material that existed before the
   film or was received as is: the Suno master, archive footage, the director's own recordings).** Both are
   git-ignored at any depth, so the path alone says whether a file is tracked.
5. **Nothing in `out/` or `media/` is overwritten, renamed or deleted.** A new try, take or version gets the next
   number. Files there often have several hard-linked names, so a tool writes beside the target and renames into
   place; it never writes into an existing path.

Before writing in a folder, read its `README.md` (section 4). If the README does not name you, or does not name the
kind of file you are writing, stop and ask the director, or write the question in `HANDOFF.md`.

## 2. The tree

Legend: **[ignored]** git-ignored media. **[gen]** written only by a builder in `tools/`, never by hand; its first
line names the builder. Everything else is tracked text kept by its owner (section 7).

```text
<film>/
  AGENTS.md                 the rules every agent obeys: read order, this layout, write rights (Codex reads it natively)
  CLAUDE.md                 starts with "@AGENTS.md", then Claude's operating manual: commands, clocks, traps (section 13)
  LAYOUT.md                 short form of this standard; its last section "Deviations" is the only part a film fills in
  README.md                 start page for people: what the film is, where it stands, links to the pages
  HANDOFF.md                where the work stands, what is running, the next step; any agent can pick up from it
  DECISIONS.md              the director's decisions, dated and verbatim; C1 to C12 rows; spending yeses; append only
  project.json              slug, kind, stage, gates, budget per supplier, resolution plan, hashes, "layout", "paths"
  MEDIA.md                  every out/ and media/ group: folder, size, checksum manifest, copies kept elsewhere
  PROJECT-STORY.md          the project story file, under the name the director chooses (section 15)
  index.html                optional hub of every stage's pages [gen]
  .gitignore  .env          keys in .env (mode 600, ignored, never copied into a checkpoint)
  package.json  package-lock.json  tsconfig.json  remotion.config.ts   machine files, Remotion films only

  00-brief/                 before stage 1: the director's ask, as received
    brief.md                the ask, verbatim and dated; a new version goes beside it as brief-vNN.md
    FIRST-CONVERSATION.md   the first questions and the director's answers

  01-song/                  stage 2: the song, fixed once picked
    SONG.md                 the rounds, the exact Suno style field, the pick and why
    lyrics.md               the lyric exactly as sung on the chosen take
    master.json             master file name, SHA-256, duration, sample rate, samples, measured vocal cues
    auditions/              auditions.json (rounds, scores) and auditions.html [gen]
    history/                earlier lyric drafts sent to Suno and rejected rounds (append only)
    media/                  [ignored] master WAV and MP3 as downloaded, audition takes; never re-encoded or replaced
    out/stems/              [ignored] stems split from the master, named by tool and date

  02-treatment/             stage 1: words and treatment, written with the director (Codex)
    treatment.md            the treatment the director signed off at C1; never edited after C1
    words/                  lyric drafts lyrics-vNN.md written in stage 1 (append only)
    history/                earlier passes, treatment-vNN.md

  03-review/                stage 3: scenario from the WAV
    README.md               which file is the working treatment
    review-memo.md          the adversarial review of the treatment
    treatment-vNN.md        THE WORKING TREATMENT (scenario); each pass beside the last, with -changes.md
    analysis/               the song measured: CUES.md, bars.csv, beats.csv, words.csv, sections.csv,
                            song-map.json, the Suno aligner export, shot-list-rules.json
    pages/                  treatment.html, the C3 decision page [gen]

  04-archive/               library from stage 3 on: real material; the director clears rights
    README.md               how material is fetched and what is cleared
    SOURCES.md  sources.csv one row per source: creator, date, licence, URL, retrieval date, draft citation
    <source-id>/cue.md      what to use from the source, where, and why
    <source-id>/media/      [ignored] the downloaded footage, stills and screenshots, original names kept
    consent/<person-id>.md  consent and rules for every real person shown or reconstructed (ignored, never published)
    pages/                  watch.html, the comment board [gen]

  05-research/              library from stage 3 on
    README.md               index of all research, including what sits in 03 and 04
    RESEARCH.md             every fact used on screen or in a post, with its source (the one research file)
    reports/  notes/        finished reports; the raw notes behind them
    facts/                  dated facts checked against a source page (tickers, cards, captions)

  06-production/            stage 4: the pre-production package, finished before any generation
    README.md               what is in the package, the order of work, gate G4 status
    SHOT-LIST-BRIEF.md      the brief the shot list is written from
    SHOT-LIST.md            the edit and shoot plan on the master's clock (checked by script)
    shots.json              one row per shot from C4 on (ids, song-clock in and out, clips; provenance in a documentary)
    catalog.json            every cast, look, prop, set, wall and graphics entry with its id (the one source)
    shot-inputs.json        one row per shot: attachments, still prompt, post note, take object (the take plan)
    never-together.json     pairs of entries that must not share a frame or a prompt
    skills-map.json         the skills sweep: every shot, element and stage with its skill, tool and agent; gaps
    SKILLS-MAP.md           the same as a table [gen by check_skills.py --record]
    CAST-AND-PROPS.md       briefs for every sheet to make, mapped to shots
    MODEL-BOOK.md           the written dimensions and view bible [gen from catalog.json]
    cast/                   README.md, NN-<role>.md (canon word for word, wardrobe, age variants), SCALE.md
    cast/canon/<name>/      dated canon pulls of an existing character; never edited, a new pull goes beside
    locations/              README.md, NN-<place>.md, props.md, plans/*.svg (measured plans, four wall views)
    continuity/BIBLE.md     sides of camera, light per hour, positions, prop states, lettering, timeline
    blockouts/<L##>/        <L##>.json (geometry in metres) and cameras.json (one camera per shot), film-blockout
    blockouts/review-choices.json  quick answers for the camera review page
    blockouts/out/<L##>/    [ignored] plan.png, guide and card per shot, layout.json, SHOTS.md (render.mjs)
    model-book/             model-book.json: which sheet pick stands for each catalog id
    model-book/out/         [ignored] hard links to the picks in 07-sheets/out/ [gen]
    tasks/                  paste-ready briefs: CODEX-TASK-*.md, FLOW-TASK.md, CODEX-BUILD-BRIEF.md
    reviews/                BOOK-REVIEW.md (Claude's review before C4), package reviews, LOCATIONS-*.json (the
                            director's camera exports, saved unedited) and LOCATIONS-*-applied.md
    pages/                  PRODUCTION.html, shot-list.html, model-book.html, spaces.html, board.html,
                            locations.html (the interactive camera review, film-blockout build_page.py) [gen]

  07-sheets/                stage 5: cast turnarounds, measuring sheet, looks, props, sets with four wall views
    README.md               rounds so far, what passed, what waits
    tasks/CODEX-TASK-rNN.md one task per round; frozen once handed to Codex
    prompts/<id>.md         one prompt per sheet; "Repair rNN" sections appended, never rewritten
    picks.json              the chosen try per id, with date and reviewer (the only record of a pick)
    log.md                  Codex's log of each round
    reviews/SHEETS-rNN.md   Claude's full-size review: SHA-256, PASS/FIX/REDO, paste-ready fix prompt
    reviews/FIX-LOG.md      fix and follow-up rounds, one change each
    out/tries/<id>-rNN.png  [ignored] every try
    out/<group>/<id>.png    [ignored] convenience hard link to the pick (groups: cast, looks, props, sets, walls, measure)
    out/prior/              [ignored] replaced picks, keyed by SHA-256
    out/crops-rNN/          [ignored] review crops
    out/action-pass/        [ignored] action-pass stills

  08-frames/                stage 6: first frames (and end frames), in batches of about 12, only for shots whose sheets passed
    README.md               batches and their state
    tasks/CODEX-TASK-bNN.md one task per batch; frozen once handed over
    prompts/<ID>-start.md   still prompts; <ID>-end.md for end frames
    picks.json              the pick per frame
    log.md                  Codex's log
    reviews/FRAMES-bNN.md   Claude's review per batch; reviews/FIX-LOG.md for repairs
    out/bNN/tries/<ID>-start-rNN.png   [ignored] every try
    out/current/<ID>-start.png         [ignored] hard link to the pick
    out/pre/<ID>-pre-<pass>.png        [ignored] the frame before a repair pass

  09-takes/                 stage 7: video per supplier, prompts written after looking at each still, in budget
    README.md               suppliers in use, budget used, what waits
    generate-now.json       the clips cleared to run now, with a budget line each [gen]
    regen-NN.json           each regeneration round; closed rounds are never edited
    takes.json              every take: supplier file name, id, take number, source frame
    verdicts.json           Claude's verdict per take
    PICKS.csv               the take kept per clip, with in and out
    log.md                  the director's download log
    reviews/TAKES-rNN.md    review reports per round
    <supplier>/prompts/     one card per clip (flow/, seedance/, a voice supplier, others)
    <supplier>/requests.json  API suppliers: requests, with the ledger beside it (ledger.jsonl)
    <supplier>/sync/        <ID>-tNN.sync.json measured sync per take
    <supplier>/media/       [ignored] inputs sent to the supplier (vocal-window stems)
    <supplier>/out/raw/     [ignored] downloads under the supplier's own file names, never renamed
    <supplier>/out/<ID>-tNN.mp4  [ignored] hard links made by the ingest tool, mapping kept in takes.json

  10-code/                  stage 8: code-made pieces (Three.js, Blender, Remotion, game captures)
    README.md               the pieces, how to render each, the render lock and GPU flags
    <piece>/SPEC.md         what the piece must show, its length, its acceptance checks (source in src/pieces/<piece>/)
    <piece>/review.md       Claude's review of each version
    <piece>/frames-vNN.sha256.json   the determinism record of each render
    out/<piece>-vNN/        [ignored] frames and review renders

  11-cut/                   stage 9: the 720p rough cut, then the motion pass
    README.md               what the current cut holds, open slates
    edit-decisions.json     the cut: segments in song order, source take, take seconds, reason
    cut-vNN.json            frozen record of each rendered cut: inputs, base, hashes, props
    sound/mix.json          the mix: song, voice, effects, levels; sound/vo-script.json
    motion/SPEC.md          the motion-pass spec and graphics register (layer code in src/vfx/)
    motion/reviews/         still checks of the motion pass over the delivered picture
    out/plates/             [ignored] conformed plates
    out/<slug>-rough-vNN.mp4          [ignored] rough cuts
    out/<slug>-cut-vNN.mp4            [ignored] cuts with the motion pass, with -overlay.mov and -captions.en.vtt
    out/<slug>-base-vNN.mp4           [ignored] base films the overlay is laid over

  12-notes/                 stage 10: the cut review loop
    README.md               the rounds and their state
    NOTES-vNN.md            the director's notes on cut vNN, as given; never edited
    response-vNN.json       what was done for each note, routed to stills, takes or code
    CHECK-vNN.md            Claude's checks of each cut (and QC-vNN.md)
    iterations.json         which take and frame each shot used in each version
    lip-table-vNN.json  reuse-vNN.json   sync and reuse tables per version
    pages/review-vNN.html   the cut review page [gen]
    out/vNN-imgNN.png       [ignored] frames grabbed for the notes

  13-final/                 stage 11: upscale or native 4K, the record, the launch kit
    FINAL.md                what was delivered: files, hashes, tools, credits
    PRODUCTION-JOURNAL.md   the numbered production journal (source of the journal PDF)
    master/                 upscale job records (*.topaz.json), *.check.json, SHA256SUMS
    master/out/             [ignored] <slug>-4k-master-vNN.mov, <slug>-4k-upload-vNN.mp4, <slug>.en.vtt
    recipe/                 <slug>-recipe.html/.pdf, <slug>-production-journal.html/.pdf, img/ (JPEG, at most 1200 px)
    launch/                 publish.json, upload-check.json, youtube/ (TITLE, DESCRIPTION, TAGS, UPLOAD.txt), x.md, linkedin.md
    launch/out/             [ignored] thumbnails, carousel PDF, the X cut
    wiki/                   the film's sources wiki and film.json [gen]
    pages/                  publish.html [gen]

  14-shorts/                stage 12: Shorts, made from the final
    PLAN.md                 each Short: its range, its idea
    shorts.json             each Short as data: range, segments, texts, slot
    FORMATS.md              the formats in use
    texts/                  titles and descriptions per Short
    media/                  [ignored] the director's own recordings for Shorts
    out/<slug>-short-NN-<name>-9x16-vNN.mp4   [ignored] renders (and -16x9 where made)
    pages/                  the Shorts page with players and copy buttons [gen]

  15-buffer/                stage 13: this film's posts as Buffer drafts; the director schedules
    posts.json              every post: channel, text file, media file, slot, draft id, status
    texts/                  post texts as sent
    links.json              which out/ files are hard-linked into the shared social folder

  src/                      machinery: all code that renders
    index.ts  Root.tsx      Remotion entry and composition registry
    vfx/                    motion-pass layers; vfx/data/ the data the film code reads; vfx/dev/ benches
    pieces/<piece>/         stage 8 code-made pieces, each with its own data/
    blockouts/              optional pinned copy of film-blockout's scripts/ (otherwise run from the skill)
    shorts/                 vertical compositions for stage 12
  public/                   machinery: Remotion's static folder; tracked fonts/ plus hard links into stage out/ and media/
  tools/                    machinery: builders and checkers; each header names what it writes
  checkpoints/              machinery: before-<change>-YYYYMMDD/ snapshots and handoff-<to>-YYYYMMDD/ copies; never edited inside
  node_modules/             [ignored]
```

A stage that a film does not use (stages 5 to 7 in a code-only film) keeps its folder with a README that says
"not used: code only". No film adds a numbered folder of its own.

## 3. One home per stage

| Stage | Home | Libraries and machinery it uses | Checkpoint |
|---|---|---|---|
| before 1: brief | `00-brief/` | | |
| 1 words and treatment | `02-treatment/` | | C1 |
| 2 Suno song | `01-song/` | | C2 |
| 3 scenario, research | `03-review/` | `04-archive/`, `05-research/` | C3 |
| 4 pre-production package | `06-production/` | `src/blockouts/`, `tools/` | C4 |
| 5 sheets, props, locations | `07-sheets/` | | C5 |
| 6 first frames | `08-frames/` | | C6 |
| 7 takes per supplier | `09-takes/` | | C7 |
| 8 code-made pieces | `10-code/` | `src/pieces/` | judged at C9 |
| 9 720p rough cut, motion pass | `11-cut/` | `src/vfx/`, `public/` | C8 |
| 10 cut review loop | `12-notes/` | | C9 (repeats) |
| 11 final, recipe, journal, launch kit | `13-final/` | | C10, C11 |
| 12 Shorts | `14-shorts/` | `src/shorts/` | C12 |
| 13 Buffer drafts | `15-buffer/` | the shared social folder named in `project.json` | |

`01` comes before `02` although the treatment comes first: the numbers are the director's, and this table gives the
order. A stage reads earlier stages' folders freely and writes only into its own home, except for the root files,
`checkpoints/` and the machinery, as section 7 allows. A stage that needs an earlier stage's media links it with a
tool; it never copies it.

## 4. The README of each stage folder

`init_project.py` writes one in every folder it creates (from `templates/layout.json`: `folders` for what each
holds and who writes it, `stageReadmes` for the names and when the stage is done), in this fixed form, kept short:

```text
# 09-takes  (stage 7: video per supplier)
Holds: take plan outputs, cards per supplier, downloads, verdicts, picks
Written by: Claude (prompts/, generate-now.json, regen-NN.json, takes.json, verdicts.json, PICKS.csv, reviews/);
            the director (<supplier>/out/raw/, log.md); the ingest tool (<supplier>/out/<ID>-tNN.mp4, sync/)
Never: overwrite or rename a file in out/; record a pick by moving a file; write outside this folder
Ignored media: <supplier>/out/, <supplier>/media/
Names: <ID>-tNN.mp4, regen-NN.json, TAKES-rNN.md
Done when: gate G7 passes (check_gates.py)
```

## 5. Root files: these and nothing else

- **Read first, in this order:** `AGENTS.md`, `HANDOFF.md`, `project.json`. Read `LAYOUT.md` before writing a new
  kind of file, and `DECISIONS.md` before changing canon or spending.
- `AGENTS.md` is the one rule file for every agent. `CLAUDE.md` begins with `@AGENTS.md` and adds Claude's
  manual. If Gemini is used, a one-line `GEMINI.md` pointing to `AGENTS.md` is allowed.
- `LAYOUT.md` is the same in every film. Its "Deviations" section starts empty; a film that keeps an older folder
  (section 12) lists it there with its standard home.
- `project.json` gains `"layout": "numbered-v1"` and a `paths` map, key to path (`"takes": "09-takes"`,
  `"shotInputs": "06-production/shot-inputs.json"`; `init_project.py` copies the full list from
  `templates/layout.json`). Scripts resolve paths through this map (`scripts/film_layout.py`), never through
  literals; `film_layout.py <film> <key>` prints one. Paths outside the repository appear only under `external`
  (the shared social folder, the series calendar).
- No loose lyrics, treatments, task files, shot lists or post texts at the root: each has a stage home. (Film 6
  had about 120 loose root files and film 1 about 15; both were hard to search.)

## 6. Naming

- Folders and files: lower-case kebab. Upper-case `.md` names are reserved for files agents look for by name:
  README, AGENTS, CLAUDE, LAYOUT, HANDOFF, DECISIONS, MEDIA, SONG, SHOT-LIST, SHOT-LIST-BRIEF, CAST-AND-PROPS,
  MODEL-BOOK, BIBLE, SPEC, PLAN, FORMATS, FINAL, PRODUCTION-JOURNAL, CODEX-TASK-*, FLOW-TASK, BOOK-REVIEW,
  SHEETS-*, FRAMES-*, TAKES-*, NOTES-*, CHECK-*, QC-*, FIX-LOG.
- Ids follow `naming.md` and never change once a file names them: shots `S010`, catalog ids `C01`, `CUFF`,
  `SERVER`, location groups `L01`, wall views `<SET>-N/E/S/W`. A split clip takes a letter (`S120b`).
- Counters are two digits, zero-padded, and only go up: tries `-rNN`, takes `-tNN`, versions `-vNN`, batches
  `bNN`, rounds `regen-NN`. Dates `YYYYMMDD` in names, ISO dates inside documents.
- Films and masters: `<slug>-<kind>-vNN[-<size>].<ext>`, kind one of rough, cut, base, overlay, 4k-master,
  4k-upload, short-NN-<name>. A name someone has watched is never reused. A labelled review copy adds
  `-labelled`. Every cut and master has a JSON record beside it, tracked outside `out/` where it can be.
- A pick is a row in that stage's `picks.json` (or `PICKS.csv` for takes). A convenience name (`<id>.png`,
  `<ID>-tNN.mp4`) is a hard link a tool makes by writing a new name and renaming it into place. Never `-pick2`
  copies.
- Supplier downloads keep the supplier's file name in `out/raw/`. The ingest tool makes the id link and records
  the mapping in `takes.json`. No spaces and no non-ASCII characters in any name a tool makes.
- Every `.html` file outside `src/` is generated, lives in a `pages/` folder (or is the root hub), and its first
  line says `generated by tools/<x> from <inputs>; do not edit`. `MODEL-BOOK.md` and `wiki/` are generated too.
- Paths inside JSON are relative to the repository root.

## 7. Who may write where

| Writer | May write | Never writes |
|---|---|---|
| The director | `00-brief/`; `02-treatment/` (with Codex in stage 1); the master into `01-song/media/`; downloads into `09-takes/<supplier>/out/raw/` and `09-takes/log.md`; `12-notes/NOTES-vNN.md`; rights in `04-archive/sources.csv`; recordings into `14-shorts/media/`; scheduling in Buffer. Claude records his approvals in `DECISIONS.md` | (his choice) |
| Claude, the production lead | root files; `03-review/`, `04-archive/` (fetch and log), `05-research/`, `06-production/`; prompts, tasks, reviews, picks and plans in `07` to `09`; `10-code/` specs and reviews; `11-cut/`; `12-notes/` except NOTES; `13-final/`, `14-shorts/`, `15-buffer/`; `src/`, `tools/`; new folders in `checkpoints/` | `00-brief/`; existing files in `02-treatment/`; `01-song/media/` after the pick; any existing file in an `out/` or `media/` folder; anything inside a checkpoint |
| Codex, stills | `07-sheets/out/`, `08-frames/out/`, their `log.md`, "Repair rNN" sections appended to prompt files | picks, reviews, data, anything else |
| Codex, coded builds | one exclusive folder per build: `src/pieces/<piece>/` or `src/blockouts/`, and `10-code/out/<piece>-vNN/` | other pieces, `src/vfx/`, data of other stages |
| Review subagents | one report in the `reviews/` folder of the stage they judge, or `12-notes/CHECK-vNN.md`, named by round and role | the files they judge; Claude merges their findings |
| Post writers | drafts in `13-final/launch/`, `14-shorts/texts/`, `15-buffer/texts/` | `posts.json`, drafts in Buffer, published state |
| Gemini (optional) | `14-shorts/out/` when asked to help with a Short; notes in `05-research/notes/` when asked | everything else |
| Builders in `tools/` | only the [gen] files their header names, and new files in `out/` | hand-kept files (a builder refuses to run if it would change one), `media/`, `checkpoints/` |
| Everyone | scratch outside the repository, in a per-film cache folder (never a folder a reboot clears, for anything kept) | `.env` into git or a checkpoint |

## 8. Git and media

`templates/gitignore.tmpl` gets these lines (the extension list already in it stays as a safety net):

```gitignore
# media: never committed; MEDIA.md says where each group lives
**/out/
**/media/
checkpoints/**
!checkpoints/**/
!checkpoints/**/SHA256SUMS*
node_modules/
public/*
!public/fonts/
04-archive/consent/
.env
.env.*
!13-final/recipe/img/*.jpg
```

- Git holds code, data, documents, generated pages, small SVG plans, the recipe HTML, its images and the two
  PDFs (each under 8 MB), and checksum manifests. `MEDIA.md` lists every `out/` and `media/` folder with its size
  and manifest.
- `scripts/check_layout.py` fails on any image, sound, video or PDF outside `out/`, `media/`, `public/` or
  `checkpoints/` (`13-final/recipe/img/*.jpg` and the recipe PDFs excepted), on any `.html` outside `src/` and
  `pages/` (the root hub, the recipe HTML, the wiki and the auditions page excepted), on runnable source inside a
  numbered folder, on a folder or loose file the standard does not name, on a missing stage folder or README, and
  on spaces or non-ASCII characters in names (supplier downloads in `out/raw/` excepted). Its lists are
  `templates/layout.json` `subfolders`, `mediaAllowed`, `htmlAllowed`, `rootAllowed`.
- `checkpoints/` stays the only undo for media; git is not. Make one before any risky change to media.
- Moves keep hard links: `mv` inside one filesystem keeps the inode; copies use `cp -a` or `rsync -aH`.
- `git add` names its paths. Never `git add -A`, never force-add a media file, never commit `.env`. Check
  `git status` before every commit. In a public repository the project story file is git-ignored.

## 9. Code and data

- All code that renders lives in `src/`; all scripts in `tools/`. Stage folders hold specs, data, documents and
  outputs, never runnable source. `public/` stays at the root because Remotion resolves it from the package root;
  it never holds the only copy of a file.
- Data the film code reads lives in `src/vfx/data/` (tracks, picks, cards, phrases, dialogue, captions, shot map,
  beats); a code-made piece keeps its own in `src/pieces/<piece>/data/`. Data people decide on (shot list,
  catalog, edit decisions, Shorts plan) lives in its stage folder. A tool generates one from the other; nobody
  keeps both by hand.
- Blockouts (film-blockout): geometry and cameras are data in `06-production/blockouts/<L##>/`, the code is the
  skill's `scripts/` (or a pinned copy in `src/blockouts/`), its renders go to `06-production/blockouts/out/<L##>/`,
  the review page is `06-production/pages/locations.html`, the director's exports go to `06-production/reviews/`,
  and the per-shot prompt lines go to `08-frames/prompts/<ID>-blockout.md`.

## 10. Variants

**Code-only film** (`--code-only`; film 5). Everything on screen is code, so `07-sheets`, `08-frames` and
`09-takes` hold only their README. `06-production/tasks/CODEX-BUILD-BRIEF.md` gives the fixed facts (picture
size, frame count, the clock, the look, machine limits), a do-not-touch list, the steps with expected counts, how
to render a review file under a new version name, and acceptance checks, determinism included (a re-render of a
range gives identical frame hashes). The build lives in `src/pieces/` with specs and renders in `10-code/`.
`06-production/cast/README.md` holds the cast at a glance, scale against one shared object, and the rig contract.
Gates G5 to G7 become: build brief and data, first sequence built and reviewed, full build with the determinism
record of every piece.

**Mixed media** (film 6). Both: generated takes in `09-takes/`, code pieces in `10-code/` (a game or a Blender
build is a piece like any other).

**Documentary** (`--documentary`). `04-archive/` leads. `06-production/shots.json` carries the provenance of each
shot (`templates/shots.json.tmpl`); consent records go in `04-archive/consent/`. G4 checks provenance and labels;
G5 to G7 apply only when `generatedShots` is true in `project.json`. The rules are in
film-director/references/documentary.md.

## 11. From the old flat layout

| Old flat path (this page before 30 Nov 2026, `init_project.py`) | Standard home |
|---|---|
| `BRIEF.md`, `FIRST-CONVERSATION.md` | `00-brief/brief.md`, `00-brief/FIRST-CONVERSATION.md` |
| `SONG.md`, `audio/` | `01-song/SONG.md`, `01-song/media/` |
| `timing/<suno-export>.json`, `timing/CUES.md`, `timing/shot-list-rules.json`, `timing/beats.json` | `03-review/analysis/` (a machine copy for code in `src/vfx/data/`) |
| `timing/stems/` | whole-song stems `01-song/out/stems/`; per-shot vocal windows `09-takes/<supplier>/media/` |
| `TREATMENT.md` | `02-treatment/treatment.md`; later passes `03-review/treatment-vNN.md` |
| `RESEARCH.md` | `05-research/RESEARCH.md` |
| `sources/`, `SOURCES.md`, `consent/` | `04-archive/<source-id>/`, `04-archive/SOURCES.md` and `sources.csv`, `04-archive/consent/` |
| `SHOT-LIST-BRIEF.md`, `SHOT-LIST.md`, `data/shots.json` | `06-production/` |
| `SHOT-LIST.html`, `PRODUCTION.html`, `spaces.html` | `06-production/pages/` |
| `characters/`, `CAST-AND-PROPS.md` | `06-production/cast/`, `06-production/CAST-AND-PROPS.md` |
| `locations/` (with `props.md`, plans) | `06-production/locations/` |
| `MODEL-BOOK.md` | `06-production/MODEL-BOOK.md` |
| `production/catalog.json`, `shot-inputs.json`, `never-together.json` | `06-production/` |
| `production/model-book/{cast,looks,props,sets,walls}/` | images `07-sheets/out/<group>/`; map `06-production/model-book/model-book.json` |
| `production/review/BOOK-REVIEW.md` | `06-production/reviews/BOOK-REVIEW.md` |
| `production/blockout/scenes/<NN-name>.json` (film 7's one-file scenes), `locations.html`, `review-choices.json` | geometry and cameras `06-production/blockouts/<L##>/` (film-blockout `split_scene.py`), the page `06-production/pages/locations.html`, the choices `06-production/blockouts/review-choices.json` |
| `production/review/SHEETS*.md`, crops; film 7's `review-claude/` | `07-sheets/reviews/`, `07-sheets/out/crops-rNN/` |
| `production/review/FRAMES*.md` | `08-frames/reviews/` |
| `production/review/CODEX-<ROUND>.md` | `tasks/` of the stage the round belongs to |
| `production/fix-round/` (`LOG.md`, `tries/`, `prior/`, `picks.json`) | `07-sheets/reviews/FIX-LOG.md`, `07-sheets/out/tries/`, `07-sheets/out/prior/`, `07-sheets/picks.json` (frames: the same in `08-frames/`) |
| `production/first-frames/batch-NN/` | `08-frames/out/bNN/` (jobs in `08-frames/tasks/`, picks in `08-frames/picks.json`) |
| `production/shots/<ID>.png` | `08-frames/out/current/<ID>-start.png` |
| `production/still-tries/<ID>-pre-<pass>.png` | `08-frames/out/pre/` |
| `production/takes/`, `takes.json`, `verdicts.json`, `regen-N.json`, `takes/PICKS.csv`, `generate-now.json` | `09-takes/` (downloads in `<supplier>/out/raw/`) |
| `production/FLOW-PROMPTS.md`, `production/prompts/<ID>.txt` | `09-takes/<supplier>/prompts/` (still prompts: `08-frames/prompts/`) |
| `code/`, `out/frames/` | source `src/pieces/<piece>/`; specs, hash records and renders `10-code/` |
| `data/{beats,timeline}.json` (code films) | `src/pieces/<piece>/data/` |
| `data/{cards,phrases,dialogue,...}.json`, `data/film.en.vtt` | `src/vfx/data/` |
| `edit/edit-decisions.json`, `cut-<ver>.json`, `out/pool` | `11-cut/` (renders in `11-cut/out/`) |
| `vfx/` | `11-cut/motion/` (spec and checks) and `src/vfx/` (code) |
| `notes/`, `edit/review-<ver>.html`, `iterations.json`, `lip-table-*.json`, `reuse-*.json` | `12-notes/` |
| `exports/` | split: cuts `11-cut/out/`, masters `13-final/master/out/`, Shorts `14-shorts/out/` |
| `FINAL.md`, `recipe/`, `PRODUCTION-JOURNAL.md` | `13-final/` |
| `publish/` | `13-final/launch/` |
| `shorts/` and `exports/shorts/` | `14-shorts/` and `14-shorts/out/` |
| `buffer/` | `15-buffer/` |
| `handoff/` | `checkpoints/handoff-<to>-YYYYMMDD/`, built on demand (film 7 kept a second copy of its checker in `handoff/`, a look-alike in every search) |
| `CLAUDE.md`, `HANDOFF.md`, `DECISIONS.md`, `project.json`, `MEDIA.md`, project story file, `checkpoints/` | root, unchanged; `AGENTS.md` and `LAYOUT.md` are new |

This settles eight places where the skills disagreed: reviews go in the judged stage's `reviews/` (no
`review-claude/`); film data has one home per kind (section 9); Shorts renders go in `14-shorts/out/`; takes
and stills always appear with their full stage path; notes are `12-notes/`; still prompts are `08-frames/prompts/`
and video prompts `09-takes/<supplier>/prompts/`, while the take plan stays the `take` object in
`shot-inputs.json`; finishing is `13-final/`; archive footage is `04-archive/` in every variant.

Done on 30 Nov 2026 in film-project: the path library `scripts/film_layout.py` (the standard's map, overridden
by `project.json` `paths`; an old film maps its flat names there), used by `init_project.py`, `check_gates.py`,
`build_model_book.py`, `attachments.py` and `check_shot_list.py`; `init_project.py` writing the numbered tree, the
folder READMEs, `AGENTS.md` and `LAYOUT.md`; the layout checker `check_layout.py`; the paths in film-project's
text and templates.

Also done on 30 Nov 2026 in the other skills: every skill now names the numbered homes in its text, templates
and script usage (film-books, film-characters, film-code, film-conform, film-director, film-finish, film-graphics,
film-ideation, film-launch, film-motion, film-publish, film-seedance, film-shorts, film-stills, film-takes,
film-text, film-flow, film-workflows), and each `SKILL.md` opens with a "Folders:" line naming where that skill
writes. Script defaults that pointed at a flat name now follow the standard: film-motion's `check_take_plan.py`,
film-shorts' `check_shorts_plan.py`, film-publish's `build_publish_page.py`, film-books' page builders, film-stills'
`check_round.py` and `stills_status.py`, film-finish's `check_recipe.py` and `upscale.sh` (job record in
`13-final/master/`), film-code's `frame_hashes.py`, film-graphics' `export-cut.sh` (cuts in `11-cut/out/`, a tracked
record in `11-cut/`), film-conform's `render_cut.py --record`, and film-takes' `ingest_takes.py` (`<ID>-tNN` names,
`takes.json` in `09-takes/`). The shared `real-people.md` names `04-archive/consent/`. Old names survive only as
the history of a named film.

Names the skills settled that the tree above does not draw (all accepted by `check_layout.py`, and now in each
stage README's list in `layout.json`): `03-review/analysis/beats.json` and `words.json`, `11-cut/selects.json`,
`11-cut/credits.md`, `12-notes/parse-vNN.md` (Claude's parse of a note; `NOTES-vNN.md` stays the director's own
file) and `12-notes/reviews/diagnosis-vNN.md`, `13-final/launch/wording.txt`, `04-archive/<source-id>/clips.csv`,
and in `14-shorts/` the per-Short `<id>.edit.json`, `<id>.words.tsv` and `<id>.silences.json`.

Still to do: some scripts take every path as an argument with a standard default but do not yet read
`project.json` `paths` through `film_layout.py` (film-takes' `ingest_takes.py`, `regen_state.py`,
`check_windows.py`, `lip_table.py`; film-conform's scripts; film-finish's `check_master.py`). An old film whose
`project.json` maps a flat name passes that path by hand until then.

## 12. Existing films

The standard applies to every new film from 30 Nov 2026. An existing film moves only when the director picks it,
one film at a time, and never while a cut is frozen. Until then its `LAYOUT.md` "Deviations" section maps its own
folders to the standard homes, and agents follow that map. A move needs:

- a checkpoint first;
- `mv` inside one filesystem, never a copy, so inodes and the links from the shared social folder survive;
- every hard-coded path changed in the same commit (90 to 245 code files per released film on 30 Nov 2026);
- the film's own checks re-run, and the social folder's links checked after.

Films 3 and 4 need the least work: their `00` to `05` already match, and `06-production/` splits into `07` to
`14` (stills into sheets and frames, clips into takes, edit, motion and audio into `11-cut`, review notes into
`12-notes`, finishing and publish into `13-final`, Shorts into `14-shorts`). The films the director marked do not
disturb stay as they are until he says otherwise.

## 13. What CLAUDE.md holds

It begins with `@AGENTS.md`. The model is film 1's manual: a new session could run the film from it alone.
`templates/CLAUDE.md.tmpl` has the headings and repeats the two hard rules of `AGENTS.md` (the folder structure, and
visual work done only after looking at screenshots at desktop and phone width). `templates/AGENTS.md.tmpl` is the
rule file every agent reads (Codex natively, Gemini through a one-line `GEMINI.md`): the layout rule, the
visual-check rule, the read order, the film, the director's rules, the never list, pointers.
`templates/LAYOUT.md.tmpl` is generated from `templates/layout.json` by `scripts/layout_md.py`.

1. One paragraph of identity: the film, its length in frames and seconds, frame rate and sizes, the master file,
   and which stage folder holds the story, the books and the words.
2. The director's standing rules, dated and verbatim, placed first.
3. Lessons from the last film, one line each.
4. Commands: every command that works today, with what it writes. The gate check first.
5. The package and who writes it: file, writer, hand or generated, and the builder of each generated file. The
   folder rules themselves are in `AGENTS.md` and `LAYOUT.md`, not repeated.
6. Clocks: frames zero-based, out points exclusive; frame 0 = sample 0; any offset stated once.
7. Source of truth: hand-edited files and generated files (change the input, re-run the builder).
8. Spending: per supplier, from `project.json`. A yes before the spend. Codex rounds on the subscription, no figure.
9. Scratch: on disk, outside the project, may be cleared.
10. Traps: one bullet per thing that has bitten, each ending with its file.

Every command and number in it is checked by running or reading, dated where it can go stale, updated in the same
sitting as the change, and free of keys.

## 14. The traps list: what belongs there

Each is a class; write the project's own instance with its file.

- **Builders that write back into a hand-edited file.** Film 7's `publish_pass.py` would have written old shot
  actions back into the shot list; the action pass marked it "Do NOT re-run". Name every such builder.
- **Fixed output names and defaults that overwrite.** Which command replaces which file; which names belong to cuts
  someone has watched.
- **Hard links.** Writing into an existing path rewrites every name of that file, snapshots included. Write beside
  the target and rename into place.
- **Stale documents.** A README or shot list that still says what a decision changed.
- **Data that looks editable but is generated** (`MODEL-BOOK.md`, every page), and data that looks generated but
  is hand-set.
- **Absolute frames in data.** Files that hold frames of one particular picture; re-conforming a shot invalidates
  them.
- **Look-alikes in searches.** Old copies in `checkpoints/`.
- **Paid commands.** What they cost last time; a second submission is a second charge.

## 15. The project story file

A plain-language file for the director, named as the director likes (`--story-file`; default
`PROJECT-STORY.md`), grown as work happens: what the project is and for whom, how it is made, why each tool was
chosen and what was rejected, what broke and how it was fixed, lessons. When a line stops being true it is
rewritten, not corrected below. No keys, no private details. In a public repository it is git-ignored
(`--public` adds it to `.gitignore`) and stays local. In the skills it is always called "the project story file".

## 16. The handoff file and handoff copies

`HANDOFF.md` (`templates/HANDOFF.md.tmpl`) exists for continuity on long jobs: the gate, the goal in the director's
words, what was found, decisions, what is done (with the checkpoint made before each change), what is in flight
(run ids, job ids), what is next, open questions, scratch. Update it at each milestone. On film 2 it let work
resume after a model limit, an overnight stop and an out-of-memory kill.

A self-contained copy for another model (the shot-list brief, the master, `SONG.md`, the working treatment,
`RESEARCH.md`, `03-review/analysis/`) is built on demand as `checkpoints/handoff-<to>-YYYYMMDD/` and never edited
after; there is no standing `handoff/` folder.

## 17. Scratch and long jobs

Scratch on disk, outside the project, named in `CLAUDE.md` (`init_project.py --scratch <folder>`). Memory caps,
keeping the machine awake, resuming from run ids: film-workflows.

## 18. Open points for the director

1. **Recipe and journal location.** The director's standing rule for his films names `recipe/<slug>-recipe.pdf`
   and a `PRODUCTION-JOURNAL.md`. This standard puts both in `13-final/`. Either the rule's wording changes to
   `13-final/recipe/`, or `recipe/` stays as the one unnumbered exception at the root.
2. **Finish and launch in one folder.** Stage 11 keeps one home (`13-final/` with `launch/` inside). A separate
   `14-launch/` would push Shorts and Buffer to `15` and `16` and end the "+2" rule at stage 10.
3. **The cross-film calendar.** Film 4 holds the series calendar and Buffer state that other films read. It
   belongs in the shared social repository; each film then keeps only `15-buffer/`.
4. **Gaps found by the migration plans of 30 Nov 2026.** Running `check_layout.py` read-only over seven existing
   films found items the standard does not yet name: `.mcp.json` at the root (Claude Code reads it only there),
   `vite.config.js` at the root of a code film, tool caches such as `.ruff_cache/`, a nested `node_modules/`, the
   few stills a wiki or recipe page embeds, and `.gitignore` negation rules, which `**/out/` makes useless (a manifest
   in `out/` then needs `git add -f` by name). Until the director decides, each film lists them under "Deviations".
5. **Small mismatches found by the skill passes of 30 Nov 2026.** film-launch's carousel source
   `13-final/pages/carousel.html` is hand-written, so `check_layout.py` warns about it (allow it in `htmlAllowed`,
   or keep its source in `src/`); `layout.json` names wall views `.webp` while film-characters and this page say
   `.png`; film-motion's code moves sit in `10-code/out/moves/` rather than a `<piece>-vNN/` folder; film-seedance's
   kit keeps one `requests.json` per shot in `out/takes/<id>/` instead of one tracked `09-takes/seedance/requests.json`;
   film-books' `check_pages.py --render` shoots 1400 and 480 px in the system theme, while the page rule asks for
   desktop and 390 px in light and dark.
