#!/usr/bin/env bash
# keep_awake.sh: hold an idle-and-sleep inhibitor for a long job and release exactly that one afterwards.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  keep_awake.sh start [--why TEXT] [--pidfile FILE]
  keep_awake.sh stop  [--pidfile FILE]
  keep_awake.sh status [--pidfile FILE]

start   holds an inhibitor in the background and records its process id in the pid file.
        Linux:  systemd-inhibit --what=idle:sleep:handle-lid-switch ... sleep infinity
        macOS:  caffeinate -dims   (written from the manual; not tested on the films' machine)
stop    ends the process recorded in the pid file, and only that one, after checking
        that it still is an inhibitor. Never kill by pattern (pkill -f can match the
        shell that runs it).
status  says whether the recorded inhibitor is alive; exit 0 if it is, 1 if not.

Options:
  --why TEXT      shown in the system's inhibitor list (default "long film job")
  --pidfile FILE  default: ${XDG_STATE_HOME:-~/.local/state}/film-keep-awake.pid
  -h, --help      this text

Notes:
  The inhibitor dies with the session's processes on some crashes: after a restart run
  "status" and "start" again. A desktop's own idle daemon (screen lock, screensaver) may
  have a separate stay-awake switch; set it at the start and put it back at the end.
  Record in the handoff file that an inhibitor is held, so the next session releases it.
USAGE
}

cmd="${1:-}"
[ $# -gt 0 ] && shift
why="long film job"
pidfile="${XDG_STATE_HOME:-$HOME/.local/state}/film-keep-awake.pid"
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --why) why="${2:?--why needs text}"; shift 2 ;;
    --pidfile) pidfile="${2:?--pidfile needs a file}"; shift 2 ;;
    *) echo "keep_awake.sh: unknown option '$1'" >&2; exit 2 ;;
  esac
done

alive() { # is the recorded pid alive and still an inhibitor?
  [ -f "$pidfile" ] || return 1
  local pid; pid=$(cat "$pidfile" 2>/dev/null || true)
  case "$pid" in ''|*[!0-9]*) return 1 ;; esac
  kill -0 "$pid" 2>/dev/null || return 1
  ps -p "$pid" -o args= 2>/dev/null | grep -Eq 'systemd-inhibit|caffeinate'
}

case "$cmd" in
  -h|--help|help|'') usage; [ -n "$cmd" ] && exit 0 || exit 2 ;;
  start)
    if alive; then echo "already held: pid $(cat "$pidfile") ($pidfile)"; exit 0; fi
    mkdir -p "$(dirname -- "$pidfile")"
    if command -v systemd-inhibit >/dev/null 2>&1; then
      nohup systemd-inhibit --what=idle:sleep:handle-lid-switch --who="keep_awake.sh" --why="$why" --mode=block \
        sleep infinity >/dev/null 2>&1 &
    elif command -v caffeinate >/dev/null 2>&1; then
      nohup caffeinate -dims >/dev/null 2>&1 &
    else
      echo "keep_awake.sh: neither systemd-inhibit nor caffeinate found; keep the machine awake by its own settings" >&2
      exit 3
    fi
    pid=$!
    echo "$pid" > "$pidfile"
    sleep 1
    if alive; then echo "held: pid $pid ($pidfile)"; else rm -f -- "$pidfile"; echo "keep_awake.sh: the inhibitor did not start" >&2; exit 1; fi
    ;;
  stop)
    if ! [ -f "$pidfile" ]; then echo "nothing recorded ($pidfile)"; exit 0; fi
    pid=$(cat "$pidfile" 2>/dev/null || true)
    if alive; then
      pkill -P "$pid" 2>/dev/null || true   # the inhibitor's own child (sleep infinity)
      kill "$pid" 2>/dev/null || true
      echo "released: pid $pid"
    else
      echo "pid ${pid:-?} is not a running inhibitor (already gone); clearing the record"
    fi
    rm -f -- "$pidfile"
    ;;
  status)
    if alive; then echo "held: pid $(cat "$pidfile") ($pidfile)"; exit 0; fi
    echo "not held"; exit 1
    ;;
  *) echo "keep_awake.sh: unknown command '$cmd'" >&2; usage >&2; exit 2 ;;
esac
