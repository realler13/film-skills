#!/usr/bin/env bash
# Export a cut: render the graphics as their own transparent track and lay it over a finished base film.
#
#   BASE=film.mp4 ID=FilmVfx export-cut.sh NAME
#
#   BASE=11-cut/out/my-film-base-v01.mp4 ID=FilmVfx PREFIX=my-film PROPS='{"picture":false}' export-cut.sh cut-v01
#   BASE=11-cut/out/my-film-base-v01.mp4 ID=FilmVfx FRAMES=600-760 export-cut.sh test   a preview clip only: $WORK/preview.mp4
#   BASE=<upscaled base> ID=FilmVfx SCALE=1 BASE_FILTER="lutyuv=y='(val+6.608)/1.00333+0.5'" export-cut.sh cut-v03
#                                         over an upscaled base, the graphics drawn at full size, its level shift undone
#   BASE=... ID=FilmVfx PROPS='{"picture":false,"ticker":false}' export-cut.sh cut-v01-lite     a lighter cut: switches
#
# Paths follow film-project's numbered layout (references/layout.md): base films and cuts in 11-cut/out/
# (git-ignored), the tracked record of each cut in 11-cut/, scratch outside the repository.
#
# Run it from the Remotion project root (or set ROOT). It writes, into OUTDIR:
#   [PREFIX-]NAME.mp4            picture + overlay, the base film's own audio packets (copied, never re-encoded),
#                                and, with VTT set, a caption track that is off until the viewer selects it
#   [PREFIX-]NAME-overlay.mov    the overlay alone, ProRes 4444 with alpha: laid over the base at 0,0 in any editor
#                                it gives the same picture
#   [PREFIX-]NAME-captions.en.vtt  a copy of VTT (its own basename, so players do not auto-load it over styled
#                                words; the language code is CAPTION_CODE)
#   [PREFIX-]NAME-cut.json       what the cut was made from: base, base SHA-256, entry, composition, props, scale,
#                                base filter, fps, frames, the check that ran, the time
# and a copy of that record as RECORD_DIR/NAME.json (11-cut/cut-v01.json for NAME cut-v01), tracked in git.
# It refuses to write over any of those names: never export over a name someone has watched. The base is only
# read. Every output is written beside its final name and renamed into place.
#
# Environment:
#   BASE          the finished film to lay the graphics over (required). Its frame N must be composition frame N.
#   ID            the graphics-only composition: transparent canvas, no audio, as long as the base (required)
#   ENTRY         the Remotion entry file (default src/index.ts)
#   PROPS         JSON input props (default {}): the layer switches of this cut
#   SCALE         render scale of the overlay. Default: base width / CANVAS_W, so the overlay matches the base
#                 pixel for pixel. The overlay is drawn at this size, never scaled up afterwards.
#   CANVAS_W      the composition's width (default 1920); only used to work out the default SCALE
#   OUTDIR        where the cut goes (default 11-cut/out; made if its parent exists); PREFIX: a file-name prefix,
#                 the film's slug, so NAME cut-v01 gives <slug>-cut-v01.mp4
#   RECORD_DIR    where the tracked copy of the record goes (default 11-cut; skipped if that folder does not
#                 exist; empty to skip)
#   FRAMES        first-last (both included): render only this range and write $WORK/preview.mp4, nothing in OUTDIR
#   BASE_FILTER   an ffmpeg filter chain applied to the base picture before the overlay goes on, for example the
#                 levels line that undoes an upscaler's shift (film-finish's check prints it). Nothing checks that the
#                 filter belongs to the base: that is yours to check. It is recorded in the cut's json.
#   VTT           a WebVTT file to add as a caption track (language CAPTION_LANG, default eng; CAPTION_CODE, default en,
#                 names the copy -captions.<code>.vtt, as film-project's layout names it). The film-text
#                 skill owns making and validating that file; validate it before exporting.
#   CHECK         a shell command run before a full export; if it fails, nothing is rendered. For example
#                 CHECK='npm run check && node tools/vfx/check_tracks.mjs src/vfx/data/picks.json --tracks=src/vfx/data/tracks'
#   WORK          scratch folder, outside the repository (default ${XDG_CACHE_HOME:-~/.cache}/export-cut/NAME). A full
#                 cut needs gigabytes (film 1: 4 GB at 1920x1080 for 5,847 frames): keep it on a disk, not a
#                 RAM-backed /tmp, and delete it after.
#   REUSE=1       composite the overlay frames already in $WORK/png (same PROPS) instead of rendering them again
#   CONCURRENCY   browser tabs for the render (default 6). For heavy frames (filters, blurs) use 1 and render
#                 halves in separate runs with their own WORK, then join the PNG folders and use REUSE=1.
#   CHROMIUM_FLAGS  JSON passed as --chromium-flags (default {"disable-partial-raster":true}; empty to send none)
#   GL            passed as --gl (default swangle, Chromium's software renderer). Keep it unless a composition
#                 needs the GPU (WebGL, heavy shaders): bursts of GPU renders from several agents timed out a
#                 desktop's GPU driver and ended the whole session (see references/traps.md). Empty to send none.
#
# What is not checked, so you must: that the overlay and the base agree about any canvas offset or reframing
# (the composite is at 0,0), and that BASE_FILTER belongs to this base.
#
# The composite is done in 4:4:4 with the base's own colour matrix, then returned to yuv420p H.264 (CRF 14).
# Only BT.709 bases were exported with it. Needs node with the project's node_modules (Remotion), ffmpeg, ffprobe
# and python3. Adapted from the film-1 tool of the same name (see references/export.md); checked with Remotion
# 4.0.545 and ffmpeg n9.1 (November 2026).
set -euo pipefail
case "${1:-}" in -h|--help|'') sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; [ -n "${1:-}" ] && exit 0 || exit 2 ;; esac
cd "${ROOT:-$PWD}"

