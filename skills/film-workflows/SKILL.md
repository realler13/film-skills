---
name: film-workflows
description: "Runs film work with several agents and keeps long sessions safe. Patterns: reviewers with a cross-checker, designers with a judge, writers then a critic, builds with exclusive folders and an integrator, notes rounds, research fan-out, each with a shared preamble, result shapes and evidence rules. Names which model does what by the director's split of 30 Nov 2026 (Fable for creative design, shot lists, plans and routing, verdicts, independent checks and post texts; Opus for builds, frame checks and skeptics; Sonnet for data work and inventories at low effort; Codex for stills and coded builds; Gemini optional), how to hand a prompt to Codex, and the format-capture rule. Operations: scratch on disk, memory caps, a render lock, one job at a time on a second machine, resuming, a handoff file, spending nothing while the director is away. Use when asked to 'run this as a workflow', 'use subagents', 'set up a judge panel', 'which model', 'write the Codex prompt', 'resume the build', or 'the session crashed'."
---

# Film workflows

How to split film work across several agents, and how to keep a session that runs for hours from losing its work.
The patterns come from sixteen workflow scripts run on one music video in November 2026 ("film 2" below), a
dozen on the film before it ("film 1"), the build, review and notes rounds of the films after ("film 3",
"film 4"), Codex's build of a coded film ("film 5") and the Codex sheet and still rounds of "film 7". All are
worked examples; nothing here assumes their character, tools or folders.

Models: the director's split of 30 Nov 2026 decides which model runs each agent and at what effort (Fable decides,
Opus makes and looks, Sonnet counts at low effort); see `references/model-split.md`.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `HANDOFF.md`
at the root, the `reviews/` folder of the stage being judged (or `12-notes/`), the `tasks/` folder of the stage a
Codex prompt belongs to, `14-shorts/FORMATS.md` and new folders in `checkpoints/`; agents' scratch stays outside the
project; never create new top-level folders; run check_layout.py before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at (this skill
builds no page itself; the rule goes into the brief of any agent that does).

This skill owns the **shape** of multi-agent work and the **operations** around it. It does not own:

- the workflow script API in Claude Code (`agent`, `parallel`, `pipeline`, schemas, resume): load the
  `workflow-authoring` skill before writing a script;
- what a brief asks for. The checklist a take reviewer uses is in `film-takes`, a design brief in `film-ideation`,
  a graphics build in `film-graphics`, the pages people decide from in `film-books`, the cut and its safety rules in
  `film-conform`. Who approves what, and how money is approved, is `film-director`.

## 1. One agent or several

Several agents are **opt-in**: use them when the director asks for a workflow, subagents, a panel or a parallel
review, or has agreed to one. Suggest it; do not start it unasked. It costs tokens and time, and every agent is one
more thing that can report work it did not look at.

| The job | Use |
|---|---|
| One shot, one take, one file, one question | one agent (yourself) |
| More material than one context can look at carefully (every shot of a cut, every take of a round) | reviewers by group + one cross-checker |
| A wide choice with no right answer yet (the look of the graphics, where lyrics sit) | designers + a judge |
| A long list of similar written items that must agree with each other (prompts for 30 shots) | writers, a critic, an assembler |
| A build with parts that can be made side by side | foundation, builders with exclusive folders, an integrator, verifiers, one fix pass |
| Facts spread over several providers or sources | one researcher per source + a recommender |

Scout first, by yourself: list the shots, find the files, measure what can be measured. A workflow is launched with
the work-list and the numbers already in its prompt.

## 2. The six patterns

Each has roles, a rule for who writes where, and a stop condition. `references/patterns.md` has the stage lists of
the sixteen scripts, the group sizes that were used, and what went wrong.

