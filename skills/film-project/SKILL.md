---
name: film-project
description: "Start or resume a film, music video or documentary. Create the numbered project layout, prepare the pre-production package, record decisions, map shots to skills and check gates G0 to G13. Use to locate files, check readiness before generation, build the model book, validate a shot list or resolve attachments."
---

# Film project

## 1. Start or resume

Set `SKILLS` to the absolute directory containing the skills. The scripts use standard Python 3.
Choose a new or empty directory. Replace the sample title and slug.

```bash
P="$SKILLS/film-project/scripts"
python3 "$P/init_project.py" new-film --title "New Film" --slug new-film --dry-run
python3 "$P/init_project.py" new-film --title "New Film" --slug new-film
cd new-film
```

- Set `--fps`, `--kind`, `--stills`, `--cut`, `--master` and external `--scratch` when needed.
  Use `--public` to keep the project story file local and `--story-file` to name it.
- `--fill` adds missing paths without replacing work. An older film moves only by director choice
  (`references/layout.md` sections 11 and 12). Read `AGENTS.md`, `HANDOFF.md` and `project.json`
  before resuming. Check the stage README, `LAYOUT.md` and decisions before writing.
- Record the brief in `00-brief/`. Use `film-director` section 1 for the first conversation.
  Fill the templates and remove template markers only after replacing the example content.
  Use `references/package.md` for the writing, timing, bibles, data and pages needed at each step.

## 2. Stage gates G0 to G13

Run from the film root. Report the next open gate first, the missing evidence and any decision needed.

```bash
python3 "$P/check_gates.py" .
python3 "$P/check_shot_list.py" .
python3 "$P/build_model_book.py" .
python3 "$P/build_model_book.py" . --check
python3 "$P/attachments.py" . --check
```

Use `references/gates.md` for the ordered checks and variants. Before G4, map the film to
the skills using `references/skills-sweep.md` sections 1 to 4. A stale map reopens the gate.

```bash
python3 "$P/check_skills.py" --map . --record
python3 "$P/check_gates.py" . --require G4
python3 "$P/check_gates.py" . --before-frames H010 H020
```

Stop on failure. Run the last command separately before each first-frame batch with its real ids.
Do not generate images or video or spend beyond the approved song round before G4.
A late review found 22 contradictions after pictures already existed. One wrong wall propagated
to every frame made from it. Agree the faces and written books first.

For generation routes, approval timing and the current spending hold use `film-director` section 4.
A gate pass cannot approve a job. For director pages use `film-books` sections 4 and 9.
Use `film-stills`, “Review and file checks”, to check the director's downloads before marking them ready.

## 3. The folder standard

Follow `references/layout.md` sections 1, 2 and 7. Keep new files inside the numbered stage or its
designated machinery. `templates/layout.json` defines paths and writers. `project.json` can override
paths per film. After changing the standard, regenerate `templates/LAYOUT.md.tmpl` with
`python3 "$P/layout_md.py"` and verify it with `--check`.

```bash
python3 "$P/film_layout.py" . shotInputs
python3 "$P/check_layout.py" . --strict
```

Fix violations before reporting done. Strict mode promotes warnings.

## 4. Names and ids

Use `references/naming.md` for stable ids, counters, prompts, reviews and frame clocks.
A renamed character keeps the same shot ids so reviews and takes still join to the shot list.

## 5. Single sources of truth

| File | Written by | Read by |
|---|---|---|
| `01-song/SONG.md`, `02-treatment/treatment.md`, `05-research/RESEARCH.md`, `03-review/analysis/CUES.md` | film-ideation (templates here) | film-project, film-text, film-books |
| `06-production/SHOT-LIST.md` | film-ideation (step 3); checked here by `check_shot_list.py` | film-project, film-books |
| `06-production/catalog.json` | film-characters (entries), film-stills (sheet paths, hashes) | film-project, film-books, film-graphics (graphics register) |
| `06-production/shot-inputs.json` | film-project (rows), film-stills (still fields), film-motion (the `take` object) | film-flow, film-seedance, film-books, film-conform |
| `project.json` | film-project | every gate and budget check |
| `09-takes/` takes, verdicts, regen lists | film-takes | film-flow, film-books, film-conform |
| `11-cut/` edit data, `12-notes/iterations.json` | film-conform | film-books, film-finish |

Use `references/consistency.md` sections 1 to 5 to rebuild, hash and reconcile the outputs.
The catalog and shot rows own facts. A change to generated prose disappears at the next rebuild.

## 6. Recording decisions

Append the director's dated words in `DECISIONS.md` using `templates/DECISIONS.md.tmpl`.
Identify the checkpoint or topic, evidence shown, question, scope and superseded decision.
A changed input needs a fresh answer. Follow `references/consistency.md` section 6 for downstream
records and `film-director` section 3 for hard choices. Never turn a recommendation into a decision.

## 7. Continuity across sessions

Update the project manual, traps, story and handoff as work changes (`references/layout.md`
sections 13 to 17). Keep the last good version, current gate, active run ids and next action.
A stopped run once survived a memory failure because the next session had the job id.

## 8. Git and media

Follow `references/layout.md` section 8 and `templates/gitignore.tmpl`. Track `MEDIA.md` and
checksum manifests so another machine can find missing media. Hard links share writes.
Copy mutable files for snapshots.

## 9. Variants

Use `--code-only` for a fully drawn film or `--documentary` for sourced material. See
`references/layout.md` section 10 for the build brief, provenance and which stages still apply.
