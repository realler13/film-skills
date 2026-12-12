# The model split

Which Claude model does which film work, and at what effort. **This file is the single place these rules live.**
Other files in the film skills point here and do not restate them; if one of them disagrees with this file, this
file is right and the other one is stale.

Dated **30 November 2026**. Model names, prices and limits change within weeks: re-check the split with the
director at the start of each project.

## 1. The split, in the director's words

The director, 30 Nov 2026, verbatim:

> Fable: the hardest and most important work. That means creative design, shot lists, plans and routing, final
> judgement, and independent checks. Higher effort goes only where it pays off.
>
> Opus: building, checking frames, and the skeptics who try to disprove findings.
>
> Sonnet: data work and inventories, at low effort.

Earlier standing notes that still hold, because they agree with it:

- **Post texts on Fable, with researched facts** (29 Nov 2026): titles, descriptions, X and LinkedIn posts, Short
  texts. Every claim is checked against a source and the research travels with the text.
- **Still and frame checks on Opus** (29 Nov 2026), at full size with 2x crops, never on thumbnails and never on a
  cheaper model.
- **A per-film instruction wins.** If the director says a film builds on one model, that film builds on that
  model (section 6).
- **Codex, with its own image model, makes stills and coded builds.** Claude writes the prompt, the director
  pastes it, Claude reviews the round (`codex-handoffs.md`).
- **Gemini is optional for part of the Shorts editing**, run by the director in his own account (`models.md`).

What this replaces: the rule of 29 Nov 2026 that everything "runs on Opus" unless a task felt harder or easier.
The judge, the cross-checker, the plan and the final verdict are no longer Opus work by default: they are Fable
work. `models.md` keeps the history.

In one line: **Sonnet counts, Opus makes and looks, Fable decides.**

## 2. Every film task, with its model

The rows follow the director's 13-stage process (`film-director`, section 2). "Default" effort means the effort
option is left out and the agent inherits the session's. The verbatim split in section 1 is the rule; this table
is its application, task by task, and where a row needs a judgement the reason is given.

| Task | Stage | Model | Effort | Why |
|---|---|---|---|---|
| Ideation: pitches, the device, the look, design panels | 1 | Fable | default | Creative design. Designers on a panel and the judge who writes the spec are both Fable. |
| Scenario from the WAV: shortlist, gags, references | 3 | Fable | high for the pass the director picks from | Creative design, and it decides what the whole film spends its seconds on. |
| Research behind the scenario | 3 | Opus finds and reads sources; Opus skeptics try to disprove each fact; Fable decides what goes in | default; low for the Sonnet list of sources already on disk | Finding is building, disproving is skeptic work, the choice is judgement. |
| Shot list on the WAV's clock | 3 | Fable | high | Named in the split. Every later credit and every hour of the director's review follows from it. |
| Bibles and books: canon, wardrobe, sets, props | 4 | Fable designs and checks the written book for contradictions; Opus builds the pages and the model book; Sonnet lists entries, ids and files | Fable default, Opus default, Sonnet low | Design and independent check, building, inventory, in that order. |
| Blockout cameras | 4 | Fable plans the cameras; Opus builds the blockout and checks its frames | Fable default, Opus default | A camera plan is a plan; a blockout scene is a build. |
| Sheet and frame checks (sheets, first frames, last frames) | 5, 6 | Opus reviews at full size; Opus skeptics try to overturn each PASS and each REDO; Fable gives the round's verdict | Opus default; Fable high for the verdict | Frame checks are named for Opus. The verdict decides what goes back to Codex and what moves on. |
| Codex prompts (sheet rounds, fix rounds, first frames, build briefs) | 5, 6, 8 | Opus writes the paste-ready prompt from the book; Fable checks it independently before the paste | default | Writing from a fixed book is building. The check must come from an agent that did not write it. |
| Take plan: supplier, approach, outputs, seconds, budget | 7 | Fable | high | Plans and routing, and it is where the video budget is committed. |
| Take prompts, each written after looking at its still | 7 | Opus writers, an Opus critic; Fable only for the final read of the generate-now list | default | Looking at a still and writing to it is building and frame work. |
| Take reviews | 7 | Opus reviewers by group; Opus skeptics on every positive finding; Fable cross-checker writes the one final file | Opus default; Fable high | The cross-checker's file decides rerolls, which cost credits. |
| Code builds (coded pieces, a coded film) | 8 | Opus, or Codex when the film is built there; Fable for the independent check of the result | default | Building. The determinism and frame-hash check is a script, whatever model runs it. |
| Edit builds: the conform, the rough cut, exports | 9 | Opus | default | Building. |
| Motion pass: spec, layers, tracking, stills over the picture | 9 | Fable writes the spec (designers and judge); Opus builds layers and checks frames; Fable does the independent check before export | Fable default, high for the spec's final author; Opus default | Design, then building, then a check by someone who built nothing. |
| Cut review and the notes round | 10 | Fable diagnoses and routes each note; Opus builds the smallest fix; Fable reviews independently; Opus exports | Fable high for routing; the rest default | Routing a note wrongly costs a generation or a day. |
| Finish: upscale, 4K master, recipe, journal | 11 | Opus builds and checks frames; Sonnet gathers the facts tables and hashes; Fable gives the go before the paid upscale and the final render | Opus default, Sonnet low, Fable high for the go | The go spends credits and fixes what ships. |
| Launch texts: titles, description, thread, LinkedIn | 11 | Fable writes; Opus fact skeptic; Fable finalises | default | Standing note: post texts on Fable with researched facts. |
| Shorts plan: which Shorts, ranges, formats, order | 12 | Fable | default; high for the plan the director approves | A plan. |
| Shorts texts | 12 | Fable writes; Opus fact skeptic; Fable finalises | default | Post texts. |
| Shorts render and QC | 12 | Opus renders and checks frames (strips, black-region scan); Fable gives the verdict on the pack | default | Building and frame checks; the pack's verdict is final judgement. |
| Calendars and Buffer drafts | 13 | Sonnet fills the calendar rows and prepares the drafts from texts already final | low | Data work. The schedule itself was decided in the Shorts plan and by the director. |
| Inventories and manifests: file lists, counts, hashes, sources logs, what exists per shot | any | Sonnet | low | Named in the split. |
| Offload: upload lists, checksum comparison, the delete list | after 13 | Sonnet | low | Data work. Checksums are computed by scripts, and nothing is deleted without the director's yes. |

