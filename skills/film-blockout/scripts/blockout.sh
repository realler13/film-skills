#!/usr/bin/env bash
# The render and review backends need Node. Only --help and render --check are offline checks.
set -euo pipefail
directory=$(cd -- "$(dirname -- "$0")" && pwd)
case ${1:-} in
  render) backend=render.mjs ;;
  review-check) backend=review_check.mjs ;;
  -h|--help)
    echo "bash scripts/blockout.sh render [--check | LOCATION --shot ID | --serve]"
    echo "bash scripts/blockout.sh review-check [PAGE] [--project DIR] [--out DIR]"
    echo "Run browser jobs as lead outside the sandbox. See each command's --help."
    exit 0 ;;
  *) echo "Expected render or review-check. See --help." >&2; exit 2 ;;
esac
shift
exec node "$directory/$backend" "$@"
