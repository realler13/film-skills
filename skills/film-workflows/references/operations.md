# Operations for long jobs

What to set up before a job that runs for hours or touches a whole film, and what to check after a crash. Commands
are as used on the films' machine (a Linux desktop with systemd, 10 cores); `platform-notes.md` covers others.

Contents: scratch; memory; keeping awake; shared load; GPU safety; environments for tools; outputs that lie; media
safety; offloading finished media; after a crash; a start-of-job checklist; render slots; two shell traps.

## Scratch on disk

```sh
SCRATCH=$(scripts/scratch_init.sh <project>)     # ~/.cache/<project>-scratch, with tools/ mcp/ sheets/ frames/ review/ build/
```

- Scratch is outside the project (it is big and disposable) and **on disk**. The script refuses a RAM-backed
  filesystem. Check any path yourself with `df --output=fstype <path>`: `tmpfs` means memory.
- *Why:* on film 2 the session's scratch was under a RAM-backed `/tmp` and held about 8 GB when one agent's job
  loaded 25 GB of frames. The kernel's out-of-memory killer ended the job and the session with it. Scratch moved
  to `~/.cache/<project>-scratch/` the same morning, with the old path left as a symlink
  (`scratch_init.sh <project> --link <old path>` after moving the contents) so existing scripts kept working.
- Base frames for a film are large (film 1: about 500 MB of JPEGs for 5,847 frames at 1280×720). One folder per
  cut (`frames/base-r4/`), and the preamble says which is current.
- Scratch **may be cleared**. Anything worth keeping is copied into its home in the project layout before the
  session ends (a verified data file into its stage folder, a review into that stage's `reviews/`, a tool that
  worked into `tools/`), and the handoff file says where scratch is.
- A render tool's work folder often defaults to `/tmp`; set it to scratch explicitly for anything large.

## Memory

```sh
scripts/capped.sh -- python3 tool.py ...            # 12G by default, no swap
scripts/capped.sh --max 8G -- ffmpeg ...            # the audit's setting
# which is:
systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 -- <command>
```

- Every command that touches many frames runs under a cap: Python tools, ffmpeg, renders. The cap turns "the
  session dies" into "this job dies with status 137".
- `MemorySwapMax=0` makes the job fail at once at the cap instead of dragging the machine through swap.
- Choose the cap from the machine: a share that leaves room for the session, the browser and the other agents.
  Film 2 used 12G for builds and 8G for audit agents running three at a time.
- **A killed job is a wrong approach.** The rule given to agents: "If a capped job is killed, fix the approach
  rather than raising the cap past 16G."
- **Frames one at a time or in small batches.** A film's frames decoded into arrays are tens of gigabytes
  (3,624 frames at 1280×720 in 8-bit RGB is 10 GB before any copies). Tools iterate over files on disk; they
  never build a list of every frame.
- The rule goes into every preamble, in words, with the command. The job that ended the session was started by an
  agent that had not been told.

## Keeping the machine awake

```sh
scripts/keep_awake.sh start --why "graphics build"    # records the pid
scripts/keep_awake.sh status
scripts/keep_awake.sh stop                             # ends that pid only
```

- On Linux it holds `systemd-inhibit --what=idle:sleep:handle-lid-switch ... sleep infinity` for the job.
- **Record the process id; never kill by pattern.** `pkill -f` on the inhibitor's command line can match the
  shell that is running it.
- A desktop's own idle daemon may have a separate stay-awake switch (the films' desktop did). Set it at the start,
  put it back at the end, and confirm its status.
- The inhibitor does not survive every crash: film 2's died with the session overnight. **For runs that outlive a
  session, hold it in a user service** (a `systemd --user` unit whose command is the same `systemd-inhibit ...
  sleep infinity`), so it survives the session; every run's first step checks that the unit is active and restarts
  it if not, and the last step of the job stops it. After a restart, check either way.
- **Scheduled wake-ups made inside a session are session-only**: they die with it. A run the director wants started
  at a set hour ("start the build tomorrow 5am") is also written in the handoff file, so whoever is there starts it.
- Note in the handoff file that an inhibitor is held, so whoever finishes releases it.
- The director of both films asked for this at the start of each long job; ask once, then make it routine.

## Shared load

- Tell agents the machine's size in the preamble and to "render stills, not long sequences, while others work".
- The workflow tool caps concurrent agents by the number of cores; heavy stages still need the memory cap,
  because several capped jobs can run at once.
- Agents "delete big intermediates when done".
- Long renders and exports run when the builders have finished, not beside them.

## GPU safety for browser renders (after film 4)

