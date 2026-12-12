#!/usr/bin/env bash
# film_sheet.sh: a contact sheet of film frames, each tile labelled with its film frame number.
# The quick way to read a shot, a cut point or a move without playing anything.
#
#   BASE_FRAMES=DIR film_sheet.sh A B STEP OUT.jpg [COLS] [W]
#
#   A B STEP   frames A to B-1 (B is exclusive, like every out point), every STEP-th one
#   OUT.jpg    the sheet; an existing file is replaced by rename, never written into
#   COLS       tiles per row (default 4)
#   W          tile width in pixels (default 426; use 640 or more when faces, hands or lettering matter)
#
# Environment
#   BASE_FRAMES  a folder holding the film as one JPEG per frame, zero-based (required)
#   PATTERN      the frame file pattern (default f%05d.jpg)
#   CROP=w:h:x:y cut every frame to that region first, in the frames' own pixels: a strip of one region reads motion
#   FONT         a .ttf or .otf for the labels (default: the system's bold monospace font, found with fc-match)
#
# Make the folder once per delivered picture (several hundred MB for a few minutes of 720p):
#   mkdir -p DIR && ffmpeg -i FILM.mp4 -start_number 0 -fps_mode passthrough -q:v 3 DIR/f%05d.jpg
# In the film folder standard (film-project, references/layout.md) DIR is git-ignored media in the cut stage,
# such as 11-cut/out/frames-v4, and sheets go in 11-cut/out/sheets/. Run from the film root.
# (-fps_mode passthrough keeps one file per frame; the older option -vsync 0 is refused by current ffmpeg, checked on n9.1.)
#
# Examples
#   BASE_FRAMES=11-cut/out/frames-v4 film_sheet.sh 595 644 4 11-cut/out/sheets/s17.jpg              one shot, every fourth frame
#   BASE_FRAMES=11-cut/out/frames-v4 film_sheet.sh 1450 1463 1 11-cut/out/sheets/strip.jpg 7 640    consecutive frames, readable size
#   CROP=480:300:0:380 BASE_FRAMES=11-cut/out/frames-v4 film_sheet.sh 1451 1464 1 11-cut/out/sheets/press.jpg 7 480    one region, a movement
#
# Needs ffmpeg. Reads only BASE_FRAMES. Adapted from the sheet tool of two music-video projects.
set -euo pipefail
usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d; s/^# \{0,1\}//'; }
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ $# -ge 4 ] || { usage >&2; exit 2; }
: "${BASE_FRAMES:?set BASE_FRAMES to a folder of film frames (see --help)}"
command -v ffmpeg >/dev/null || { echo "film_sheet.sh: ffmpeg not found" >&2; exit 1; }
A=$1; B=$2; STEP=$3; OUT=$4; COLS=${5:-4}; W=${6:-426}; PATTERN=${PATTERN:-f%05d.jpg}
for v in "$A" "$B" "$STEP" "$COLS" "$W"; do
  case "$v" in ''|*[!0-9]*) echo "film_sheet.sh: A, B, STEP, COLS and W must be whole numbers (got '$v')" >&2; exit 2 ;; esac
done
[ "$B" -gt "$A" ] || { echo "film_sheet.sh: B ($B) must be after A ($A)" >&2; exit 2; }
[ "$STEP" -ge 1 ] || { echo "film_sheet.sh: STEP must be 1 or more" >&2; exit 2; }
for f in $(seq "$A" "$STEP" $((B - 1))); do
  # shellcheck disable=SC2059
  p="$BASE_FRAMES/$(printf "$PATTERN" "$f")"
  [ -f "$p" ] || { echo "film_sheet.sh: no frame $p" >&2; exit 1; }
done
FONT=${FONT:-$(fc-match -f '%{file}' 'monospace:bold' 2>/dev/null || true)}
FONTARG=""; [ -n "$FONT" ] && [ -f "$FONT" ] && FONTARG="fontfile='$FONT':"
N=$(( (B - A + STEP - 1) / STEP )); ROWS=$(( (N + COLS - 1) / COLS ))
SIZE=$(( W / 28 )); [ "$SIZE" -lt 15 ] && SIZE=15
TMP="${OUT%.*}.part.${OUT##*.}"
ffmpeg -v error -y -start_number "$A" -i "$BASE_FRAMES/$PATTERN" -vf "trim=end_frame=$((B-A)),select='not(mod(n\,$STEP))',${CROP:+crop=$CROP,}scale=$W:-2,drawtext=${FONTARG}text='%{eif\:n*$STEP+$A\:d}':x=w-tw-5:y=5:fontsize=$SIZE:fontcolor=yellow:box=1:boxcolor=black@0.8,tile=${COLS}x${ROWS}:padding=2" -fps_mode passthrough -frames:v 1 -q:v 3 "$TMP"
mv -f "$TMP" "$OUT"
echo "$OUT: frames $A..$((B-1)) step $STEP, ${COLS}x${ROWS} tiles of ${W}px${CROP:+, crop $CROP}"
