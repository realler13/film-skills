#!/usr/bin/env bash
# Upscale a clean generated plate through the Topaz Labs video API (their cloud), frame for frame, with a spend guard.
#
#   upscale.sh dry IN.mp4 --size 4k                      free and offline: probe IN, print the request, no key needed
#   upscale.sh status | balance | estimate IN.mp4 --size 4k     online checks before approval
#   MAX_CREDITS=N upscale.sh run IN.mp4 OUT.mov --size 4k       accepts a billable job or resumes it
#
# Run it from the film's root. In the project layout (film-project's references/layout.md) IN is a silent copy
# of the generated plate or mapped reel, and OUT goes in 13-final/master/out/ (git-ignored), for example
# 13-final/master/out/<slug>-base-vNN-4k.mov; the job record then goes in 13-final/master/ (see the spend guard).
#
# --size (or SIZE in the environment) is required for dry, estimate and run: 4k or uhd = 3840x2160, 1080p =
# 1920x1080, or any WxH. There is no default, so a job is never priced or paid at a size nobody chose. The size must
# keep the source's aspect ratio (within 0.5%) and must not be smaller than the source.
#
# See references/upscale.md sections 2 to 4 for current settings, upload limits and past bills.
# Upload a clean, silent plate. The script requests no audio transfer or interpolation.
# Use the environment or supply ENV_FILE outside the project. Keep credentials out of checkpoints.
# Before accepting a job, get C10 approval and check the current spending rules in film-director section 4.
# Set MAX_CREDITS to the unused portion of the approved cap across all jobs, including tests and patches.
# The entire estimate must fit. Never discard a job record to restart after an interruption.
# STATE defaults to OUT.topaz.json, moved one level up for out/ unless the old record exists beside OUT.
#
# The output is written beside its final name and renamed into place, then checked: same frame count as the
# input, the size that was asked for (exit 3 if not). Check the deletion response. The default
# remote retention is seven days (checked 12 Dec 2026).
#
# What the API does not promise, and so must be checked on every result (upscale_check.py, beside this script):
# that the frame count is unchanged, that the picture has not moved by a fraction of a pixel, that repeated
# frames still repeat, and that levels are unchanged.
#
# Needs GNU stat, ffprobe, jq, awk, curl and md5sum. Confirm the status and estimate before approval.
# Exit 0 on success, 1 on failure, 2 on usage errors and 3 on a mismatched result.
set -euo pipefail
usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; }
API=https://api.topazlabs.com
UA='User-Agent: video-finisher/1.0'

# Pull --size out of the arguments wherever it is; keep the rest in order.
ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --size) SIZE=${2:?--size needs a value}; shift 2 ;;
    --size=*) SIZE=${1#--size=}; shift ;;
    *) ARGS+=("$1"); shift ;;
  esac
done
set -- "${ARGS[@]+"${ARGS[@]}"}"
[ $# -ge 1 ] || { usage; exit 2; }
cmd=$1
case "$cmd" in dry|status|balance|estimate|run) ;; *) echo "upscale.sh: unknown command $cmd (dry | status | balance | estimate IN | run IN OUT; --help)" >&2; exit 2 ;; esac
if [ "$cmd" = status ]; then
  curl -sS --fail-with-body "$API/video/status" -H "$UA" | jq '{isAvailable, availabilityMessage, supportedModels}'
  exit 0
fi

need_key() {
  if [ -z "${TOPAZ_API_KEY:-}" ] && [ -n "${ENV_FILE:-}" ] && [ -f "$ENV_FILE" ]; then
    # Read the one assignment as data. A credentials file is not a shell script.
    TOPAZ_API_KEY=$(sed -n -E 's/^(export +)?TOPAZ_API_KEY=(.*)$/\2/p' "$ENV_FILE" | head -n 1)
    TOPAZ_API_KEY=${TOPAZ_API_KEY%\"}; TOPAZ_API_KEY=${TOPAZ_API_KEY#\"}
    TOPAZ_API_KEY=${TOPAZ_API_KEY%\'}; TOPAZ_API_KEY=${TOPAZ_API_KEY#\'}
  fi
  [ -n "${TOPAZ_API_KEY:-}" ] || { echo "upscale.sh: set TOPAZ_API_KEY or specify ENV_FILE" >&2; exit 2; }
  H=(-H "X-API-Key: $TOPAZ_API_KEY" -H "$UA")
}
if [ "$cmd" = balance ]; then
  need_key
  curl -sS --fail-with-body "$API/account/v1/credits/balance" "${H[@]}" | jq .
  exit 0
fi

IN=${2:-}
[ -n "$IN" ] || { echo "upscale.sh: $cmd needs an input film" >&2; exit 2; }
[ -f "$IN" ] || { echo "upscale.sh: no file $IN" >&2; exit 1; }
case "${SIZE:-}" in
  4k|4K|uhd|UHD|2160p) SIZE=3840x2160 ;;
  1080p|fhd|FHD) SIZE=1920x1080 ;;
  '') echo "upscale.sh: give the output size: --size 4k (3840x2160), --size 1080p (1920x1080) or --size WxH" >&2; exit 2 ;;