**A. Reviewers by group, then one cross-checker.** Split the material by a natural group (place, look, thirds of
the film, silent against sung). Each reviewer returns the same result shape. The cross-checker checks coverage
(every shot accounted for, auditing itself any that were missed), looks again at every positive finding, samples
the negatives so nothing was waved through, and writes the one final file.
*Writes:* reviewers only under `<scratch>/<job>/<their name>/`; the cross-checker writes one named project file in
the `reviews/` folder of the stage it judges (`07-sheets/reviews/SHEETS-rNN.md`, `09-takes/reviews/TAKES-rNN.md`),
or `12-notes/CHECK-vNN.md` for a cut.
*Stops:* after the cross-check. A shot with no usable take keeps its current plate and goes on the reroll list.
*Added by film 4:* reviewers run at **fixed stops** in the making (after the reference sheets, after the first
frames of the first clips, then per batch), not once at the end. They are given the strict standard **in words**
(for hands and props, the six-step check of `film-stills`; "fine for video" is not a verdict), open every pick at
full size, and read the maker's notes last and as claims, not evidence. The lead confirms every REDO itself before
it goes on a list, and does not overrule a strict hold to keep the schedule.

**B. Designers, then a judge who is the final author.** One agent first writes the inventory every designer works
from. Two or three designers work alone, each from a stated angle, to the same outline. The judge scores each on
named criteria, picks a base, grafts the best specific ideas of the others, cuts what clutters, settles every
conflict in a table with a reason, and writes the spec.
*Writes:* all in scratch; the spec goes into its stage folder after the director has read it (a motion-pass spec:
`11-cut/motion/SPEC.md`; a treatment: `03-review/treatment-vNN.md`).
*Stops:* at the spec. Open choices are listed for the director, not decided.

**C. Writers, a critic, an assembler.** Writers by group, plus one for what the groups share (looks, props,
places). The critic lists every problem with its exact fix: the text to replace, quoted, and the replacement. The
assembler applies the fixes it agrees with, reports the ones it rejected and why, writes the data file as
`.part` then renames it, and runs the page builder (`film-books`).
*Writes:* writers in scratch; the assembler writes the one data file in its stage folder (a take plan:
`06-production/shot-inputs.json`; a regeneration round: `09-takes/regen-NN.json`).
*Stops:* after one critique. A second round is a new decision.

**D. A build with an integrator.** A foundation agent creates the shared files and the contract. Builders work in
parallel, each in folders that are theirs alone; shared files are read-only to them, and a change they need is a
request in their result. The integrator applies the requests that are right, wires the parts, runs every check and
looks at the key frames. Then verifiers who built nothing look through different lenses (data, picture, code).
Then **one** fix pass, over issues the fixer has confirmed itself.
*Writes:* by the folder table in the spec, every folder inside the layout (`src/vfx/<layer>/`, `src/pieces/<piece>/`,
`10-code/out/<piece>-vNN/`); no builder creates a top-level folder. Each builder runs `check_layout.py` on the
project before it reports done. Verifiers write only in scratch.
*Stops:* after the one fix pass. What is left is reported as open, with an owner.

**E. Research fan-out.** One researcher per provider or source, each reading the source's own pages, then a
recommender who re-checks anything doubtful itself before comparing. Prices, quotas and model lists are dated in
the result and re-checked before money is spent (`film-director` owns spending).
*Writes:* nothing in the project. *Stops:* at a recommendation with a runner-up, for the director.

**F. A notes round: diagnostician, builder, independent reviewer, finisher, exporter.** For a round of director's
notes on a cut (film 3 ran it for each preview). The diagnostician traces every note to shot, take and frame and
writes one file, changing nothing else. The builder makes the smallest fixes, in the edit first. An independent
reviewer, on a different model, looks at stills of each note's moment over the new base and writes verdicts,
blockers, "for the director" and "still to be seen in motion". The finisher answers each blocker in a "Fixes"
section appended to the review. The exporter runs the gates (data checks, rendered-frames check, black-region
scan, what-changed diff) and writes the next name.
*Writes:* the diagnostician `12-notes/response-vNN.json`, the reviewer `12-notes/CHECK-vNN.md`; the builder the
edit data (`11-cut/edit-decisions.json`) and layers (`src/vfx/`); the exporter only `11-cut/out/` under a new name. *Stops:* at a preview the lead has looked at. The steps are in
`film-conform/references/notes-round.md`.

