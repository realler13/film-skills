# Operations for long jobs

## Start-of-job checklist

- [ ] Confirm scope, expected time, roles and any director approvals (`SKILL.md` sections 1, 5 and 10).
- [ ] Name the project, snapshot, initial gate, input versions, scratch and run ID in `HANDOFF.md`.
- [ ] Verify the available space and memory, shared lock directory and stay-awake status below.
- [ ] Read one assembled brief. Check that each role has exclusive output paths and the right wrappers.
- [ ] Check that no helper can spend, open a browser or start playback. Name the lead doing visual checks.
- [ ] For work on a second machine, use its own lock (`film-code/references/blender.md`, “Running a job”).

Commands here are examples from Linux jobs in November 2026. See `platform-notes.md` elsewhere.
Set `WF` to the absolute path of this skill. Supply actual input and fresh output paths before running.

## Scratch on disk

```bash
SCRATCH=$(bash "$WF/scripts/scratch_init.sh" "$project_name") || exit
df -h "$SCRATCH"
df --output=fstype "$SCRATCH"
```

Use a plain project name. The script creates the project's scratch directory in the user cache with
`tools/`, `mcp/`, `sheets/`, `frames/`, `review/` and `build/`. Use `--base` for a disk outside the
project. It rejects known memory filesystems. Check an unknown type yourself. After moving data, use
`--link` with the unused old path to preserve references. Set heavy tools' temporary folders here.
Give each cut its own frame directory and name the current one in the brief. In film 2, 8 GB of scratch
in memory plus a job holding 25 GB of frames took down the session.

## Memory and shared load

```bash
bash "$WF/scripts/capped.sh" --require --max 8G -- nice -n 10 ffmpeg -i "$video" -i "$audio" -c copy "$new_mux"
bash "$WF/scripts/render_slot.sh" --status   # a script that takes a slot itself is never wrapped in another
bash "$WF/scripts/render_slot.sh" --slot 1 --mem 8G -- "$exporter" "$version"
# Lead only, with the project's installed Remotion command
bash "$WF/scripts/render_slot.sh" -- "$remotion" render "$entry" "$composition" "$output" --gl=swangle
```

Stream frames or work in small batches. Cap every heavy command and leave room for the desktop and
other workers. `capped.sh` defaults to 12G with no swap. Use `--require` to stop if the scope is unavailable.
A kill (often status 137) calls for a smaller batch or a streaming implementation. Raising the cap
can turn one lost job into a lost session. Concurrent caps still add up. Film 2 used a 12G build cap,
8G per reviewer and a 16G ceiling. A single array of 3,624 RGB frames at 1280 × 720 takes 10 GB.

## Render slots

Use one lock folder across projects. Wrap even an exporter that omits its own lock. A lock per project
does nothing when two projects render together. Give agents the exact wrapper command to avoid blocked jobs.

- Slot 1 takes browser renders including single stills. Also queue whole-film encodes, upscale checks
  and long tracking jobs. The wrapper uses `flock`, nice 10 and an 8G cap by default when available.
  Check stderr for an uncapped run. `--no-wait` exits 75 on contention.
- Use `--slot 2 --mem 6G` only for independent non-browser work with enough memory. Return to one slot
  below about 6 GB free. Prefer single frames while builders work. Leave long exports until they finish.
- A short ffmpeg clip, mux, concat, stream copy or contact sheet needs only the cap and nice.
- Delete big intermediates (frame folders, scratch renders) when the job is done.
  Fifteen jobs once waited hours behind the lock, including a two-minute mux on an idle machine.
- Tie each renderer child to its launcher where supported, for example with `setpriv --pdeathsig KILL`
  at the child launch. Inspect leftover processes after a timeout. The wrapper alone cannot supervise
  detached grandchildren. An orphan once kept the slot and blocked 23 starts.
- For Blender on the second machine follow `film-code` section 8 and `film-code/templates/blender-job.md`.
  The local slot cannot protect a shared remote machine. Polling before taking its lock starved a waiting job.

