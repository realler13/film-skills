#!/usr/bin/env bash
# open_cut_editor.sh: open a frame EDL (references/cut-editors.md) in an editor the director can drag clips in.
#
#   open_cut_editor.sh kdenlive 11-cut/rough-v18.json    # writes 11-cut/rough-v18.kdenlive once, opens Kdenlive
#   open_cut_editor.sh remotion 11-cut/rough-v18.json    # writes <piece>/edits/rough-v18.tsx once, starts Studio
#
# Run from the project root (the root every path in the EDL is relative to). An edit that already exists is kept
# (it may hold the director's changes). Afterwards read it back into a new EDL (never over the base):
#   python3 "$SKILLS/film-conform/scripts/kdenlive_to_edl.py" 11-cut/rough-v18.kdenlive
#   python3 "$SKILLS/film-conform/scripts/remotion_to_edl.py" src/pieces/cut-editor/edits/rough-v18.tsx
# Use Kdenlive for placement against audio. In the December 2026 Studio test, clips timed by props resisted
# dragging and a double-click opened code. The lead uses Studio for trimming literal sequences.
# The Remotion piece needs film-conform's templates/cut-editor/ (parts.tsx, index.ts) in src/pieces/cut-editor/.
# Needs python3 and ffprobe; Kdenlive for kdenlive, Node with remotion and zod installed in the project for remotion.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
case "${1:-}" in -h|--help|"") sed -n '2,/^set -euo pipefail/{ /^#/p; }' "$0" | sed 's/^# \{0,1\}//'; [ -n "${1:-}" ] && exit 0 || exit 2 ;; esac
what="$1"; edl="${2:?usage: open_cut_editor.sh kdenlive|remotion EDL.json}"
shift 2
case "$what" in
  kdenlive)
    proj="${edl%.json}.kdenlive"
    if [ -e "$proj" ]; then echo "keeping $proj"; else python3 "$here/edl_to_kdenlive.py" "$edl"; fi
    exec kdenlive "$proj" ;;
  remotion)
    name="$(basename "${edl%.json}")"
    if [ -e "src/pieces/cut-editor/edits/$name.tsx" ]; then echo "keeping src/pieces/cut-editor/edits/$name.tsx"
    else python3 "$here/edl_to_remotion.py" "$edl"; fi
    exec npx --no-install remotion studio src/pieces/cut-editor/index.ts --no-open "$@" ;;
  *) echo "usage: open_cut_editor.sh kdenlive|remotion EDL.json" >&2; exit 2 ;;
esac