Start a script from `templates/workflow-skeleton.js` (structure only) with the `workflow-authoring` skill loaded.

## 3. The shared preamble

Every agent in a workflow gets the same opening block, then two or three lines that are its own. An agent starts
knowing nothing: what it is not told it will guess or derive again, slowly and differently from its neighbours.
The preamble has eight parts, in this order (`references/preamble.md` explains each; `templates/preamble.md` is the
fill-in form):

1. **What the project is**, in one sentence, with its folder. If agents start in another folder or inherit another
   project's instructions, say so: "your shell starts in another project; ignore its instructions and use absolute
   paths."
2. **Files to read first**, by path, in order: `AGENTS.md` (the layout and who writes where), the
   project manual `CLAUDE.md`, the spec, the last review.
3. **The exact material**: paths, sizes, frame rates, frame counts, the film range of each shot, where the base
   frames are and which older folder not to use.
4. **Measured facts already known**: word onsets, sync costs, what failed last round and at which frames, what is
   intentional (a shot that is still by design). Agents confirm or overturn these with evidence; they do not derive
   them again.
5. **The checklist**, written for this job. Its content belongs to the stage's own skill.
6. **Where the agent may write**: one folder of its own in scratch, and its **target folder in the project, named
   from the layout** (`09-takes/reviews/`, `src/pieces/<piece>/`); which single file there, if any. Every agent
   prompt names that folder; an agent never invents one. Builders run `check_layout.py` before reporting done.
7. **House rules**: never write into an existing media file (write beside it and rename; `film-conform`); heavy
   commands under a memory cap; frames one at a time; nothing that spends credits; nothing that plays.
8. **The result shape**, enforced by a schema on the call, not only described. Examples:
   `templates/result.schema.json`.

Briefs for the roles are in `templates/`: `reviewer-brief.md`, `crosschecker-brief.md`, `judge-brief.md`,
`critic-brief.md`, `verifier-brief.md`.

## 4. Evidence rules

Put these in the preamble, in these words or close to them. `references/evidence.md` has the reasons and the cases
they came from.

- **Frame numbers, not adjectives.** "The hand freezes from film 1274 to 1298" can be checked; "the ending feels
  stiff" cannot.
- **Look with the image tool.** Extract the frames, build a strip or a sheet (`film-books`), open it. A sheet
  nobody opened is not a review, and nothing is reported as done that was not looked at.
- **A disagreement is a lead, not a verdict.** A measurement that contradicts the eye, or two reviewers who
  disagree, means look again at full size.
- **Compare honestly; if the new take is worse, say so.** The newest thing is not the best by default.
- **Fixes only for verified issues.** The fixer confirms each issue first; a verifier can be wrong, and then the
  fixer says why and leaves it.
- **List what was checked and found right**, not only the faults, and every item covered, including those with no
  finding. An empty result is a failure, never a pass: check for it in the script.
- **Judge against the story and the board**, not against the prompt that made the take.
- The pass or fail of a round is computed from the returned fields in code, not taken from an agent's summary.
- **The lead looks at the deliverable itself** before showing it or starting the expensive render. Twice a checking
  agent's PASS was wrong: a preview with glitches and unreadable gags went to a 1080p render ("did you check the
  video before going to 1080?"), and a set of vertical promos was delivered half black. So: contact sheets through
  every gag, cameo and chorus, a per-frame scan for spikes and for black regions (`film-conform/scripts/black_region_scan.py`), a frame strip of every deliverable, and no final render until the director has
  approved the preview.
- **A review states its limits**: what was not looked at, and what stills cannot show.

