# Template: the resume note

Appended to the prompts of the agents that have **not** finished, when an interrupted run is relaunched from its
run id. Keep it in its own constant; do not touch the shared preamble or any finished agent's prompt, or those
agents run again. Guidance: `../references/resume.md`.

```text
NOTE (<date>, <time>): this workflow was interrupted at <time> and resumed. The <names of finished stages>
reports above are from before the interruption.

Since then:
- <another build finished and changed these shared files: ... (see <README>)>
- <these tools or components changed: ...>
- <the picture changed: round <n> was cut in at <time>; shots <ids> have new plates>
- <these data files are therefore stale until redone: ...>

Expected, and not issues for you to report: <the staleness above; the checks that will complain about it; whose
job it is and when>.
Judge this work against <which picture or base frames>, as designed. <What is the integration's job, not yours.>
Write only in <this job's own paths>. <Another resumed job owns <paths>; leave it alone.>

<New house rule from the interruption, with its reason and the exact command. For example:>
MEMORY (the machine ran out of memory because one job held every frame of the film): run every command that
touches many frames under a cap, e.g. "systemd-run --user --scope -q -p MemoryMax=<12G> -p MemorySwapMax=0
<command>"; read frames one at a time or in small batches; keep large outputs in <scratch on disk>. If a capped
job is killed, fix the approach rather than raising the cap.
```

Checklist before relaunching:

- [ ] The cause of the stop is fixed (memory, disk, limit).
- [ ] Scratch paths in the script still exist.
- [ ] The inhibitor is held again if the job is long.
- [ ] The note is added only to unfinished agents.
- [ ] The handoff file says the run was resumed, with its run id.
