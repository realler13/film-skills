# Resume an interrupted run

Film 2 lost two builds and a sleep inhibitor overnight. Saved results let the team resume both.
A runner may support replay by run ID, but every job needs a file-based fallback.

## Before launch

1. Add the run ID, script or brief path, version, inputs, options and expected outputs to the
   handoff table. Scrollback disappears with the session.
2. Ask each agent to save its returned object as a file in its own disk scratch directory.
   Preserve the exact brief and model, effort and schema. Use fixed inputs for dates and seeds.
   A clock or random value makes a repeated call different.
3. For external job IDs and duplicate charges follow `SKILL.md` section 10.

## After a stop

1. Run the checks in `operations.md`, “After a crash”. Check each in-flight job and scratch path.
2. Compare the handoff to actual files and any available journal or transcript tail. Identify completed,
   failed, partial and missing work. Inspect outputs even when a runner reports success.
3. Preserve partial files and uncommitted changes. At a usage limit a builder stopped near the end.
   Continue from its last verified output with the existing review findings. For a model change see
   `models.md`, “Switching”.
4. Fill `templates/resume-note.md` for unfinished stages only. Note when the run stopped, which reports
   predate it, the files and shots that changed, expected staleness, the owner of each follow-up and
   any new safety rule. In film 2 new plates made tracks stale. Without the note, verifiers reported
   expected changes as faults and risked repeating the memory failure.
5. If the runner supports replay, relaunch the saved script with its run ID. The November 2026 runs
   reused the unchanged prefix of calls. Changing a prompt, model or schema repeated that stage and
   later calls. Keep the shared preamble fixed. Verify which results were actually restored.
6. Without replay, or to change options safely, feed verified results directly to a continuation
   as data. Film 3 embedded a saved build result instead of rerunning its builder. Reopen affected
   approvals if inputs changed. Log the restart method, results reused and first live stage.