## 5. Which model does what

**The rule is the director's split of 30 Nov 2026, in `references/model-split.md`**: Fable for the hardest and
most important work (creative design, shot lists, plans and routing, final judgement, independent checks), Opus
for building, frame checks and skeptics, Sonnet for data work and inventories at low effort. That file has every
task with its model and effort, the patterns with a model per stage, how to set both in a script, and the
precedence. The table and the rules below are its summary; where anything here differs from it, the split wins.

The roles as the director set them, **November 2026; model names and availability change, re-check them with the
director at the start of each project**. A per-film instruction in the project manual wins over this table.

| Role | Model (Nov 2026) | Source |
|---|---|---|
| **The hardest and most important work**: creative design, the scenario from the WAV and its gags, shot lists, plans and routing (take plans, notes), the judge, the cross-checker, round verdicts, independent checks | Claude Fable; high effort only where the result decides money, the director's time or what ships | the director, 30 Nov 2026 (`references/model-split.md`) |
| **Building and looking**: builds, edits, graphics passes, tracking, renders, fixes, the integrator, reviewers, frame checks, the skeptics who try to disprove findings, finding and reading research sources | Claude Opus | the director, 30 Nov 2026 |
| **Post texts**: titles, descriptions, X and LinkedIn posts, Short texts, every claim researched and sourced (`film-shorts`, `film-launch`) | Claude Fable | the director, 29 Nov 2026: posts on Fable "for more creative touch", with "thorough research" |
| **Data work and inventories**: surveying files, bookkeeping, renaming, counting, manifests, calendars, offload lists; never a check that judges a picture | Claude Sonnet, low effort | the director, 30 Nov 2026 |
| **Still-image checks** at full size: hands, props, canon, measurements, crops, lettering (`film-stills`) | Claude Opus, never a cheaper model | the director, 29 Nov 2026: "opus for stills checks would work better" |
| **Stills and sheets** (with its image model), and on film 5 **the coded film** itself (`film-code`) | Codex | film 7's sheet and still rounds; film 5 was built and rendered by Codex from Claude's build brief |
| **Part of the Shorts work** (`film-shorts`), optional: above all a second editor for real-footage cuts | Gemini, for example in Antigravity | Claire Vo's How I AI video of 30 Nov 2026 (Gemini 4 Neon in Antigravity). **Untested here (Nov 2026)** |

Rules that go with the table:

- **Ask the director before switching models**, for a role or mid-run. When a model's limit runs out, ask whether
  to wait or move on; never switch silently (`references/resume.md`). When work passes from one agent to another,
  continue it as it stands unless asked to review it: the director said so when a re-edit was moved between
  models on film 6.
- **The checker is not the maker.** Codex makes the stills and Opus checks them; a Claude builder's work is checked
  by an agent that did not build it. Where this skill says "the strongest model" (patterns, resume), read the model
  `references/model-split.md` gives that task: Opus for builds and frame checks, Fable for verdicts and
  independent checks.
- **Split every picture check in two**: sizes, lengths, counts and crops go to scripts, which answer the same
  whatever model runs them; garment, side, hand and prop faults go to Opus at full size with 2x crops. Reviewing
  stills and takes by the strict standard is not "reading": film 4's cheap passes over thumbnails are what the
  director rejected, and a judge on a documentary's stills round found eight faults the maker's log had passed,
  every one a small detail found by eye (`film-stills`, Checks).
- **Gemini runs in the director's own account, not by Claude.** Claude writes the brief and the prompt; the
  director runs it; its output (a cut list, timings, captions) goes through the same checkers as Claude's work
  before anything is rendered (`film-shorts`). Try it on one recording first and record the result.
- Set the model on every call of a film workflow, by the split, so it holds whatever model the session runs on;
  set effort only where the split raises or lowers it (`references/model-split.md`, sections 4 and 5). The
  history and the older wording: `references/models.md`.

