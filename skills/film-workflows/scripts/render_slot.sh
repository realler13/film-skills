#!/usr/bin/env bash
# render_slot.sh: run one heavy render inside a shared lock and a memory cap.
#
#   render_slot.sh [--slot N] [--mem 8G] [--lock-dir DIR] [--no-wait] -- COMMAND [ARGS...]
#   render_slot.sh --status [--lock-dir DIR]
#
# Why: several agents on one machine each think they are the only one rendering. Two browser renders at once run
# out of memory or take three times as long. Every heavy render (a Remotion render, a whole-film encode, an
# upscale check) takes a slot; whoever comes second waits.
#
#   --slot N      which slot (default 1). Reserve slot 1 for browser jobs. Slot 2 is for non-browser work
#                 with at least about 6 GB free after slot 1.
#   --mem SIZE    memory cap for the command (default 8G), with no swap. Where systemd-run is missing the command
#                 runs uncapped and this script says so.
#   --lock-dir    where the lock files live (default $FILM_RENDER_LOCK_DIR, else film-render-slots in the user cache). All projects on the machine must
#                 use the same folder, or the lock protects nothing.
#   --no-wait     exit 75 at once if the slot is taken, instead of waiting.
#   --status      say which slots are held, and exit.
#
# A browser render inside the slot still needs the software renderer: pass --gl=swangle to Remotion unless the
# composition needs the GPU. The slot caps how many renders run; it does not protect a GPU that the desktop shares
# (bursts of GPU renders ended a whole desktop session; see references/operations.md, "GPU safety").
#
# Light ffmpeg-only jobs (a mux, a concat, a stream copy) do not need a slot: run them with capped.sh instead.
# Nesting: a command already inside a slot (its script calls render_slot.sh again, as an npm render script that
# takes slot 1 itself) runs at once in the slot it is in, under the outer cap, instead of waiting for a lock its own
# parent holds (a 9.5 h deadlock, 13 Dec 2026). Never wrap such a script; this only stops the hang.
# The command runs niced (nice 10). Exit status is the command's own. Needs bash and flock (util-linux).
set -euo pipefail

SLOT=1; MEM=8G; DIR="${FILM_RENDER_LOCK_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/film-render-slots}"; WAIT=1; STATUS=0
while [ $# -gt 0 ]; do
  case "$1" in
    --slot) SLOT="$2"; shift ;;
    --mem) MEM="$2"; shift ;;
    --lock-dir) DIR="$2"; shift ;;
    --no-wait) WAIT=0 ;;
    --status) STATUS=1 ;;
    -h|--help) sed -n '2,28p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    --) shift; break ;;
    *) echo "render_slot.sh: unknown option $1 (see --help)" >&2; exit 2 ;;
  esac
  shift
done
command -v flock >/dev/null || { echo "render_slot.sh: flock not found (util-linux)" >&2; exit 2; }
mkdir -p "$DIR"

if [ $STATUS -eq 1 ]; then
  for f in "$DIR"/slot-*.lock; do
    [ -e "$f" ] || { echo "no slot has been used yet in $DIR"; exit 0; }
    if flock -n "$f" true 2>/dev/null; then echo "$(basename "$f" .lock): free"; else echo "$(basename "$f" .lock): HELD ($(cat "$f.who" 2>/dev/null || echo unknown))"; fi
  done
  exit 0
fi

[ $# -gt 0 ] || { echo "render_slot.sh: give a command after --" >&2; exit 2; }
case "$SLOT" in ''|*[!0-9]*) echo "render_slot.sh: --slot takes a number" >&2; exit 2 ;; esac
LOCK="$DIR/slot-$SLOT.lock"

# Already inside a slot of this lock folder: run here, without a second lock or scope (see Nesting above).
if [ -n "${FILM_RENDER_SLOT_HELD:-}" ] && [ "${FILM_RENDER_SLOT_HELD%/slot-*}" = "$DIR" ]; then
  echo "render_slot.sh: already inside $(basename "$FILM_RENDER_SLOT_HELD" .lock); running in it, not waiting for slot $SLOT" >&2
  exec nice -n 10 "$@"
fi

if command -v systemd-run >/dev/null && systemd-run --user --scope -q true 2>/dev/null; then
  RUN=(systemd-run --user --scope -q -p "MemoryMax=$MEM" -p MemorySwapMax=0 nice -n 10 "$@")
else
  echo "render_slot.sh: no systemd user scope here; running WITHOUT a memory cap" >&2
  RUN=(nice -n 10 "$@")
fi

exec 9>"$LOCK"
if [ $WAIT -eq 1 ]; then
  flock -n 9 || { echo "render_slot.sh: slot $SLOT is held ($(cat "$LOCK.who" 2>/dev/null || echo unknown)); waiting" >&2; flock 9; }
else
  flock -n 9 || { echo "render_slot.sh: slot $SLOT is held; not waiting" >&2; exit 75; }
fi
printf '%s pid %s: %s\n' "$(date +%H:%M:%S)" "$$" "$(basename "$1")" > "$LOCK.who"
set +e
FILM_RENDER_SLOT_HELD="$LOCK" "${RUN[@]}" 9>&-
rc=$?
set -e
rm -f "$LOCK.who"
exit $rc
