# Hand-offs to Codex (and other outside agents)

Codex is not a subagent: Claude cannot call it, watch it or resume it. Claude writes a prompt into a file, the
director pastes it into Codex, Codex works for an hour or a night, and Claude reviews what it made. Film 7 ran its
sheet rounds, the fix round, the follow-up and the first frames this way; film 5's whole coded build was Codex's,
from Claude's build brief. The prompt is the only contract, so it carries everything.

## The rules

### 1. The prompt a reviewer reads is the prompt Codex pastes

- One file per hand-off, kept in the `tasks/` folder of its stage: `07-sheets/tasks/CODEX-TASK-rNN.md`,
  `08-frames/tasks/CODEX-TASK-bNN.md`, `06-production/tasks/CODEX-BUILD-BRIEF.md` (film 7 kept its fix-round and
  follow-up files in a review folder of its own, before the layout). It opens with one line ("Paste the block below
  into Codex.") and then **one fenced block**, the whole prompt. Nothing
  outside the block is meant for Codex.
- A review checks that block word for word, not a summary of it. After the review the block is pasted unchanged; a
  change after the review is a new review.
- **Prompts that also live in data** (a sheet prompt in a JSON file and in the builder that writes the pass
  document) are checked in every copy, and fixed in the source that the others are built from. Film 7's first check
  of the action pass found the scientist's sheet prompt taking his face from "the full-length young man standing on
  the right in the first image"; on the reference sheet as it then was he stood on the left (a later remake put him on
  the right, and the follow-up prompt said so). The wrong word was in the pass
  document, its JSON and its builder, and the check asked for all three to be fixed before Codex pasted it.
- A note for a round already running is its own small file and block ("Paste into Codex when it reaches a natural
  stop"), with the same rules (film 7: the note naming the idol).

### 2. Every prompt ends with a director's-decisions block

- **Dated, numbered, in the director's own terms**, and stating that it overrides the reports where they differ.
  The reports Codex reads are long; the decisions are short and win.
- Film 7's fix round had four decisions (which sheet is the scientist, what she is and is not, a sequence that is
  being replaced and must not be fixed, all lettering drawn in post); the follow-up had three (her name, a set kept
  as built with the book changed to match, a drawing moved to post).
- The template puts the block last, after the order of work and the stop points, so it is the last thing Codex
  reads. Film 7 put it before the order of work; either way it is inside the pasted block, never in a separate file
  Codex may not open.
- A decision that changes the book says so and says the order: the book first, then the images and prompts by
  rebuild, never a hand edit of a generated file (film 7's naming decision listed every document and its builder).

### 3. Codex keeps its own log per round

- Codex writes its log as it works, in the stage's `log.md` (`07-sheets/log.md`, `08-frames/log.md`), one section
  per round: decisions applied, what changed, what is held, every try with its SHA-256, and for an edit round each
  edit's inputs and prompt. Film 7 kept these as a fix-round log, a stills log and a job list in the round's own
  folder, before the layout.
- The prompt asks for it: "log it, then the next", "report at the end of each step", "with the new SHA-256 of each
  file and what you checked at full size".
- Claude reads the log **last and as claims** (SKILL.md section 4): in film 7 the maker's own check passed a prop
  drawn on the wrong hand, and its fix-round log records that an earlier side check of its own had read a hand the
  wrong way. The review cites the file and the crop, not the log.
- Keep the log with the review it answers; never overwrite one round's log with the next.

### 4. What else every Codex prompt says

- Its first line: **"Work inside the project layout (AGENTS.md)"**. Codex reads `AGENTS.md` natively; the line
  makes the rule the first thing in the prompt as well.
- Its target folder, named from the layout (film-project `references/layout.md`, section 7): for stills
  `07-sheets/out/` or `08-frames/out/` and that stage's `log.md`; for a coded build one exclusive folder,
  `src/pieces/<piece>/` (or `src/blockouts/`) and `10-code/out/<piece>-vNN/`. Codex never creates a top-level
  folder, and a builder runs `check_layout.py` on the project before it reports done.
- The project's folder and the files to read first, by path, in order.
- The order of work in numbered steps, each ending with a stop or a report.
- The strict standard in words: every image at full size against its sheets; a fault in a hand or a prop is a redo,
  never "fine for video" (`film-stills`).
- Keep every try; never overwrite a pick.
- Commit code and text by name, never the images, never `git add -A`.
- For still and sheet rounds: **"runs on the director's subscription, no cost limit."** No dollar estimate, no cap,
  no "stop and ask at $N" (the director, 29 Nov 2026, after a task told Codex to stop at $6: "we're doing on
  subscription, no $6 stops please"). The director approves the round's scope instead.
- For anything that bills credits (Flow, Seedance, Topaz, a voice tool): nothing. Codex does not spend credits; those
  runs need the director's yes with a number and are not in a Codex prompt.

### 5. The hand-off line

What Claude gives the director to paste into Codex is one line, never the block itself:

```text
Read <full absolute path of the task file> and follow the instructions in it.
```

The path is absolute, so Codex finds the file whatever folder it starts in, and the file on disk is the one the
review read: nothing is retyped or trimmed on the way. The line is said in the chat, not written into the file (a
home-folder path in a file that may leave the project is a leak). For a note to a round already running, the same
line names the note's file.

### 6. Camera approval state in a first-frames task

When a batch includes shots whose place has a blockout (`film-blockout`), the block carries a **CAMERA APPROVAL**
section (`templates/codex-prompt.md.tmpl`): the camera gate pass with its date
(`film-project/scripts/check_gates.py <project> --before-frames <ids>`), the review export the cameras were
approved in, per shot the guide render to attach second and the `08-frames/prompts/<ID>-blockout.md` lines to paste,
the order for shots that share a camera, and the shots held because their camera is not approved ("do not make
them"). Codex cannot see the director's page; this section is how it knows which cameras are settled. A still that
disagrees with its guide render is a redo.

`scripts/check_codex_prompt.py PROMPT.md` checks a prompt file for the fenced block, the layout line at its start,
the decisions block, the subscription line, dollar figures and `git add -A`, warns on home-folder paths and on a
stills block that uses blockouts without stating the camera approval, and exits 1 on a failure.

## A coded build (film 5)

The build brief is the same kind of hand-off at a larger scale: fixed facts (the master WAV, frame count, size),
the build order, the checks Codex runs, and what it may not change. Claude's reviews then give each note a frame,
a measured cause and a proposed fix; Codex fixes, and the next cut proves each fix frame by frame. The engine rules
are in `film-code`.

## Gemini

The same shape works for a brief the director runs in Gemini: one block, the files, the rules, the result shape,
a decisions block. Its output is checked like Claude's (`models.md`, "Gemini as a second editor").
