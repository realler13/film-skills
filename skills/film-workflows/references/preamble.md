# The shared preamble

Every script on both films opened with one constant block (named `COMMON` or `CONTEXT`) that went, unchanged, to
every agent in the run. After it came two or three lines per agent: its name, its items, its angle or its role.
This file explains the eight parts and gives examples from the films. The fill-in form is
`templates/preamble.md`.

## Why one block for all

- Agents in one run then agree on the facts: the same frame ranges, the same base frames, the same rules.
- The block is written once and read by you before launch; that reading is where most mistakes are caught.
- On resume the block is unchanged, so finished agents stay cached (see `resume.md`).

## The eight parts

### 1. What the project is

One sentence, the project folder, and a warning if the agent's starting point misleads it.

> You are auditing the motion of the round-4 picture cut of "<film>", a music video (project `<project>`; read its
> AGENTS.md, CLAUDE.md and HANDOFF.md; your shell starts in another project, so use absolute paths).

Film 2's workflows were launched from a session opened in film 1's folder, so every agent inherited film 1's
instructions. The preamble said so in words: "The instructions you were given at start-up belong to another
project; its graphics folder is only a model." If the agents start in the right project they already have its
manual; then name the one rule the stage needs instead of pasting the manual.

### 2. Files to read first

By path, in the order to read them, with what each is for: `AGENTS.md` (the layout and who writes where), the
manual `CLAUDE.md`, the spec ("in full"), the previous round's review ("what failed in each of these shots, and how
sung takes were placed"), each at its home in the layout (film-project `references/layout.md`).

### 3. The exact material

Everything an agent will open, with the facts needed to open it correctly:

> - Round-3 takes: `<project>/09-takes/flow/out/<ID>-tNN.mp4` (1280×720, 24 fps, 192 frames), matched to shots in
>   `09-takes/takes.json` (certain). Sheets: `<scratch>/sheets-r3/<shot>--<take>.jpg` (16 frames, labelled with source
>   frames).
> - The cut as it is now: `11-cut/edit-decisions.json` and `06-production/shots.json` (each shot's film range), and its frames:
>   `<scratch>/base-frames-r2/fNNNNN.jpg`. (`<scratch>/base-frames/` is the previous cut: do not use it.)

State the clock ("24 fps; film frame n = frame n"), half-open ranges ("film [1183, 1298)"), and anything that is
newer than the documents the agent was told to read ("the state of the picture, newer than the spec: ...").

### 4. Measured facts already known

The numbers you have, so that agents confirm or overturn them instead of deriving them again:

> Measured: the take moves only until source frame 107 (film 1274), then parks on its last frame. That one is
> known and being fixed.
>
> The sync tool measured it: cost 0.24, offsets −0.53 to −0.36 s, rate 1.14; its map is `.../take-2.sync.json`.
>
> Known intentional stillness: S70 (dead still to the end, by design), S35a (a still with a slow push made in
> code, 18 frames).

Include: word onsets and where their file is; previous failures with frames; decisions already taken on open
points; which data is stale and why. Say what a measurement cannot see.

### 5. The checklist

Written for this job, as checks an agent can carry out, each one concrete ("the streak on her right and the clip on
her left; no second clip; nothing crosses the screen for 111 frames"). For a method with steps, number them
(measure, flag by threshold, look, decide, propose the least costly fix and test it). The content comes from the
skill for the stage: `film-takes` for reviews and sync, `film-characters` for identity, `film-graphics` and
`film-text` for layers.

### 6. Where the agent may write

> Write only under `<scratch>/motion-audit/<your name>/`. Do not edit project files.

Every agent prompt names its target folder from the project layout, even when that folder is only read: a review
lands in the `reviews/` folder of the stage it judges, a cut check in `12-notes/`, a build in its own folder under
`src/` with renders in that stage's `out/`. No agent creates a top-level folder.

For the one agent that writes into the project, name the file: "That file is the only project file you write:
`09-takes/reviews/TAKES-r04.md`." For builders: "write only in your role's folders (spec §14), all inside the
layout; shared files are the integrator's: ask for changes in your result instead of making them; run
`check_layout.py <project>` before you report done." An agent that builds a page is told: "A page is done only when
its screenshots at desktop and 390 px, light and dark, have been looked at."

### 7. House rules

The standing rules of the project, as short imperatives. From the films:

- Never write into an existing media file (most media is hard-linked; write a new file and rename). Do not run the
  picture pipeline or touch the folders of approved media. (`film-conform` owns these rules.)
- Run every command that touches many frames under a cap, e.g.
  `systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 <command>`; read frames one at a time or in
  small batches; if a capped job is killed, fix the approach rather than raising the cap past 16G.
- Scratch output under `<scratch>/build/<your role>/`; delete big intermediates when done.
- Render stills, not long sequences, while others work.
- Deterministic: renders must be byte-identical however they are ordered.
- The type check must pass when you finish.
- Look at your stills with the image tool; do not report something as done that you have not looked at.
- Spend nothing; open nothing that plays; print no key or token.

### 8. The result shape

Described in the prompt and enforced with a schema on the call. Describe it in the prompt even so: the agent plans
its work around what it must return.

> Return JSON only: {"shots": [{"id", "film": [in, out], "takes": [{"take", "verdict": "usable|flawed|fails",
> "issues": [{"what", "frames"}]}], "chosen", "segment": {"inFrame", "outFrame", "frames", "speed"}, "reroll":
> null or {"why", "promptChange"}, "notes"}]}

Shapes that were used are in `templates/result.schema.json`: a review entry, an audit finding, a builder's report,
a verifier's report, a critic's problem list, a cross-checker's final list. Give every shape an evidence field and
a place for things the director must decide.

## The per-agent lines

After the preamble, short and specific:

> Your name: sung. Your shots: S22, S47 (sung) and S50 (the retry).
>
> YOUR NAME: b. YOUR SHOTS: every shot in film [1183, 2309): S29 to S50 (S29 is known: confirm the measured freeze
> point; skip S50, which is being replaced). List every shot you checked, including the ones with no finding.

The name doubles as the agent's scratch folder and its label in the progress display.

## Before launch

Read the assembled prompt of one agent from top to bottom as if you knew nothing. Check every path exists
(`ls` them), every frame range against the current edit, and that no private detail (a key, an account id) is in
it.
