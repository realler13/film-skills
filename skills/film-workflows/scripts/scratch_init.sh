#!/usr/bin/env bash
# scratch_init.sh: create a film project's scratch folder on disk and print its path.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  scratch_init.sh PROJECT [--base DIR] [--subdirs "a b c"] [--link OLDPATH] [--allow-ram]

Creates DIR/PROJECT-scratch (DIR defaults to ${XDG_CACHE_HOME:-~/.cache}) with the
sub-folders agents are usually told to write into, and prints the path on stdout
(everything else goes to stderr, so SCRATCH=$(scratch_init.sh myfilm) works).

It refuses a RAM-backed place (tmpfs, ramfs) unless --allow-ram is given: scratch held
in memory counts against the machine's memory and is lost on reboot. Film 2 lost a
session that way (8 GB of scratch in memory beside one 25 GB job).

Options:
  --base DIR        parent folder (default ${XDG_CACHE_HOME:-~/.cache})
  --subdirs "..."   space-separated sub-folders (default "tools mcp sheets frames review build")
  --link OLDPATH    make OLDPATH a symlink to the new folder, when OLDPATH does not exist
                    yet (use it to keep an old scratch path working after a move)
  --allow-ram       create it even on a RAM-backed filesystem
  -h, --help        this text

Safe to run again: existing folders and files are left alone.

Example:
  SCRATCH=$(scratch_init.sh myfilm)      # ~/.cache/myfilm-scratch
USAGE
}

project=""
base="${XDG_CACHE_HOME:-$HOME/.cache}"
subdirs="tools mcp sheets frames review build"
link=""
allow_ram=0
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    --base) base="${2:?--base needs a folder}"; shift 2 ;;
    --subdirs) subdirs="${2-}"; shift 2 ;;
    --link) link="${2:?--link needs a path}"; shift 2 ;;
    --allow-ram) allow_ram=1; shift ;;
    -*) echo "scratch_init.sh: unknown option '$1'" >&2; exit 2 ;;
    *) [ -z "$project" ] || { echo "scratch_init.sh: one project name only" >&2; exit 2; }; project="$1"; shift ;;
  esac
done
[ -n "$project" ] || { usage >&2; exit 2; }
case "$project" in */*|.*) echo "scratch_init.sh: PROJECT is a plain name, not a path" >&2; exit 2 ;; esac

fstype_of() { # filesystem type of the nearest existing parent of $1
  local p="$1"
  while [ ! -e "$p" ]; do p=$(dirname -- "$p"); done
  if df --output=fstype "$p" >/dev/null 2>&1; then df --output=fstype "$p" | tail -n 1 | tr -d ' '
  elif stat -f -c %T "$p" >/dev/null 2>&1; then stat -f -c %T "$p"
  else echo unknown; fi
}

dir="$base/$project-scratch"
fs=$(fstype_of "$dir")
case "$fs" in
  tmpfs|ramfs)
    if [ "$allow_ram" = 0 ]; then
      echo "scratch_init.sh: $base is RAM-backed ($fs). Choose a folder on disk with --base, or pass --allow-ram." >&2
      exit 3
    fi
    echo "scratch_init.sh: warning: $dir is RAM-backed ($fs): it uses memory and is lost on reboot" >&2 ;;
esac

mkdir -p "$dir"
for s in $subdirs; do mkdir -p "$dir/$s"; done

if [ -n "$link" ]; then
  if [ -e "$link" ] || [ -L "$link" ]; then
    echo "scratch_init.sh: $link already exists; not linking (move its contents first, then run again)" >&2
  else
    mkdir -p "$(dirname -- "$link")"
    ln -s "$dir" "$link"
    echo "linked $link -> $dir" >&2
  fi
fi

free=$(df -h "$dir" 2>/dev/null | awk 'NR==2 {print $4}')
echo "scratch: $dir (filesystem $fs, ${free:-?} free). It may be cleared: copy anything worth keeping into the project." >&2
echo "$dir"
