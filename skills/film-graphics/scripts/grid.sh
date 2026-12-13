#!/usr/bin/env bash
# One film frame at full size with a labelled pixel grid, to read coordinates off before keying a track.
#
#   BASE_FRAMES=DIR grid.sh F OUT.jpg [X Y W H ...]
#
#   export BASE_FRAMES="$SCRATCH/base-v01-frames"             (film-project's layout; images go in 11-cut/motion/out/)
#   grid.sh 620 11-cut/motion/out/grid-620.jpg                       the grid alone
#   grid.sh 620 11-cut/motion/out/grid-620.jpg 500 200 300 160       a key box, to check before track.py
#   STEP=40 grid.sh 620 11-cut/motion/out/grid-620.jpg               a finer grid (default 80 px)
#
# Any boxes "X Y W H" given after OUT are drawn in yellow, to check a key box before handing it to track.py.
# Coordinates are pixels of the frames in DIR (fNNNNN.jpg, one per film frame, zero-based). The frame's size is
# read from the file. FONT=/path/to/font.ttf sets the label font. Only reads DIR; writes OUT. Needs ffmpeg and ffprobe.
set -euo pipefail
case "${1:-}" in -h|--help|'') sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; [ -n "${1:-}" ] && exit 0 || exit 2 ;; esac
: "${BASE_FRAMES:?set BASE_FRAMES to a folder of fNNNNN.jpg film frames}"
F=${1:?usage: grid.sh F OUT.jpg [X Y W H ...]}; OUT=${2:?}; shift 2
STEP=${STEP:-80}
IN="$BASE_FRAMES/f$(printf %05d "$F").jpg"
[ -f "$IN" ] || { echo "grid.sh: no frame $IN" >&2; exit 1; }
IFS=x read -r W H <<<"$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$IN")"
font=${FONT:+fontfile=$FONT:}
VF="drawgrid=w=$STEP:h=$STEP:t=1:c=white@0.28"
for x in $(seq 0 "$STEP" $((W - 1))); do VF="$VF,drawtext=${font}text='$x':x=$((x+3)):y=3:fontsize=13:fontcolor=white:box=1:boxcolor=black@0.6"; done
for y in $(seq "$STEP" "$STEP" $((H - 1))); do VF="$VF,drawtext=${font}text='$y':x=3:y=$((y+3)):fontsize=13:fontcolor=white:box=1:boxcolor=black@0.6"; done
while [ $# -ge 4 ]; do VF="$VF,drawbox=x=$1:y=$2:w=$3:h=$4:t=2:c=yellow"; shift 4; done
[ $# -eq 0 ] || { echo "grid.sh: a box is four numbers, X Y W H" >&2; exit 2; }
ffmpeg -v error -y -i "$IN" -vf "$VF" -frames:v 1 -q:v 2 "$OUT"
echo "$OUT: film frame $F (${W}x${H}) with a $STEP px grid"
