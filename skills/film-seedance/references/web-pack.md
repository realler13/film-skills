# Manual upload packs

Use this to prepare one or more runnable cards for the director. Approval still applies separately
to each job (`film-seedance` section 2). The script sends nothing. Use Python 3 with ffmpeg,
ffprobe and `film-books/scripts/pagekit.py` installed alongside this skill.

## Build it

From the film root set `S` as in `film-seedance` section 3. Replace the example ids and round.
Choose **one** input. Keep every pack in a fresh directory because a revised prompt can otherwise
leave old uploads beside it.

```bash
T=09-takes/seedance
python3 "$S/build_web_pack.py" --plan 06-production/shot-inputs.json --ids S01 S02 \
  --out "$T/out/web-r01" --round r01 --generate-now 09-takes/generate-now.json \
  --save-to "$T/out/raw/"
python3 "$S/build_web_pack.py" "$T/out/build/jobs" --out "$T/out/web-r02" --round r02 \
  --notes "$T/notes-r02.json" --title "Sung takes" --lead "Check the final word."
python3 "$S/build_web_pack.py" "$T/jobs" --root . --ids S03 --out "$T/out/web-r03" --round r03
```

- `--ids` selects and orders jobs. Omit it to use plan order or sorted filenames. Use
  `--model-label` and `--image-label` for the current reference and image modes. A job's
  `model_label` or the plan's `take.model` takes precedence.
- `--notes` takes a JSON object such as `{"S01":{"state":"go","note":"Check sleeve."},"S02":"New angle"}`.
  A note may override `title`. Keep internal findings out of visible text. `wait` and `skip`
  stay in the log. `--budget` is the available seconds for the first pass. An overrun stops the build.
- Use `--cashback S03` only for a job whose actual cashback coverage was checked. This is a manual
  declaration. The builder cannot read balances or grant approval.

## From the take plan

Use `film-motion/references/take-plan.md` for the schema. `--plan` reads a list or `{"shots":[...]}`.
Paths resolve against `--root` or the nearest enclosing project, otherwise the plan's directory.

| Field on a Seedance row | Effect |
|---|---|
| `id`, `title` | Stable id and optional card title |
| `take.supplier`, `take.approach`, `take.model` | `seedance`, `seedance-reference` and the current model. Other approaches need the manual trial below. |
| `take.inputs.still`, `take.stillSha256` | First frame and digest. A change invalidates the prompt. Reinspect and rewrite. |
| `take.inputs.references` | A sung job needs a matching sheet after the first frame with sound on. Use image mode alone only for a silent shot without a face. |
| `take.inputs.stem` | Gated voice. Omit only with `take.silent: true`. |
| `take.promptFile` | Exact text from `09-takes/seedance/prompts/<ID>.md` |
| `take.secondsPerOutput`, `resolution`, `aspectRatio` | Positive whole seconds. Defaults for size and aspect are 720p and 16:9. |
| `take.outputs`, `retries`, `rate`, `ceiling` | `outputs` is 1: one take per job. Rate needs amount, unit, per second or output and read date. Check the full cost of outputs plus retries against the ceiling. Sum currencies separately. |

Only rows with positive outputs and an approved `stillVerdict` (GO, PASS, APPROVE or APPROVED)
enter the pack. Rows flagged `wait`, `stale`, `failed`, `superseded` or with outstanding `problems`
stay off the page. `--generate-now` removes prior Seedance entries from `clips` and `waiting`,
preserving other suppliers. Even a subset build replaces the full Seedance queue. Coordinate with
`film-flow/scripts/make_flow_cards.py` so two writers never replace each other's changes.

## Kit or hand-written jobs

For kit jobs the root defaults to the closest enclosing book directory or two levels above
the jobs folder. For a manual trial copy `templates/settings.json.tmpl` to
`09-takes/seedance/jobs/<ID>.json`. Use `--root .` and supply project-relative paths.

Include `id`, `prompt`, `duration`, `resolution`, `aspect_ratio` and `generate_audio`. In reference
mode order `images` by role and put the voice in `audio`. For a trial supply `image_roles`
in the same order. In image mode use `first_frame`, optional `last_frame` and empty `images`
and `audio`. See `references/untested.md`. Reconcile kit and manual jobs to the plan by hand,
including verdict, digest, price and eligibility. The builder cannot infer those from a folder.

## Checks and delivery

1. The builder checks files, prompt tags and audio (at most one window, duration within 0.05 s,
   peak at least -60 dBFS). Structural errors stop the build. `--force` logs and omits failed
   preflight checks. It cannot make a failed job runnable. Inspect the log even on success.
2. Each `<id>[-<title>]/` holds numbered images in order, `prompt.txt`, `settings.txt` and
   the voice file if used. Prefer the WAV. A 320 kb/s MP3 is supplied if WAV is refused.
   Keep the portable `index.html` with its sibling media. Copy folder paths relative to the pack.
3. The lead follows `film-books` section 9 before sharing. Confirm prompt copy, attachment order,
   paused players, the download-folder note (original names kept), round-specific ticks and clear action. A tick counts one take's
   seconds. It cannot track extra outputs, retries, bills or approvals.
4. Upload only the approved job, match the site's input tags, then use `film-seedance` section 4.
   Keep the downloaded name and the job-to-file mapping. Use a new round for a retry.
