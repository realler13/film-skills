#!/usr/bin/env bash
# Bash entry points for the two Node tools. Run in the film's Remotion project.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
case "${1:-}" in
  stills) file=stills.mjs ;;
  check-tracks) file=check_tracks.mjs ;;
  -h|--help) echo "Usage: bash graphics.sh {stills|check-tracks} [arguments]  (needs Node; each tool takes --help)"; exit 0 ;;
  *) echo "Usage: bash graphics.sh {stills|check-tracks} [arguments]" >&2; exit 2 ;;
esac
shift
exec node "$here/$file" "$@"
