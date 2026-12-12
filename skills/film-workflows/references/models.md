# Which model does what: Codex, Gemini, switching and history

**Which Claude model does which task, and at what effort, is in `model-split.md`** (the director's split of
30 Nov 2026: Fable decides, Opus makes and looks, Sonnet counts). That file is the single place those rules live;
nothing here restates them, and where an older text says "Opus by default" or "the strongest model", read the
split instead. This file keeps what the split does not cover: the agents outside Claude (Codex, Gemini), how to
switch models, and how the roles came about. Every name here is **November 2026; re-check with the director at the
start of each project**: models are renamed, retired and repriced within weeks, and a per-film instruction in the
project manual wins over this file and over the split.

## Agents outside Claude

| Task | Model | Notes |
|---|---|---|
| Any task done by a Claude model: design, plans, builds, frame checks, skeptics, verdicts, texts, inventories | see `model-split.md` | the table there has every task of the 13 stages with its model, effort and reason |
| The lead's own checks before showing anything (SKILL.md section 4) | the session model | never delegated away; the lead opens the frames itself |
| Sheets, place plates, first and last frames | Codex with its image model | Claude writes the prompt, the director pastes it, Claude reviews (`film-stills`, SKILL.md section 12) |
| A coded film or a coded piece (film 5) | Codex | from Claude's build brief: fixed facts, build order, checks; Claude reviews by frame and cause (`film-code`) |
| A second cut of a real-footage Short | Gemini, run by the director (for example in Antigravity) | optional and **untested here (Nov 2026)**; output checked like Claude's (`film-shorts`) |

Sizes, lengths, counts, hashes and crops are measured by scripts whatever model runs them. The model judges what
only an eye can: garments, sides, hands, props, faces, whether a gag reads.

## Switching

- **Ask before switching**, for a role or mid-run. Say what would change and why in one line; do not switch and
  report afterwards. Film 6: a re-edit was started on another model than the one the director had set for that film,
  and had to be moved back.
- **When a model's limit runs out**, ask whether to wait for the reset or continue on the next model
  (`resume.md`). Film 4's director chose the next model at once.
- **Taking over from another agent**: continue the work as it stands. Re-check it only when asked: the director
  said so when the film 6 re-edit moved between models.
- **In a workflow script**, set the `model` option on every call, by the split, with `effort` where the split
  gives one (`model-split.md`, section 5 has the examples).
  Changing the option of a finished call before a resume re-runs it (`resume.md`): embed its saved result instead.

## Gemini as a second editor (untested here)

Claire Vo's How I AI video of 30 Nov 2026 shows a long recording cut into a punch-in Short by Gemini 4 Neon in
Antigravity, with her claim that it watches video well. In this skill set:

- **The director runs it in his own account.** Claude does not drive another vendor's agent and does not hold its
  login.
- **Claude writes the brief**: the recording's path and length, the format from `14-shorts/FORMATS.md`, the rules of the
  real-footage branch (cut on word boundaries, keep source in and out points, never cut only to hit a runtime) and
  the result shape (a cut list with source times), from `film-shorts`.
- **Its output goes through the same checkers** as Claude's cut before anything renders. A disagreement between the
  two cuts is a lead to look again, not a vote.
- Try it on one recording first and write the result (time, faults, what it found that Claude missed) into the
  project's formats file.

## History (how the roles came about)

- 21 Nov 2026 (film 1): the director asked for cheaper models for reading-heavy work ("don't be shy to use
  Opus or Sonnet for speed and cost saving"). The earlier version of this skill put all review on the cheaper side.
- Film 4 (date not recorded): cheap passes over thumbnails let hand and prop faults through; the director rejected that
  standard, and picture checks moved to the strongest model at full size.
- 25 Nov 2026: hard tasks to Fable by default.
- 29 Nov 2026: the director replaced that: "runs on opus; you use fable or sonnet if you feel the task is harder or
  easier, for texts on posts i wanted fable for more creative touch". The same day: "opus for stills checks would
  work better", and post writing on Fable "with thorough research".
- 30 Nov 2026: the director's process names Claude "Opus, Fable if needed" for the scenario, Codex for the lyrics,
  the first treatment and the sheets, props and locations, and Gemini as an option for part of the Shorts.
- 30 Nov 2026, later the same day: the director set the split that now holds and replaces "runs on opus" as the
  default: Fable for the hardest and most important work (creative design, shot lists, plans and routing, final
  judgement, independent checks), Opus for building, frame checks and skeptics, Sonnet for data work and
  inventories at low effort. The words and their application are in `model-split.md`.
