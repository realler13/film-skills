# From an approved camera to the still card

The name `scripts/codex_lines.py` is historical. The script produces text locally.
For generation and repairs follow `film-director` section 4 and
`film-stills/references/task-file.md`, “Resolve the inputs”.

## 1. Split the round by need

Prepare colour or hand repairs to kept frames whose camera is already approved while waiting for
geometry decisions. A
faulty wall sheet must be repaired and logged before it can anchor any dependent shot.
Run the batch gate in SKILL.md section 4 for every first frame, including replacements.

Use `python3 scripts/codex_lines.py . S010 --draft` to inspect a held block. For
runnable blocks use `--write` after approval, with shot ids, `--location L01` or
`--approved`. The output is `08-frames/prompts/<ID>-blockout.md`. If a camera changes,
regenerate the guide and its words. Hand edits can put the old camera back in the prompt.

## 2. The block per shot

1. Review the “Make after” dependency. For repeated camera numbers or `sameCameraAs`,
   approve the master picture first. Film 7 reused one approved plate for three shots.
   Keep poses and action specific to the new shot.
2. For a new still composition, put the place sheet first. Use the wall the lens looks
   toward (`wallViews` in the catalog, as in film-project, can override the path; the older `wallSheets` is still read), or the set sheet for a straight-down view.
   For the normal guide order put the clean `<ID>-guide.png` second and
   use the exact `GUIDE_SENTENCE` from `scripts/blockout_data.py`. A labelled card can
   put labels in the picture. The guide is required on every still card of a shot in a built set
   (director, 13 Dec 2026); only the director waives it (`"guideWaived"` on the row).
3. Check visible cast, separate looks and props against `film-project/scripts/attachments.py`.
   The block lists candidates. Resolve missing, forbidden, replaced or duplicate sheets
   in the catalog before publishing. Exclude measuring sheets and faulty earlier attempts.
   Name a wrong wall explicitly if it caused a previous miss.
4. Copy the computed camera and person lines from `layout.json`. Confirm picture sides
   against [rules.md](rules.md) section 9 and check visibility in the render. The words
   do not model occlusion. Old camera notes are omitted after a director move.
5. Copy setup positions and any justified override. Reconcile the answer, question and
   prompt. Give each hand an owner, picture side, palm or back, thumb side and grip.
   Check the shot's requirements for mouths, lettering and displays. If a block contradicts the book or the
   blockout, hold the shot and report the conflict before any still is made.

A camera above a monitor cannot see the desk directly below it. If the answer
on S070 selects S070-ALT, withhold S070. Apply the chosen angle to the affected setup
or retire the unused variant, rebuild and have the director confirm the resulting view.
A `right` mark on the old view does not transfer.

## 3. Video ingredients

For `take.approach: "elements"` with no start, attach the guide render last in `take.inputs`, named in
words with the composition-only sentence of `film-flow/references/card-guide.md` section 2 (director,
13 Dec 2026: the first Omni takes made without it lost perspective and scale). Still specify framing,
movement and left and right in the card text. Compare each return with the plan and record any drift.
See `film-motion/references/suppliers.md`, “Flow video”, and `film-takes` section 1.
For an edit to a still use `film-stills/references/edits.md` section 1.
