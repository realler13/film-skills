#!/usr/bin/env bash
# base_frames.sh: write a film as one JPEG per film frame, fNNNNN.jpg, numbered from 0.
#
# Sheets, trackers, previews and motion scans read these instead of decoding the film again,
# and the file name is the film frame, so a tool and a person mean the same frame.
# Standard tools: bash, ffmpeg, ffprobe, sha256sum.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: base_frames.sh [options] FILM DIR

Write every frame of FILM into DIR as f00000.jpg, f00001.jpg, ... (film frame = file number).

  FILM            the delivered cut (the exact file later work is laid over)
  DIR             a new or empty folder, on disk (not a RAM-backed temp folder), outside
                  the project (scratch, e.g. ~/.cache/<slug>-scratch/base-frames-v05)

Options:
  -q N            JPEG quality for ffmpeg -q:v, 2 (best) to 31 (default 3)
  --digits N      digits in the file name (default 5)
  --filter CHAIN  an ffmpeg filter chain applied first, e.g. the level correction a later
                  export applies to this base, so previews match the delivered picture
  -h, --help      this text

Frames are written with -fps_mode passthrough: one file per decoded frame, none dropped or
repeated to fit a frame rate. Afterwards the files are counted against the film's decoded
frame count; a mismatch is an error. DIR/base-frames.json records the film's name, size,
SHA-256 and frame count, so a later tool or person can tell a stale folder from a current one.
Make the folder again whenever the cut changes. About 85 kB a frame at 1280x720 and -q 3
(roughly 500 MB for a three-minute film at 30 fps).
USAGE
}

quality=3
digits=5
filter=""
args=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    -q) quality="$2"; shift 2 ;;
    --digits) digits="$2"; shift 2 ;;
    --filter) filter="$2"; shift 2 ;;
    --) shift; args+=("$@"); break ;;
    -*) echo "base_frames.sh: unknown option $1" >&2; exit 2 ;;
    *) args+=("$1"); shift ;;
  esac
done
if [ "${#args[@]}" -ne 2 ]; then usage >&2; exit 2; fi
film="${args[0]}"
dir="${args[1]}"

[ -f "$film" ] || { echo "base_frames.sh: no such film: $film" >&2; exit 1; }
if [ -d "$dir" ] && [ -n "$(ls -A "$dir")" ]; then
  echo "base_frames.sh: $dir is not empty; use a new folder (a half-old folder is a stale folder)" >&2
  exit 1
fi
mkdir -p "$dir"

vf=()
[ -n "$filter" ] && vf=(-vf "$filter")
ffmpeg -nostdin -loglevel error -i "$film" -map 0:v:0 "${vf[@]}" \
  -start_number 0 -fps_mode passthrough -q:v "$quality" "$dir/f%0${digits}d.jpg"

want=$(ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=nb_read_frames -of csv=p=0 "$film" | tr -d ', \n')
got=$(find "$dir" -maxdepth 1 -name 'f*.jpg' | wc -l)
if [ "$want" != "$got" ]; then
  echo "base_frames.sh: the film decodes to $want frames but $got files were written" >&2
  exit 1
fi
size=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0:s=x "$film" | tr -d ' \n')
rate=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$film" | tr -d ', \n')
hash=$(sha256sum "$film" | cut -d' ' -f1)
cat > "$dir/base-frames.json.part" <<JSON
{
  "film": "$(basename "$film")",
  "sha256": "$hash",
  "frames": $got,
  "size": "$size",
  "fps": "$rate",
  "filter": "$(printf '%s' "$filter" | sed 's/\\/\\\\/g; s/"/\\"/g')",
  "pattern": "f%0${digits}d.jpg",
  "clock": "file number = zero-based film frame"
}
JSON
mv "$dir/base-frames.json.part" "$dir/base-frames.json"
echo "wrote $got frames ($size, $rate fps) to $dir"
