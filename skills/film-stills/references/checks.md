# Check each delivery

## File checks

Run from the film root. The first command checks a sheet round, the second a batch after review.
Repeat the batch command without `--review` before the visual pass. Set the actual size floor for the
job. These are example dimensions, not supplier limits.

```bash
python3 "$SKILLS/film-stills/scripts/check_round.py" 07-sheets/out --jobs 07-sheets/tasks/jobs.json --min 1024x1024
python3 "$SKILLS/film-stills/scripts/check_round.py" 08-frames/out/b01 --jobs 08-frames/tasks/jobs-b01.json --review 08-frames/reviews/FRAMES-b01.md
python3 "$SKILLS/film-stills/scripts/stills_status.py" 06-production/shot-inputs.json --min 1536x864 --aspect 16:9 --strict
python3 "$SKILLS/film-stills/scripts/contact_sheet.py" 08-frames/out/b01/contact-b01.jpg 08-frames/out/b01/tries --mark 16:9
```

- `check_round.py` checks registered jobs, tries, picks, archives and optional review hashes. Explicitly
  pass `--picks` with the stage's `picks.json` when picks exist. A clean folder scan without records
  proves no approval. Match the item count against the task. For a pre-review delivery with no picks,
  inspect dimensions on the downloads too. The size and enlargement tests apply to picks.
- Record hashes against immutable input files. Verify any change against the old and current sources.
  Never update a digest just to pass a check. Missing or changed inputs hold the job.
- Copies in `tries/`, `prior/`, `pre/` and evidence are ordinarily expected. Use `--all-dup` to
  investigate. In film 7 every second “pick” copied its base. Allow deliberate reuse only by recorded
  ID with `--allow-dup S080`. Confirm that the shot asks for that file.
- Match `--min` and `--max-scale` to the planned sizes before checking. At the default 1.5 factor,
  a 1.15 enlargement passed and a 3.33 crop failed. Check sheet groups with different floors separately (`--only PREFIX` with that group's `--min`).
- `stills_status.py` inventories the full plan. Use `--only missing` during production. A future batch
  can legitimately show missing before it starts. Check the planned total and use `--strict` for delivery.
  A zero count failed to catch a missing start when the prompt was on the parent row. An unrecognised
  plan now fails strict mode. Explicitly skipped starts are valid. The ready count tests local paths
  only. Use `references/task-file.md`, “Resolve the inputs”, to check catalog IDs and approvals.
- The labelled contact sheet is for comparisons. Keep sheets of all tries internal. The script runs with
  `python3` and uses local Pillow or ImageMagick. Use `--columns`, `--cell` and `--mark` for a closer look.

## Full-size inspection

Open each original at native resolution. Pan through large files. Inspect detail at least 800 pixels
across where the source allows. Use `references/hands-and-props.md` for the eight logged answers and
`references/review-doc.md` for crop scale and verdicts. Write the tolerances before the round; they are never
stricter than their rule.

| Check | What can go wrong |
|---|---|
| Identity, age, expression and wardrobe | Use `film-characters/references/drift-checks.md`, “The still checklist” and “Face size”. A small turned face changed person half a second into a take. Compare the full outfit, jewellery and mic count. |
| Camera and blocking | Wipe, overlay or blink against the approved guide on the locations page. Compare horizon, wall sides, openings, furniture distances, positions, facing, hand sides and prop coordinates. A mirrored door or moved person requires REDO. |
| Framing | Compare height, crop, aspect, edges, modesty and the shot's own never-list. A floor camera produced an inappropriate angle. A taller crop cut off hands. |
| Corners and surfaces | Check all four corners, borders, keycaps, fobs, badges, dials, paper, clothes, screens and vehicles. Four kept stills hid a faint caption. A faint stamp on a key is still lettering; lettering softened into scuffs is reduced, not removed. |
| Objects and timing | Count people even behind glass, lanes, cabinets and repeated objects. Check actual support and contact. A finger touching a button ruined the instant before the press. |
| Continuity | Compare set, season, time, light and weather with the preceding shot. Wet glass once appeared before rain, and winter trees stood beside summer leaves. |
| Motion and post | Keep space for graphics. Check the intended emotion, mouth and gesture. A moon in a reflection became a moving disc in the take. |
| Repairs and ends | Compare with the saved source at full size, then inspect the pixel difference and raise contrast at the edges. Report the changed area, any seam and any drift outside it. |

## If a check fails

Trace repeated faults to the earliest wrong reference or clause. Fixing three microphone shots without
correcting the look would have left the next shot just as wrong. Use `references/task-file.md`,
“Return a decision”, for retry limits. Append the successful wording to the prompt as “Repair rNN”
and update the shot data. Refer recurring book changes to the book owner.
