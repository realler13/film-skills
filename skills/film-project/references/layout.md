# Layout: the film folder standard and the operating manual

This page is the folder standard for every film (`numbered-v1`, set by the director on 30 Nov 2026). Any agent
that works in a film repository works under it. The same content, as data, is `templates/layout.json`.

The director's words: "I want a good structure and it should be in the rules as well: we need to have the folder
structure and any other agent should go and work under that structure." The model is the layout of films 3 and 4
(`00-brief` to `06-production`), which this standard keeps exactly and extends with one folder per later stage.

Use `film-project` section 3 for path lookup and the layout check. Every gate runs it.

## 1. Five rules any agent can apply without reading further

1. **Numbers are stages, plain words are machinery, capitals at the root are the files everyone reads.** A
   numbered folder holds the work of one stage. `src/`, `public/`, `tools/` and `checkpoints/` serve every stage.
2. **From stage 4 on, folder number = stage number + 2.** Stage 7 (takes) is `09-takes/`, stage 11 (final) is
   `13-final/`. Stages 1 to 3 use the director's own folders `02-treatment`, `01-song` and `03-review`;
   `04-archive` and `05-research` are libraries that stage 3 opens and later stages add to.
3. **Every stage folder uses the same small set of names**: `README.md`, `log.md`, `picks.json`, `prompts/`,
   `tasks/`, `reviews/`, `pages/`, `out/`, `media/`. An agent that knows one stage folder knows them all. The
   director's decision JSONs (a page's Copy decisions JSON or Save .json) go in that stage's `reviews/`, named after
   the page and the date, such as `06-production/reviews/production-2026-12-13.json` (director, 13 Dec 2026).