NAME=$1
[[ "$NAME" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*$ ]] || { echo "export-cut.sh: a name is letters, digits, . _ and -" >&2; exit 2; }
: "${BASE:?set BASE to the finished film the graphics go over}"
: "${ID:?set ID to the graphics-only composition}"
ENTRY=${ENTRY:-src/index.ts}
PROPS=${PROPS:-'{}'}
FRAMES=${FRAMES:-}
BASE_FILTER=${BASE_FILTER:-}
CONCURRENCY=${CONCURRENCY:-6}
CHROMIUM_FLAGS=${CHROMIUM_FLAGS-'{"disable-partial-raster":true}'}
GL=${GL-swangle}
VTT=${VTT:-}
CAPTION_LANG=${CAPTION_LANG:-eng}
CAPTION_CODE=${CAPTION_CODE:-en}
CHECK=${CHECK:-}
WORK=${WORK:-${XDG_CACHE_HOME:-$HOME/.cache}/export-cut/$NAME}
OUTDIR=${OUTDIR:-11-cut/out}
RECORD_DIR=${RECORD_DIR-11-cut}
[ -z "$RECORD_DIR" ] || [ -d "$RECORD_DIR" ] || RECORD_DIR=""
OUT=$OUTDIR/${PREFIX:+$PREFIX-}$NAME
[ -f "$BASE" ] || { echo "export-cut.sh: no base $BASE" >&2; exit 1; }
[ -z "$VTT" ] || [ -f "$VTT" ] || { echo "export-cut.sh: no caption file $VTT" >&2; exit 1; }
python3 -I -c "import json, sys; json.loads(sys.argv[1])" "$PROPS" 2>/dev/null || { echo "export-cut.sh: PROPS is not JSON: $PROPS" >&2; exit 2; }

probe() { ffprobe -v error -select_streams v:0 -show_entries "stream=$1" -of default=nw=1:nk=1 "$BASE"; }
BASE_W=$(probe width); BASE_H=$(probe height); RATE=$(probe r_frame_rate)
BASE_N=$(probe nb_frames)
[[ "$BASE_N" =~ ^[0-9]+$ ]] || BASE_N=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 "$BASE")
SCALE=${SCALE:-$(python3 -I -c "print(repr($BASE_W / ${CANVAS_W:-1920}))")}
tag() { local v; v=$(probe "$1"); case "$v" in ''|unknown|unspecified) echo "$2" ;; *) echo "$v" ;; esac; }
cs=$(tag color_space bt709); cp=$(tag color_primaries bt709); ct=$(tag color_transfer bt709); cr=$(tag color_range tv)
[ "$cs" = bt709 ] || echo "export-cut.sh: warning: the base is tagged $cs; only BT.709 bases were exported with this script" >&2