## 6. Resume

A workflow run has a run id. After a crash, a usage limit or a deliberate stop, relaunch the same script with that
id: agents that finished return their saved results, and the first unfinished one runs live. Three habits make
that work (`references/resume.md`):

- Record every run id, with the script's path, in the handoff file the moment the run starts.
- Do not edit the prompt or the options (a `model:` override included) of a finished agent before resuming; the
  saved prefix ends at the first changed call. To change one anyway, embed its result in the script as a literal.
- A run stopped by a usage limit leaves its work on disk: continue from the stopped agent's transcript and the
  files, never from scratch.
- Append a **resume note** to the prompts of the agents still to run: when the run stopped, what changed in the
  project since the earlier stages ran (plates re-cut, shared files moved, tracks now stale), what is therefore
  expected and not a fault, and any new house rule. `templates/resume-note.md` is the form; both of film 2's
  resumed builds carried one.

## 7. Operations for long jobs

Set these up before the first heavy command, not after the first crash. Commands and the reasons are in
`references/operations.md`; other platforms in `references/platform-notes.md`.

- **Scratch on disk.** `scripts/scratch_init.sh <project>` creates `~/.cache/<project>-scratch/` and prints the
  path; it refuses a RAM-backed place. On many Linux desktops `/tmp` is held in memory: scratch there counts against
  memory and is lost on reboot. *Learned on film 2:* one job holding 25 GB of frames, beside 8 GB of scratch in
  memory, ended the whole session.
