# Scenario shortlist: {{FILM_TITLE}}

<!-- Saved as 03-review/shortlist.md. -->

Built by Claude from `03-review/treatment-v{{N}}.md` (or `02-treatment/treatment.md`) on the master {{MASTER_FILE}}
(SHA-256 {{FIRST_12_HEX}}...).
Times from `03-review/analysis/CUES.md`: [S] the song service's estimate, [W] measured on the WAV.
Research status: `check_research.py` {{N_ENTRIES}} entries, {{N_DROPPED}} dropped, {{N_FAILURES}} failures.

## 1. From the treatment

Every item the treatment names, in master order. Dropped items stay, with the reason.

| id | Idea (what we see) | From (quoted) | Bars / time | Serves the device | Tier | Cost | Research | Risk | Keep? |
|---|---|---|---|---|---|---|---|---|---|
| I01 | {{...}} | "{{treatment or lyric line}}" | bars {{a-b}} [W] | {{how}} | {{still, parallax, motion, sung, graphic, footage, code}} | {{free / N paid s / rights}} | C01, R02 | {{...}} | yes |
| I02 | {{...}} | "{{...}}" | {{t0-t1}} s [S] | decorates | motion | {{...}} | none | {{...}} | dropped: {{reason}} |

## 2. Claude's suggestions

Marked as suggestions; none is in the film until the director keeps it.

| id | SUGGESTION | Why it is worth adding | Bars / time | Serves the device | Tier | Cost | Research | Risk |
|---|---|---|---|---|---|---|---|---|
| S01 | {{...}} | {{a landmark the treatment missed / a research finding / a plant for a payoff}} | {{...}} | {{...}} | {{...}} | {{...}} | {{...}} | {{...}} |

## 3. The song's landmarks

Each rest, stop, hit, scream, held note or spelled hook, with the item that uses it, or "unused" and why.

| Landmark | Time | Used by |
|---|---|---|
| {{first word}} | {{s}} [S] | I01 |

## 4. Sum

- Items kept {{N}}, dropped {{N}}; suggestions {{N}}.
- Paid seconds planned {{N}} at {{PRICE}} per second (dated {{DATE}}; re-check before spending), x2 for retries:
  {{ESTIMATE}}. Codex stills: on the director's subscription.
- Open questions for the director: {{...}}

## Question (the pick; C3 follows with the checked shot list)

"Keep every item marked yes, and suggestions {{S-IDS}}? Default: yes."

Director's answer, verbatim and dated: {{ANSWER}}
