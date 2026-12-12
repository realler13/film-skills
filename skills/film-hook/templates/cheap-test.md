# Cheap test {{R}}: {{SONG_TITLE}}, directions {{LIST}}

<!-- Saved as 01-song/reviews/HOOK-TEST-r{{R}}.md. One file per test round. The requests themselves are
     01-song/tasks/suno-brief-r{{R}}-<key>.md (film-ideation's template). -->

## The spend (asked before anything is generated)

> "Test: one plain-text request per direction, {{N}} directions, 2 takes each, about {{C}} credits per request
> at the rate in DECISIONS.md ({{date}}): {{TOTAL}} credits for {{2N}} takes. Downloads to measure the takes that
> pass: about 1 credit each, asked again then. Go? Default: Direction {{first}} only."

- Director's answer, verbatim and dated: {{ANSWER}} (copied into `DECISIONS.md`). Silence never approves.
- Each request is a full song written and generated from scratch. No Extend and no Cover of an earlier take or
  fragment: Suno does not grow songs well (the director, 4 Dec 2026).
- Before sending: `scripts/hook_lint.py --request <file> --title "<title>"` shows no FAIL; each WARN is read
  and kept on purpose or fixed.

## Listening: the first 45 seconds only

The director listens to the first 45 seconds of each take and answers four questions. **Reject on the first no.**
Verses after 0:45 and endings are not judged at this stage. Claude fills the [S] column from the song service's
aligned lyrics, so the director knows where to listen; it does not answer the questions for him.

| Take | Title sung by 0:10? | Chorus clearly higher than the verse? | Something answers the title? | Can you hum it back after one listen? | First title line [S] | Result |
|---|---|---|---|---|---|---|
| D{{n}} take 1 | | | | | | |
| D{{n}} take 2 | | | | | | |

## Measuring the takes that passed

Only after a second yes for the downloads. Stems with `film-takes/scripts/separate_stems.sh`; profile with
`scripts/vocal_profile.py`, the reference first, first verse and first chorus spans.

| Take | Verse median | Chorus median | Lift (pass at 7 st or more) | Band spread | Voice in |
|---|---|---|---|---|---|
| | | | | | |

## Decision

- A direction that fails only on its answering voice (a robot, a bored spoken line) is fixed in the edit, not
  with another round.
- If no take passes, the next lever is the title itself: a shorter sung hook, the full sentence kept for one line
  per chorus. That is the director's decision.
- The fallback take: {{which}}, kept until a new take beats it by ear.
- The director's pick, verbatim and dated: {{PICK}}. The pick then goes to `film-ideation` (listening page, the
  ear pick at C2, the WAV, intake).
