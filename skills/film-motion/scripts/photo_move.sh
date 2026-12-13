#!/usr/bin/env bash
# photo_move.sh: a code-made camera move on a still (push, pull or pan), as a clip of exact length.
# Every output pixel comes from the input picture; nothing is invented. ffmpeg and ffprobe only.
set -euo pipefail

usage() {
cat <<'USAGE'
photo_move.sh: a code-made camera move on a still image, as a silent clip of exact length. Needs ffmpeg and ffprobe.

  photo_move.sh IMAGE OUT.mp4 --move MOVE --frames N [options]

MOVE
  push        start on the whole picture, end AMOUNT closer
  pull        the reverse: start close, end on the whole picture
  pan-right   the window travels left to right at a fixed ZOOM
  pan-left    right to left
  pan-down    top to bottom
  pan-up      bottom to top

Options
  --frames N        length in frames (required); the clip has exactly N frames
  --fps F           frame rate (default 30); may be a fraction such as 30000/1001
  --size WxH        output size (default 1920x1080)
  --amount A        push or pull: how far to zoom, as a fraction (default 0.15 = 15 %)
  --zoom Z          pan: the fixed zoom (default 1.2); must be greater than 1
  --focus X,Y       push or pull: where the close end is centred, as fractions of the
                    picture from its top left (default 0.5,0.5); kept inside the picture
  --ease E          linear or smooth (default smooth: slow start, slow end)
  --fit MODE        what to do when the picture's shape is not the output's:
                    refuse (default), cover (crop to fill, centred), pad (whole picture
                    on a plain background)
  --pad-color C     background for --fit pad (default black)
  --oversize K      work on a picture K times the output size (default 4); zoompan places
                    its window on whole pixels, so a slow move on a small picture stutters
  --crf Q           x264 quality (default 16)
  -h, --help        this text

The output is written beside its final name and renamed into place; an existing OUT is
refused, so a clip someone has watched is never replaced. Keep the picture's source id
in OUT's name so the clip traces back to the sources log.

Examples (from the film's root; clips go in 10-code/out/moves/, the source stays where it is)
  photo_move.sh 08-frames/out/current/S020-start.png 10-code/out/moves/S020-push-v01.mp4 --move push --frames 150
  photo_move.sh 04-archive/A12/media/letter.jpg 10-code/out/moves/S044-A12-pan-down-v01.mp4 --move pan-down --frames 120 --fps 24 --size 1280x720 --fit cover
  photo_move.sh 04-archive/A07/media/group.png 10-code/out/moves/S031-A07-push-v01.mp4 --move push --amount 0.3 --focus 0.62,0.35 --frames 96 --fps 24
USAGE
}

MOVE="" FRAMES="" FPS=30 SIZE=1920x1080 AMOUNT=0.15 ZOOM=1.2 FOCUS=0.5,0.5 EASE=smooth FIT=refuse PADCOLOR=black K=4 CRF=16
POS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --move) MOVE="$2"; shift 2 ;;
    --frames) FRAMES="$2"; shift 2 ;;
    --fps) FPS="$2"; shift 2 ;;
    --size) SIZE="$2"; shift 2 ;;
    --amount) AMOUNT="$2"; shift 2 ;;
    --zoom) ZOOM="$2"; shift 2 ;;
    --focus) FOCUS="$2"; shift 2 ;;
    --ease) EASE="$2"; shift 2 ;;
    --fit) FIT="$2"; shift 2 ;;
    --pad-color) PADCOLOR="$2"; shift 2 ;;
    --oversize) K="$2"; shift 2 ;;
    --crf) CRF="$2"; shift 2 ;;
    --) shift; POS+=("$@"); break ;;
    -*) echo "unknown option: $1 (try --help)" >&2; exit 2 ;;
    *) POS+=("$1"); shift ;;
  esac
