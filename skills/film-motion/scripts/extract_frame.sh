#!/usr/bin/env bash
# extract_frame.sh: one exact frame of a take as a PNG, unchanged, for a continuation.
set -euo pipefail
usage() {
cat <<'USAGE'
extract_frame.sh: one exact frame of a take as a PNG, to use as the first frame of a
take that continues it. The frame is extracted as it is, not edited or resized, so the
new take starts on the same picture and the join does not jump.

  extract_frame.sh TAKE N OUT.png      frame N (zero-based, counted by decoding)
  extract_frame.sh TAKE last OUT.png   the take's last frame

An existing OUT is refused. Prints the take's frame count, size and rate so the frame
number can be written into the edit note. Uses ffmpeg and ffprobe.

Example (from the film's root; extracted frames go in 08-frames/out/joins/)
  extract_frame.sh 09-takes/flow/out/S029-t02.mp4 108 08-frames/out/joins/S029-hold-f108.png
USAGE
}
case "${1:-}" in -h|--help) usage; exit 0 ;; esac
[ $# -eq 3 ] || { usage >&2; exit 2; }
TAKE="$1" N="$2" OUT="$3"
die() { echo "extract_frame.sh: $*" >&2; exit 2; }
[ -f "$TAKE" ] || die "no such take: $TAKE"
[ -e "$OUT" ] && die "$OUT exists: choose a new name"
IFS=, read -r W H RATE COUNT < <(ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=width,height,r_frame_rate,nb_read_frames -of csv=p=0 "$TAKE")
[ -n "${COUNT:-}" ] || die "cannot read $TAKE"
[ "$N" = last ] && N=$((COUNT - 1))
[[ "$N" =~ ^[0-9]+$ ]] || die "N must be a frame number or 'last'"
[ "$N" -lt "$COUNT" ] || die "frame $N is outside the take's $COUNT frames (0 to $((COUNT - 1)))"
DIR=$(dirname -- "$OUT"); BASE=$(basename -- "$OUT"); mkdir -p -- "$DIR"
PART="$DIR/.${BASE%.*}.part.png"
trap 'rm -f -- "$PART"' EXIT
ffmpeg -nostdin -v error -y -i "$TAKE" -vf "select=eq(n\,$N)" -fps_mode passthrough -frames:v 1 "$PART"
[ -s "$PART" ] || die "no frame was written"
mv -n -- "$PART" "$OUT"
trap - EXIT
echo "$OUT: frame $N of $(basename -- "$TAKE") ($COUNT frames, ${W}x${H}, $RATE fps)"
