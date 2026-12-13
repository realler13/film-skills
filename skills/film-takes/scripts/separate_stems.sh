#!/usr/bin/env bash
# Separate a song or a recording into vocals and the rest with Demucs, then measure the
# stems, because a separation can write silent files and still exit 0.
set -euo pipefail

usage() {
  cat <<'H'
separate_stems.sh IN.wav OUTDIR

Runs Demucs (htdemucs, two stems: vocals / no_vocals) with python3, then checks each stem's
level with stem_level.py. Writes OUTDIR/htdemucs/<name>/vocals.wav and no_vocals.wav.
Exits 1 if a stem is silent. In the project layout of film-project: IN is the master in
01-song/media/, OUTDIR a new folder 01-song/out/stems/demucs-YYYYMMDD (per-shot vocal
windows go to 09-takes/<supplier>/media/ instead).

Environment:
  TORCH_PIN   torch and torchaudio version to pin (default 2.5.1). On an ARM (aarch64)
              Linux machine, torch 2.8 gave all-zero stems with exit code 0 and one
              warning ("invalid value encountered in cast"); 2.5.1 worked (November
              2026). Set TORCH_PIN= (empty) to use the installed pair without a version check.
  USE_UV      set to 1 for the original isolated environment with uv
  DEMUCS_MODEL  model name (default htdemucs)
  MEM_MAX     if set (for example 12G) and systemd-run exists, the job runs under that
              memory cap, so a heavy job cannot take the session down with it.

Use a source stem when it matches the approved master. Check alignment first.
Needs ffmpeg, Demucs, soundfile, torch and torchaudio in the python3 environment.
The first run may download the model. Recorded on one machine: about 64 s on 8 CPU threads for a
5-minute song, 2.7 GB peak (four stems).
H
}
case "${1:-}" in -h|--help|"") usage; exit 0;; esac
[ $# -eq 2 ] || { usage; exit 2; }
IN=$1; OUT=$2
[ -f "$IN" ] || { echo "not found: $IN" >&2; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd)
PIN=${TORCH_PIN-2.5.1}; MODEL=${DEMUCS_MODEL:-htdemucs}
CMD=(python3)
if [ "${USE_UV:-0}" = 1 ]; then
  CMD=(uv run --no-project --python 3.12 --with demucs --with soundfile)
  [ -z "$PIN" ] || CMD+=(--with "torch==$PIN" --with "torchaudio==$PIN")
  CMD+=(python3)
else
  python3 - "$PIN" <<'CHECK_PIN'
from importlib.metadata import PackageNotFoundError, version
import sys
for package in ("demucs", "soundfile", "torch", "torchaudio"):
    try:
        installed = version(package).split("+")[0]
    except PackageNotFoundError:
        sys.exit(f"Install {package} in the python3 environment. See separate_stems.sh --help.")
    if package in ("torch", "torchaudio") and sys.argv[1] and installed != sys.argv[1]:
        sys.exit(f"Expected {package} {sys.argv[1]}, found {installed}. See TORCH_PIN in --help.")
CHECK_PIN
fi
CMD+=(-m demucs -n "$MODEL" --two-stems=vocals -o "$OUT" "$IN")
if [ -n "${MEM_MAX:-}" ] && command -v systemd-run >/dev/null; then
  CMD=(systemd-run --user --scope -q -p "MemoryMax=$MEM_MAX" "${CMD[@]}")
fi
mkdir -p "$OUT"
echo "+ ${CMD[*]}"
"${CMD[@]}"
NAME=$(basename "${IN%.*}"); D="$OUT/$MODEL/$NAME"; bad=0
for s in vocals no_vocals; do
  python3 "$HERE/stem_level.py" "$D/$s.wav" || bad=1
done
if [ $bad -ne 0 ]; then
  echo "A stem is silent. Do not use these files. Try another TORCH_PIN (2.5.1 worked on ARM Linux)." >&2; exit 1
fi
echo "stems: $D/vocals.wav  $D/no_vocals.wav"
