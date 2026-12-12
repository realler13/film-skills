# Resume: picking a run up after it stopped

Runs stop: a usage limit, a crash, a machine that ran out of memory, a deliberate stop to change course. On film 2
the session ended once overnight (the machine stayed up, the session did not) and took two running builds and the
sleep inhibitor with it; both builds were resumed in the morning from their run ids with the finished agents
cached. This file is the procedure. The mechanics of the Workflow tool are in the `workflow-authoring` skill; read
its "Resume" section before relaunching.

## Before a run: make it resumable

1. **Record the run id and the script's path in the handoff file as soon as the tool returns them**, under "In
   flight", with where the results will land. A run id that lives only in a dead session's scrollback is hard to
   find.
2. **Agents write their results to scratch as well as returning them** ("also write `<scratch>/prescribe/<group>.json`
   with the same object you return"). If the run cannot be resumed, the files are still there.
3. **No clock and no random numbers in the script.** They are unavailable in workflow scripts because they would
   break resume. Pass a timestamp in as an argument or write it in the text by hand.
4. **Scratch is on disk** (`operations.md`). A resumed agent is told to read files that earlier agents wrote; they
   must still exist.
5. **Paid jobs record their job id beside their inputs before waiting**, so a restarted agent adopts the queued
   job instead of submitting, and paying, again.

## After a stop: the order of work

1. **Find out what happened first.** Is the machine short of memory or disk? Did a job die at a cap? Fix the cause
   before relaunching, or the resumed run dies the same way. (`operations.md` has the checks.)
2. **Restore the operations.** The sleep inhibitor may have died with the session: `keep_awake.sh status`, then
   `start`. Check that scratch is where the script expects it.
3. **Read the handoff file**, then list what changed in the project since the stopped run's finished stages ran:
   other workflows that completed, files the integrator moved, a new cut, data that is now stale.
4. **Write the resume note** (`templates/resume-note.md`) and append it to the prompts of the agents that have not
   finished yet, and only those.
5. **Relaunch with the same script and the run id.** The longest unchanged prefix of agent calls returns saved
   results at once; the first edited, new, failed or never-started call, and everything after it, runs live.
6. **Do not assume a cached result is good.** If a resumed run returns something empty or odd, read the run's
   journal (it records what each agent actually returned) before blaming the live stages.
7. **Update the handoff file**: the new state, and that the run was resumed.

## What not to change

A finished agent's saved result is found by a key made of its prompt **and its options** (the model, the schema).
Changing either makes it, and every call after it, run again; a failed call is never saved. On film 4, removing a
`model:` override after the strongest model's limit ran out re-ran stages that had finished. So:

- leave the shared preamble exactly as it was;
- put new information in a separate constant (`RESUME_NOTE`) and add it only where the remaining agents'
  prompts are assembled (on film 2: the verifiers and the fixer, not the builders that had finished);
- to deliberately run a finished stage again, change its prompt, and know that everything after it runs again;
- to change a finished stage's options anyway (a model whose limit ran out), first write its saved result into the
  script as a literal constant and have later stages read that instead of calling it (film 3's build result went in
  as a `BUILT` constant).

## The resume note

Four things, in a few sentences. Film 2's note for one build, reduced:

> NOTE (date, time): this workflow was interrupted at 01:36 and resumed; the builder, layer and gate reports
> above are from before. Since then the graphics layers build finished and its integrator changed shared files
> (see the README); the tools fix changed these files: ...; and round 4 was cut in at 00:55 (these shots changed;
> their tracks are stale until re-tracked). Verify this build against the round-2 base frames, as designed; its
> re-solve on the new picture is the integration's job, so do not report the round-4 changes themselves as
> issues. Write only in this build's own paths. MEMORY (the machine ran out of memory because one job held every
> frame of the film, 25 GB): run every command that touches many frames under a cap ...; read frames one at a
> time or in small batches; if a capped job is killed, fix the approach rather than raising the cap.

1. **When** it stopped and resumed, and which reports above are from before.
2. **What changed since**, by file and by shot.
3. **What is therefore expected and not a fault**, and whose job it is.
4. **New house rules** learned from the stop.

Without the note, verifiers reported the expected staleness as defects, and a resumed agent could repeat the job
that caused the crash.

## When resume is not possible

No run id, or the script changed too much: read the agents' saved results in scratch (and the transcripts the
tool keeps), write a continuation script whose first stage is given those results as text, and say in the handoff
file that the run was continued by hand.

## A run stopped by a usage limit

A limit stops agents mid-stage, often near the end of a long build (film 4's builder stopped at about 810k tokens).
What it wrote to disk survives: renders, edited data, uncommitted changes. Do not start the stage again. A
continuation run's first agent reads the stopped agent's transcript tail (the tool keeps each agent's transcript),
lists what is on disk and what is committed, commits the saved work, and carries on from there; the reviews that
had already run feed its fix round. Record in the handoff file that the run was continued, and from where.

When the limit is the strongest model's, **ask the director** whether to wait for the reset or continue on the next
model (the recommended default); do not switch silently. Film 4's director chose the next model at once; reviewers
stayed where they were.

## Another model or another session

A handoff after a usage limit is the same problem. The next session has no memory of this one: it has the project
manual, the handoff file, the scratch folder and the run ids. Write the handoff file for that reader
(`templates/HANDOFF.md.tmpl`).
