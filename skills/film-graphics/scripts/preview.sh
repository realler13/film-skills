#!/usr/bin/env bash
# Stills of a graphics overlay laid over the delivered picture, as JPEGs: what the finished cut shows on those frames.
#
#   BASE_FRAMES=DIR preview.sh OUTDIR <frame | first-last> [more...] --entry=FILE [--id=ID] [--props=JSON] [--scale=N] [--root=DIR]
#
#   export BASE_FRAMES=11-cut/out/base-v01-frames
#   preview.sh 11-cut/motion/out/hud 660 2611 3595-3600 --entry=src/vfx/dev/hud.entry.tsx
#   preview.sh 11-cut/motion/out/film 1459-1470 --entry=src/index.ts --id=FilmVfx --props='{"picture":false}' --scale=0.6666666666666666
#   LIGHT=1 preview.sh 11-cut/motion/out/light 1453 --entry=src/index.ts --id=FilmVfx     two passes: over and light
#
# BASE_FRAMES is a folder holding the base film as fNNNNN.jpg, one per film frame, zero-based, in a git-ignored
# out/ folder of film-project's layout (11-cut/out/base-vNN-frames); OUTDIR goes in 11-cut/motion/out/:
#   ffmpeg -i 11-cut/out/<slug>-base-v01.mp4 -start_number 0 -fps_mode passthrough -q:v 3 DIR/f%05d.jpg
# Make it again whenever the picture changes. The entry must draw on a transparent canvas with film-frame
# numbering (frame N of the composition is film frame N): the film's graphics-only composition, or a dev bench
# built that way. Everything after OUTDIR is passed to stills.mjs (beside this script), which writes
# OUTDIR/overlay/fNNNNN.png; each is then laid over its base frame and written as OUTDIR/fNNNNN.jpg.
# The overlay and the base frames must be the same size: set --scale so they are.
#
# LIGHT=1 renders two passes instead (stills.mjs --passes=over,light: the composition takes a "pass" prop) and
# composites as film 2's export did: the light pass screen-blended onto the picture, the over pass laid on top.
#
# A still of the full composition in Studio shows the plates, not the delivered picture: do not judge from it
# when the base film differs from the plates. Needs node, ffmpeg and ffprobe; run it from the Remotion project
# or pass --root=DIR.
set -euo pipefail
case "${1:-}" in -h|--help|'') sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; [ -n "${1:-}" ] && exit 0 || exit 2 ;; esac
HERE=$(cd "$(dirname "$0")" && pwd)
: "${BASE_FRAMES:?set BASE_FRAMES to the folder of base-film frames (see --help)}"
OUT=$1; shift
[ $# -gt 0 ] || { echo "preview.sh: give at least one frame" >&2; exit 2; }
size() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$1"; }
MARK=$(mktemp); trap 'rm -f "$MARK"' EXIT
if [ -n "${LIGHT:-}" ]; then
  mkdir -p "$OUT"; first_dir="$OUT/over"; extra=(--passes=over,light)
else
  mkdir -p "$OUT/overlay"; first_dir="$OUT/overlay"; extra=()
fi
target=$OUT; [ -z "${LIGHT:-}" ] && target="$OUT/overlay"
set +e
node "$HERE/stills.mjs" "$target" "$@" "${extra[@]}" | grep -v '^wrote '
status=${PIPESTATUS[0]}
set -e
[ "$status" = 0 ] || { echo "preview.sh: stills.mjs failed (exit $status); nothing was composited" >&2; exit "$status"; }
count=0
while IFS= read -r png; do
  name=$(basename "$png"); n=${name%.png}; n=$((10#${n#f}))
  base="$BASE_FRAMES/f$(printf %05d "$n").jpg"
  [ -f "$base" ] || { echo "preview.sh: no base frame $base" >&2; exit 1; }
  if [ "$count" = 0 ] && [ "$(size "$png")" != "$(size "$base")" ]; then
    echo "preview.sh: the overlay is $(size "$png") but the base frames are $(size "$base"): set --scale" >&2; exit 1
  fi
  dest="$OUT/f$(printf %05d "$n").jpg"
  if [ -n "${LIGHT:-}" ]; then
    light="$OUT/light/$name"
    [ -f "$light" ] || { echo "preview.sh: no light pass for frame $n ($light)" >&2; exit 1; }
    ffmpeg -v error -y -i "$base" -i "$light" -i "$png" -filter_complex \
      "[0:v]format=gbrp[b];[1:v]format=gbrp[l];[b][l]blend=all_mode=screen[lit];[2:v]format=gbrap[o];[lit][o]overlay=format=auto" \
      -frames:v 1 -q:v 2 "$dest"
  else
    ffmpeg -v error -y -i "$base" -i "$png" -filter_complex "[0:v][1:v]overlay=format=auto" -frames:v 1 -q:v 2 "$dest"
  fi
  count=$((count + 1))
done < <(find "$first_dir" -name 'f*.png' -newer "$MARK" | sort)
[ "$count" -gt 0 ] || { echo "preview.sh: no stills were rendered" >&2; exit 1; }
echo "$count still(s) over the base picture in $OUT (fNNNNN.jpg)"
