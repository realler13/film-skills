# The take plan

Keep one `take` object per shot in `06-production/shot-inputs.json` (`project.json`
`paths.shotInputs`). A second list can drift from the prompts and budget.
`film-project` owns the rows, `film-stills` the still review and `film-motion` the take plan.
Use [the examples](../templates/take-plan.json.tmpl) as partial rows. Replace all placeholders.

## Fields

| Field | Meaning |
|---|---|
| `supplier`, `approach`, `model` | Use the [supplier table](suppliers.md) and the actual model shown on the day for generated video. |
| `batch` | Number the first group 1 and subsequent groups 2, 3 and so on. |
| `inputs` | Project-relative paths. Use `still`, `endStill`, `references` and `stem` as the approach requires. For `continue` give the extracted still and name the source take and frame in `fromTake`. |
| `lockedCamera`, `pod` | `ltx-lipsync` only: `lockedCamera: true`, and `pod.hardStopMinutes` (1 to 240) set before the RunPod pod starts. Rate: the GPU's hourly price read on the day, per output. |
| `stillSha256` | Hash of the input still at prompt time. A replacement makes the old card stale. Inspect it at full size and rewrite the prompt before updating the hash. Omit for ingredients. |
| `stillVerdict` | On the shot or take for a start image. GO, PASS, APPROVE or APPROVED can proceed. For ingredients mark `stillPlanned: false` on the shot and review the sheets directly. |
| `guideWaived` | On the shot or take, only with the director's words and date: this shot in a built set goes without its blockout guide render. Otherwise every card of a shot in a built set attaches `06-production/blockouts/out/<L##>/<ID>-guide.png` (ingredients: last in `inputs.references`; director, 13 Dec 2026). |
| `promptFile` | Final paste text under `09-takes/<supplier>/prompts/`. Write it from the actual inputs. |
| `outputs`, `retries`, `perGeneration` | First-pass count and extra outputs for misses. See `film-flow/references/omni-modes.md`, “Plan the run”. Count every output per click. Seedance: `outputs` 1, one take per job. |
| `secondsPerOutput` | Generated length. See `film-flow/references/flow-facts.md`, “Modes” (checked 12 Dec 2026). For Seedance use `film-seedance/references/windows.md`, “The recipe”. The November 2026 kit used whole seconds from 4 to 15. |
| `resolution` | Plan 720p. For the Seedance exception in [suppliers.md](suppliers.md#performance) inspect the paid and cashback balances before and after the job (`film-seedance/references/routes-and-costs.md`), then give `--cashback ID` to the checker and the Seedance pack builder. |
| `rate`, `ceiling` | Record `amount`, `per` (`second` or `output`), `unit` and `read` (source and date). The ceiling covers the full row including retries. Zero and an empty date in examples mean unpriced. |
| `editSeconds`, `handleSeconds` | Default edit length is `(end - start) / fps`. Generate at least edit plus handle. Tell the model when to complete the action, e.g. by 1.40 s, and let it settle. The cut can leave the tail unused. |
| `post` | What to add in code, e.g. a tracked screen, or “Use the captured action.” |
| `render`, `reuse` | Code needs `engine`, `frames` and `machine`. Reuse needs `from` and `window`. Keep code, local and reuse rows with zero outputs, retries and cost so coverage stays visible. |

## Budget

Sum outputs, generated seconds and cost per supplier twice, first pass and with retries.
For each sum multiply the count by the quoted output price, or by seconds per output
times the per-second rate. For Flow over 10 s use `rate.per: "output"` and the entire output
quote. A flat rate misses the higher band. See `film-flow/references/flow-facts.md`, “Credits”
(checked 12 Dec 2026). Keep currencies separate. Compare the second sum with the cap.
`--budget` overrides `project.json` `budget`. Both support one total or per-supplier numbers.
For a film use `budget.<supplier>.cap` with `approved` alongside it. The project gate needs the approval record.

**Historical example, 30 Nov 2026.** Film 7 budgeted 24 credits for a 4 s output
with one retry and zero for each of 21 local shots. See `film-flow/references/flow-facts.md`,
“Credits” for the first pass and full plan. Requote after any change of route.

Film 6 recorded tiers of 10, 20, 24 and 100 credits per 8 s output and an allowance of
50 credits a day in November 2026. It planned at 20 without reading that model's price.
Only offer a days-to-complete estimate after checking the actual account allowance.

## Approval and retries

- Present the prompts, first pass and full ceiling per supplier at C7. Record the director's
  answer for G7. Apply `film-director/references/spending.md`, “Where each yes is asked”,
  including any active studio spending hold and separate approval of each Higgsfield video job
  (checked 12 Dec 2026).
- Run five approved shots first. Test the hardest cases, e.g. face, end state and hand contact.
  Inspect the results with the director before groups of about a dozen. For a new method use
  the single test in `film-director/references/spending.md`, “Quote before the run”.
- Use the [edit ladder](edit-ladder.md) first. On a miss change one clause to test the cause,
  as on film 4. A retry beyond the approved scope or ceiling needs a fresh decision.

## The checker

```bash
python3 scripts/check_take_plan.py --file 06-production/shot-inputs.json --budget flow=1206
python3 scripts/check_take_plan.py --file templates/take-plan.json.tmpl --skip-files
```

The first command illustrates the historical cap. Supply the approved figures for the
actual plan. Use `--root` for paths in a standalone list. The second command checks the
example's shape and arithmetic only. Run it from the skill folder.

Check the full plan on disk, including hashes, prompt files, inputs, duration, ceilings,
render lines and units. Follow `film-flow` section 2 for the two house word ranges.
Repeated screen and mouth clauses put 43 of 91 frame drafts over 140 words. Cut irrelevant
clauses. Use `--words lo,hi` for a deliberate range across Flow modes. Check duration warnings against
the actual account.

The checker reads older aliases with warnings. It writes nothing. Its shortlist excludes
already numbered takes when given `--takes 09-takes`. It cannot grant approval.
`film-flow/scripts/make_flow_cards.py` and `film-seedance/scripts/build_web_pack.py`
build supplier cards from the same rows. See `film-books` section 4 for the page.
