#!/usr/bin/env bash
# freeze.sh: pin approved media with a SHA-256 manifest, and prove later that none of it changed.
#
# A frozen revision is a promise that these bytes are the film people approved. The manifest
# is the proof. Standard tools: bash, find, sha256sum, mv.
set -euo pipefail

usage() {
  cat <<'USAGE'
Usage:
  freeze.sh make   [-C DIR] MANIFEST PATH [PATH...]
  freeze.sh verify [-C DIR] [--new] MANIFEST
  freeze.sh list   [-C DIR] MANIFEST

make     hash every file under each PATH (files or folders, relative to DIR) and write
         MANIFEST in sha256sum's format. It refuses an existing MANIFEST: a frozen
         revision gets a new manifest, the old one stays as the record.
verify   re-hash and compare. Silent and exit 0 when every file matches; otherwise it
         names each changed or missing file and exits 1. With --new it also lists files
         that have appeared since in the folders the manifest covers (they are not frozen
         and not a failure: 11-cut/out/ is meant to receive new files).
list     print the paths in MANIFEST with the number of names (hard links) each has.

Options:
  -C DIR         the project folder that paths in the manifest are relative to
                 (default: the current folder). MANIFEST itself is also relative to DIR.
  -h, --help     this text

Rules: paths in a manifest are relative, so the project can move. Files named .env or
.env.* are never hashed into a manifest. Symbolic links are skipped. Run verify before
and after any later pass (graphics, captions, promos) that must not touch the picture.

Examples:
  freeze.sh make -C ~/films/my-film checkpoints/before-graphics-20261130/SHA256SUMS-media 11-cut/out/plates 01-song/media 11-cut/out/my-film-cut-v04.mp4
  freeze.sh verify -C ~/films/my-film checkpoints/before-graphics-20261130/SHA256SUMS-media
USAGE
}

[ $# -ge 1 ] || { usage >&2; exit 2; }
case "$1" in -h|--help) usage; exit 0 ;; esac
mode="$1"; shift
dir="."
show_new=0
args=()
while [ $# -gt 0 ]; do
  case "$1" in
    -h|--help) usage; exit 0 ;;
    -C) dir="$2"; shift 2 ;;
    --new) show_new=1; shift ;;
    -*) echo "freeze.sh: unknown option $1" >&2; exit 2 ;;
    *) args+=("$1"); shift ;;
  esac
done
[ -d "$dir" ] || { echo "freeze.sh: no such folder: $dir" >&2; exit 1; }
cd "$dir"

case "$mode" in
  make)
    [ "${#args[@]}" -ge 2 ] || { usage >&2; exit 2; }
    manifest="${args[0]}"
    [ -e "$manifest" ] && { echo "freeze.sh: $manifest exists; a new freeze gets a new manifest" >&2; exit 1; }
    for p in "${args[@]:1}"; do
      case "$p" in /*|../*|*/../*) echo "freeze.sh: give paths relative to and inside the project: $p" >&2; exit 1 ;; esac
      [ -e "$p" ] || { echo "freeze.sh: no such path: $p" >&2; exit 1; }
    done
    mkdir -p "$(dirname "$manifest")"
    tmp="$manifest.part"
    find "${args[@]:1}" -type f ! -name '.env' ! -name '.env.*' ! -name '*.part' -print0 \
      | sort -z | xargs -0 -r sha256sum -- > "$tmp"
    n=$(wc -l < "$tmp")
    [ "$n" -gt 0 ] || { rm -f "$tmp"; echo "freeze.sh: no files found" >&2; exit 1; }
    mv "$tmp" "$manifest"
    echo "froze $n file(s) in $manifest"
    ;;
  verify)
    [ "${#args[@]}" -eq 1 ] || { usage >&2; exit 2; }
    manifest="${args[0]}"
    [ -f "$manifest" ] || { echo "freeze.sh: no such manifest: $manifest" >&2; exit 1; }
    status=0
    sha256sum -c --quiet "$manifest" || status=1
    # Files that appeared in a frozen folder since the manifest was written.
    [ "$show_new" -eq 1 ] || { [ "$status" -eq 0 ] && exit 0; echo "freeze.sh: frozen media has changed (see above)" >&2; exit 1; }
    listed=$(sed -E 's/^[0-9a-f]{64} [ *]//' "$manifest" | sort)
    folders=$(printf '%s\n' "$listed" | sed -E 's#/[^/]*$##' | sort -u)
    while IFS= read -r folder; do
      [ -n "$folder" ] && [ -d "$folder" ] || continue
      while IFS= read -r f; do
        [ -n "$f" ] || continue
        if ! printf '%s\n' "$listed" | grep -Fxq -- "$f"; then
          [ "$f" = "$manifest" ] || echo "not in the manifest (new since the freeze): $f"
        fi
      done < <(find "$folder" -maxdepth 1 -type f ! -name '.env' ! -name '.env.*' ! -name '*.part' | sed 's#^\./##' | sort)
    done <<< "$folders"
    if [ "$status" -ne 0 ]; then
      echo "freeze.sh: frozen media has changed (see above)" >&2
      exit 1
    fi
    ;;
  list)
    [ "${#args[@]}" -eq 1 ] || { usage >&2; exit 2; }
    manifest="${args[0]}"
    [ -f "$manifest" ] || { echo "freeze.sh: no such manifest: $manifest" >&2; exit 1; }
    sed -E 's/^[0-9a-f]{64} [ *]//' "$manifest" | while IFS= read -r f; do
      if [ -f "$f" ]; then
        printf '%s\t%s name(s)\n' "$f" "$(stat -c %h "$f" 2>/dev/null || stat -f %l "$f")"
      else
        printf '%s\tMISSING\n' "$f"
      fi
    done
    ;;
  *) usage >&2; exit 2 ;;
esac
