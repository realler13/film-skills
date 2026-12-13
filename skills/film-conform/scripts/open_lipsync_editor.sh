#!/usr/bin/env bash
# open_lipsync_editor.sh: open a lip-sync timeline (written by lipsync_timeline.py) in Kdenlive.
#
#   open_lipsync_editor.sh PROJECT.kdenlive
#
# Hand it to the director with full paths, through a render slot (film-workflows), for example:
#   bash "$SKILLS/film-workflows/scripts/render_slot.sh" --slot 1 --mem 8G -- \
#     bash "$SKILLS/film-conform/scripts/open_lipsync_editor.sh" "$PWD/11-cut/lipsync-r01.kdenlive"
# In Kdenlive: each take is a video track named by the take; slide it (its position is the lip-sync number), trim
# its ends, switch a track off (or delete the clip) to drop a take. Save (Ctrl+S) and close.
# Then read it back:
#   python3 "$SKILLS/film-conform/scripts/lipsync_readback.py" 11-cut/lipsync-r01.kdenlive
# One setup kept PROJECT_backupN.kdenlive files beside it. Copy the saved project under a dated name before any
# rebuild (the builder never overwrites it, but a person might).
set -euo pipefail
case "${1:-}" in -h|--help|"") sed -n '2,/^set -euo pipefail/{ /^#/p; }' "$0" | sed 's/^# \{0,1\}//'; [ -n "${1:-}" ] && exit 0 || exit 2 ;; esac
proj="$1"
[ -f "$proj" ] || { echo "open_lipsync_editor.sh: no such project: $proj (run lipsync_timeline.py first)" >&2; exit 2; }
command -v kdenlive >/dev/null || { echo "open_lipsync_editor.sh: kdenlive is not installed" >&2; exit 2; }
exec kdenlive "$proj"