4. **Media lives only in folders named `out/` (made for this film) or `media/` (material that existed before the
   film or was received as is: the Suno master, archive footage, the director's own recordings).** Both are
   git-ignored at any depth, so a new clone needs the original media. The tracked print assets are listed in section 8.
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
  AGENTS.md                 the rules every agent obeys: read order, this layout, write rights
  CLAUDE.md                 starts with "@AGENTS.md", then the lead's operating manual: commands, clocks, traps (section 13)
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
    auditions/              auditions.json (rounds, scores)
    pages/takes.html        [gen] newest round first, paused Suno embeds
    history/                earlier lyric drafts sent to Suno and rejected rounds (append only)
    media/                  [ignored] only the chosen download, never re-encoded or replaced
    out/stems/              [ignored] stems split from the master, named by tool and date

  02-treatment/             stage 1: words and treatment, written with the director
    treatment.md            the treatment the director signed off at C1; never edited after C1
    words/                  lyric drafts lyrics-vNN.md written in stage 1 (append only)
    history/                earlier passes, treatment-vNN.md

  03-review/                stage 3: scenario from the WAV
    README.md               which file is the working treatment
    review-memo.md          the adversarial review of the treatment
    treatment-vNN.md        THE WORKING TREATMENT (scenario); each pass beside the last, with -changes.md
    analysis/               the song measured: CUES.md, bars.csv, beats.json, words.json, sections.csv,
                            song-map.json, the Suno aligner export, shot-list-rules.json
    pages/                  treatment.html, the C3 decision page [gen]

  04-archive/               library from stage 3 on: real material; the director decides its use
    README.md               how material is fetched and the basis of use the director relies on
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

  06-production/            stage 4: the pre-production package, finished before picture generation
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
    world/                  world.json (the world book, the one source), WORLD.md [gen]; README.md
    model-book/out/         [ignored] hard links to the picks in 07-sheets/out/ [gen]
    tasks/                  paste-ready briefs: FLOW-TASK-*.md, CODEX-BUILD-BRIEF.md (shared filename for any builder)
    reviews/                BOOK-REVIEW.md (the lead's review before C4), package reviews, LOCATIONS-*.json (the
                            director's camera exports, saved unedited) and LOCATIONS-*-applied.md
    pages/                  PRODUCTION.html, shot-list.html, model-book.html, spaces.html, board.html,
                            locations.html (the interactive camera review, film-blockout build_page.py) [gen]
                            world.html and world-proposed.html (the world book and its PROPOSED calls) [gen]

  07-sheets/                stage 5: cast turnarounds, measuring sheet, looks, props, sets with four wall views
    README.md               rounds so far, what passed, what waits
    pages/generate-now.html [gen] runnable Flow cards for the director
    tasks/FLOW-TASK-rNN.md one task per round; frozen once handed to the director
    prompts/<id>.md         one prompt per sheet; "Repair rNN" sections appended, never rewritten
    picks.json              the chosen try per id, with date and reviewer (the only record of a pick)
    log.md                  the lead's log of each round
    reviews/SHEETS-rNN.md   the lead's full-size review: SHA-256, PASS/FIX/REDO, paste-ready fix prompt
    reviews/FIX-LOG.md      fix and follow-up rounds, one change each
    out/tries/<id>-rNN.png  [ignored] every try
    out/<group>/<id>.png    [ignored] convenience hard link to the pick (cast, looks, props, sets; a measuring sheet sits in cast/, neverAttach)
    out/walls/<SET>-<D>.webp [ignored] four wall views, directions in `references/naming.md`
    out/prior/              [ignored] replaced picks, keyed by SHA-256
    out/crops-rNN/          [ignored] review crops
    out/action-pass/        [ignored] action-pass stills

  08-frames/                stage 6: first frames (and end frames), in batches of about 12, only for shots whose sheets passed
    README.md               batches and their state
    pages/generate-now.html [gen] runnable Flow cards for the director
    tasks/FLOW-TASK-bNN.md one task per batch; frozen once handed over
    prompts/<ID>-start.md   still prompts; <ID>-end.md for end frames
    picks.json              the pick per frame
    log.md                  the lead's log
    reviews/FRAMES-bNN.md   the lead's review per batch; reviews/FIX-LOG.md for repairs
    out/bNN/tries/<ID>-start-rNN.png   [ignored] every try
    out/current/<ID>-start.png         [ignored] hard link to the pick
    out/pre/<ID>-pre-<pass>.png        [ignored] the frame before a repair pass

  09-takes/                 stage 7: video per supplier, prompts written after looking at each still, in budget
    README.md               suppliers in use, budget used, what waits
    generate-now.json       the clips cleared to run now, with a budget line each [gen]
    regen-NN.json           each regeneration round; closed rounds are never edited
    takes.json              every take: supplier file name, id, take number, source frame
    verdicts.json           the lead's verdict per take
    PICKS.csv               the take kept per clip, with in and out
    log.md                  the director's download log
    reviews/TAKES-rNN.md    review reports per round
    <supplier>/prompts/     one card per clip (flow/, seedance/, a voice supplier, others)
    seedance/ledger.jsonl   tracked kit spend. Requests live in seedance/out/takes/<id>/requests.json
    <supplier>/sync/        <ID>-tNN.sync.json measured sync per take
    <supplier>/media/       [ignored] inputs sent to the supplier (vocal-window stems)
    <supplier>/out/raw/     [ignored] downloads under the supplier's own file names, never renamed
    <supplier>/out/<ID>-tNN.mp4  [ignored] hard links made by the ingest tool, mapping kept in takes.json

  10-code/                  stage 8: code-made pieces (Three.js, Blender, Remotion, game captures)
    README.md               the pieces, how to render each, the render lock and GPU flags
    <piece>/SPEC.md         what the piece must show, its length, its acceptance checks (source in src/pieces/<piece>/)
    <piece>/review.md       the lead's review of each version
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
    decisions/              original dated decision exports
    response-vNN.json       what was done for each note, routed to stills, takes or code
    CHECK-vNN.md            the lead's checks of each cut (and QC-vNN.md)
    iterations.json         which take and frame each shot used in each version
    lip-table-vNN.json  reuse-vNN.json   sync and reuse tables per version
    pages/review-vNN.html   the cut review page [gen]
    out/vNN-imgNN.png       [ignored] frames grabbed for the notes

  13-final/                 stage 11: upscale or native 4K, the record, the launch kit
    FINAL.md                what was delivered: files, hashes, tools, credits
    PRODUCTION-JOURNAL.md   the numbered record used to write the print HTML for the journal PDF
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

Use `templates/layout.json` under `stageFolders` for stage numbers and
`film-director/references/pipeline.md` for owners and gates. Code enters the cut between gates,
so stage numbers alone cannot identify the next approval. A stage reads earlier stages' folders freely and
writes only into its own home; media it needs from an earlier stage is linked with a tool, never copied.

## 4. The README of each stage folder

`init_project.py` writes one in every folder it creates (from `templates/layout.json`: `folders` for what each
holds and who writes it, `stageReadmes` for the names and when the stage is done), in this fixed form, kept short:

```text
# 09-takes  (stage 7: video per supplier)
Holds: take plan outputs, cards per supplier, downloads, verdicts, picks
Written by: the lead (prompts/, generate-now.json, regen-NN.json, takes.json, verdicts.json, PICKS.csv, reviews/);
            the director (<supplier>/out/raw/, log.md); the ingest tool (<supplier>/out/<ID>-tNN.mp4, sync/)
Never: overwrite or rename a file in out/; record a pick by moving a file; write outside this folder
Ignored media: <supplier>/out/, <supplier>/media/
Names: <ID>-tNN.mp4, regen-NN.json, TAKES-rNN.md
Done when: gate G7 passes (check_gates.py)
```

## 5. Root files: these and nothing else

- **Read first, in this order:** `AGENTS.md`, `HANDOFF.md`, `project.json`. Read `LAYOUT.md` before writing a new
  kind of file, and `DECISIONS.md` before changing canon or spending.
- `AGENTS.md` is the one rule file for every agent. `CLAUDE.md` begins with `@AGENTS.md` and adds the lead's
  manual. An optional `GEMINI.md` may point to `AGENTS.md`.
- `LAYOUT.md` is the same in every film. Its "Deviations" section starts empty; a film that keeps an older folder
  (section 12) lists it there with its standard home, as do root files the standard does not name yet (`.mcp.json`,
  a code film's `vite.config.js`, tool caches such as `.ruff_cache/`).
- `project.json` gains `"layout": "numbered-v1"` and a `paths` map, key to path (`"takes": "09-takes"`,
  `"shotInputs": "06-production/shot-inputs.json"`; `init_project.py` copies the full list from
  `templates/layout.json`). Scripts resolve paths through this map (`scripts/film_layout.py`), never through
  literals where supported; `film_layout.py <film> <key>` prints one. Paths outside the repository appear only under `external`
  (the shared social folder, the series calendar).
- No loose lyrics, treatments, task files, shot lists or post texts at the root: each has a stage home. (Film 6
  had about 120 loose root files and film 1 about 15; both were hard to search.)

## 6. Naming

Use `references/naming.md` for ids and versions. Keep original supplier downloads in
`09-takes/<supplier>/out/raw/` so a name change never breaks the intake record.

## 7. Who may write where

Resolve the role in `templates/layout.json` under `roles` and check `writers` in
the folder entry (only the listed writers may write; `neverWrites`, where present, names roles barred outright). The generated `LAYOUT.md` and folder READMEs spell these out.

- The director owns the brief, picked sound, download decisions, notes and scheduling.
- The production lead records approvals, prepares Flow cards and files the director's downloads
  under `07-sheets/out/` or `08-frames/out/`. Preserve every original. See `film-director` section 4
  for the image route. The lead owns reviews, data and task briefs.
- Give each code builder an exclusive piece under `src/pieces/` or the designated `src/blockouts/`
  and its own render directory. This keeps one build from replacing another piece's output.
- Reviewers write a report in the judged stage and leave the source alone. The lead merges findings.
  Helpers work only on assigned Shorts or research. Post writers prepare drafts only.
- Builders write only declared outputs and refuse to run if they would change a hand-kept file. Leave prior checkpoints and watched files untouched.

## 8. Git and media

See `templates/gitignore.tmpl` for patterns and exceptions. A `.gitignore` negation cannot reopen a file under
`**/out/`: add a manifest there with `git add -f` by name.

- Git holds code, data, documents, generated pages, small SVG plans, the recipe HTML, its images and the two
  PDFs (at most 7.5 MB and 7.9 MB, images 1200 px wide: `film-finish/references/recipe-format.md` and
  `journal-format.md`), and checksum manifests. `MEDIA.md` lists every `out/` and `media/` folder with its size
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

Use `flatToNumbered` in `templates/layout.json` for the old-to-new map. Override `project.json`
paths for an unmoved film and pass explicit arguments to tools without a path resolver.
A second copy of a checker in a standing handoff folder once polluted every search. Freeze
handoff copies under `checkpoints/` and exclude them from routine searches.

## 12. Existing films

The standard applies to every new film from 30 Nov 2026. An existing film moves only when the director picks it,
one film at a time, and never while a cut is frozen. `--fill` adds missing files only. Repeat the original
variant, `--story-file` and `--public` settings so it does not create a second story file.
Until a move, the film's `LAYOUT.md` "Deviations" section maps its own
folders to the standard homes, and agents follow that map. A move needs:

- a checkpoint first;
- `mv` inside one filesystem, never a copy, so inodes and the links from the shared social folder survive;
- every hard-coded path changed in the same commit (90 to 245 code files per released film on 30 Nov 2026);
- the film's own checks re-run, and the social folder's links checked after.

Older combined production folders can cover sheets through Shorts. Split them using the migration
map only after checking the film's paths. Leave any film the director marked off limits in place.

## 13. Project manual

`templates/CLAUDE.md.tmpl` keeps the import `@AGENTS.md` for compatible clients. Any agent can
read the two files directly. Keep commands, clocks, writers, generated outputs, scratch location
and traps current. Verify every command and date anything that can expire. The common rules,
film identity and director's instructions belong in `templates/AGENTS.md.tmpl`.

## 14. The traps list: what belongs there

Each is a class; write the project's own instance with its file.

- **Builders that write back into a hand-edited file.** Film 7's old builder would have written old shot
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

Scratch on disk, outside the project, named in `CLAUDE.md` (`init_project.py --scratch <folder>`). See `film-workflows` sections 6 to 8 for memory limits, keeping the machine awake and resuming by run id.

## 18. Exceptions

Use the Deviations table in section 12 for a retained layout. Keep the cross-film calendar outside
the film under `project.json` in `external`. The generated layout lists the active exceptions.