- **Heavy jobs under a cap.** `scripts/capped.sh -- <command>` runs it under
  `systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0` (film 2's motion audit used 8G), so a
  runaway job dies alone. Where no cap exists it says so. If a capped job is killed, fix the approach; do not raise
  the cap.
- **Heavy renders take a shared lock.** Every Remotion render or whole-film encode takes one render slot
  (`flock <lockfile> ...`), inside the memory cap and niced, so two agents cannot start two at once. Light
  ffmpeg-only jobs (a mux, a concat, a stream copy) may skip the queue, still capped: about fifteen jobs once
  waited hours behind the lock on an idle machine. A second slot with its own lock is fine when memory allows;
  drop back to one under about 6 GB free. An export script that does not take the lock itself is wrapped by its
  caller. **Tell subagents the rule in the preamble**, or a permission check blocks them or they queue forever.
  **A lock is only as good as its cleanup**: a renderer that gave up waiting killed its launcher, the browser
  started later with nobody driving it and held the slot, and 23 render starts failed that afternoon. Tie the
  child's life to its parent (`setpriv --pdeathsig KILL` in the wrapper that takes the lock).
- **A command handed to the director names the wrapper by its full path**:
  `~/.claude/skills/film-workflows/scripts/render_slot.sh -- <command>` (and the same for `capped.sh`). The
  skill's scripts are not on his PATH, so a bare `render_slot.sh` fails in his terminal.
- **Browser renders use the software renderer, and never come in bursts.** Every Remotion or headless-Chromium
  render in a brief carries `--gl=swangle`, unless the composition really needs the GPU; `--gl=angle-egl` is for
  one watched check, never a batch. Two renders at once at most, through the render slots; many stills go into one
  run, not one command per frame. During any GPU render keep `journalctl -k -f` open and **kill the renders at
  the first burst of GPU timeout lines**: once "Failed to invalidate GPU context" appears the session is lost.
  *Learned after film 4:* parallel agents fired GPU still renders dozens a minute on a laptop whose desktop shares
  that GPU; the driver timed out and the whole graphical session ended, taking two running workflows with it.
  Put the rule and the exact flag in the preamble (`references/operations.md`, "GPU safety").
- **Real 3D renders on a second machine, one job at a time.** Once a piece's idea, timing and look are agreed, real
  3D (light, glass, reflections) is a Blender script rendered on a second machine that other users also render on.
  Every job takes that machine's shared lock **first**, then waits for any other Blender process, then runs; a job
  that waits without holding the lock can starve behind jobs that run back to back. No host name, user or path of
  that machine goes into a skill, a brief or a handoff that leaves the project. The job rules are in `film-code`
  (section 8 and `film-code/templates/blender-job.md`); `references/operations.md`, "A second machine", has the
  part every preamble needs.
- **Never background a chain that starts with `cd` and then calls a relative tool path.** Sister projects have
  tools with the same names; the chain can run the wrong project's tool. Use absolute paths.
- **Never message a running workflow agent.** On one system the message did not reach it: it resumed a second
  copy, which ran beside the first and rewrote a notes file as a blank template. Steer through files the agent
  reads (a queue, a stop flag, notes in its scratch folder) or wait for the run to end.
- **Source media is read-only on disk** (`chmod a-w`), not just by rule: a watching agent wrote ffmpeg output over
  three library videos, one left at 981 bytes. Extract to scratch.
- **Parallel agents extend shared files, never replace them.** An agent that rewrites a shared data file from its
  own copy deletes its neighbours' rows.
- **Frames one at a time**, or in small batches. No tool reads a whole film into memory. Write this rule into the
  preamble: the job that ended the session was an agent's.
- **Keep the machine awake** for the length of the job and put it back after: `scripts/keep_awake.sh start`, then
  `stop`, which records the inhibitor's process id and ends only that process; for runs across sessions, a user
  service that holds the inhibitor, checked active at each start. Scheduled wake-ups made inside a session die with
  it: write a timed start into the handoff file too.
- **Offload finished films' media, then verify, then wait**: upload to the director's cloud storage, check every
  file by checksum, and delete nothing until he approves the list (`references/operations.md`).
- **Render stills, not long sequences**, while other agents are working, and delete big intermediates when done.
- **Tools with dependencies carry their own environment** (an inline `uv` header with a pinned Python), because a
  system Python may lack the packages or behave differently. Check an output's content, not only its exit code:
  film 2 had a separated vocal stem that was silent with exit code 0 (`film-takes`).

## 8. While the director is away

Asleep, out, or simply not answering: **render, check, and list paths.** Spend no credits and start no paid job.
Open nothing that plays: no video in a browser or player, no autoplay, also not when they return, until they ask;
then in the director's own browser, paused.
Finished cuts are reported as paths with one line each on what changed. Questions wait in the handoff file with a
default beside each. `references/away-mode.md` has the full list, and what to say about players that do not show
an embedded caption track.

## 9. The handoff file

A build that will run for hours gets a `HANDOFF.md` in the project, pointed to from the project manual while the
work is open. It lets another session or another model continue after a limit or a crash. It holds: the goal in
the director's own words; what was found; decisions; what is done, dated; what is in flight, with run ids and where
results land; what is next, in order; open questions for the director; where scratch is, and that it may be
cleared. Template: `templates/HANDOFF.md.tmpl` (the same file `film-project` scaffolds, with a block for workflow
runs).

It sits at the project root, where the layout puts it. Update it when a run starts (its id), when a run ends (where the result is), at each decision, before anything
risky, and before the session is likely to end. Copy small results that matter out of scratch into the project as
they arrive, each into the stage folder it belongs to. Remove the file when the work is finished and documented.

## 10. Tool answers and secrets

- **Cache and save tool answers.** A wrapper that caches by tool and arguments makes a re-run of a generator free
  and identical; an answer a decision rests on is saved, dated, beside what it checked.
- **Save every tool answer you rely on.** `scripts/mcp_call.sh --endpoint <url> TOOL 'JSON-ARGS' OUTFILE` calls one
  MCP tool over HTTP and writes the text to a file (one retry on an empty reply), so any agent can use the server
  from a shell and every answer used can be read again later. Keep them in `<scratch>/mcp/` and copy the ones a
  decision rests on into the project (`05-research/notes/`, or the stage folder of that decision). Example, with the public server both films used:
  `scripts/mcp_call.sh --endpoint https://claudia.gallery/mcp get_guide '{"topic":"motion"}' <scratch>/mcp/guide-motion.md`
- **Secrets are never printed and never copied.** Keys live in one file with owner-only permissions, named in the
  ignore file. No agent echoes one, puts one in a prompt, a log, a handoff or a result, or copies the key file into
  a checkpoint folder. Say so in the preamble of any workflow that touches a paid service.
- **A paid job's id is saved beside its inputs** before waiting on it, so a restart adopts the job instead of paying
  twice (`film-seedance`, `film-graphics` for the upscale).

## 11. Doubts go to the director

Agents surface legal, brand and likeness doubts; they do not settle them. A real logo on a vehicle in a generated
take, a face that resembles a real person, a channel name on a screen, a fact with no primary source: each goes
into the result under a field of its own ("for the director") and from there into the handoff file's open
questions. Give every result shape that field.

When the film shows real people, as a documentary does, the preamble states the rules in words, and no agent may
relax them: no likeness of a real person is generated without that person's consent; generated or reconstructed
material is labelled on screen or in the credits; nothing generated is presented as genuine archive footage;
generated characters stay clearly fictional or consented. The full rules are in `film-director` and
`film-characters`.

## 12. Hand-offs to Codex

Codex is an agent outside the session: Claude writes a prompt, the director pastes it, Codex works, and Claude
reviews what it made. Film 7 ran every sheet and still round this way, film 5 its whole coded build. The rules
(`references/codex-handoffs.md` has the evidence; `templates/codex-prompt.md.tmpl` is the form):

- **Every Codex prompt starts with "Work inside the project layout (AGENTS.md)"**, names its target folder from the
  layout (stills: `07-sheets/out/` or `08-frames/out/` and that stage's `log.md`; a coded build: `src/pieces/<piece>/`
  and `10-code/out/<piece>-vNN/`), and is itself kept in the `tasks/` folder of its stage
  (`07-sheets/tasks/CODEX-TASK-rNN.md`, `08-frames/tasks/CODEX-TASK-bNN.md`, `06-production/tasks/CODEX-BUILD-BRIEF.md`).
- **The prompt a reviewer reads is the prompt Codex pastes.** One paste-ready block, in one file, is reviewed and
  then pasted unchanged. If the same prompt also lives in a data file or a builder, the review names every copy
  and all are fixed before the paste: film 7's first check of an action pass found one sheet prompt that said
  "right" for a man who stood on the left of that sheet, in the pass document, its JSON and its builder alike.
- **Every Codex prompt ends with a director's-decisions block**: dated, numbered, in the director's terms, and
  saying that it overrides the reports where they differ. Film 7's fix round carried four such decisions (who the
  scientist is, what she is, a sequence not to fix, all lettering in post), its follow-up three.
