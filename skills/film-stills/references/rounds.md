# Sheet rounds and first-frame batches

Use the gate and scope checks in `SKILL.md` before making cards. A round is a batch of cards.
A try is one delivered output. A pick is the version that passed review and was selected.

## 1. Run in dependency order

For each active image entry in the catalog, prepare its prompt in `07-sheets/prompts/<id>.md`.
Use `film-characters/references/sheets.md`, “Choose the sheet”, for sheet content.
Pause before any dependent card until its inputs have passed.

1. Lead faces, bodies and looks. Show the director the face first. All five outfits in one round
   inherited a bad hair streak from a single unchecked portrait.
2. Measuring sheet on one baseline. Add the ruler in code. A drawn ruler skipped 70. Apply
   `film-characters/references/scale.md`, “The measuring sheet is never an input”.
3. Other cast, groups, lineups and age variants with separate IDs.
4. Single-prop sheets. A combined sheet hid a plug that could never fit the socket.
5. One set sheet with four views. Save each wall separately as `07-sheets/out/walls/<SET>-<N|E|S|W>.webp`
   by the direction the lens looks. Match the approved plan. Reversed doors spread across a scene.

## 2. Review, repair, then follow up

- Register the delivered jobs and check the files. Review every try with `references/review-doc.md`.
  In film 7 the first review exposed 22 contradictions in the book as well as image faults.
- Apply `film-characters` section 4, “The book wins by default”.
  A square lobby replaced a written corridor only after the director chose it. Rebuild dependent
  prompts and pages from the corrected source. A rename changes the text, never an established ID.
- Follow `templates/fix-round.md.tmpl`. Resolve book contradictions and missing entries first,
  then repair sheets with the most dependants, then affected frames; within a step, what unblocks the director
  first (film 2 put the two stills that opened sung shots at the top). Stop for checks after each step.
  Log one-change fixes in the stage's `reviews/FIX-LOG.md`. Compare every repair with its stated fault,
  hash and previous version. Two corrections on a key prop still had a wrong wrist and a mirrored panel.
- Carry forward the director's latest answers, remaining fixes, optional changes and the named hold list
  to the next round. Do not remake passed work. If a reference changes, identify every dependent
  sheet, frame, end and take by its recorded inputs. Hold them until rechecked or remade under approval.

## 3. Action pass

When the director changes action after the sheets exist, change the plan once in data. Use a project
generator in `tools/` to write three files in `07-sheets/tasks/` from the same source.

| Output | Contents |
|---|---|
| `action-<name>.md` | `templates/action-pass.md.tmpl` with the decision, changed shots, prompts and post notes |
| `action-<name>-sheets.json` | planned sheet cards using the jobs fields below, before output hashes exist |
| `action-<name>-shot-rows.json` | changes for `06-production/shot-inputs.json` in film order |

Reserve new IDs between existing shots. Film 7 added five shots among 21 changed rows and 18 sheet jobs
without moving a lyric or breaking earlier notes. Keep each old prompt in the row history. Check the
new frames, actions, attachments, post notes and take proposals with the owners of the affected fields.
Update bibles, catalog and the shot list at source. Name any stale builder that could undo those changes.
Recheck `film-project/scripts/check_shot_list.py` and G4. Review new sheets before releasing dependent cards.
Keep pass sheets in `07-sheets/out/action-pass/`. Record later frame changes in their own batch.

## 4. C5 and first-frame batches

Show technically passed candidates on `06-production/pages/PRODUCTION.html`. Record C5 and the director's batch scope
in `DECISIONS.md`. Before G5 all active sheets need their paths, hashes and wall views. Check cameras
on the locations page using `film-blockout`, “Workflow” and “The gate”.

```bash
python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G5
python3 "$SKILLS/film-project/scripts/check_gates.py" . --before-frames S070 S080
```

