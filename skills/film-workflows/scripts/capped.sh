#!/usr/bin/env bash
# capped.sh: run a heavy command under a memory cap, so a runaway job is killed alone
# instead of taking the session (and every other agent) with it.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  capped.sh [--max SIZE] [--swap SIZE] [--require] -- COMMAND [ARGS...]

Runs COMMAND in its own systemd scope with a memory limit:
  systemd-run --user --scope -q -p MemoryMax=SIZE -p MemorySwapMax=SWAP -- COMMAND ...
When the job passes the limit the kernel kills that job only; capped.sh then exits
with the job's status (137 for a kill) and says what happened.

Options:
  --max SIZE    the cap, as systemd writes sizes: 8G, 12G, 512M (default 12G, or CAPPED_MAX)
  --swap SIZE   swap the job may use on top (default 0: a job that hits the cap dies
                at once instead of grinding the machine through swap)
  --require     exit 3 instead of running uncapped when no cap can be applied
  -h, --help    this text

Where systemd-run or a user session is missing (macOS, most containers), capped.sh says
so on stderr and runs the command uncapped, unless --require is given.

A killed job means the approach is wrong (it is holding too much at once): read frames
one at a time or in small batches. Do not answer a kill by raising the cap.

Examples:
  capped.sh -- python3 scan_motion.py --frames ~/.cache/myfilm-scratch/base-frames
  capped.sh --max 8G -- ffmpeg -i cut.mp4 -q:v 3 frames/f%05d.jpg
USAGE
}

max="${CAPPED_MAX:-12G}"
swap="0"
require=0
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --max) max="${2:?--max needs a size}"; shift 2 ;;
    --swap) swap="${2:?--swap needs a size}"; shift 2 ;;
    --require) require=1; shift ;;
    --) shift; break ;;
    *) echo "capped.sh: unknown option '$1' (put the command after --)" >&2; exit 2 ;;
  esac
done
[ $# -gt 0 ] || { usage >&2; exit 2; }

can_cap=0
if command -v systemd-run >/dev/null 2>&1; then
  if systemd-run --user --scope -q -p MemoryMax="$max" -- true >/dev/null 2>&1; then can_cap=1; fi
fi

if [ "$can_cap" = 0 ]; then
  if [ "$require" = 1 ]; then
    echo "capped.sh: no memory cap available here (systemd-run --user --scope failed or is missing); not running (--require)" >&2
    exit 3
  fi
  echo "capped.sh: no memory cap available here (systemd-run --user --scope failed or is missing); running UNCAPPED" >&2
  exec "$@"
fi

rc=0
systemd-run --user --scope -q -p MemoryMax="$max" -p MemorySwapMax="$swap" -- "$@" || rc=$?
if [ "$rc" = 137 ]; then
  echo "capped.sh: the job was killed (status 137), most likely at the $max cap. Fix the approach (smaller batches) rather than raising the cap." >&2
fi
exit "$rc"
