# Platform notes

The Linux examples in `operations.md` ran on a systemd desktop in November 2026. The alternatives
below were untested on the films then. Test on a small input before trusting them with a long job.

| Need | What to check |
|---|---|
| Disk scratch | Linux `df --output=fstype` or `stat -f -c %T`. Reject `tmpfs` and `ramfs`. On macOS inspect `df -h` and supply a disk directory with `--base`. In WSL inspect the actual mount. |
| Cap | The Linux wrappers probe a systemd user scope. Verify the memory controller is delegated and the cap applied. A missing scope can leave a job uncapped. |
| Other environments | A subshell with `ulimit -v` limits address space in kilobytes and may fail early. For an existing Docker job compare `--memory 12g --memory-swap 12g`. When no cap is available, test 100 frames one by one and watch memory before scaling up. |
| Locks | `render_slot.sh` needs Bash and `flock`. Arrange an equivalent shared lock before rendering on a machine without it. |
| Stay awake | Inspect `systemd-inhibit --list` on Linux. On macOS try `caffeinate -dims` or `-w` with the job's PID. On Windows agree on a temporary power plan and restore it manually. |
| Diagnose a macOS stop | Inspect Activity Monitor, `vm_stat`, `df -h` and `log show --last 1h --predicate 'eventMessage contains "memory"'`. |
| Read-only tool replies | `scripts/mcp_call.sh` uses Bash, curl and Python 3. Servers requiring authentication flows, initialisation or session negotiation need a compatible client. |

For playback use `away-mode.md`, “On return”. Never assume a launcher opens paused.