Use the actual IDs before **every** first-frame batch, including repairs, after the cards are written. Record the
result in the task. Every first-frame card of a shot in a built set attaches its blockout guide render
(`film-blockout/references/codex-lines.md` section 2); the gate fails a card that does not name it, unless the
director waived it (director, 13 Dec 2026).
A camera failure holds that shot. Check the remaining batch again. No partial batch bypasses G5.

- Read the shot plan. Where `stillPlanned` is false, do not invent a first frame. For an ingredients-only
  sequence, make only the references, empty rooms and clean plates the shots actually need. Prioritise the
  plates used by the most cards. Keep camera and left/right directions in words. The video card of an
  ingredients-only shot in a built set attaches the guide render last (`film-flow` section 1).
- Group planned starts in batches of about 12 (`b01`, `b02`). Follow the approved “Make after” order.
  Review each start before making an end. After a replacement start, make its end again. Two bad starts
  once gave the same fault to both ends.
- Use `08-frames/prompts/<ID>-start.md` and `<ID>-end.md`. In the shot row record `first`, `prompt`,
  `still.file`, `still.sha256`, `still.batch`, `stillTries`, `pictureStatus` and, after the director's C6
  approval, `stillVerdict: "GO"` (the take tools hold a start without it). Keep `lastFrame` for
  a planned end. Use `project.json` field `resolution.stills` for final first-frame dimensions.
  The `take` object belongs to `film-motion`.

## 5. C6 and handoff

Review every batch internally. Ask the director to review kept frames by batch or on one completed
board. For a shot without a start show its approved inputs and the reason. Record C6. Run
`python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G6`. Give the take planner the
approved files, hashes, unresolved holds and prop comparison. A changed approval reopens its gate.

## Register the files

- Archive every original download unchanged. Use a new numbered name per output, e.g.
  `07-sheets/out/tries/<id>-rNN.png` or `08-frames/out/bNN/tries/<ID>-start-rNN.png`.
  Keep the actual format and extension. Log any derivative and its source separately. A JPEG or WebP
  download becomes a logged PNG derivative before it is linked to a `.png` pick path: G6 reads the PNG header.
- Append each completed output to `07-sheets/tasks/jobs.json` or `08-frames/tasks/jobs-bNN.json`.
  Use project-relative paths. Hash the inputs **before** the run. Keep the exact ordered attachments
  and prompt, stable source paths, destination and final hash. A changed attachment otherwise looks
  like the one the director used. Example fields, with digests shortened here only:

```json
[{"id":"S070-start-r01","refs":["07-sheets/out/walls/ROOM-N.webp"],
  "inputSha256":{"07-sheets/out/walls/ROOM-N.webp":"abc123ef"},
  "prompt":"An empty room facing north. The place follows the first image. No text, no letters, no logos.",
  "dest":"08-frames/out/b01/tries/S070-start-r01.png","sha256":"def456ab"}]
```

- Record every try in `log.md` using `templates/stills-log.md`. Keep one `picks.json` per stage.
  Use an ID map or list as in `scripts/check_round.py --help`. Include `file`, full `sha256`,
  `source`, `tries` (path to hash), `archive` if replacing a pick, visual check, reviewer and date.
  For a crop record `crop` as [x, y, width, height] in source pixels.
- Preserve the old pick first under `07-sheets/out/prior/` by digest or `08-frames/out/pre/<ID>-pre-<pass>.png`.
  Install the new link beside the target and rename it into place. In-place writes change all hard links,
  including checkpoints. Use `07-sheets/out/<group>/<id>.png` for picked sheets and
  `08-frames/out/current/<ID>-start.png` or `<ID>-end.png` for shot picks.
- Once the chosen sheet exists and passes, update its `sheet` and `sha256` in the catalog. Clear `pending`
  only after the director approves it at C5: the production page shows pending sheets for that approval. Mark removed entries `retired`. Rebuild the model book and pages from data.
  Keep media out of commits.
