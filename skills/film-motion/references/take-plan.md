# The take plan

One row per clip, written by Claude after the first frames pass (G6) and before any take (C7). It says, for every
shot, which supplier and approach ([suppliers.md](suppliers.md)), how many outputs of how many seconds, how many
retries, what that costs and the ceiling it may not pass. The director approves it with a yes and a number at C7
(film-director); gate G7 (film-project) needs that yes on file.

## Where it lives

The take plan is the `take` object inside each row of `06-production/shot-inputs.json` (film-project's layout,
`project.json` `paths` key `shotInputs`). film-project owns the rows
(id, start, end), film-stills the still fields, film-motion the `take` object. There is no separate take-plan
file: two files would drift (film 7 kept its take fields, `tries` and `seconds`, in each shot row next to the
prompt). A project without the package keeps a JSON list of rows of the same shape and points the checker at it
with `--file`. `templates/take-plan.json.tmpl` shows one example row per approach.

film-flow (`make_flow_cards.py`) and film-seedance read the `take` objects and are the only writers of
`09-takes/generate-now.json`. film-books renders that file; it computes nothing.

## Fields of the `take` object

| Field | Meaning |
|---|---|
| `supplier` | `flow`, `seedance`, `code`, `local` or `reuse` |
| `model` | the name the picker or the provider shows on the day, e.g. "Omni Flash 1.2" |
| `approach` | one of the values in [suppliers.md](suppliers.md); it must belong to the supplier |
| `batch` | 1 for the first five, then 2, 3 ...; batches of about a dozen after the first |
| `inputs` | `still` (first frame, `08-frames/out/current/<ID>-start.png`), `endStill` (`<ID>-end.png` beside it), `stem` (a gated vocal window, `09-takes/seedance/media/`), `references` (sheets in `07-sheets/out/<group>/`, only for elements and Seedance), `fromTake` (for `continue`) |
| `stillSha256` | SHA-256 of the still when the prompt was written. A new still makes the prompt and its card stale |
| `promptFile` | the prompt as it will be pasted, one file per row, in `09-takes/<supplier>/prompts/`. Claude writes it after looking at the still at full size |
| `outputs` | outputs in the first pass |
| `retries` | extra outputs reserved for a failed performance, a moving hand or a continuity miss |
| `secondsPerOutput` | the generated length (Flow offered 4, 6 or 8 s; Seedance whole seconds from 4 to 15; Nov 2026) |
| `rate` | `amount`, `per` (`second` or `output`), `unit` (`credits` or `usd`), `read` (the date and where it was read) |
| `ceiling` | the most this row may cost, at full retries |
| `editSeconds` | the length used in the edit; computed from `start` and `end` at the project fps when absent |
| `handleSeconds` | room after the action so the cut can land; the generated length must be at least edit plus handle |
| `post` | the "in post" line: what code adds after the take (screen content, labels, a matte), or "Use the captured action." |
| `render` | code rows only: `engine`, `frames`, `machine` |
| `reuse` | reuse rows only: `from` (shot or take) and `window` |
| `stillVerdict` | optional, written by film-stills; only GO, PASS or APPROVE rows reach the generate-now list |

## Rules

- **The generated length is at least the edit length plus the handle.** Film 7 wrote it into every prompt:
  "Complete the action within the first 1.40 seconds; settle and hold the final pose for the remaining handle."
  Its paid shots last 0.7 to 4.1 s in the edit and are generated at 4 or 6 s. The cut uses a window; the rest is
  handle, never padding that the film must play.
- **Rates are read on the day and dated.** Film 7 planned at 3 credits per generated second (Omni Flash 1.2,
  720p) and its book says "Check the picker before placing the order". Film 6 recorded four tiers (10, 20, 24 and
  100 credits an 8 s output) and planned at 20 an output, while noting Omni 1.2's own price "was not read from
  here". Neither figure is a price to quote: write what the picker shows, with the date.
