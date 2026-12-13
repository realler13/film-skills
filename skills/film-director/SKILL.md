---
name: film-director
description: Plan or resume a film, music video or documentary from the brief to the 4K release. Use for “make a film”, “where are we”, “what comes next”, choosing a skill, approving a budget, tracing archive footage or routing cut notes. Maps thirteen stages to twelve director checkpoints, including code-only and mixed films. Covers consent, provenance, safe snapshots, edit repairs and the final record.
---

# Film director

Start here for a request that spans stages. The director decides. The lead coordinates the work, prepares
the choices and records the answers. Read the skill for each stage before starting it.

**Folders:** Follow `film-project` section 3. Keep the brief in `00-brief/`, answers in `DECISIONS.md`,
progress in `HANDOFF.md`, snapshots in `checkpoints/`, sources in `04-archive/`, shot data in `06-production/`,
cut records in `11-cut/`, notes in `12-notes/` and the final record in `13-final/`. Run the layout check before
reporting completion. Paths to this skill's scripts, references and templates are relative to its folder. The scripts need python3
(standard library) and bash with GNU coreutils and findutils (`checkpoint.sh --hash` uses `sha256sum`, `sort -z`);
where there is no shell, read them as reference code and apply the rules by hand.

## 1. Start or resume

For a new project use `film-project` section 1 and its `scripts/init_project.py`. Send the unanswered
questions from `templates/first-conversation.md` together. Save the original request and answers verbatim.

- For a sung film start with the song. A face that drifts or a mouth off the beat can ruin a performance.
- For narration use the recording and word times. An illustration must land on the words it explains.
- For an archive film start with the sources and interviews. For mixed material also agree which gaps
  justify labelled reconstruction. See section 6 before choosing how to move a photograph.
- Decide separately which shots use generated takes, code, real material or a mix. Use `film-motion`
  sections 1 and 2 to choose the simplest motion that tells the truth about the source.

To answer “where are we?”, read `HANDOFF.md` and `DECISIONS.md`, then run the gate report.
If the handoff is missing, reconstruct it from the files and decisions (`film-workflows` section 9).
Report the last approval, first open gate, blocker and next action. A missing file is work for production.

```bash
# From the film root, set SKILLS to the directory containing the film skill folders.
python3 "$SKILLS/film-project/scripts/check_gates.py" .
python3 "$SKILLS/film-project/scripts/check_layout.py" .
```

## 2. The pipeline

[The thirteen stages](references/pipeline.md) map outputs to skills, gates and checkpoints. Follow the row
for the current stage and the variant in `project.json`. The numbered steps are the director's process of
30 November 2026. The stage number diverges from the gate number when code enters the cut.

- Before picture or video generation use `film-project` section 2 for G4 and the separate camera check
  before each first-frame batch. A late book review left 22 contradictions in work already drawn.
- Keep the cut playable end to end with labelled stand-ins while takes are missing. Check every code
  piece before inclusion (`film-code` section 3). Start the motion pass after C8 and the finish after C10.
- For parallel work, second machines and recovery, use `film-workflows` sections 2, 6 and 7.
  A task must name its writer and what that writer may change.

## 3. Director decisions

Use [the twelve checkpoints](references/checkpoints.md) for what to show, what to ask and how to record it.
A checkpoint is an answer. A gate checks that answer and the files on disk (`film-project/references/gates.md`).
A default is a recommendation. Only the director can accept it.

Lead every report and page with the decision or result. For an unresolved creative, story, brand or other hard
call, ask the director in one line (through the producer where the studio has one), with the recommended choice pre-ticked. An earlier
team mistook its own readings for the director's choices and had to withdraw the record.
Search the project before asking the director for a file, and say where you looked when it is not there. Save his decision JSONs in the stage's `reviews/` (named after the page and the date) and apply the notes he writes beside a choice (director, 13 Dec 2026).

**Director pages, checked 12 Dec 2026.** Use `film-books/references/pagekit.md`, “Decisions sit next to their pictures”.
The lead handles browser work, renders and screenshots outside any sandboxed worker (such as Codex). Open director pages in the director's browser (Brave Origin in
this studio) when requested, with players paused. Show runnable cards and kept material only. Keep failures in the review logs.
A director scrolling between a picture and a separate question list could lose track of the choice.

## 4. Spending and generation

Read [the spending rules](references/spending.md) before any quote, generation or retry. A review cannot
authorise a job that already ran. A quality complaint stops spending across all jobs.

**Image route, checked 12 Dec 2026.** For every project the director makes every generated image in Google Flow
with Nano Banana 3. Prepare generate-now cards with copyable prompts, run order, ordered attachments and save
names. Review the downloads at full size and check the files (`film-stills`, “Review and file checks”).
No agent, MCP or connector generates images, including sheets, edits, frames, posters, thumbnails and still
upscales. Drawing in code and extracting the film's own frames remain available.

Use `film-flow` section 1 for video in Flow. For Higgsfield video the per-job approval in
`references/spending.md` applies even inside an approved plan.

## 5. Notes, snapshots and final record

- Before a risky change use [Safe writes](references/safe-writes.md), including the hard-link warning.
  A watched cut must remain recoverable under its own name.
- Parse long notes with `templates/notes.md.tmpl` and [The notes file](references/checkpoints.md#the-notes-file).
  [Fix in the edit first](references/fix-in-the-edit.md) explains how to trace a fault before ordering a new take.
- At C10 use `templates/FINAL.md.tmpl` for the single `13-final/FINAL.md`. Record each accepted fault and
  the fix declined so a later session leaves it alone. `film-finish` sections 1 and 4 to 7 complete the lock,
  master hashes, checks, recipe, production journal and world book in the same record.

## 6. Real people and real material

Read [The four rules](references/real-people.md#the-four-rules) for consent, labels, honest archive and
fictional characters. Apply [the documentary chain](references/documentary.md) to any real source, including
a comment or television insert in fiction. An unlogged select can lose its attribution in every later edit.

Run `scripts/check_provenance.py` on `06-production/shots.json` (documentaries; `init_project.py --documentary`
makes it) before C6, C8, each showing and every export. A fiction film with real inserts logs them on the
screens board instead ([Real material in a fiction film](references/documentary.md#real-material-in-a-fiction-film)).
See [The check](references/documentary.md#the-check) for the source log, consent paths, credits check and
generated-material cue sheet. The script checks records. Inspect the rendered labels too.