On 2026-11-25 two workflows were running on one laptop (Apple silicon under Linux, the Asahi GPU driver). Their
agents, builders of vertical promos and checkers of graphics, each rendered stills and short clips with Remotion,
on the GPU, dozens of renders a minute between them. The kernel log filled with GPU timeout lines, then printed
"Failed to invalidate GPU context", and the graphical session ended: every terminal, both workflows and every
agent in them. No memory cap helps here: the desktop and the renders share one GPU, and the driver failed, not a
process.

- **Render with `--gl=swangle`** (Chromium's software renderer) on every `remotion render`, `remotion still` and
  any other headless-Chromium render, unless a composition really needs the GPU. The `film-graphics` scripts
  default to it.
- **`--gl=angle-egl` only for a one-off check**: one render, started by hand or by the lead, watched. Never in a
  batch, never in a subagent's brief.
- **Cap concurrent renders with the shared lock**: two slots at most (below), every project on the machine using
  the same lock folder. Stills count: a still is a browser render. Many frames go through one run with one
  browser, not one command per frame.
- **Watch the kernel log while anything renders on the GPU:**

  ```bash
  journalctl -k -f | grep --line-buffered -i -E "gpu|timeout"
  ```

  At the first burst of GPU timeout lines, kill the render jobs right away
  (`pkill -f "remotion (render|still)"`, then check `ps` for the headless browsers they started). Once
  "Failed to invalidate GPU context" appears it is too late to save the session.
- **Say it in the preamble**, with the flag written out. An agent that is not told renders the default way.
- **Models in a heavy pass run on the CPU** too (film 4's matting model): hide the GPU from the library before it
  loads (`CUDA_VISIBLE_DEVICES=""`), and keep the memory cap and `nice`.
- After such a crash, the steps under "After a crash" apply; look for the GPU lines in the previous boot's log:
  `journalctl -k -b -1 | grep -i -E "gpu|timeout" | tail -40`.

## Environments for tools

- A tool with third-party imports carries an inline `uv` header with a pinned Python, or is run as
  `uv run --no-project --python 3.13 --with numpy --with pillow python tool.py`. *Why:* the films' system Python
  (3.14) had neither numpy nor Pillow, and behaved differently from the pinned ones in one upload tool.
- A helper that shells out to `node` or `python3` gets whichever is first on `PATH`; on the films' machine one
  of two installed Node versions failed on a script that the other ran. Say which interpreter in the tool's header.
- Known version pins are written next to the command (film 2: vocal separation produced silent stems with a
  newer library version on that machine; the pin is in `film-takes`).

## Outputs that lie

- **Exit code 0 is not proof.** The separated stem above had the right length and no sound. Measure before
  trusting: `ffmpeg -i stem.wav -af volumedetect -f null -` and read `mean_volume`.
- **A JSON file that parses can still be empty.** Count its entries.
- **A render that finished can be the wrong frames.** Open a still.
- **A workflow that "succeeded" can hold empty results.** Check them in the script (`evidence.md`, rule 7).

## Media safety (owned by `film-conform`, summarised for preambles)

- No version control was used on either film; **checkpoint folders** were the only undo. A checkpoint is made
  before a risky change and named in the preamble.
- **New outputs get new names.** Never export over a name someone has already watched.
- **Write beside the target, then rename into place** (`.part`, then `mv`). Media in both projects was
  hard-linked under several names, so writing into an existing file rewrote every "frozen" copy at once.
- **Key files never go into a checkpoint**, and are never printed.

## Offloading finished films' media

When the disk runs short, in this order (films 1 to 3, November 2026):

1. **Scratch of finished films first**: frames and intermediate renders that can all be made again (131 GB went).
   Before deleting, copy out anything delivered that lives only there.
2. **Sort the rest per film into keep, offload and ask.** Keep: the published films and Shorts, the clean base films
   a later upscale needs, the stills and character and prop sheets that an article or the skills point to, and the
   film in production whole. Offload: old export versions, checkpoints, plates, raw takes, intermediates. Ask:
   anything unsure.
3. **Upload to the director's cloud storage** (rclone, with a remote he authorised that can see only the files it
   creates), then **verify by checksum** against the local copies (`rclone check`: 3,160 files, 0 differences).
4. **Delete nothing until the director approves the list.** He held the deletion while an article was still being
   outlined; the list was checked against the article's needs first.
5. A hard-linked file frees nothing until its last name goes: count the names (`find -samefile`) before promising
   space. A drive that misbehaves (one attached by USB) is not a target.

## After a crash

1. `free -h` and `df -h <scratch>`: is memory or disk the cause? `journalctl -k --since "-1h" | grep -i -E "out of memory|oom"`
   shows a kill by the kernel (may need privileges on some systems). If the whole desktop went, not one job, read
   the previous boot for the GPU: `journalctl -k -b -1 | grep -i -E "gpu|timeout" | tail -40` ("GPU safety" above).
2. `scripts/keep_awake.sh status`; start it again if the job continues.
3. Look for half-written files: `find <project> <scratch> -name '*.part'`. Delete them; the real files are intact
   because of write-then-rename.
4. Read the handoff file; check each "in flight" item: finished, dead, or still running (`ps`).
5. Paid jobs: read the saved job ids and ask the provider for their status before submitting anything.
6. Resume the workflows from their run ids (`resume.md`), with a resume note that includes the new rule the
   crash taught.
7. Write what happened into the handoff file and, if it is a lasting lesson, into the project manual.

## Start-of-job checklist

- [ ] The director has opted in to a long or multi-agent job, and knows roughly how long.
- [ ] Scratch exists on disk; the preamble names it.
- [ ] A checkpoint folder exists in `checkpoints/` if project files will change.
- [ ] Every agent prompt names its target folder from the project layout (film-project `references/layout.md`);
      builders are told to run `check_layout.py` before reporting done.
- [ ] The handoff file exists and names the job.
- [ ] The inhibitor is held (the user service is active) and noted.
- [ ] The preamble has the memory rule with the command.
- [ ] The preamble has the render rule: `--gl=swangle`, the slot wrapper line, no bursts of stills.
- [ ] Nothing in the run can spend credits or open a player.
- [ ] The run id is written down as soon as it exists.
- [ ] Each agent's model follows the role table (SKILL.md section 5); any switch was asked first.
- [ ] A Blender job on the second machine goes through its shared one-job lock, and no host name is in the brief.

## Render slots (films 3 and 4)

Several sessions and their subagents shared one machine. The rule that held:

```bash
scripts/render_slot.sh -- npx remotion render <entry> <Composition> out.mov --gl=swangle   # waits for slot 1, capped at 8G
scripts/render_slot.sh --slot 2 --mem 6G -- <another heavy command>                 # a second slot, when memory allows
scripts/render_slot.sh --status
scripts/capped.sh -- ffmpeg -i a.mp4 -i b.wav -c copy out.mp4                       # a light job: no slot, still capped
```

Agents call the scripts by the skill's path. **A command written for the director to paste uses the full path**,
`~/.claude/skills/film-workflows/scripts/render_slot.sh -- <command>` (and `.../scripts/capped.sh`), because the
skill's `scripts/` folder is not on his PATH.

- **Heavy** (takes a slot): any browser render (a single still included, and always with `--gl=swangle`: "GPU
  safety" above), a whole-film encode, an upscale check over a whole film, a
  tracker over many shots.
- **Light** (no slot, still capped and niced): a mux, a concat, a stream copy, a short clip, a contact sheet.
  The reason for the split: about fifteen finished jobs once waited hours behind the lock, a two-minute mux among
  them, while the machine sat mostly idle.
- **A second slot** has its own lock and a disjoint set of jobs. Check free memory first; go back to one slot when
  free memory falls under about 6 GB.
- **All projects use the same lock folder.** A lock per project protects nothing.
- **Say the rule in every workflow's preamble**: which commands take a slot, which may skip it, and the exact
  wrapper line. A subagent that is not told either skips the lock or is stopped by a permission check.
- An export script that does not take the lock itself must be wrapped by whoever calls it; write that into the
  project manual's traps.

## A second machine (real 3D)

Real 3D (light, glass, reflections, a 3D camera) is rendered in Blender on a second machine once the piece's idea,
timing and look are agreed in code (film 6's look test, 27 Nov 2026; flat graphics and type stay in Remotion or
code). Other projects render on that machine too. The part every preamble needs:

- **One Blender job at a time**, under a lock shared by every user of that machine. The job takes the lock
  **first**, then waits until no other Blender process runs, then starts. A job that polls for a gap without holding
  the lock can wait forever behind jobs that run back to back.
- **Release the lock per job**, and keep the machine awake for the length of the job.
- **The laptop's render slots do not cover it.** The second machine has its own lock; a Remotion render on the
  laptop still takes a local slot with `--gl=swangle`.
- **No host name, user, address or path of that machine** in a skill, a brief, a result or a handoff that leaves the
  project. Connection details stay in the director's own notes; briefs say "the second machine".
- Frames come back through a temporary name and a rename, and are checked (size, not black, hashed) before they
  become an edit source. The run line, the resume rule and the checks: `film-code` (section 8,
  `film-code/templates/blender-job.md`).

## Two shell traps

- **`cd X && tools/thing.py &`** in the background: when the session's working folder is reset, or `cd` fails, the
  relative path resolves in another project that has a tool of the same name. Use absolute paths for anything
  backgrounded.
- **A shared file rewritten whole** by one of several parallel agents loses the others' rows. Shared files are
  extended (append a row, add a key) and written `.part` then renamed; better, each agent writes its own file and
  one integrator merges.