Three rules that go with the table:

- **Scripts first.** Sizes, lengths, counts, hashes and crops are measured by scripts, which answer the same
  whatever model runs them. A model is asked only what an eye or a judgement must answer.
- **A check that judges a picture is never data work.** Sonnet lists the files of a round; it does not pass or
  fail a hand, a prop or a face.
- **The lead still looks.** Whatever model the lead session runs on, it opens the deliverable itself before
  showing it or starting the expensive render (SKILL.md, section 4). The split assigns agents; it does not
  delegate that look away.

## 3. Workflow patterns, with the model per stage

The six patterns of SKILL.md section 2 keep their shapes. These three chains say which model sits at each step.

**Find or build, disprove, judge.** For reviews, audits and any build that must be trusted.

```
finder or builder (Opus)  ->  skeptic (Opus)  ->  judge (Fable)
```

The skeptic gets the finding and the evidence paths, and is told to try to disprove it. It is not told what the
judge is expected to conclude. The judge reads findings and refutations together and writes the one final file.

**Inventory first, then design, build, check.** For anything made from material that must first be counted: a
motion pass, a book, a Shorts pack.

```
inventory (Sonnet, low)  ->  design (Fable)  ->  build (Opus)  ->  independent check (Fable)
```

The inventory is facts only (ids, paths, ranges, counts), in a fixed shape, so the designer starts from a list
and does not spend its effort finding files. The checker did not design and did not build.

**Write, check the facts, finish.** For every text that will be posted.

```
writer (Fable)  ->  fact skeptic (Opus)  ->  final (Fable)
```

The fact skeptic opens each source itself and tries to disprove each claim, handle and date. The final pass
applies what was disproved and changes nothing else that was already sourced.

Mapped to the six patterns:

| Pattern (SKILL.md section 2) | Sonnet, low | Opus | Fable |
|---|---|---|---|
| A. Reviewers, then a cross-checker | the coverage list | reviewers, skeptics | the cross-checker |
| B. Designers, then a judge | the inventory | none | designers, the judge |
| C. Writers, a critic, an assembler | the shared lists | writers, the critic, the assembler | the final read, when the list commits money |
| D. A build with an integrator | file and data inventories | foundation, builders, integrator, frame verifiers, the fixer | the independent check after the fix pass |
| E. Research fan-out | lists of what is already on disk | researchers, skeptics | the recommender |
| F. A notes round | none | builder, finisher, exporter | diagnostician, independent reviewer |

## 4. Effort

Effort is a second dial, set per agent. The director's rule: **higher effort goes only where it pays off.**

- **Sonnet data stages: low.** Always. If a Sonnet stage seems to need more, it is not a data stage; give it to
  Opus.
- **Opus stages: default.** Leave the option out. Builders, frame checkers and skeptics inherit the session's
  effort.
