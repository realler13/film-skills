#!/usr/bin/env bash
# loop_clip.sh: make a clip loop without a visible seam, by dissolving its end into its start.
set -euo pipefail
usage() {
cat <<'USAGE'
loop_clip.sh: make a clip that loops without a visible seam.

  loop_clip.sh CLIP OUT.mp4 [--dissolve SECONDS] [--crf Q]

The last SECONDS of the clip (default 0.5) dissolve into its first SECONDS, and the
result starts just after those first SECONDS. Its last frame is therefore almost the
frame before its first, so playing it on repeat shows no cut. The result is shorter
than the clip by the dissolve: frames out = frames in - dissolve frames.

Use it for a locked-off ambient take (water, clouds, lights, a screen saver): the camera
must not move, and nothing should cross the frame during the dissolve, or it shows as a
ghost. Silent output, x264 (default CRF 14). An existing OUT is refused. ffmpeg and ffprobe only.

Example (from the film's root; the loop goes beside the take under a new name)
  loop_clip.sh 09-takes/flow/out/S012-t01.mp4 09-takes/flow/out/S012-loop-r01.mp4 --dissolve 0.5
USAGE
}
D=0.5 CRF=14 POS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --dissolve) D="$2"; shift 2 ;;
    --crf) CRF="$2"; shift 2 ;;
    -*) echo "unknown option: $1 (try --help)" >&2; exit 2 ;;
    *) POS+=("$1"); shift ;;
  esac
done
die() { echo "loop_clip.sh: $*" >&2; exit 2; }
[ ${#POS[@]} -eq 2 ] || { usage >&2; exit 2; }
IN="${POS[0]}" OUT="${POS[1]}"
[ -f "$IN" ] || die "no such clip: $IN"
[ -e "$OUT" ] && die "$OUT exists: choose a new name"
IFS=, read -r RATE COUNT < <(ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=r_frame_rate,nb_read_frames -of csv=p=0 "$IN")
[ -n "${COUNT:-}" ] || die "cannot read $IN"
NUM="${RATE%/*}" DEN="${RATE#*/}"; [ "$DEN" = "$RATE" ] && DEN=1
# Dissolve length in whole frames.
N=$(awk -v d="$D" -v n="$NUM" -v m="$DEN" 'BEGIN{printf "%d", d*n/m+0.5}')
[ "$N" -ge 1 ] || die "the dissolve is shorter than one frame"
[ $((2 * N)) -lt "$COUNT" ] || die "the clip ($COUNT frames) is too short for a $N-frame dissolve"
LEN=$((COUNT - N))
DUR=$(awk -v n="$N" -v a="$NUM" -v b="$DEN" 'BEGIN{printf "%.6f", n*b/a}')
OFF=$(awk -v n="$((LEN - N))" -v a="$NUM" -v b="$DEN" 'BEGIN{printf "%.6f", n*b/a}')
DIR=$(dirname -- "$OUT"); BASE=$(basename -- "$OUT"); mkdir -p -- "$DIR"
PART="$DIR/.${BASE%.*}.part.${BASE##*.}"
trap 'rm -f -- "$PART"' EXIT
ffmpeg -nostdin -v error -y -i "$IN" -filter_complex \
  "[0:v]split[x][y];[x]trim=start_frame=${N},setpts=PTS-STARTPTS,format=yuv420p,settb=${DEN}/${NUM}[body];[y]trim=end_frame=${N},setpts=PTS-STARTPTS,format=yuv420p,settb=${DEN}/${NUM}[head];[body][head]xfade=transition=fade:duration=${DUR}:offset=${OFF},format=yuv420p[v]" \
  -map "[v]" -an -c:v libx264 -crf "$CRF" -pix_fmt yuv420p -r "$RATE" -movflags +faststart "$PART"
GOT=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$PART")
[ "$GOT" = "$LEN" ] || die "rendered $GOT frames, expected $LEN"
mv -n -- "$PART" "$OUT"
trap - EXIT
echo "$OUT: $LEN frames ($COUNT in, $N-frame dissolve at the seam), $RATE fps"
