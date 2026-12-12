#!/usr/bin/env bash
# names_of.sh: list every name (hard link) of a file under a folder.
#
# Media in a film project often has several names: a plate in 11-cut/out/plates/, in the
# folder a renderer plays from (public/), in another out/ folder and in checkpoints/. Writing INTO any one of
# them changes all of them. Look before you write. Standard tools: bash, find, stat.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: names_of.sh [options] FILE [ROOT]

Print every path under ROOT (default: the current folder) that is the same file as FILE,
one per line, then the link count the filesystem reports.

Options:
  --count        print only "<names found> <link count>"
  --prune DIR    do not descend into folders of this name (repeatable; default: node_modules)
  -h, --help     this text

If the link count is higher than the number of names found, the file has more names
outside ROOT: search from a higher folder before writing. A count of 1 means the file
has one name and no other copy changes with it.

Exit status: 0 if FILE has one name, 3 if it has several (so a script can refuse to
write into it), 1 on an error.
USAGE
}

count_only=0
prunes=()
args=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --count) count_only=1; shift ;;
    --prune) prunes+=("$2"); shift 2 ;;
    -*) echo "names_of.sh: unknown option $1" >&2; exit 2 ;;
    *) args+=("$1"); shift ;;
  esac
done
if [ "${#args[@]}" -lt 1 ] || [ "${#args[@]}" -gt 2 ]; then usage >&2; exit 2; fi
file="${args[0]}"
root="${args[1]:-.}"
[ -f "$file" ] || { echo "names_of.sh: no such file: $file" >&2; exit 1; }
[ -d "$root" ] || { echo "names_of.sh: no such folder: $root" >&2; exit 1; }
[ "${#prunes[@]}" -eq 0 ] && prunes=(node_modules)

expr=()
for p in "${prunes[@]}"; do expr+=(-name "$p" -prune -o); done
names=$(find "$root" "${expr[@]}" -samefile "$file" -print | sort)
found=$(printf '%s\n' "$names" | grep -c . || true)
links=$(stat -c %h "$file" 2>/dev/null || stat -f %l "$file")

if [ "$count_only" -eq 1 ]; then
  echo "$found $links"
else
  printf '%s\n' "$names"
  echo "$found name(s) under $root; the filesystem counts $links link(s)"
  if [ "$links" -gt "$found" ]; then
    echo "more names exist outside $root: search from a higher folder before writing"
  fi
fi
[ "$links" -gt 1 ] && exit 3
exit 0
