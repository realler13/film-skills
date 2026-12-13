# Suno round {{R}} for {{FILM_TITLE}}, lyric draft {{NN}}

Run this round only? {{GENERATION_COUNT}} requests, {{EXPECTED_TAKES}} takes, {{TOTAL_AND_UNIT}} from
{{ALLOWANCE_OR_APPROVED_BUDGET}}. Recommended default {{ANSWER_AND_WHY}}.

- Account terms read on {{DATE}} · {{UNIT_AND_RATE}}. Hold if unknown.
- Director's dated answer {{VERBATIM}}. Separate download approval {{PENDING_OR_TERMS}}.
- Route {{CURRENT_OPERATION_AND_PARAMETERS_OR_MANUAL_ENTRY}}. See `film-ideation/references/sound-stage.md` sections 4-6.
  Send fresh lyrics and style text only. Leave length controls unset.

The three fenced blocks are what is pasted into Suno; `film-hook/scripts/hook_lint.py --request` reads them.

## Lyrics

```text
{{THE_LYRICS_FROM_THE_APPROVED_SONG_DRAFT_INCLUDING_SECTION_TAGS}}
```

## Style field

```text
{{GENRE_AND_LEAD_INSTRUMENT}}, {{BPM}} BPM in {{METRE}}. {{VOICE_AND_FIRST_ENTRY}}.
{{PER_SECTION_CHANGES_IN_PLAIN_WORDS}}. {{HOOK}}. {{ENDING_AND_WHAT_MUST_STAY_AUDIBLE}}.
```

## Exclude styles

```text
{{EXCLUDE_LIST_OR_NONE}}
```

## Optional comparison

| Variant | One difference from the style field |
|---|---|
| A | {{...}} |
| B | {{...}} |

## Return

{{ACTUAL_TAKES_AND_BALANCE_CHANGE}}. Follow `film-ideation/references/sound-stage.md` sections 7-10 for the checks,
embed page, C2, picked WAV and intake.
