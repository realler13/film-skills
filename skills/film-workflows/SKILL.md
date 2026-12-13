---
name: film-workflows
description: "Plan and run film work with several agents. Choose reviewers and a cross-checker, a design panel, writers and a critic, parallel builders, researchers or a notes round. Assign models, write a handoff, verify evidence, manage memory and render slots, resume a stopped build, work while the director is away or save a successful format. Use for requests to split a review, brief another agent, run a panel, recover after a crash or check a build before delivery."
---

# Film workflows

Folders: read `AGENTS.md`, `HANDOFF.md`, `project.json` and the stage's `README.md` in the film project.
Use the stage's `tasks/` for briefs, the stage's `reviews/` for results, `14-shorts/FORMATS.md` for edit formats, `12-notes/` for cut reviews and `checkpoints/` for snapshots.
Follow `film-project/references/layout.md` sections 1 and 7. Run `film-project/scripts/check_layout.py`
on the project before reporting done. Paths below are relative to this skill or, for numbered stages, the film.

## 1. One agent or several

Start alone. Inventory the files, shot IDs, frame ranges and known measurements. Keep one small job with one
agent. Get agreement before delegating any part, including a single outside review. Every extra reviewer
costs time and can claim to have checked an item nobody opened.

## 2. Choose a pattern

Pick the matching section in `references/patterns.md` for write permissions, group sizes and stopping points.

| Job | Pattern | Brief |
|---|---|---|
| More takes or frames than one reviewer can inspect | A. Reviewers by group, then a cross-checker | `templates/reviewer-brief.md` and `templates/crosschecker-brief.md` |
| Several plausible designs | B. Independent designers, then a judge who writes the proposal | `templates/judge-brief.md` |
| A long list that must agree across groups | C. Writers, critic, assembler | `templates/critic-brief.md` |
| Parts of a build with separate owners | D. Foundation, builders, integrator, verifiers, one fix pass | `templates/verifier-brief.md` |
| Facts spread across providers | E. One researcher per source, then a recommendation | `research` in `templates/result.schema.json` |
| Director's notes on a cut | F. Diagnosis through export | `film-conform/references/notes-round.md` sections 1 to 6 |

## 3. Brief the team

Fill `templates/preamble.md` once using `references/preamble.md`. Add the role, assignments, write access
and result shape for each agent. Read one assembled brief end to end. Verify every input path and range.
Use `templates/result.schema.json` to validate replies, with the runner's schema support or a separate check.
For a review without a workflow engine, use the coverage check in `references/patterns.md`, section A.

## 4. Check the evidence

Use `references/evidence.md` before accepting any result. A reviewer once passed an export with two figures
where the builder's proof showed one. The lead checks the actual deliverable before showing it or starting
an expensive render. Frame checks, export scans and the limits of those tests are in `film-conform` section 5.

## 5. Assign roles

Use `references/model-split.md` for the dated assignments and effort, and `references/models.md` for
switches and outside sessions. Match the work to the role regardless of which agent leads.

**Browser work belongs to the lead** (checked 12 Dec 2026). Codex never runs a browser in its sandbox.
Send page rendering, screenshots and browser-based frame requests to a lead who can run them.
If none is available, report the outstanding visual check. Never report a page passed from its source alone.
For director pages use `film-director` section 3 and `film-books/references/pagekit.md`, “Checks”.

## 6. Resume a stopped run

Follow `references/resume.md`. Reuse finished results only after checking their contents. A changed model
option once repeated finished stages. Put new facts in `templates/resume-note.md` for unfinished work only.

## 7. Operations for long jobs

Start with the checklist in `references/operations.md`. Use `references/platform-notes.md` for alternatives.
Give the director the resolved absolute wrapper path in a local command. A bare script name failed outside
the skill folder. Read each script's `--help` before changing defaults.

## 8. While the director is away

Follow `references/away-mode.md`. Continue independent checks, keep playback off and leave paths to results.
A cut once started playing in the room without a request.

## 9. The handoff file

Use the existing root `HANDOFF.md`. `templates/HANDOFF.md.tmpl` adds a run table to the project handoff.
Record each run as soon as it starts and update it at every decision, stop, risky change and finish.
Copy lasting results from disposable scratch to their stage as they arrive. Link the active handoff from
the project manual and retire a run's handoff only once the work is documented. The root `HANDOFF.md` is
updated or emptied, never deleted: `check_layout.py` requires it. See `film-project/references/layout.md` section 16.

## 10. Tool answers, costs and private data

- For spending and holds use `film-director` section 4 and the latest `DECISIONS.md`. Carry the current
  hold into every brief. A deadline or reset never grants approval.
- Record any approved paid job ID beside its inputs before waiting. On restart check its status first.
  This prevents a second charge for work already queued.
- Save dated read-only answers by tool and arguments in scratch. Preserve sources for decisions in
  `05-research/notes/` or the relevant stage. Reuse unchanged answers, refresh quotes before spending.
  `scripts/mcp_call.sh` saves a text reply over HTTP. Use it only for permitted read-only queries.
  It can retry an empty reply, so a call with side effects could run twice.
- Keep credentials in one owner-only, ignored file. Exclude it from checkpoints. Keep secrets and
  private machine details out of prompts, results, logs and handoffs.

## 11. Ask the director

Apply `film-director` section 3 for the report order and pre-ticked choices. Collect each
worker's `forDirector` items, state what waits and propose a default. Two answers once had to be
withdrawn because the director never saw the page. Log actual answers using `film-project` section 6.
For a real subject, give the team `film-director` section 6 and `film-characters` section 1 before work starts.

## 12. Hand work to another agent

Use `references/codex-handoffs.md` and `templates/codex-prompt.md.tmpl` for any runner.
Use `scripts/check_codex_prompt.py` on the filled file. A handoff can request a build, a review or
preparation of Flow cards. For the image route see `film-director` section 4.
For identity see `film-characters` section 8.

## 13. Format capture

When the director likes a result, record the correction that produced it the same day. A favourite export
alone does not tell the next editor where to cut. Fill `templates/format-entry.md` with the date, quote,
file, before and after numbers, changed prompt or data line and exceptions. Save it in `14-shorts/FORMATS.md`
for Shorts or the project manual for other work. Propose exact wording and the owning skill's section.
Change the skill only on the director's yes and log the change. Future briefs can cite the format and plan.
Credit for the practice goes to Claire Vo, *How I AI*, 30 Nov 2026.