done
die() { echo "photo_move.sh: $*" >&2; exit 2; }
[ ${#POS[@]} -eq 2 ] || { usage >&2; exit 2; }
IMG="${POS[0]}" OUT="${POS[1]}"
[ -f "$IMG" ] || die "no such image: $IMG"
[ -e "$OUT" ] && die "$OUT exists: choose a new name (clips are never overwritten)"
[[ "$FRAMES" =~ ^[0-9]+$ ]] && [ "$FRAMES" -ge 2 ] || die "--frames must be a whole number of at least 2"
[[ "$SIZE" =~ ^([0-9]+)x([0-9]+)$ ]] || die "--size must look like 1920x1080"
W="${BASH_REMATCH[1]}" H="${BASH_REMATCH[2]}"
[ $((W % 2)) -eq 0 ] && [ $((H % 2)) -eq 0 ] || die "--size must be even in both directions"
[[ "$K" =~ ^[1-9]$ ]] || die "--oversize must be 1 to 9"
[[ "$FOCUS" =~ ^(0?\.[0-9]+|[01](\.0*)?),(0?\.[0-9]+|[01](\.0*)?)$ ]] || die "--focus must be two fractions, such as 0.6,0.4"
FX="${FOCUS%,*}" FY="${FOCUS#*,}"
BW=$((W * K)) BH=$((H * K))

# The picture's size, to decide about the fit.
IFS=, read -r IW IH < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$IMG") || true
[ -n "${IW:-}" ] && [ -n "${IH:-}" ] || die "cannot read the size of $IMG"
SAME=$(awk -v iw="$IW" -v ih="$IH" -v w="$W" -v h="$H" 'BEGIN{d=iw/ih-w/h; if(d<0)d=-d; print (d<0.005)?1:0}')
case "$FIT" in
  refuse) [ "$SAME" = 1 ] || die "$IMG is ${IW}x${IH}, not the shape of ${W}x${H}: choose --fit cover (crop) or --fit pad (background), per picture"
          PRE="scale=${BW}:${BH}:flags=lanczos" ;;
  cover)  PRE="scale=${BW}:${BH}:force_original_aspect_ratio=increase:flags=lanczos,crop=${BW}:${BH}" ;;
  pad)    PRE="scale=${BW}:${BH}:force_original_aspect_ratio=decrease:flags=lanczos,pad=${BW}:${BH}:(ow-iw)/2:(oh-ih)/2:color=${PADCOLOR}" ;;
  *) die "--fit must be refuse, cover or pad" ;;
esac

# Progress 0..1 over the clip: 'on' is zoompan's output frame number.
LIN="(on/($FRAMES-1))"
case "$EASE" in
  linear) P="$LIN" ;;
  smooth) P="($LIN*$LIN*(3-2*$LIN))" ;;
  *) die "--ease must be linear or smooth" ;;
esac
INV="(1-$P)"
CLAMPX="max(0,min(iw-iw/zoom,%s))" CLAMPY="max(0,min(ih-ih/zoom,%s))"
case "$MOVE" in
  push|pull)
    [ "$MOVE" = push ] && Q="$P" || Q="$INV"
    Z="1+$AMOUNT*$Q"
    # The window's centre travels from the picture's centre to the focus as the zoom grows.
    X=$(printf "$CLAMPX" "(0.5+($FX-0.5)*$Q)*iw-iw/zoom/2")
    Y=$(printf "$CLAMPY" "(0.5+($FY-0.5)*$Q)*ih-ih/zoom/2") ;;
  pan-right) Z="$ZOOM"; X="(iw-iw/zoom)*$P";   Y="(ih-ih/zoom)/2" ;;
  pan-left)  Z="$ZOOM"; X="(iw-iw/zoom)*$INV"; Y="(ih-ih/zoom)/2" ;;
  pan-down)  Z="$ZOOM"; X="(iw-iw/zoom)/2";    Y="(ih-ih/zoom)*$P" ;;
  pan-up)    Z="$ZOOM"; X="(iw-iw/zoom)/2";    Y="(ih-ih/zoom)*$INV" ;;
  "") die "--move is required (try --help)" ;;
  *) die "unknown move: $MOVE" ;;
esac
case "$MOVE" in pan-*) awk -v z="$ZOOM" 'BEGIN{exit !(z>1)}' || die "--zoom must be greater than 1 for a pan (there is nothing to travel over at 1)";; esac

DIR=$(dirname -- "$OUT"); BASE=$(basename -- "$OUT"); mkdir -p -- "$DIR"
PART="$DIR/.${BASE%.*}.part.${BASE##*.}"
trap 'rm -f -- "$PART"' EXIT
ffmpeg -nostdin -v error -y -loop 1 -i "$IMG" \
  -vf "${PRE},zoompan=z='${Z}':x='${X}':y='${Y}':d=${FRAMES}:s=${W}x${H}:fps=${FPS},format=yuv420p" \
  -frames:v "$FRAMES" -an -c:v libx264 -crf "$CRF" -pix_fmt yuv420p -movflags +faststart "$PART"
GOT=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$PART")
[ "$GOT" = "$FRAMES" ] || die "rendered $GOT frames, expected $FRAMES"
mv -n -- "$PART" "$OUT"
trap - EXIT
echo "$OUT: $FRAMES frames at $FPS fps, ${W}x${H}, $MOVE ($EASE) from $(basename -- "$IMG")"