if [ -z "$FRAMES" ]; then
  [ -d "$OUTDIR" ] || { [ -d "$(dirname "$OUTDIR")" ] && mkdir "$OUTDIR"; } || { echo "export-cut.sh: no folder $OUTDIR" >&2; exit 1; }
  for f in "$OUT.mp4" "$OUT-overlay.mov" "$OUT-captions.$CAPTION_CODE.vtt" "$OUT-cut.json" ${RECORD_DIR:+"$RECORD_DIR/$NAME.json"}; do
    [ -e "$f" ] && { echo "export-cut.sh: $f exists. Never export over a name someone has watched: choose another NAME." >&2; exit 1; }
  done
fi
CHECKED=none
if [ -z "$FRAMES" ] && [ -n "$CHECK" ]; then
  echo "check before the export: $CHECK"
  bash -c "$CHECK" || { echo "export-cut.sh: the check failed; nothing was rendered" >&2; exit 1; }
  CHECKED=passed
fi

mkdir -p "$WORK"
start=0
if [ -n "$FRAMES" ]; then
  [[ "$FRAMES" =~ ^([0-9]+)-([0-9]+)$ ]] || { echo "export-cut.sh: FRAMES is first-last, for example 600-760" >&2; exit 2; }
  start=${BASH_REMATCH[1]}; last=${BASH_REMATCH[2]}
  [ "$last" -ge "$start" ] && [ "$last" -lt "$BASE_N" ] || { echo "export-cut.sh: FRAMES=$FRAMES is outside the base's 0-$((BASE_N - 1))" >&2; exit 2; }
fi

