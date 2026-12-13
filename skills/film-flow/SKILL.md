---
name: film-flow
description: Prepare Google Flow Omni video cards from a take plan. Use for ingredient prompts, animating an approved first frame, landing on an end frame, continuing a frozen take, costing a round or diagnosing face, prop and motion errors. Builds the director's generate-now list and checks prompt text, attachments, duration, hashes and budget. The director runs the cards by hand.
---

# Google Flow video cards

Prepare a card for each approved shot. The director runs it by hand. The scripts here work locally.
Read `film-director` sections 2, 4 and 6 for gates, spending, image work and consent. Keep real photographs
and archive evidence out of image-to-video. For movement use `film-motion` section 3.

**Folders:** Follow `film-project` sections 3 to 5. Run commands from the film root with `SKILLS` set
to the directory containing the skill folders. The plan is `06-production/shot-inputs.json`.
Keep plain prompt text in `09-takes/flow/prompts/<ID>.md`, join images in `08-frames/out/joins/`
and dated picker readings in `09-takes/README.md`. Run the layout check before reporting completion.

## 1. Settings and modes

Google Flow video uses Omni, Flash 1.2 or the current picker entry (checked 12 Dec 2026).
Record the exact model and quote using [Flow facts](references/flow-facts.md).
Use 720p from the start. Lower resolution hid face and prop errors.

- Default to Ingredients with no first frame (`elements`). Set `stillPlanned: false` on the shot.
  Three tests kept the intended references.
- **A shot in a built set attaches its blockout guide render** (`film-blockout`: the measured set and the shot's
  approved camera), in every mode (director, 13 Dec 2026: "check the perspective and scales, seems that those lack
  the mockups we used with great success"). Ingredients: the guide is the last picture, with the composition-only
  sentence of [the card guide](references/card-guide.md) section 2, so its grey shapes are not copied. Frames: the
  first frame was made with it (`film-stills`). `make_flow_cards.py` fails a card without it; only the director
  waives it (`"guideWaived": "<his words, date>"` on the row).
- For precise geometry, count or expression use Frames to Video. Choose `start-frame`, `start-end`
  or `continue` in [Modes](references/omni-modes.md). For a generated still or repair follow
  `film-stills`, “Run the stills stages”.
- Use `film-motion/references/take-plan.md`, “Fields” and “Approval and retries”, for the plan,
  C7, G7 and first batch. New methods need the one-shot test in `film-director/references/spending.md`.

## 2. Write and check the prompt

Inspect the actual full-size files. Use [the ingredient card guide](references/card-guide.md) or
[frame prompt rules](references/prompt-rules.md). Run the guide's pre-flight check before handoff.
A thumbnail can hide a wrong grip or a second prop.

```bash
FLOW="$SKILLS/film-flow/scripts"
python3 "$FLOW/flow_prompt_check.py" 09-takes/flow/prompts/H020.md
python3 "$FLOW/flow_prompt_check.py" --json 09-takes/generate-now.json --key prompt
```

The checker was `veo_prompt_check.py` and the frame templates `veo-*.md` before Omni replaced Veo; the old
checker name still runs, for older projects.
Use `--ingredients` on an untagged draft, `--text` on a string or `-` for standard input.
Review warnings against the pictures. Use `--allow lens` only for a deliberate look from a face-on start.
The checker cannot see a hand, a cut or the size of a face. See [failure examples](references/failures.md).

## 3. Build the cards

Use [the example row](templates/flow-card.md.tmpl). Set `CAP` to the approved Flow credit ceiling
and `FPS` to the film clock. First check the full plan with `film-motion` section 2, then run the builder.

```bash
python3 "$FLOW/make_flow_cards.py" --inputs 06-production/shot-inputs.json --root . \
  --fps "$FPS" --budget "$CAP" --check
python3 "$FLOW/make_flow_cards.py" --inputs 06-production/shot-inputs.json --root . \
  --fps "$FPS" --budget "$CAP" --out-md 09-takes/flow/prompts/FLOW-PROMPTS.md \
  --out-json 09-takes/generate-now.json
```

- The internal book includes local, code and reuse rows. `clips` contains runnable Flow rows without
  numbered takes and preserves other suppliers' entries. `waiting` stays off the page. Check `runFirst`,
  the attachment order and the totals. Run supplier writers one at a time to avoid losing changes.
- A failed lint check, mixed modes, missing planned paths, changed start hash, short duration or excess cost
  stops the build. Missing files, unresolved reviews, missing hash, cap or dated price hold the card.
  Correct the plan and rebuild. A failed check leaves the old list on disk. Do not run it.
  The script cannot grant approval.
- For a standalone list use `--file`. For older flat rows supply a verified `--rate` and `--rate-date`
  where needed. `--lengths` checks picker options. `--prefix`, `--pad` and `--old-names` handle prior
  file conventions. Run `--help` for overrides. Keep a changed prompt under its round before replacing it.

## 4. Run and receive

Use `film-director` section 3 and `film-books/references/preproduction-pages.md` section 4 for
the generate-now page. Put the copyable
prompt, full-size attachments in order, settings, credits, checks and the download folder (`09-takes/flow/out/raw/`, Flow's own names kept) beside the shot.
The director checks the remaining allowance, attaches the files, pastes the prompt and runs the stated
outputs. Stop on a refusal. Follow `film-director/references/spending.md`, “Quote before the run”.

Save original downloads to `09-takes/flow/out/raw/`. Quote filenames because a long name may contain
a literal ellipsis. Use `film-takes` sections 1 to 3 for intake, `09-takes/log.md` and usable windows.
For ingredients use the explicit assignment in `film-takes/references/data-files.md` section 2.
There is no start to match. Pass the picker name to `film-text` section 6a for credits.

## 5. Last frames

Use [the two-frame template](templates/frames-first-last.md) for a required landing. Record the frame
where movement stops. A forced end once held from frame 107 of 192. Trim the tail or use section 7.

## 6. Sung lines

Route sync to `film-seedance` sections 1 to 4. For an approved short hook experiment see
[the timing template](templates/frames-sung-hook.md). If the board calls for no sync, let hands,
feet or objects carry the hook. Adding a new mouth later changes the performance.

## 7. Continue from a frame

Use [the continuation template](templates/frames-continue-from-frame.md) and `film-motion/references/joins.md`
section 2. Start from the earlier take's actual join frame. Even a 1.7% resize made a visible jump.

## 8. Repairs

Use `film-takes` section 4 to prepare the highest numbered `09-takes/regen-NN.json`.
Add `--regen 09-takes/regen-02.json` with the actual list to both commands in section 3, without `--out-md`:
with `--regen` the book holds only the repair cards and would replace the full book. Set the cap to
the remaining approved round allowance. Verify the merged IDs after every supplier updates its rows.
An empty list means no Flow work. See [the list example](templates/regen.json.tmpl),
[the repair template](templates/frames-repair.md) and [when to stop](references/rounds.md).
Cut in the reviewed windows using `film-conform` sections 3 to 6.

## Dependencies

All scripts accept `--help` and use the Python standard library. Checking a downloaded take
(`references/flow-facts.md`) uses ffprobe.
