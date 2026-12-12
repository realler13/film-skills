#!/usr/bin/env bash
# serve.sh: serve a folder of pages to this machine only, after checking that the port is free.
#
#   serve.sh [DIR] [PORT]        serve DIR (default: the current folder) on 127.0.0.1:PORT (default 8000)
#   serve.sh --check [PORT]      only say whether something already listens on PORT
#
# Why a server at all: a page opened as file:// cannot always use the clipboard, download a file by its link or play
# media reliably, and links that climb out of the page's folder (../stills/...) need a common root. Serve the folder
# that contains both the page and everything it links to, and open the page by its path under that folder.
#
# What it will not do
#   - bind to anything but 127.0.0.1 (the pages hold unreleased pictures, prompts and notes);
#   - stop or replace a server that is already there: it prints what listens on the port and exits with code 3,
#     because that server is probably the one you wanted, started in an earlier session;
#   - open a browser or play anything. It prints the address; the person opens it.
#
# The server runs in the foreground until Ctrl+C. To leave it running: nohup serve.sh DIR PORT >SCRATCH/serve.log 2>&1 &
# (SCRATCH is a folder outside the film; never leave a log in the film root)
# and write the pid ($!) down, so it can be stopped by pid later and never by a pattern.
#
# Examples
#   serve.sh . 3104               from the film root, then open http://127.0.0.1:3104/09-takes/pages/book-r2.html
#   serve.sh --check 3104
#
# Needs python3 (standard library only).
set -euo pipefail
usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; }
listening() {  # exit 0 when something accepts connections on 127.0.0.1:$1
  python3 - "$1" <<'PY'
import socket, sys
s = socket.socket(); s.settimeout(0.5)
sys.exit(0 if s.connect_ex(("127.0.0.1", int(sys.argv[1]))) == 0 else 1)
PY
}
who() { command -v ss >/dev/null && ss -ltnp 2>/dev/null | grep -E ":$1\b" || true; }
number() { case "$1" in ''|*[!0-9]*) echo "serve.sh: the port must be a number (got '$1')" >&2; exit 2 ;; esac; }
case "${1:-}" in
  -h|--help) usage; exit 0 ;;
  --check) PORT=${2:-8000}; number "$PORT"
    if listening "$PORT"; then echo "port $PORT: in use"; who "$PORT"; exit 3; else echo "port $PORT: free"; exit 0; fi ;;
esac
DIR=${1:-.}; PORT=${2:-8000}; number "$PORT"
[ -d "$DIR" ] || { echo "serve.sh: no folder $DIR" >&2; exit 2; }
command -v python3 >/dev/null || { echo "serve.sh: python3 not found" >&2; exit 1; }
if listening "$PORT"; then
  echo "serve.sh: something already listens on 127.0.0.1:$PORT; not starting a second server." >&2
  who "$PORT" >&2
  echo "Open http://127.0.0.1:$PORT/ to see whether it is the server you want, or choose another port." >&2
  exit 3
fi
echo "Serving $DIR at http://127.0.0.1:$PORT/ (this machine only). Ctrl+C stops it."
exec python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$DIR"
