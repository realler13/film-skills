# Write the book against the shot list

## Files and ownership

Use paths below inside `06-production/`. Start with the film's `SHOT-LIST.md` and treatment. For
catalog structure use `film-project/templates/catalog.json.tmpl` and for source ownership use
`film-project/references/consistency.md` section 1.

| File | What to record |
|---|---|
| `CAST-AND-PROPS.md` | Principal references, required matches and views by shot ID, group coverage, graphics and prop versions, first batch and tests, dated decisions |
| `cast/README.md` | Index of role files, scale, locations and model book |
| `cast/NN-<role>.md` | Story, checks and shot coverage from `templates/character-bible.md.tmpl` |
| `cast/SCALE.md` | Body measurements and comparison landmarks from `scale.md` |
| `locations/README.md` and `locations/NN-<place>.md` | Index, connected spaces, plans and camera coverage from `locations.md` |
| `locations/props.md` | Physical objects, states, placement and incompatible sheets |
| `catalog.json` | IDs, size lines, descriptions, set dimensions and walls. The stills round registers paths and hashes. |
| `continuity/BIBLE.md` | Scene state and time from the underlying data in a complex film (`continuity-bible.md`) |
| `MODEL-BOOK.md` and `pages/` | Rebuild from the catalog with `film-project/scripts/build_model_book.py` and the page builders in `film-books` section 2 |

## Cast files and groups

- Describe the character's goal first. In the checks, name visible details and exclusions such as
  “one yellow band on the anatomical left wrist, never on the other lead”. Give the action and
  mouth rule by shot, for example “hang the coat at S220, lips closed throughout”. Mark post inserts.
- Copy the canon and wardrobe strings exactly and the size line from `SCALE.md`. Give every prop
  its catalog ID, hand or resting place and shot range. A sleeve hiding a mark is different from a
  mark on the wrong arm.
- Give extras stable IDs such as `X01-1` and `X01-2`. Index the group sheet by panel. Vary height
  and build and reserve identifying colours for the lead. Give every extra a job and a mark. A crowd
  that stood frozen for an entire cut needed individual actions and checks for movement.
- Key action to the person as well as the seat. A second scene shuffled the seating and the cue
  still named the old seat. Check handoffs through the cut so a player picks up the new instrument
  before playing it.
- Give adult variants, doubles and look-alikes distinct IDs, sheets and shot ranges. Preserve shared
  features explicitly, for example “same jaw and eyes at 35”. Distinguish them by job, prop, posture
  and costume. A label alone left viewers unsure who was who.

## Catalog state

| Field | Effect |
|---|---|
| `pending: true` | Keep the written entry. Hold dependent shots while its sheet is missing or awaiting approval. Clear only with the checked file and hash. |
| `retired` | Preserve the old ID and file marked “Archive only”, with date and reason. Exclude it from new work. |
| `replacedBy` | Route the cast, look or prop ID to the replacement. Replace explicit file references too. A raw superseded path fails the attachment check. |
| `neverAttach: true` | A measuring sheet stays outside prompts. Where appropriate use `resolvesTo` for the individual cast IDs. |

For the exact checks use `film-project/scripts/attachments.py` and `film-project/references/gates.md`,
“The package check”. Check every shot against the index and the actual files. A late security group
once had a catalog entry and a paragraph in the index but no character file. Missing states included
joined chopsticks, a peel pile and a rotated display.

## Review before sheets

Follow `SKILL.md` section 2. Check each contradiction against the story, measurements and source.
These cases from film 7 show why a list of existing files is insufficient.

| Check | Symptom | Proposed correction |
|---|---|---|
| State and story time | A folder was unsigned a week after signing | Give the signed version a dated state |
| Owner | Two people who never meet shared one handset | Split `PHONE-S` and `PHONE-R` |
| Clearance | A 75 cm desk plus 42 cm monitor reached 117 cm under a board starting at 112 cm | Move the board above the case and verify the gap |
| Missing part | A brake named in the story was missing on its parent assembly | Specify the pedal on both entries |
| Registration | Two marks for one fixture or a door open in only one view | Use one coordinate and a state by scene |
| Copied data | Three rooms had identical dimensions | Check each against its own plan |
| Source mismatch | Written extras wore glasses absent from their references | Reconcile the source and wording before attaching |

## Find affected shots

Run from the film root. The project resolver expands `set`, `wall`, `cast`, `looks` and `props`
in `shot-inputs.json` and handles explicit `files`. Use the resolved paths for path and pair checks.
Set `SCRATCH` to a verified disk scratch directory. Refresh the export whenever inputs change.

```bash
# after a retire or never-attach edit attachments.py refuses and writes nothing: its REFUSED lines are the
# affected shots. Fix those rows first, then run the stale check.
python3 "$SKILLS/film-project/scripts/attachments.py" . --out "$SCRATCH/attachments.json" || exit
check="$SKILLS/film-characters/scripts/book_stale.py"
shots=06-production/shot-inputs.json
python3 "$check" --shots "$shots" --attachments "$SCRATCH/attachments.json" \
  --catalog 06-production/catalog.json --changed LOBBY --text "green negotiator phone"
python3 "$check" --shots "$shots" --attachments "$SCRATCH/attachments.json" \
  --pairs 06-production/never-together.json
```

Use `--sheet` for a path change or `--prefix` for group IDs. Use `--strict` to fail on stale rows.
A forbidden pair always fails. The tool lists candidates without editing approvals. Search the source
and generated outputs for the old terms too. One phone split left its old words in the shot list and
a square badge was still described as oval in the cast file. Review old and new attachment lists if
references were removed. A current list alone cannot identify a deleted dependency.