# 1. The overlay, as a PNG sequence with alpha, named fNNNNN.png by film frame.
if [ -z "${REUSE:-}" ]; then
  rm -rf "$WORK/png"; mkdir -p "$WORK/png"
  range=(); [ -n "$FRAMES" ] && range=(--frames="$FRAMES")
  cflags=(); [ -n "$CHROMIUM_FLAGS" ] && cflags=(--chromium-flags="$CHROMIUM_FLAGS")
  [ -n "$GL" ] && cflags+=(--gl="$GL")
  echo "rendering $ID ($ENTRY) at scale $SCALE${FRAMES:+, frames $FRAMES}"
  npx --no-install remotion render "$ENTRY" "$ID" "$WORK/png" --props="$PROPS" \
    --sequence --image-format=png --scale="$SCALE" --concurrency="$CONCURRENCY" "${range[@]}" "${cflags[@]}"
  # Remotion pads frame numbers to the width of the largest one; give every file five digits.
  for f in "$WORK"/png/element-*.png; do
    n=${f##*element-}; n=${n%.png}
    mv "$f" "$(printf '%s/png/f%05d.png' "$WORK" "$((10#$n))")"
  done
fi
frames=("$WORK"/png/f*.png)   # the shell sorts these; no pipe to break under pipefail
[ -e "${frames[0]}" ] || { echo "export-cut.sh: no overlay frames in $WORK/png" >&2; exit 1; }
first=${frames[0]##*/f}; first=$((10#${first%.png}))
count=${#frames[@]}
[ "$first" = "$start" ] || { echo "export-cut.sh: the overlay starts at frame $first, expected $start (REUSE with other FRAMES?)" >&2; exit 1; }
pattern="$WORK/png/f%05d.png"
size() { ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$1"; }
[ "$(size "${frames[0]}")" = "${BASE_W}x${BASE_H}" ] || {
  echo "export-cut.sh: the overlay is $(size "${frames[0]}") but $BASE is ${BASE_W}x${BASE_H}: set SCALE" >&2; exit 1; }
echo "overlay: $count frames from film frame $first, ${BASE_W}x${BASE_H}, $RATE fps"

# 2. Composite in 4:4:4 with the picture's own matrix so overlay colours and edges stay true, then return
# to the delivery format. -reinit_filter 0 on both inputs: a base can change colour tags mid-stream, and
# Remotion writes fully opaque overlay frames as RGB and the rest as RGBA. A filter graph that
# re-initialises at such a switch drops the overlay for two frames (seen on film 1).
# A preview seeks the base to half a frame before its first frame, so its timestamps are reset.
reset=; [ -n "$FRAMES" ] && reset="setpts=PTS-STARTPTS,"
graph="[1:v]scale=out_color_matrix=$cs:out_range=$cr,format=yuva444p[fx];[0:v]${reset}${BASE_FILTER:+$BASE_FILTER,}format=yuv444p[bg];\
[bg][fx]overlay=format=yuv444:eof_action=pass,format=yuv420p[v]"
x264=(-c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -colorspace "$cs" -color_primaries "$cp" -color_trc "$ct" -color_range "$cr" -r "$RATE")
overlay_in=(-reinit_filter 0 -framerate "$RATE" -start_number "$first" -i "$pattern")

if [ -n "$FRAMES" ]; then
  read -r ss half dur <<<"$(python3 -I -c "
from fractions import Fraction
r = Fraction('$RATE'); print(f'{float(($first - Fraction(1, 2)) / r if $first else 0):.6f} {float(Fraction(1, 2) / r if $first else 0):.6f} {float($count / r):.6f}')")"
  audio=(-an); agraph=
  if ffprobe -v error -select_streams a:0 -show_entries stream=index -of csv=p=0 "$BASE" | grep -q .; then
    audio=(-map '[a]' -c:a aac -b:a 192k); agraph=";[0:a]atrim=start=$half,asetpts=PTS-STARTPTS[a]"
  fi
  ffmpeg -v error -y -reinit_filter 0 -ss "$ss" -i "$BASE" "${overlay_in[@]}" -filter_complex "$graph$agraph" -map '[v]' "${audio[@]}" \
    -frames:v "$count" -t "$dur" "${x264[@]}" -movflags +faststart "$WORK/preview.next.mp4"
  mv "$WORK/preview.next.mp4" "$WORK/preview.mp4"
  echo "preview: $WORK/preview.mp4 ($count frames, film frames $first-$((first + count - 1)))"
  exit 0
fi

[ "$count" = "$BASE_N" ] || { echo "export-cut.sh: the overlay has $count frames, the base $BASE_N" >&2; exit 1; }

subs=(); submap=()
if [ -n "$VTT" ]; then
  subs=(-i "$VTT"); submap=(-map 2:0 -c:s mov_text -metadata:s:s:0 "language=$CAPTION_LANG" -disposition:s:0 0)
fi
ffmpeg -v error -y -reinit_filter 0 -i "$BASE" "${overlay_in[@]}" "${subs[@]}" \
  -filter_complex "$graph" -map '[v]' -map '0:a:0?' -c:a copy "${submap[@]}" "${x264[@]}" \
  -movflags +faststart "$OUT.next.mp4"
got=$(ffprobe -v error -select_streams v:0 -show_entries stream=nb_frames -of csv=p=0 "$OUT.next.mp4")
[ "$got" = "$BASE_N" ] || { echo "export-cut.sh: the cut has $got frames, the base $BASE_N" >&2; rm -f "$OUT.next.mp4"; exit 1; }
ffmpeg -v error -y "${overlay_in[@]}" \
  -vf "scale=out_color_matrix=$cs:out_range=$cr,format=yuva444p10le" -c:v prores_ks -profile:v 4444 \
  -pix_fmt yuva444p10le -vendor apl0 -colorspace "$cs" -color_primaries "$cp" -color_trc "$ct" "$OUT-overlay.next.mov"

# ffmpeg's MP4 muxer marks the first subtitle track as enabled whatever -disposition says, and players read
# that as "show by default". Clear bit 0 of the track header's flags on every subtitle track (one byte each),
# so the captions stay in the menu but are not drawn over the film's own words until selected.
if [ -n "$VTT" ]; then
  python3 -I - "$OUT.next.mp4" <<'PY'
import struct, sys
path = sys.argv[1]
def boxes(buf, start, end):
    at = start
    while at + 8 <= end:
        size, kind = struct.unpack('>I4s', buf[at:at + 8])
        payload = at + 8
        if size == 1:
            size = struct.unpack('>Q', buf[at + 8:at + 16])[0]; payload = at + 16
        elif size == 0:
            size = end - at
        if size < payload - at or at + size > end:
            sys.exit('export-cut.sh: not a well-formed MP4')
        yield kind.decode('latin1'), payload, at + size
        at += size
with open(path, 'r+b') as f:
    f.seek(0, 2); total = f.tell(); at = 0; moov = None
    while at + 8 <= total:
        f.seek(at); head = f.read(16)
        size, kind = struct.unpack('>I4s', head[:8])
        if size == 1: size = struct.unpack('>Q', head[8:16])[0]
        elif size == 0: size = total - at
        if size < 8: sys.exit('export-cut.sh: not a well-formed MP4')
        if kind == b'moov':
            f.seek(at); moov = f.read(size); break
        at += size
    if moov is None: sys.exit('export-cut.sh: no moov box in ' + path)
    _, top, end = next(boxes(moov, 0, len(moov)))
    cleared = 0
    for kind, p, e in boxes(moov, top, end):
        if kind != 'trak': continue
        inside = {k: (pp, ee) for k, pp, ee in boxes(moov, p, e)}
        if 'tkhd' not in inside or 'mdia' not in inside: continue
        hdlr = {k: (pp, ee) for k, pp, ee in boxes(moov, *inside['mdia'])}.get('hdlr')
        handler = moov[hdlr[0] + 8:hdlr[0] + 12].decode('latin1') if hdlr else ''
        if handler in ('sbtl', 'text', 'subt', 'clcp'):
            flag = inside['tkhd'][0] + 3
            if moov[flag] & 1:
                f.seek(at + flag); f.write(bytes([moov[flag] & ~1])); cleared += 1
    print(f'caption track: off by default ({cleared} track flag(s) cleared)')
PY
  cp "$VTT" "$OUT-captions.$CAPTION_CODE.next.vtt"
fi
python3 -I - "$OUT" "$BASE" "$ENTRY" "$ID" "$PROPS" "$SCALE" "$BASE_FILTER" "$count" "$RATE" "${CHECK:+$CHECK: }$CHECKED" "$VTT" "$CAPTION_CODE" <<'PY'
import hashlib, json, sys, time
out, base, entry, comp, props, scale, base_filter, count, rate, checked, vtt, code = sys.argv[1:13]
digest = hashlib.sha256()
with open(base, 'rb') as f:
    for chunk in iter(lambda: f.read(1 << 20), b''): digest.update(chunk)
record = {'cut': out + '.mp4', 'overlay': out + '-overlay.mov', 'captions': out + '-captions.' + code + '.vtt' if vtt else None,
          'base': base, 'baseSha256': digest.hexdigest(), 'entry': entry, 'composition': comp, 'props': json.loads(props),
          'scale': float(scale), 'baseFilter': base_filter, 'fps': rate, 'frames': int(count), 'check': checked,
          'made': time.strftime('%Y-%m-%d %H:%M')}
with open(out + '-cut.next.json', 'w') as f:
    json.dump(record, f, indent=1); f.write('\n')
PY
mv "$OUT.next.mp4" "$OUT.mp4"
mv "$OUT-overlay.next.mov" "$OUT-overlay.mov"
[ -n "$VTT" ] && mv "$OUT-captions.$CAPTION_CODE.next.vtt" "$OUT-captions.$CAPTION_CODE.vtt"
mv "$OUT-cut.next.json" "$OUT-cut.json"
if [ -n "$RECORD_DIR" ]; then
  cp "$OUT-cut.json" "$RECORD_DIR/$NAME.next.json" && mv "$RECORD_DIR/$NAME.next.json" "$RECORD_DIR/$NAME.json"
fi
ffprobe -v error -show_entries stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames -of compact=p=0 "$OUT.mp4"
echo "wrote $OUT.mp4, $OUT-overlay.mov${VTT:+, $OUT-captions.$CAPTION_CODE.vtt} and $OUT-cut.json${RECORD_DIR:+ (record: $RECORD_DIR/$NAME.json)} (scratch in $WORK: delete it when done)"
