# Shared brief

Fill the common block once. Select one write rule and result shape per role at the end.
See `references/preamble.md`. Remove inapplicable lines before launch.

```text
Project and goal
<Film root, job, version, known starting directory issue.>

Read in order
<Project instructions, stage README, decisions, spec, prior review and why each matters.>

Material
<IDs and paths to the current cut, shot ranges, takes, sheet labels, base frames, audio and timing data.>
<Dimensions, frame count, fps, source and film clocks, exclusive out points. Exclude these old files.>

Measured or approved
<Facts and files, previous failures with frames, intentional choices, stale items and owners, measurement limits.>

Checklist
<Stage rules and concrete tests. Measure, inspect the frames, compare, propose a fix and test it.>
<When real people appear, give the provenance, consent and label requirements from the shared rules.>

Folders
Work inside the project layout (AGENTS.md). The target stage is <stage>. Use <scratch>/<job>/<name>/.
<Snapshot and paths to preserve. Select write access below.>

House rules
- Inspect the material yourself. Cite files and frames for each finding. Reopen disagreements at full size.
  Include clean items, coverage gaps and anything that still needs motion or sound.
- Read frames in small batches under <absolute cap command>. On a kill reduce the batch.
  Heavy jobs use <absolute render slot command>. <Light commands and their cap.>
- Send browser work to the lead. Include frames, states and sizes needed. Do not launch a browser.
- Write new media beside the target and rename. Never overwrite an existing pick. Delete big intermediates when done.
- Spend nothing. Open nothing that plays. Do not generate images. Keep credentials private.

Result
<Schema name and fields or required document outline. Lead with the outcome. Include evidence and forDirector.>
```

Add per worker:

```text
Name, role, items and exceptions: <...>.
Write access: <scratch only | one named project file plus scratch | exclusive build paths plus scratch>.
<Builders only: report shared changes to the integrator. Run film-project/scripts/check_layout.py on the project and report the result.>
<Save your result as ... and return the same object.>
```
