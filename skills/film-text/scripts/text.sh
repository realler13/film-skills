#!/usr/bin/env bash
# One shell entry point for the existing Node tools. Preserve their arguments and exit status.
set -eu
here=$(cd -- "$(dirname -- "$0")" && pwd)
case ${1:-} in
    words_to_cards|check_card_timing|make_phrases|lyric_gate|check_text_cards|make_vtt|validate_vtt|caption_track_off)
        tool=$1
        shift
        ;;
    --help|-h|'')
        printf '%s\n' 'bash text.sh NAME [arguments]  (use NAME --help for options)' \
            'words_to_cards  check_card_timing  make_phrases  lyric_gate' \
            'check_text_cards  make_vtt  validate_vtt  caption_track_off'
        exit 0
        ;;
    *) printf 'Unknown text tool %s. See --help.\n' "$1" >&2; exit 2 ;;
esac
command -v node >/dev/null || { echo 'Install Node to run the text data tools.' >&2; exit 127; }
exec node "$here/$tool.mjs" "$@"