esac
[[ "$SIZE" =~ ^[0-9]+x[0-9]+$ ]] || { echo "upscale.sh: size '$SIZE' is not WxH" >&2; exit 2; }
OW=${SIZE%x*}; OH=${SIZE#*x}
FILTERS=${FILTERS:-'[{"model":"prob-4","auto":"Auto"}]'}
ENCODER=${ENCODER:-ProRes}; PROFILE=${PROFILE:-422 HQ}; CONTAINER=${CONTAINER:-mov}

probe() {
  BYTES=$(stat -c %s "$IN")
  IFS=, read -r W HT FC <<<"$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=width,height,nb_read_packets -of csv=p=0 "$IN")"
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
  RATE=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate -of csv=p=0 "$IN")
  FPS=$(awk -v r="$RATE" 'BEGIN { split(r, p, "/"); v = p[1] / (p[2] ? p[2] : 1); printf (v == int(v) ? "%d" : "%.3f"), v }')
  case "${IN##*.}" in mov|MOV) SRC_CONTAINER=mov ;; *) SRC_CONTAINER=mp4 ;; esac
  [ -n "$W" ] && [ -n "$FC" ] || { echo "upscale.sh: ffprobe could not read $IN" >&2; exit 1; }
  [[ "$FC" =~ ^[1-9][0-9]*$ ]] || { echo "upscale.sh: cannot count frames" >&2; exit 1; }
  # Above both limits Topaz issues multiple URLs only after reserving credits (checked 12 Dec 2026).
  if [ "$cmd" != estimate ] && (( BYTES > 500000000 && FC > 1000 )); then
    echo "upscale.sh: multipart upload required. Split the reel, update the map and get new estimates" >&2
    exit 2
  fi
  # Aspect within 0.5%, and never smaller than the source.
  awk -v w="$W" -v h="$HT" -v ow="$OW" -v oh="$OH" 'BEGIN { a = (ow / oh) / (w / h); exit !(a > 0.995 && a < 1.005) }' \
    || { echo "upscale.sh: ${OW}x${OH} does not keep the source's aspect (${W}x${HT}); reframe first" >&2; exit 2; }
  [ "$OW" -ge "$W" ] || { echo "upscale.sh: ${OW}x${OH} is smaller than the source (${W}x${HT})" >&2; exit 2; }
  echo "source: $BYTES bytes, ${W}x${HT}, $FC frames, $DUR s, $FPS fps, $SRC_CONTAINER -> ${OW}x${OH}, filters $FILTERS" >&2
}
body() {
  jq -n --argjson size "$BYTES" --argjson dur "$DUR" --argjson fc "$FC" --argjson w "$W" --argjson h "$HT" \
    --argjson ow "$OW" --argjson oh "$OH" --argjson filters "$FILTERS" --arg enc "$ENCODER" --arg prof "$PROFILE" --arg cont "$CONTAINER" --argjson fps "$FPS" --arg src "$SRC_CONTAINER" '{
      source: {container: $src, size: $size, duration: $dur, frameCount: $fc, frameRate: $fps, resolution: {width: $w, height: $h}},
      filters: $filters,
      output: {resolution: {width: $ow, height: $oh}, frameRate: $fps, audioTransfer: "None",
               videoEncoder: $enc, videoProfile: $prof, container: $cont}}'
}
create() { curl -sS --fail-with-body -X POST "$API/video/" "${H[@]}" -H 'Content-Type: application/json' --data "$(body)"; }

if [ "$cmd" = dry ]; then
  probe
  body
  echo "offline: nothing was sent" >&2
  exit 0
fi
if [ "$cmd" = estimate ]; then
  probe
  need_key
  create | jq '{requestId, estimates}'
  echo "nothing was reserved: the request was not accepted" >&2
  exit 0
fi
OUT=${3:-}
[ -n "$OUT" ] || { echo "upscale.sh: run needs IN and OUT" >&2; exit 2; }
if [ -z "${STATE:-}" ]; then
  OUT_DIR=$(dirname -- "$OUT")
  if [ -f "$OUT.topaz.json" ] || [ "$(basename -- "$OUT_DIR")" != out ]; then
    STATE=$OUT.topaz.json
  else
    STATE=$(dirname -- "$OUT_DIR")/$(basename -- "$OUT").topaz.json
  fi
fi
[[ "${MAX_CREDITS:-}" =~ ^[0-9]+([.][0-9]+)?$ ]] && awk -v n="$MAX_CREDITS" 'BEGIN {exit !(n>0)}' ||
  { echo "upscale.sh: set MAX_CREDITS to the remaining approved amount" >&2; exit 2; }

