#!/usr/bin/env bash
# Contact sheet of film frames, each tile labelled with its film frame number: the quick way to read a shot.
#
#   BASE_FRAMES=DIR sheet.sh A B STEP OUT.jpg [COLS=4] [W=426]
#
#   BASE_FRAMES=11-cut/out/base-v01-frames sheet.sh 639 739 6 11-cut/motion/out/shot07.jpg    frames 639 to 738, every sixth, four across
#   BASE_FRAMES=11-cut/motion/out/hud sheet.sh 1450 1463 1 11-cut/motion/out/strip.jpg 7 640   a preview.sh output folder works too
#   CROP=480:300:0:380 BASE_FRAMES=11-cut/motion/out/hud sheet.sh 1451 1464 1 11-cut/motion/out/strip.jpg 7 480   a region, to read motion
# (Paths follow film-project's numbered layout: base frames in 11-cut/out/, stills and sheets in 11-cut/motion/out/.)
#
# Frames A to B-1, every STEP-th one. DIR holds one JPEG per film frame as fNNNNN.jpg: the bare picture
#   ffmpeg -i BASE.mp4 -start_number 0 -fps_mode passthrough -q:v 3 DIR/f%05d.jpg
# or a finished cut split the same way, or the stills preview.sh writes. CROP=w:h:x:y (pixels of those frames)
# cuts every frame to that region first, so a few consecutive frames of one gesture read at a glance.
# FONT=/path/to/font.ttf sets the label's font (default: whatever ffmpeg's drawtext finds through fontconfig).
# Only reads DIR; writes OUT. Needs ffmpeg with drawtext.
set -euo pipefail
case "${1:-}" in -h|--help|'') sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; [ -n "${1:-}" ] && exit 0 || exit 2 ;; esac
: "${BASE_FRAMES:?set BASE_FRAMES to a folder of fNNNNN.jpg film frames}"
A=${1:?usage: sheet.sh A B STEP OUT.jpg [COLS] [W]}; B=${2:?}; STEP=${3:?}; OUT=${4:?}; COLS=${5:-4}; W=${6:-426}
[ "$B" -gt "$A" ] || { echo "sheet.sh: B ($B) must be after A ($A)" >&2; exit 2; }
[ "$STEP" -ge 1 ] || { echo "sheet.sh: STEP must be 1 or more" >&2; exit 2; }
for f in $(seq "$A" "$STEP" $((B - 1))); do
  [ -f "$BASE_FRAMES/f$(printf %05d "$f").jpg" ] || { echo "sheet.sh: no frame $BASE_FRAMES/f$(printf %05d "$f").jpg" >&2; exit 1; }
done
font=${FONT:+fontfile=$FONT:}
N=$(( (B - A + STEP - 1) / STEP )); ROWS=$(( (N + COLS - 1) / COLS ))
ffmpeg -v error -y -start_number "$A" -i "$BASE_FRAMES/f%05d.jpg" -vf "trim=end_frame=$((B-A)),select='not(mod(n\,$STEP))',${CROP:+crop=$CROP,}scale=$W:-2,drawtext=${font}text='%{eif\:n*$STEP+$A\:d}':x=w-tw-5:y=5:fontsize=15:fontcolor=yellow:box=1:boxcolor=black@0.8,tile=${COLS}x${ROWS}:padding=2" -fps_mode passthrough -frames:v 1 -q:v 3 "$OUT"
echo "$OUT: frames $A..$((B-1)) step $STEP, ${COLS}x${ROWS} tiles of ${W}px"
