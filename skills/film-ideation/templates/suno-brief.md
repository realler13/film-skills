# Suno round {{R}}: {{FILM_TITLE}}, lyric draft {{NN}}

<!-- Saved as 01-song/tasks/suno-brief-r{{R}}.md. -->

Written by Claude after C1. Nothing is generated until the director says yes to the spend line below.

## The spend (asked before any generation)

- Generations this round: {{N}} (each returns {{TAKES_PER_GENERATION}} takes; two in every round so far, Nov 2026).
- Billing: {{CREDITS_PER_GENERATION_OR "on the plan"}}, read from the account on {{DATE}}. If unknown: "not
  recorded, check the account".
- Director's answer, verbatim and dated: {{ANSWER}}

## The route

- Suno through its MCP. Tool names and parameters as listed by the MCP on {{DATE}}: {{TOOL_NAMES}}.
  (Not recorded in the skills; never guessed.)
- Or the website, by the director, pasting the two fields below.

## Lyrics (paste as is)

The fenced block from `01-song/SONG.md` draft {{NN}} (`02-treatment/words/lyrics-v{{NN}}.md`), unchanged, bracketed
section tags included.

## Style field (one paragraph, paste as is)

{{GENRE_AND_LEAD_INSTRUMENT}}, {{BPM}} BPM in {{METRE}}, about {{LENGTH}}. {{VOICE}}. {{HOW_THE_FIRST_ENTRY_LANDS}}.
{{PER_SECTION: what changes, naming the lyric words it happens on}}. {{THE_ENDING_AND_WHAT_MUST_STAY_AUDIBLE}}.

Shape checks before sending:
- every instruction names a section or a lyric word, not a mood alone;
- the hook's treatment is stated once, plainly;
- the ending is stated (hard stop, near silence, fade) and the last words' audibility.

## Variants in this round (optional)

If the round tests two directions (film 7 round 1: a clean lead against one scream), name them A and B and state
the one difference:

| Variant | Difference from the field above |
|---|---|
| A | {{...}} |
| B | {{...}} |

## After the round

For each candidate: round, take, the service's song id, duration, and the checks in
`references/sound-stage.md` section 7 (`song_intake.py --json`, `lyric_diff.py`, the listening checks that could
not be made). Then the listening page (`01-song/auditions/auditions.html`), then the director's ear pick (C2); the
WAV goes into `01-song/media/`.
