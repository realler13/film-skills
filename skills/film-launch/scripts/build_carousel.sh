#!/usr/bin/env bash
# build_carousel.sh: print a carousel HTML file to a PDF of cards, with the network blocked, and split it to PNGs.
#
#   build_carousel.sh CAROUSEL.html OUTDIR [--pages N] [--name carousel] [--size 1080x1350]
#
# CAROUSEL.html is one file with an @page rule of the card size and one section per card (see
# ../templates/carousel.html). Its pictures and font are local files, referenced relative to the HTML file.
# Layout: CAROUSEL.html is 13-final/pages/carousel.html, OUTDIR 13-final/launch/out/carousel (pictures in its img/).
#
# What it does:
#   1. prints the HTML to OUTDIR/NAME.pdf with a headless Chromium, every host name mapped to nowhere, so a card
#      that depends on a web font or a remote picture fails here and not in front of readers;
#   2. checks the page count (--pages, when given) and that every page is the card size (default 1080x1350 px,
#      which is 810 x 1012.5 pt at 96 px to the inch);
#   3. writes OUTDIR/card-1.png ... card-N.png at 96 dpi for review.
#
# It refuses to replace an existing OUTDIR/NAME.pdf: keep each version (--name carousel-v2). Work files go to
# OUTDIR/.build and are removed. Needs a Chromium browser (chromium, chromium-browser or google-chrome; or set
# CHROMIUM=/path), pdfinfo and pdftoppm (poppler). Exit 0 on success, 1 on a failed check, 2 on a usage error.
set -euo pipefail

usage() { sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'; }
[ $# -ge 1 ] || { usage; exit 2; }
case "$1" in -h|--help) usage; exit 0 ;; esac
[ $# -ge 2 ] || { usage; exit 2; }
SRC="$1"; OUT="$2"; shift 2
PAGES=""; NAME="carousel"; SIZE="1080x1350"
while [ $# -gt 0 ]; do
  case "$1" in
    --pages) PAGES="$2"; shift ;;
    --name) NAME="$2"; shift ;;
    --size) SIZE="$2"; shift ;;
    *) echo "build_carousel.sh: unknown option $1 (see --help)" >&2; exit 2 ;;
  esac
  shift
done
[ -f "$SRC" ] || { echo "build_carousel.sh: $SRC not found" >&2; exit 2; }
grep -Eq '<meta name="built" content="[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2} PT">' "$SRC" || {
  echo "build_carousel.sh: set <meta name=\"built\"> in $SRC to the build time, YYYY-MM-DD HH:MM PT" >&2; exit 1; }
grep -Eq 'class="built">built [0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2} PT<' "$SRC" || {
  echo "build_carousel.sh: set the printed stamp on the cover card in $SRC (class=\"built\") to the build time" >&2; exit 1; }
BROWSER="${CHROMIUM:-}"
if [ -z "$BROWSER" ]; then
  for c in chromium chromium-browser google-chrome google-chrome-stable; do
    if command -v "$c" >/dev/null; then BROWSER="$c"; break; fi
  done
fi
[ -n "$BROWSER" ] || { echo "build_carousel.sh: no Chromium browser found (set CHROMIUM=/path)" >&2; exit 2; }
for t in pdfinfo pdftoppm; do command -v "$t" >/dev/null || { echo "build_carousel.sh: $t not found (poppler)" >&2; exit 2; }; done

mkdir -p "$OUT"
[ ! -e "$OUT/$NAME.pdf" ] || { echo "build_carousel.sh: $OUT/$NAME.pdf exists; keep it and pass --name for the new version" >&2; exit 2; }
SRC_ABS="$(cd "$(dirname "$SRC")" && pwd)/$(basename "$SRC")"
TMP="$OUT/.build"; rm -rf "$TMP"; mkdir -p "$TMP"
trap 'rm -rf "$TMP"' EXIT

"$BROWSER" --headless=new --disable-gpu --no-pdf-header-footer --disable-background-networking \
  --host-resolver-rules="MAP * ~NOTFOUND" --allow-file-access-from-files \
  --user-data-dir="$TMP/profile" --print-to-pdf="$TMP/out.pdf" "file://$SRC_ABS" >/dev/null 2>&1 || true
[ -s "$TMP/out.pdf" ] || { echo "build_carousel.sh: the browser wrote no PDF" >&2; exit 1; }

W="${SIZE%x*}"; H="${SIZE#*x}"
want_w="$(awk -v v="$W" 'BEGIN{printf "%.1f", v*0.75}')"; want_h="$(awk -v v="$H" 'BEGIN{printf "%.1f", v*0.75}')"
n="$(pdfinfo "$TMP/out.pdf" | awk '/^Pages:/{print $2}')"
fail=0
if [ -n "$PAGES" ] && [ "$n" != "$PAGES" ]; then echo "FAIL pages: $n, wanted $PAGES (a card overflowed onto a second page, or one is missing)"; fail=1; fi
while read -r pw ph; do
  ok="$(awk -v a="$pw" -v b="$ph" -v w="$want_w" -v h="$want_h" 'BEGIN{print (a-w<1 && w-a<1 && b-h<1 && h-b<1) ? 1 : 0}')"
  if [ "$ok" != 1 ]; then echo "FAIL page size: $pw x $ph pt, wanted $want_w x $want_h pt"; fail=1; fi
done < <(pdfinfo -f 1 -l "$n" "$TMP/out.pdf" | awk '/^Page +[0-9]+ size:/{print $4, $6}')
[ $fail -eq 0 ] || exit 1

pdftoppm -r 96 -png "$TMP/out.pdf" "$TMP/card" 2>/dev/null
i=0
for p in $(ls "$TMP"/card-*.png | sort -V); do i=$((i + 1)); mv "$p" "$OUT/card-$i.png"; done
mv "$TMP/out.pdf" "$OUT/$NAME.pdf"
echo "$OUT/$NAME.pdf: $n pages of ${W}x${H}; card-1.png to card-$i.png written. Look at each at full size."
