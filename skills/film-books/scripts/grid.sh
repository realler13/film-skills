#!/usr/bin/env bash
# grid.sh: one frame at full size with a labelled pixel grid, to read coordinates off a picture.
# Use it before tracking a label onto an object, placing a word, setting a crop or measuring a face.
#
#   BASE_FRAMES=DIR grid.sh F OUT.jpg [X Y W H ...]       film frame F from a base-frames folder
#   grid.sh IMAGE OUT.jpg [X Y W H ...]                   any image file (a still, an extracted frame)
#
#   X Y W H    any number of boxes, drawn in yellow: check a box before handing it to a tracker or a crop
#
# Environment
#   BASE_FRAMES  folder of film frames, one JPEG per frame, zero-based (needed only when the first argument is a number)
#   PATTERN      the frame file pattern (default f%05d.jpg)
#   GRID         grid spacing in pixels (default 80)
#   FONT         a .ttf or .otf for the labels (default: the system's bold monospace font, found with fc-match)
#
# The picture is never scaled: one pixel of the sheet is one pixel of the frame, and the labels are the frame's own
# coordinates (x across the top, y down the left side).
#
# Examples
#   BASE_FRAMES=$scratch/base-frames-v04 grid.sh 660 11-cut/out/sheets/f660-grid.jpg
#   BASE_FRAMES=$scratch/base-frames-v04 grid.sh 660 11-cut/out/sheets/f660-box.jpg 412 188 96 120
#   GRID=100 grid.sh 08-frames/out/current/S012-start.png 08-frames/out/grids/S012-grid.jpg
#
# Run from the film root. Base frames come from film-conform/scripts/base_frames.sh in scratch outside the
# project; sheets are git-ignored media in the stage's out/ folder.
#
# Needs ffmpeg and ffprobe. Adapted from the grid tool of a music-video graphics pass.
set -euo pipefail
usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; }
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ $# -ge 2 ] || { usage >&2; exit 2; }
command -v ffmpeg >/dev/null && command -v ffprobe >/dev/null || { echo "grid.sh: ffmpeg and ffprobe are needed" >&2; exit 1; }
SRC=$1; OUT=$2; shift 2
G=${GRID:-80}
case "$SRC" in
  ''|*[!0-9]*) IN=$SRC; WHAT=$SRC ;;
  *) [ -n "${BASE_FRAMES:-}" ] || { echo "grid.sh: set BASE_FRAMES to a folder of film frames, or give an image file (see --help)" >&2; exit 2; }
     # shellcheck disable=SC2059
     IN="$BASE_FRAMES/$(printf "${PATTERN:-f%05d.jpg}" "$SRC")"; WHAT="film frame $SRC" ;;
esac
[ -f "$IN" ] || { echo "grid.sh: no file $IN" >&2; exit 1; }
[ $(( $# % 4 )) -eq 0 ] || { echo "grid.sh: boxes are given as X Y W H (got $# numbers)" >&2; exit 2; }
SIZE=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$IN")
IW=${SIZE%x*}; IH=${SIZE#*x}
FONT=${FONT:-$(fc-match -f '%{file}' 'monospace:bold' 2>/dev/null || true)}
FONTARG=""; [ -n "$FONT" ] && [ -f "$FONT" ] && FONTARG="fontfile='$FONT':"
VF="drawgrid=w=$G:h=$G:t=1:c=white@0.28"
for x in $(seq 0 "$G" $((IW - 1))); do VF="$VF,drawtext=${FONTARG}text='$x':x=$((x+3)):y=3:fontsize=13:fontcolor=white:box=1:boxcolor=black@0.6"; done
for y in $(seq "$G" "$G" $((IH - 1))); do VF="$VF,drawtext=${FONTARG}text='$y':x=3:y=$((y+3)):fontsize=13:fontcolor=white:box=1:boxcolor=black@0.6"; done
BOXES=0
while [ $# -ge 4 ]; do VF="$VF,drawbox=x=$1:y=$2:w=$3:h=$4:t=2:c=yellow"; BOXES=$((BOXES+1)); shift 4; done
TMP="${OUT%.*}.part.${OUT##*.}"
ffmpeg -v error -y -i "$IN" -vf "$VF" -frames:v 1 -q:v 2 "$TMP"
mv -f "$TMP" "$OUT"
echo "$OUT: $WHAT, ${IW}x${IH}, $G px grid, $BOXES boxes"