- **Free-credit days are optional.** Film 6 counted Flow's free allowance as 50 credits a day (Nov 2026). Film 6
  turned its total into days at that rate ("about N days at 50 free credits a day, or a paid plan's monthly
  credits"). Offer the number of days; the director chooses.
- **Run five first.** Films 4 and 6 named their first five clips; the director looks at them before the rest
  is run. Pick five that test the hardest things: the end-frame insert, the lead's face, the hand on a prop.
- **Retries are planned, not improvised.** A retry changes one clause of the prompt, never the whole prompt
  (film 4); a clip whose outputs all miss gets one more generation after a one-clause fix (film 6). Retries
  past the plan go back to the director.
- **Zero-cost rows stay in the plan.** Code, still-code-move, local-edit and reuse rows carry zero credits and
  zero outputs, so the plan covers every shot and nobody wonders whether a shot was forgotten. A code row carries
  a render line instead (engine, frames, machine).
- **A new still makes the prompt stale.** Record the still's SHA-256 in the row; when the still is replaced, the
  checker fails the row until Claude has looked at the new still and rewritten the prompt.
- **Spend nothing without the C7 yes**, given as a number per supplier. Credit-billed suppliers (Flow, Seedance)
  are approved here. Codex sheet and still rounds are not: they run on the director's subscription, and only
  their scope is approved, before each round (film-director).

## Budget

The checker sums outputs, generated seconds and cost per supplier, first pass and with all planned retries,
and compares the full-retries figure with the caps. Caps come from `--budget` (`1206`, or
`flow=1206,seedance=40`) or from the `budget` key of `project.json` (film-project owns that file; the checker
reads `budget: N`, `budget: {supplier: N}` or `budget: {supplier: {cap: N}}`). Suppliers billed in different
units are capped per supplier, never added.

## Film 7: the worked example

Priced on 30 Nov 2026 and not yet run. 90 shots on a 178.8 s master at 30 fps.

| | Outputs | Generated seconds | Credits |
|---|---:|---:|---:|
| First pass | 69 | 304 | 912 |
| With all planned retries | 91 | 402 | 1,206 |

- Frames to Video, Omni Flash 1.2, 720p, 16:9, first frame only, one output at a time, generated audio
  discarded. Estimate at 3 credits per generated second.
- Each row reads like "One 4-second output, up to 2 total. Ceiling 24 credits." Ceilings in the book: 12, 18,
  24 and 36 credits.
- 21 shots are "Local edit. Zero paid tries or generated seconds.": a still with a slow push, a graphic
  composite or black. Their prompts are kept as a contingency outside the baseline budget.
- Every row has an "In post" line: for example, place the headline and notification on the blank phone and dim
  the screen at the end; or "Use the captured action."
- The book and the shot cards are built from the same rows by one script, so the page and the budget cannot
  disagree.
- Film 7's prompts were written before a word check: 43 of its 91 prompts (90 shots and one alternative) are
  over 140 words, because shared clauses about screens, lips and dryness are appended to each. Run the checker
  before C7 and cut shared clauses to what the shot shows.

## The checker

```bash
python3 scripts/check_take_plan.py                                    # 06-production/shot-inputs.json
python3 scripts/check_take_plan.py --file take-plan.json --budget flow=1206
python3 scripts/check_take_plan.py --batch 1 --takes 09-takes         # the first five, minus rows with takes
python3 scripts/check_take_plan.py --file templates/take-plan.json.tmpl --skip-files
```

It fails when a row exceeds its ceiling, a supplier exceeds its cap or the plan its total budget, a paid row has
no still or no prompt file (or they are not on disk), a still changed after its prompt was written, a Flow prompt
is outside 60 to 140 words, the edit length plus the handle is longer than the generated length, a code row has
no render line, or a free row carries a cost. It warns on untested approaches, undated rates, unfilled rates and
lengths the supplier did not offer. It prints the generate-now list (rows that pass, are priced, have a good
still verdict and no take on disk: a file `<ID>-tNN.*` or `<ID>-take*` anywhere under `--takes`) and writes
nothing. Run from the film's root, it finds the take plan through `project.json` `paths` (`shotInputs`), so an
older film that maps its own folders there is read too.

The field names in the table above are the schema. The checker also reads the names film-flow's card builder used
in Nov 2026 (`start-only`, `local`, `seconds`, `handle`, `still` or `first`, `last`, a bare number as `rate`,
`ratePerOutput`, and film 7's `tries`), and warns on each, so a plan written with them is still checked; new
plans use the schema's names.