check_budget() {
  # Fail closed on an unknown estimate, including when resuming before acceptance.
  jq -e --argjson cap "$MAX_CREDITS" '
    .estimates.cost | type == "array" and length >= 2 and
    all(.[]; type == "number" and . >= 0 and . <= $cap)
  ' >/dev/null || { echo "upscale.sh: missing or invalid estimate, or above MAX_CREDITS=$MAX_CREDITS" >&2; exit 1; }
}
[ -e "$OUT" ] && { echo "$OUT exists; choose a new name" >&2; exit 1; }
probe
if [ -n "$(ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "$IN")" ]; then
  echo "upscale.sh: remove audio from the upload by stream copy first" >&2; exit 1
fi
need_key

if [ -f "$STATE" ]; then
  ID=$(jq -er '.requestId // empty' "$STATE")
  jq -e --arg in "$IN" '.input == $in and (.step == "created" or .step == "processing")' "$STATE" >/dev/null ||
    { echo "upscale.sh: check the recorded input and job state before resuming" >&2; exit 1; }
  [ "$(jq -r .size "$STATE")" = "$SIZE" ] || { echo "upscale.sh: $STATE is a job at $(jq -r .size "$STATE"), not $SIZE; refusing" >&2; exit 1; }
  echo "carrying on with request $ID (from $STATE)" >&2
else
  REQ=$(create)
  ID=$(jq -er '.requestId // empty' <<<"$REQ")
  echo "estimate: $(jq -c .estimates <<<"$REQ")" >&2
  check_budget <<<"$REQ"
  jq -n --arg id "$ID" --arg in "$IN" --argjson est "$(jq .estimates <<<"$REQ")" --argjson filters "$FILTERS" --arg size "$SIZE" \
    '{requestId: $id, input: $in, estimates: $est, filters: $filters, size: $size, step: "created"}' > "$STATE.part" && mv "$STATE.part" "$STATE"
fi

step=$(jq -r .step "$STATE")
if [ "$step" = created ]; then
  check_budget < "$STATE"
  ACC=$(curl -sS --fail-with-body -X PATCH "$API/video/$ID/accept" "${H[@]}")
  [ "$(jq '.urls | length' <<<"$ACC")" = 1 ] || { echo "the API asked for a multi-part upload, which this script does not do" >&2; exit 1; }
  ETAG=$(curl -sS --fail-with-body -X PUT --upload-file "$IN" -H "Content-Type: video/$([ "$SRC_CONTAINER" = mov ] && echo quicktime || echo mp4)" --dump-header - --output /dev/null \
    "$(jq -r '.urls[0]' <<<"$ACC")" | awk 'tolower($1) == "etag:" { gsub("\r", "", $2); print $2 }')
  echo "uploaded" >&2
  curl -sS --fail-with-body -X PATCH "$API/video/$ID/complete-upload/" "${H[@]}" -H 'Content-Type: application/json' \
    --data "$(jq -n --arg e "${ETAG:-unused}" --arg m "$(md5sum "$IN" | cut -d' ' -f1)" '{md5Hash: $m, uploadResults: [{partNum: 1, eTag: $e}]}')" >/dev/null
  jq '.step = "processing"' "$STATE" > "$STATE.part" && mv "$STATE.part" "$STATE"
fi

while :; do
  ST=$(curl -sS --fail-with-body "$API/video/$ID/status" "${H[@]}")
  st=$(jq -r '.status | ascii_downcase' <<<"$ST")
  echo "$(date +%T) $st $(jq -r '.progress // ""' <<<"$ST")" >&2
  case $st in
    complete) break ;;
    failed | canceled | cancelled) jq 'del(.urls)' <<<"$ST" >&2; exit 1 ;;
  esac
  sleep "${POLL:-20}"
done

curl -sS --fail-with-body -L -o "$OUT.part" "$(jq -r .download.url <<<"$ST")"
IFS=, read -r GW GH GF <<<"$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=width,height,nb_read_packets -of csv=p=0 "$OUT.part")"
echo "result: ${GW}x${GH}, $GF frames" >&2
mv "$OUT.part" "$OUT"
REC=$(curl -sS "$API/video/$ID" "${H[@]}" | jq '{status, destination: (.destination | del(.download)), transactions}')
jq --argjson rec "$REC" --arg out "$OUT" --argjson frames "$GF" '.step = "done" | .output = $out | .outputFrames = $frames | .record = $rec' "$STATE" > "$STATE.part" && mv "$STATE.part" "$STATE"
curl -sS -X DELETE "$API/video/$ID/media" "${H[@]}" -o /dev/null -w 'Topaz deletion request: HTTP %{http_code}\n' >&2 || true
[ "$GF" = "$FC" ] || { echo "FRAME COUNT CHANGED: $FC in, $GF out" >&2; exit 3; }
[ "${GW}x${GH}" = "$SIZE" ] || { echo "SIZE IS ${GW}x${GH}, asked for $SIZE" >&2; exit 3; }
echo "wrote $OUT ($GF frames, ${GW}x${GH}); credits and record in $STATE" >&2