- **Fable stages: default, and high only where the result decides money, the director's time, or what ships.**
  That means shot lists, take plans, routing of notes, cross-checker and round verdicts, and the go before a paid
  render. A design draft that a judge will read next does not need it; the judge may.
- **Never high effort on bookkeeping.** Not on inventories, manifests, calendars, renames or offload lists,
  whatever model runs them.
- When unsure, leave effort out. Raising it is a decision with a reason, written as a comment next to the option.

## 5. How to set it

**In a Workflow script**, the model and the effort are options of each `agent()` call: `model` is `'fable'`,
`'opus'` or `'sonnet'`; `effort` is `'low'`, `'medium'`, `'high'`, `'xhigh'` or `'max'`. Leave either out to
inherit the session's. Check the option names against the `workflow-authoring` skill before launch.

```js
const inventory = await agent(`${COMMON}\n\nList every shot with its files and frame counts.`,
  { label: 'inventory', phase: 'Inventory', model: 'sonnet', effort: 'low', schema: INVENTORY })
const reviews = await parallel(GROUPS.map(g => () =>
  agent(`${COMMON}\n\nYOUR ITEMS: ${g.items}`, { label: `review:${g.name}`, phase: 'Review', model: 'opus', schema: REVIEW })))
const skeptics = await parallel(findings.map(f => () =>
  agent(`${COMMON}\n\nTry to disprove this finding. Look at the frames yourself.\n${JSON.stringify(f)}`,
    { label: `skeptic:${f.id}`, phase: 'Skeptic', model: 'opus', schema: VERDICT })))
// high: this file decides the rerolls, and rerolls cost credits
const final = await agent(`${COMMON}\n\nFindings and refutations:\n${JSON.stringify(pairs)}`,
  { label: 'judge', phase: 'Judge', model: 'fable', effort: 'high', schema: FINAL })
```

Set the model on **every** call in a film workflow, so the split holds whatever model the session happens to run
on. Changing the `model` or `effort` of a call that has finished makes a resume run it again (`resume.md`): to
change one anyway, embed its saved result in the script as a literal.

**With the Agent tool** (one subagent, no script), pass the model with the call and put the role in the first
line of the prompt:

```
Agent({ description: 'Inventory of round 3 stills', model: 'sonnet',
        prompt: 'Data work only: list every file in 08-frames/out/ with its shot id, size and SHA-256. Judge nothing.' })
```

If the Agent tool on your system has no effort option, the subagent inherits the session's effort; keep data
tasks small and say "data work only, judge nothing" in the prompt. Check the tool's own parameter list, which
changes between versions.

## 6. Precedence

1. **A per-film instruction from the director.** Written in the project manual or `DECISIONS.md`, dated, in his
   words. "This film builds on Opus" means its builders run on Opus even where this file would say otherwise, and
   only for the roles he named: the rest of the split still applies.
2. **This split.**
3. **Convenience.** The model the session happens to be on, the model with limit left, the model that is faster
   today. Convenience never overrides 1 or 2 silently: when a limit runs out, ask the director whether to wait or
   move on (`models.md`, "Switching", and `resume.md`).

Two rules sit above all three and are not about models: the maker does not check its own work, and nothing spends
credits without the director's yes (`film-director`).

## 7. Anti-patterns seen in these films

- **A builder grading its own work.** The maker's log passed stills on which an independent judge then found
  eight faults, every one a small detail found by eye. The agent that builds reports what it did; a different
  agent says whether it is right.
- **A checker anchored on the builder's report.** Twice a checking agent's PASS was wrong and a faulty preview
  went on to an expensive render or a delivery. A checker reads the maker's notes **last, and as claims**; it is
  given the material, the standard in words and the paths, and opens the frames before it opens the report.
- **Fable spent on inventories.** Listing files, counting frames and filling calendars on the strongest model, at
  its normal effort, buys nothing: the answer is the same from Sonnet at low effort or from a script. The cost is
  the limit running out before the shot list or the verdict that needed it.
- **A skeptic told the conclusion.** "Confirm that shot 12 is fine" produces a confirmation. The skeptic's brief
  says "try to disprove this", gives the finding and the evidence paths, and leaves out what the lead, the
  builder or the judge hope to hear. If uncertain, it reports the finding as not proven.
- **Cheap passes over thumbnails called a review.** Film 4's hand and prop faults went through this way. Frame
  checks are Opus work at full size; this is why the split names them.
- **High effort everywhere.** It hides where the real decisions are and slows every stage. If more than a few
  calls in a script carry `effort: 'high'`, re-read section 4.
