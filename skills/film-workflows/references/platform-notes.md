# Platform notes

Everything in this skill was run on one machine: a Linux desktop (aarch64, 10 cores) with systemd, a
RAM-backed `/tmp`, bash, ffmpeg n9.1, `uv`, and Python 3.14 as the system Python. The Linux commands below are as
used and tested there in November 2026. **The macOS and Windows lines are written from those systems' manuals and
were not tested on the films.** Try each once on the target machine before relying on it.

## Is this path in memory?

| | Command | Reading |
|---|---|---|
| Linux (tested) | `df --output=fstype <path>` | `tmpfs` or `ramfs` means memory |
| macOS (untested) | `df -h <path>` | `/tmp` is on disk on macOS; RAM disks appear only if someone made one |
| Windows / WSL (untested) | inside WSL use the Linux command | WSL's `/tmp` is normally on its virtual disk |

`scripts/scratch_init.sh` uses `df --output=fstype` and falls back to `stat -f -c %T`; where neither works it
reports the type as `unknown` and creates the folder.

## Scratch location

| | Default used by `scratch_init.sh` |
|---|---|
| Linux | `${XDG_CACHE_HOME:-~/.cache}/<project>-scratch` |
| macOS (untested) | the same path works; `~/Library/Caches/<project>-scratch` is the native place, via `--base ~/Library/Caches` |

Cache folders may be cleaned by system tools. That is acceptable for scratch and is why anything worth keeping is
copied into the project.

## Memory cap

| | Command | Notes |
|---|---|---|
| Linux with systemd (tested) | `systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 -- <command>` | needs a user session and cgroup v2 with the memory controller delegated; `capped.sh` probes for this |
| Linux without systemd, containers | `ulimit -v <kilobytes>` in a subshell | limits address space, not resident memory; many programs fail early under it. Untested here |
| macOS (untested) | no direct equivalent for resident memory | `capped.sh` runs the command uncapped and says so; rely on small batches and watch Activity Monitor |
| Docker (untested) | `docker run --memory 12g --memory-swap 12g ...` | when the tool already runs in a container |

Where there is no cap, the batch rule carries all the weight: frames one at a time, and test a heavy tool on
100 frames before the whole film.

## Keeping awake

| | Command | Notes |
|---|---|---|
| Linux with systemd (tested) | `systemd-inhibit --what=idle:sleep:handle-lid-switch --who=<name> --why=<text> --mode=block sleep infinity &` | list holders with `systemd-inhibit --list` |
| macOS (untested) | `caffeinate -dims &` | `-w <pid>` ties it to one process instead |
| Windows (untested) | a power plan change, or a keep-awake utility | not covered by `keep_awake.sh` |

A desktop environment's own idle daemon (lock screen, screensaver, display off) may not honour the inhibitor and
may have its own switch. On the films' desktop both were used: the desktop's stay-awake toggle and the inhibitor.

## After a crash

| | Command |
|---|---|
| Linux (tested) | `free -h`; `df -h <path>`; `journalctl -k --since "-1h" \| grep -i -E "out of memory\|oom"`; after a lost desktop session, the GPU: `journalctl -k -b -1 \| grep -i -E "gpu\|timeout" \| tail -40` |
| macOS (untested) | `vm_stat`; `df -h <path>`; `log show --last 1h --predicate 'eventMessage contains "memory"'` |

## Opening a video (only when the director asks)

| | Command |
|---|---|
| Linux (tested) | `setsid -f <browser or player> "file://<absolute path>"` so it outlives the shell |
| macOS (untested) | `open -a <application> <path>` |

Use the player the director uses, and say when that player does not show embedded captions (`away-mode.md`).

## Shell tools

- `mcp_call.sh` needs `bash`, `curl` and `python3` (standard library only).
- macOS ships bash 3.2; the scripts avoid features newer than that as far as known, but were run only under
  bash 5.
- `timeout`, `setsid` and GNU `df --output` are GNU tools; on macOS install coreutils or use the fallbacks.
