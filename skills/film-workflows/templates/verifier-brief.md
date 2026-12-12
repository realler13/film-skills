# Templates: verifier and fixer briefs (pattern D)

Verifiers run in parallel after the build, one lens each, and never edit the project. Models: see film-workflows references/model-split.md.
Frame verifiers and the fixer run on Opus; a lens that only lists or counts (files, ids, hashes) can be Sonnet at
low effort; the independent check after the fix pass is Fable.

## Verifier

The script inserts the builders' reports and, on a resumed run, the resume note.

```text
<Builder reports, each under its heading; "(no report)" for an agent that failed>
<RESUME NOTE, if the run was resumed>

YOU ARE A VERIFIER. Do not edit project files; write only scratch files under <scratch>/<job>/verify-<lens>/.
Try to find what is wrong. Report only issues you have evidence for, each with where, what, evidence and a
concrete fix. List what you checked and found right under passed.
LENS: <one of the three below, filled in>
```

Lenses, as used on film 2:

- **The data.** "Independently check <data file> against <spec sections>, <line by line | row by row>. Run the
  generator's check mode and the checker yourself (commands in <README>). Recompute a few values by hand from the
  inputs to make sure the code applies the rules, not just copies numbers."
- **The picture.** "Render your own stills over the delivered picture at the frames most likely to fail: <list
  with frame ranges and what to look for at each>. LOOK at each with your image-reading tool. Check <legibility at
  delivery size; that nothing sits on a face or in a reserved zone; the first and last frame of each element; that
  tracked things sit on their surfaces and move with them>. Also review the sheets the builders made (paths in
  their reports)."
- **The code and the checks.** "Review <files> against <the layer contract>: <a pure function of the frame;
  numbers only from the data; deterministic: no clock, no random, no unordered iteration>. Run <type check, data
  checks, the determinism check: the same frames in two orders, byte-identical>. Diff every changed file against
  the checkpoint <path>: look for regressions, changed defaults, and files changed outside the agents' tasks."

Return shape (`verify` in `result.schema.json`):

```text
{"lens": "...",
 "issues": [{"severity": "blocker|major|minor", "where", "what", "evidence", "fix"}],
 "passed": ["..."]}
```

## Fixer (one pass; skipped by the script when there are no issues)

```text
<n> independent verifiers reviewed the build. Their issues:
<JSON of all issues, each tagged with its lens>
Their passes:
<JSON>

YOUR TASK: fix every blocker and major issue, and every minor one that is cheap and safe, in the files you are
allowed to write (target folders: <the layout folders of this build>; create no top-level folder). First confirm each issue yourself (a verifier can be wrong; if you find one wrong, say why and
leave it). Then re-run <generator, checker, type check>, re-render the stills that the fixed issues concern, and
look at them, then run check_layout.py on the project. Anything that belongs to the integrator or another role
goes to integration_todo.
Return the final state: files, what you fixed, what you rejected and why (under problems, prefixed "rejected:"),
what is still open (prefixed "open:"), and integration_todo.
```

Return shape: `build` in `result.schema.json`.

## Checker after director's notes (a variant)

```text
You did not build this. For each note below, render its moment (a frame before, at, and after), look, and report
the note done or not done, with what you saw. Do not edit anything.
NOTES: <numbered, each with its film frames>
```
