#!/usr/bin/env bash
# checkpoint.sh: snapshot named folders and files of a project before a risky change.
#
# Writes <project>/checkpoints/<name>-<YYYYMMDD>/ holding a copy of each path given,
# at the same relative path. checkpoints/ is the machinery folder of the film-project
# folder standard (numbered-v1); NAME follows its naming, before-<change>, and the
# date is added here. It refuses to write into a snapshot that already exists.
# Files named .env (or .env.*) are never kept in a snapshot.
#
# Standard tools only: bash, cp, find, mktemp, sha256sum (only with --hash). Tested with GNU
# coreutils on Linux; --link needs GNU cp (cp -al) and --hash GNU sort -z and xargs -r, which macOS does not ship.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage: checkpoint.sh [options] NAME PATH [PATH...]

Snapshot PATHs (relative to the project) into checkpoints/NAME-YYYYMMDD/.

  NAME            what is about to happen, e.g. before-cut-v03 (letters, digits, . _ -)
  PATH            a folder or file inside the project, at its path in the folder standard
                  (numbered-v1), e.g. 06-production 11-cut src

Options:
  -C DIR          the project folder (default: the current folder)
  --link          hard-link the files instead of copying them (cp -al, GNU cp only). Shares file data and
                  suits large media, but protects only against writers that replace a file
                  by rename: a tool that writes into an existing path changes the snapshot too.
                  Use it for media that scripts replace by rename; copy data and source.
  --hash          also write SHA256SUMS in the snapshot (check later: sha256sum -c --quiet SHA256SUMS)
  --date STAMP    use STAMP instead of today's date
  --dry-run       print what would be done and do nothing
  -h, --help      this text

Without --link the copy is 'cp -a': a full copy that keeps times, modes and the hard links
between the copied files. Examples:

  checkpoint.sh -C . before-cut-v03 11-cut/edit-decisions.json 06-production src
  checkpoint.sh --link --hash before-regen-02 11-cut/out/plates 11-cut/out/my-film-cut-v02.mp4
USAGE
}

project="."
mode="copy"
hash=0
dry=0
stamp="$(date +%Y%m%d)"
args=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    -C) [ $# -ge 2 ] || { echo "error: -C needs a folder" >&2; exit 2; }; project="$2"; shift 2 ;;
    --link) mode="link"; shift ;;
    --hash) hash=1; shift ;;
    --dry-run) dry=1; shift ;;
    --date) [ $# -ge 2 ] || { echo "error: --date needs a value" >&2; exit 2; }; stamp="$2"; shift 2 ;;
    --) shift; while [ $# -gt 0 ]; do args+=("$1"); shift; done ;;
    -*) echo "error: unknown option $1 (see --help)" >&2; exit 2 ;;
    *) args+=("$1"); shift ;;
  esac
done

if [ "${#args[@]}" -lt 2 ]; then
  usage >&2
  exit 2
fi
name="${args[0]}"
paths=("${args[@]:1}")

case "$name" in
  *[!A-Za-z0-9._-]*|"") echo "error: NAME may hold only letters, digits, dot, underscore and hyphen" >&2; exit 2 ;;
esac
case "$stamp" in
  *[!A-Za-z0-9._-]*|"") echo "error: --date may hold only letters, digits, dot, underscore and hyphen" >&2; exit 2 ;;
esac
[ -d "$project" ] || { echo "error: no such project folder: $project" >&2; exit 2; }
cd "$project"

dest="checkpoints/${name}-${stamp}"
if [ -e "$dest" ]; then
  echo "refusing: $dest already exists (a snapshot is never added to or replaced; pick another NAME)" >&2
  exit 1
fi

for p in "${paths[@]}"; do
  case "$p" in
    /*|..|../*|*/..|*/../*) echo "error: PATH must be relative and inside the project: $p" >&2; exit 2 ;;
  esac
  p="${p%/}"
  while [[ "$p" == ./* ]]; do p="${p#./}"; done   # so ./checkpoints cannot slip past the guard below
  [ -e "$p" ] || { echo "error: no such path in the project: $p" >&2; exit 2; }
  case "$p/" in
    checkpoints/*) echo "error: a snapshot of checkpoints/ itself is not allowed: $p" >&2; exit 2 ;;
  esac
  if [ "$p" = "." ]; then
    echo "error: name the folders to snapshot (the whole project would include checkpoints/ itself)" >&2; exit 2
  fi
done

if [ "$dry" -eq 1 ]; then
  echo "would create $dest ($mode)"
  for p in "${paths[@]}"; do echo "  ${p%/}"; done
  exit 0
fi

mkdir -p "checkpoints"
tmp="$(mktemp -d -- "${dest}.part.XXXXXX")"
trap 'rm -rf -- "$tmp"' EXIT

for p in "${paths[@]}"; do
  p="${p%/}"
  parent="$(dirname -- "$p")"
  mkdir -p -- "$tmp/$parent"
  if [ "$mode" = "link" ]; then
    cp -al -- "$p" "$tmp/$parent/"
  else
    cp -a -- "$p" "$tmp/$parent/"
  fi
done

# keys never go into a snapshot (removing a hard link here does not touch the original)
removed="$(find "$tmp" \( -name '.env' -o -name '.env.*' \) -print -delete | wc -l)"

{
  echo "checkpoint: ${name}"
  echo "made: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "mode: ${mode}"
  echo "paths:"
  for p in "${paths[@]}"; do echo "  ${p%/}"; done
} > "$tmp/CHECKPOINT.txt"

if [ "$hash" -eq 1 ]; then
  ( cd "$tmp" && find . -type f ! -name SHA256SUMS ! -name CHECKPOINT.txt -print0 | sort -z | xargs -0 -r sha256sum > SHA256SUMS )
fi

mv -- "$tmp" "$dest"
trap - EXIT

files="$(find "$dest" -type f | wc -l)"
echo "created $dest ($mode, $files files)"
[ "$removed" -gt 0 ] && echo "left out $removed .env file(s)"
[ "$hash" -eq 1 ] && echo "hashes: $dest/SHA256SUMS"
exit 0