## GPU safety

The lead batches headless frames in a single working Chromium. Use the software renderer with
`--gl=swangle` on Remotion renders and stills. Use the equivalent software setting for other runners.
Use the CPU for heavy model passes too, hiding the GPU before loading a library that honours
`CUDA_VISIBLE_DEVICES=""`. Keep the cap and priority settings.

Only when necessary, the lead may try `--gl=angle-egl` once under observation. Monitor
`journalctl -k -f | grep --line-buffered -iE "gpu|timeout"`. Stop the affected jobs by their recorded
process IDs at the first burst of timeouts and check for orphaned children. On 25 Nov two teams fired
bursts of GPU renders. By “Failed to invalidate GPU context” the shared desktop and both runs were lost.

## Keeping awake

```bash
bash "$WF/scripts/keep_awake.sh" start --why "graphics build" --pidfile "$SCRATCH/awake.pid"
bash "$WF/scripts/keep_awake.sh" status --pidfile "$SCRATCH/awake.pid"
# At the end of this job
bash "$WF/scripts/keep_awake.sh" stop --pidfile "$SCRATCH/awake.pid"
```

Agree on the hold once. Record the PID file. Release only this inhibitor because a pattern kill can match
its own shell. Check any separate desktop idle switch and restore it afterwards. A crash once removed an
overnight hold. For jobs spanning sessions put `systemd-inhibit --what=idle:sleep:handle-lid-switch
--mode=block sleep infinity` in a user service. Verify it at each start, restart if needed and stop it
at the end. Record timed starts too. A session timer may vanish with its session.

## Files, process ownership and output checks

- Before changing media read `film-conform/references/safe-writes.md`, “Find all names first”
  and “Inspect the output path”. Protect original media on disk (`chmod a-w` on owned inputs with permission). An agent overwrote three originals with
  ffmpeg, leaving one at 981 bytes. Extract to scratch.
- Give background jobs absolute tool and input paths. A relative path after a directory change ran
  a sibling project's identically named tool.
- Steer active workers through an agreed queue, stop flag or note in their scratch folder, or wait.
  A live message once started a second copy that replaced a notes file with a blank template.
- Have workers write separate outputs and one integrator merge shared rows. Replacing a shared file
  from one worker's copy erased the others' changes, even with a temporary file and rename.
- A Python helper with third-party imports carries an inline `uv` header with a pinned Python (or runs with
  `uv run --no-project --python X --with Y`), never the system Python by chance.
- Record the working interpreter and dependency versions beside commands. Different interpreters on
  the search path broke an upload and a build. Count JSON entries and inspect the frames. A zero exit
  status hid a silent stem. For the level test use `film-takes/references/stems.md` section 3.

## Offloading finished media

1. Find reproducible intermediates first. Rescue anything delivered only from scratch. Separate keep,
   offload and uncertain lists. Keep masters, Shorts, bases needed for upscales, cited references and
   work in progress. Old versions, raw takes, plates and checkpoints may be archived.
2. Count hard links with `find "$project" -samefile "$file"`. Space returns only after the last link.
   Avoid unreliable drives. Request approval for the destination, contents and transfer.
3. On approval, upload to the director's scoped cloud remote. Verify counts and checksums with
   `rclone check` against the local source. Record mismatches and retain every unverified file.
4. Wait for explicit approval of the deletion list. A later article still needed some references.
   Remove only approved files, then measure space again.

## After a crash

Check `free -h` and `df -h "$SCRATCH"`. Inspect `journalctl -k --since "-1h" | grep -iE "out of memory|oom"`.
For a lost desktop, check `journalctl -k -b -1 | grep -iE "gpu|timeout" | tail -40`. Identify surviving
jobs with `ps` before inspecting `find "$project" "$SCRATCH" -name '*.part'`. Never remove a live writer's
file. Recover unique work and discard only confirmed disposable fragments. Fix the cause, restore the
hold and follow `resume.md`. Record what failed, how it was fixed and the lasting rule in the manual.