- **The hand-off is one line**, given in the chat with the task file's full absolute path:
  `Read <full absolute path> and follow the instructions in it.` Codex reads the reviewed file itself; the block is
  never retyped into the chat.
- **A first-frames task states the camera approval** for shots whose place has a blockout (`film-blockout`): a
  CAMERA APPROVAL section with the `check_gates.py --before-frames` pass, the guide render and the
  `<ID>-blockout.md` lines per shot, the shared-camera order and the shots held for camera.
- **Codex keeps its own log per round**, in the stage's `log.md`, one section per round (film 7 kept a fix-round
  log, a stills log and the follow-up's job list in the round's own folder; the layout now puts them in
  `07-sheets/log.md` and `08-frames/log.md`). Claude reads it last and as claims, never as evidence (section 4), and keeps it with
  the review it answers.

Still and sheet tasks say **"runs on the director's subscription, no cost limit"** and carry no dollar estimate,
cap or "stop at $N" line: the director's standing rule since 29 Nov 2026. What he approves for such a round is its
scope (which round, how many items: `film-director`). Credit-billed tools (Flow, Seedance, Topaz, a voice tool)
still need an explicit yes with a number. `scripts/check_codex_prompt.py` checks a prompt file for these rules,
the layout line included, before it is handed over.

## 13. Format capture

