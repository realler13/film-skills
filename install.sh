#!/usr/bin/env bash
# install.sh: copy the film skills into an agent's user skills folder (Claude Code by default).
#
#   ./install.sh                 install or update every skill into ~/.claude/skills/<name>/
#   ./install.sh --dry-run       say what would happen, change nothing
#   ./install.sh --only film-flow --only film-takes     just these
#   ./install.sh --agents        into ~/.agents/skills/<name>/, the shared folder Codex, Gemini CLI and Antigravity read
#   ./install.sh --dest DIR      another skills folder (for example <project>/.claude/skills)
#   ./install.sh --uninstall     remove the skills this script installed, and nothing else
#
# A folder this script installs gets a marker file, .film-skills. On a later run a folder with the marker is
# replaced whole (so files deleted from a skill disappear); a folder of the same name WITHOUT the marker was
# put there by someone else and is never touched: it is reported and the script exits 1 after doing the rest.
# The new copy is written beside the old one and swapped in, so a failed copy leaves the old skill in place.
# Caches (__pycache__, *.pyc) are not copied. Needs bash and cp, nothing else.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/skills"
DEST="${CLAUDE_SKILLS_DIR:-$HOME/.claude/skills}"
MARK=".film-skills"
DRY=0; UNINSTALL=0; ONLY=()

while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY=1 ;;
    --uninstall) UNINSTALL=1 ;;
    --agents) DEST="$HOME/.agents/skills" ;;
    --dest) [ $# -ge 2 ] || { echo "install.sh: --dest needs a folder" >&2; exit 2; }; DEST="$2"; shift ;;
    --only) [ $# -ge 2 ] || { echo "install.sh: --only needs a skill name" >&2; exit 2; }; ONLY+=("$2"); shift ;;
    -h|--help) sed -n '2,15p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    *) echo "install.sh: unknown option $1 (see --help)" >&2; exit 2 ;;
  esac
  shift
done

[ -d "$SRC" ] || { echo "install.sh: no skills folder beside this script" >&2; exit 2; }
names=()
for d in "$SRC"/*/; do
  n="$(basename "$d")"
  [ -f "$d/SKILL.md" ] || continue
  if [ ${#ONLY[@]} -gt 0 ]; then
    keep=0; for o in "${ONLY[@]}"; do [ "$o" = "$n" ] && keep=1; done
    [ $keep -eq 1 ] || continue
  fi
  names+=("$n")
done
[ ${#names[@]} -gt 0 ] || { echo "install.sh: no skill matches" >&2; exit 2; }

say() { printf '%-9s %s\n' "$1" "$2"; }
refused=0; done_n=0
[ $DRY -eq 1 ] || mkdir -p "$DEST"

for n in "${names[@]}"; do
  target="$DEST/$n"
  if [ -e "$target" ] || [ -L "$target" ]; then
    if [ -L "$target" ] || [ ! -f "$target/$MARK" ]; then
      say "REFUSED" "$target exists and was not installed by this script; left alone"
      refused=$((refused + 1)); continue
    fi
    state="updated"
  else
    state="installed"
    [ $UNINSTALL -eq 1 ] && { say "absent" "$target"; continue; }
  fi

  if [ $UNINSTALL -eq 1 ]; then
    [ $DRY -eq 1 ] || rm -rf "$target"
    say "removed" "$target"; done_n=$((done_n + 1)); continue
  fi

  if [ $DRY -eq 0 ]; then
    new="$DEST/.$n.film-skills-new"; old="$DEST/.$n.film-skills-old"
    rm -rf "$new" "$old"
    cp -R "$SRC/$n" "$new"
    find "$new" -name '__pycache__' -type d -prune -exec rm -rf {} +
    find "$new" -name '*.pyc' -type f -delete
    commit="$(git -C "$SRC" rev-parse --short HEAD 2>/dev/null || echo unknown)"
    printf 'Installed by the film-skills install.sh on %s.\nThis folder is replaced whole on the next install; edit the source folder, not this copy.\nSource: %s\nCommit: %s\n' \
      "$(date +%Y-%m-%d)" "$SRC/$n" "$commit" > "$new/$MARK"
    if [ -d "$target" ]; then mv "$target" "$old"; fi
    mv "$new" "$target"
    rm -rf "$old"
  fi
  say "$state" "$target"; done_n=$((done_n + 1))
done

echo
if [ $DRY -eq 1 ]; then echo "dry run: nothing was changed"; fi
echo "$done_n skill(s) done, $refused refused, in $DEST"
[ $refused -eq 0 ] || exit 1
