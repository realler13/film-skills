#!/usr/bin/env bash
# build_pdf.sh: print an HTML page to PDF with headless Chromium, then report its size against a limit.
#
#   build_pdf.sh PAGE.html OUT.pdf [--limit-mb 7.5] [--pages DIR]
#
# For the recipe (limit 7.5 MB) and the production journal (limit 7.9 MB) of a finished film. The page's own CSS
# sets the paper (@page size and margins); Chromium's header and footer are switched off. Images and fonts load
# from paths relative to the page, so build from the page's real place in the project: in the project layout
# (film-project's references/layout.md) both pages, their PDFs and img/ are in 13-final/recipe/, for example
#   build_pdf.sh 13-final/recipe/<slug>-recipe.html 13-final/recipe/<slug>-recipe.pdf --pages <scratch>/recipe-pages
# Page images for --pages go to scratch outside the project, never into the stage folder. The PDF is written beside
# its final name and renamed into place; an existing OUT is replaced (it is generated: the HTML is the source).
#
# --limit-mb N   fail (exit 1) when the PDF is over N MB, 1 MB = 1,000,000 bytes. Default: 7.5 when OUT's name
#                ends in -recipe.pdf, 7.9 when it ends in -production-journal.pdf, otherwise no limit.
# --pages DIR    also render every PDF page as a PNG at 60 dpi into DIR (needs pdftoppm from poppler), so the
#                pages can be looked at. Looking at them is part of the job: a PDF that prints is not a PDF that reads.
#
# Chromium is found as $CHROMIUM, or chromium, chromium-browser, google-chrome, google-chrome-stable on PATH. It
# runs with --disable-gpu (software rendering) and a throwaway profile directory, so it never touches a browser
# profile in use. Page count is printed when pdfinfo (poppler) is present. Exit 0 under the limit, 1 over it or
# when printing failed, 2 on a usage error. Tested on Linux with Chromium; macOS paths are not tried.
set -euo pipefail
usage() { sed -n '2,/^set -euo/p' "$0" | sed '$d' | sed 's/^# \{0,1\}//'; }
LIMIT=""; PAGES=""; ARGS=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --limit-mb) LIMIT=${2:?--limit-mb needs a number}; shift 2 ;;
    --pages) PAGES=${2:?--pages needs a folder}; shift 2 ;;
    *) ARGS+=("$1"); shift ;;
  esac
done
[ ${#ARGS[@]} -eq 2 ] || { usage >&2; exit 2; }
IN=${ARGS[0]}; OUT=${ARGS[1]}
[ -f "$IN" ] || { echo "build_pdf.sh: no file $IN" >&2; exit 2; }
case "$OUT" in *.pdf) ;; *) echo "build_pdf.sh: OUT must end in .pdf" >&2; exit 2 ;; esac
if [ -z "$LIMIT" ]; then
  case "$OUT" in *-recipe.pdf) LIMIT=7.5 ;; *-production-journal.pdf) LIMIT=7.9 ;; esac
fi
BROWSER=${CHROMIUM:-}
if [ -z "$BROWSER" ]; then
  for b in chromium chromium-browser google-chrome google-chrome-stable; do
    if command -v "$b" >/dev/null 2>&1; then BROWSER=$(command -v "$b"); break; fi
  done
fi
[ -n "$BROWSER" ] || { echo "build_pdf.sh: no Chromium found; set CHROMIUM" >&2; exit 2; }

ABS_IN=$(cd "$(dirname "$IN")" && pwd)/$(basename "$IN")
OUT_DIR=$(cd "$(dirname "$OUT")" && pwd)
PART="$OUT_DIR/.$(basename "$OUT").part"
PROFILE=$(mktemp -d "${TMPDIR:-/tmp}/build-pdf-profile.XXXXXX")
trap 'rm -rf "$PROFILE" "$PART"' EXIT
"$BROWSER" --headless --disable-gpu --no-first-run --no-default-browser-check --user-data-dir="$PROFILE" \
  --allow-file-access-from-files --run-all-compositor-stages-before-draw --virtual-time-budget=15000 \
  --no-pdf-header-footer --print-to-pdf="$PART" "file://$ABS_IN" >/dev/null 2>&1 || true
[ -s "$PART" ] || { echo "build_pdf.sh: Chromium wrote no PDF for $IN" >&2; exit 1; }
mv "$PART" "$OUT"
BYTES=$(stat -c %s "$OUT")
MB=$(awk -v b="$BYTES" 'BEGIN { printf "%.2f", b / 1000000 }')
NP=""
command -v pdfinfo >/dev/null 2>&1 && NP=", $(pdfinfo "$OUT" 2>/dev/null | awk '/^Pages:/ { print $2 }') pages"
if [ -n "$PAGES" ]; then
  command -v pdftoppm >/dev/null 2>&1 || { echo "build_pdf.sh: --pages needs pdftoppm (poppler)" >&2; exit 2; }
  mkdir -p "$PAGES"
  pdftoppm -r 60 -png "$OUT" "$PAGES/page"
  echo "page images: $PAGES/page-*.png (look at every one)"
fi
if [ -n "$LIMIT" ]; then
  if awk -v b="$BYTES" -v l="$LIMIT" 'BEGIN { exit !(b < l * 1000000) }'; then
    echo "ok   $OUT: $MB MB$NP (limit $LIMIT MB)"
  else
    echo "FAIL $OUT: $MB MB$NP is over the $LIMIT MB limit: shrink the images (JPEG, at most 1200 px wide)" >&2
    exit 1
  fi
else
  echo "ok   $OUT: $MB MB$NP (no limit given)"
fi