When the director likes a result, the correction that produced it is kept, not only the result. The same day:

1. Write it into the project's formats file (`14-shorts/FORMATS.md` for Shorts, owned by `film-shorts`; the project
   manual's notes otherwise): the date, his words, the file that shows it, and the correction as numbers (timings, sizes,
   positions, the prompt line that changed), not adjectives.
2. Propose it for the skill that owns that stage: a short note naming the skill, the section and the text to add,
   with the result as evidence. The skill changes only after the director's yes, and the change is logged in the
   skills' changelog.

This rule is owned here; `film-shorts` and `film-graphics` point to it. The habit of keeping a liked format in a
skill is Claire Vo's (How I AI, 30 Nov 2026), credited; none of her text is used. `templates/format-entry.md` is
the entry and the proposal.

Once a format is written into a skill, the request for the next one can be short: name the skill and the plan
file, and do not restate the rules in the prompt. A short prompt works only because the skill holds the format.

## Files in this skill

| File | Read it when |
|---|---|
| `references/patterns.md` | choosing a pattern, sizing groups, writing the stage list |
| `references/preamble.md` | writing the shared opening block |
| `references/evidence.md` | writing the checklist and the reporting rules |
| `references/resume.md` | a run was interrupted, or you are editing a script mid-run |
| `references/operations.md` | before a long or heavy job; after a crash |
| `references/away-mode.md` | the director has stepped away or gone to sleep |
| `references/platform-notes.md` | not on a Linux desktop with systemd |
| `references/model-split.md` | choosing a Claude model and an effort for any task or workflow stage: the director's split of 30 Nov 2026 |
| `references/models.md` | Codex and Gemini as agents; switching models; the history of the roles |
| `references/codex-handoffs.md` | writing a prompt for Codex, reviewing its round, keeping its logs; briefing Gemini |
| `templates/codex-prompt.md.tmpl` | the paste-ready Codex prompt with its director's-decisions block |
| `templates/format-entry.md` | the director liked a result: the formats-file entry and the skill proposal |
| `templates/` (role briefs) | the preamble, five role briefs, the resume note, the handoff file, result shapes, a script skeleton |
| `scripts/render_slot.sh` | running a heavy render inside the shared lock and a memory cap |
| `scripts/check_codex_prompt.py` | before handing a prompt to Codex: the layout line, decisions block, subscription line, no dollar cap; warns on home-folder paths |
| `scripts/` | `scratch_init.sh`, `capped.sh`, `render_slot.sh`, `keep_awake.sh`, `mcp_call.sh`; each has `--help` |

## Related skills

- `film-project`: the folder standard (`references/layout.md`, `templates/layout.json`) and `check_layout.py`.

- `film-director`: who approves what, the checkpoints, spending, the routing of notes.
- `film-ideation`: the scenario and research passes that run on Fable; design panels and research fan-out.
- `film-hook`: the song rethink panel (five writers, two judges and a critic per direction, a synthesis), pattern
  B with a critic, as a workflow template.
- `film-stills`: Codex as the drawing agent, the review stops, the strict check that runs on Opus.
- `film-code`: Codex as the builder of a coded film, and Blender on the second machine under its one-job lock.
- `film-shorts`: Gemini as an optional second editor, Short texts on Fable, the `14-shorts/FORMATS.md` file.
- `film-launch`: post texts on Fable with every claim sourced.
- `film-conform`: the notes round, media safety, the black-region scan.
- `film-takes`, `film-books`, `film-graphics`: what reviewers check, the pages people decide from, the overlay.
- `workflow-authoring` (Claude Code): the workflow script API.
