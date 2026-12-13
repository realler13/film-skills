# Stage gates G0 to G13

A gate is files on disk that must exist and pass a check. A checkpoint is the director's answer, recorded verbatim
in a row of the `DECISIONS.md` table (film-director holds the checkpoints C1 to C12 and how to ask them). A gate
from G1 to G12 cannot pass without its checkpoint answer; G0 and G13 have none. A gate counts as passed only when
every earlier gate has passed. `scripts/check_gates.py` checks all of it and prints the next gate and what the
director owes. Every path below is the folder standard's (`numbered-v1`, `layout.md`); the checker reads each one
from `project.json` `paths`, so a film that keeps an older folder maps it there and lists it under "Deviations" in
`LAYOUT.md`.

**The layout check runs at every gate.** `check_gates.py` runs `check_layout.py` once per report and adds its
violations to every gate: while a folder or file sits outside the standard, a stage folder or its README is
missing, or media, a page or code is in the wrong place, no gate passes. Fix the violation, or list a kept older
folder under "Deviations"; never pass a gate around it.

Run the preflight in `film-project` section 2 yourself. A supplier may have no gate integration.
The latest matching answer cell must be filled. The script cannot interpret a refusal,
verify the scope or decide whether an old answer still applies. Read it before proceeding.

## The table (generated film)

| Gate | Stage (director's step) | Files that must exist | The check | Checkpoint |
|---|---|---|---|---|
| G0 | Brief | `00-brief/brief.md`, `AGENTS.md`, `CLAUDE.md`, `LAYOUT.md`, `DECISIONS.md`, `project.json` | not templates; title, slug, fps set; listed hashes match; the layout check passes | none |
| G1 | Words and first treatment, written with the director (1) | `01-song/SONG.md` (sung films), `02-treatment/treatment.md` | not templates; for a sung film name `song.supplier` (default Suno) in the decision topic. Approve rounds and billing after C1, before requesting music | C1 |
| G2 | Song picked by ear, chosen WAV downloaded (2) | the master named in `project.json` `song.file` (in `01-song/media/`) | its SHA-256 equals `song.sha256` (never edited or re-encoded) | C2 |
| G3 | Scenario, shortlist, research, shot list (3) | `05-research/RESEARCH.md`, `03-review/analysis/CUES.md`, `06-production/SHOT-LIST.md` | CUES prints the master's hash; `project.json` `frames` set; `check_shot_list.py` passes | C3 |
| G4 | The package, before generating pictures (4) | in `06-production/`: `CAST-AND-PROPS.md`, `cast/README.md`, `cast/SCALE.md`, `locations/README.md`, `locations/props.md`, `catalog.json`, `MODEL-BOOK.md`, `shot-inputs.json`, `pages/shot-list.html`, `pages/PRODUCTION.html`, `pages/spaces.html` (or a `spaces` section in `PRODUCTION.html`), `reviews/BOOK-REVIEW.md`, the storyboard `board-book.json` and `pages/board.html`; `blockouts/<L##>/` and `pages/locations.html` for a film with locations | the package check (below), the blockout check, the storyboard check (a drawn panel per shot, no placeholders: film-books book-patterns.md), the skills sweep (below); a `DECISIONS.md` row on faces, casting or look | C4 |
| G5 | Sheets, props and sets from director-run Flow cards (5) | `07-sheets/reviews/SHEETS*.md` | no entry pending; every sheet and wall view on disk in `07-sheets/out/`; every sheet matches its `sha256`; attachments resolve to files | C5 |
| G6 | First frames (6) | `08-frames/reviews/FRAMES*.md` | every planned first frame on disk (size checked for PNG files) (default `08-frames/out/current/<ID>-start.png`), matching `still.sha256`; if present, `08-frames/picks.json` file and hash pairs match; the camera gate (below) passes for every shot | C6 |
| G7 | Take plan, approach, count and length in budget (7) | `06-production/shot-inputs.json` | every row has a `take` object (zero tries is a plan); every credit-billed supplier used has `budget.<supplier>.approved` | C7 |
| G8 | Rough cut at the cut size (9) | `11-cut/edit-decisions.json`, `11-cut/out/*-rough-v*.mp4` | every code piece in `codePieces` has its determinism record (film-code, in `10-code/<piece>/`) | C8 |
| G9 | Motion pass and review rounds (9, 10) | `12-notes/iterations.json` | (film-conform writes it at every version build) | C9 |
| G10 | Upscale and master (11) | `finish.master` in `project.json` (in `13-final/master/out/`) | the master matches `finish.masterSha256`; `budget.topaz.approved` when `generatedShots` is true | C10 |
| G11 | Final package (11) | `13-final/FINAL.md`, `13-final/PRODUCTION-JOURNAL.md`, `13-final/recipe/*-recipe.pdf`, `13-final/recipe/*-production-journal.pdf`, the world book (`06-production/world/world.json`, `WORLD.md`, `06-production/pages/world.html` and `world-proposed.html`), `13-final/launch/publish.json` | present and not templates | C11 |
| G12 | Shorts plan (12) | `14-shorts/shorts.json`, `14-shorts/FORMATS.md` | present | C12 |
| G13 | Posting (13) | `14-shorts/shorts.json`, `15-buffer/posts.json` | every post's `status` in `posts.json` is draft, scheduled, sent, or director (the director's own post); only the director posts | none |

At G7 the gate checker only sees that every row has a `take` object and that each billed supplier has its yes. The
take plan's own check (approach and supplier, lengths, sums of outputs, seconds and credits against the caps) is
`film-motion/scripts/check_take_plan.py`. Run it before asking C7. Suppliers `code`, `local` and `reuse` bill nothing.

Step 8 (code-made pieces) has no gate of its own: a code piece enters the rough cut only after film-code's
determinism and frame-hash check passes, which is a condition of G8.

## The skills sweep (G4, every variant)

`06-production/skills-map.json` must be current (`scripts/check_skills.py`, called by `check_gates.py`): every
shot and the stages cut, review, finish, launch and shorts each mapped to a skill, a tool or reference of it that
exists, and an agent; every gap marked "no skill: new method" with what was searched and the director's yes; the
skills check recorded as passed; the treatment, the working treatment, the shot list and the shot inputs unchanged
since the sweep (their SHA-256 are in the map). Re-run `check_skills.py --map . --record` after a material change.
The procedure is `references/skills-sweep.md`.

## The package check (G4)

Folded in from film 7's model-book check, which held its offline book together:

- every local link and anchor in `06-production/MODEL-BOOK.md`, `SHOT-LIST.md`, `CAST-AND-PROPS.md`, and
  `pages/shot-list.html`, `pages/PRODUCTION.html` and `pages/spaces.html` (when it exists) resolves (Markdown anchors are heading
  slugs);
- `catalog.json` has `cast`, `props`, `sets` and `graphics`; ids are unique; every active entry has a size and a
  description; every set has four wall descriptions N, E, S, W; every graphics layer has a name and a placement;
- `MODEL-BOOK.md` equals what `build_model_book.py` gives (not stale, not hand-edited) and has an article for every
  active entry;
- every shot of `SHOT-LIST.md` has a row in `shot-inputs.json` with the same frames, and no row is extra; every row
  has a `post` note (an empty string when nothing is drawn in post);
- every shot has a card in `06-production/pages/PRODUCTION.html` (an element id that contains the shot id);
- `attachments.py` requires no retired or unknown id, no measuring sheet, no `-pick2.` or `-post-proof`
  file, no story name or measuring-sheet id in a prompt, place before cast before look before props.

## Blockouts at G4, the camera gate before first frames

Blockouts are part of the package for every film with locations (film-blockout). At G4 the checker wants every
active catalog set that has shots to be listed in the `sets` of a location file
`06-production/blockouts/<L##>/<L##>.json`, or to carry `"noBlockout": "<reason>"` in the catalog (a one-shot insert
with no room around it, said in its location bible too), and, once any location exists, the camera review page
`06-production/pages/locations.html`.

The director approves each camera on that page; that approval is the gate before first frames, inside the C5 to C6
stretch. Run it per batch, before delivering the cards to the director.

```bash
python3 "$SKILLS/film-project/scripts/check_gates.py" . --before-frames H010 H020 H030
```

It exits 1 unless G0 to G5 pass and film-blockout's `check_cameras.py --ids <those shots>` passes: every shot whose
set has a blockout has a camera with verdict `right` whose `cameraApproved` equals the camera in the file, its
question answered, a guide render made from the current scene, no `sameCameraAs` that differs, and (`--cards`) a
still card that names the guide render. G6 runs the camera check over every shot. G7 runs it with `--cards` over
every shot before any video take: an Omni ingredients card lists the guide last in `take.inputs` (director, 13 Dec
2026: "check the perspective and scales, seems that those lack the mockups"). Only the director waives a guide, with
`"guideWaived": "<his words, date>"` on the row. `check_gates.py` finds the script in `project.json` `blockout.scripts`, then
`src/blockouts/`, then the film-blockout skill installed beside film-project; a film with blockouts and no script
fails the gate. Record the pass in the batch task.

Review `06-production/reviews/BOOK-REVIEW.md` for contradictions and omissions before sheets.
If the director chooses ingredients only, set `stillPlanned: false` for those shots. At G6
document the approved exception in a frame review and retain camera checks; the guide then goes on the video card. Do not invent
a first frame to satisfy a file check. Inspect wall views, all dimensions and picks manually.

## Spending at the gates

Follow `film-director/references/spending.md` under “Where each yes is asked”.
Record approvals in `DECISIONS.md` and `project.json`. G7 reads supplier flags only.
Check individual job approvals separately. The supplier flag alone cannot confirm what the director agreed to.

## Variants

| Gate | Code-only film (film 5) | Documentary |
|---|---|---|
| G1 | `02-treatment/treatment.md` (and `01-song/SONG.md` when sung) | `02-treatment/treatment.md` (and `01-song/SONG.md` when sung) |
| G2 | the master | "Sound approved": the narration or score file, hashed |
| G3 | as above | `05-research/RESEARCH.md`, `04-archive/SOURCES.md` (`03-review/analysis/CUES.md` when sung) |
| G4 | `06-production/SHOT-LIST.md`, `06-production/cast/README.md`, `06-production/tasks/CODEX-BUILD-BRIEF.md`, the faces/look decision | faces or look decision and `06-production/shots.json`: each row needs provenance. The checker needs a label for generated B-roll or reconstruction and a `sourceId` for real material (a drawn `graphic` checks each dated fact instead); with `generatedShots` also `catalog.json` and `shot-inputs.json` |
| G5 | Build brief and data: `codePieces` registered | sheets, only when `generatedShots` is true |
| G6 | First sequence built and reviewed: a `10-code/<piece>/review.md` | first frames, only when `generatedShots` is true |
| G7 | Full build: every code piece's determinism record | take plan, only when `generatedShots` is true |
| G8 to G13 | as above (no Topaz: code renders natively at the master size) | as above |

## Using the checker from other tools

```bash
python3 "$SKILLS/film-project/scripts/check_layout.py" .                # the folder standard alone (exit 1 on a violation)
python3 "$SKILLS/film-project/scripts/check_gates.py" .                 # report (runs the layout check)
python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G4    # exit 1 unless G0 to G4 pass
python3 "$SKILLS/film-project/scripts/check_gates.py" . --before-frames H010 H020   # the camera gate before a batch
python3 "$SKILLS/film-project/scripts/check_gates.py" . --json          # for a page or another script
python3 "$SKILLS/film-project/scripts/check_gates.py" . --record        # store pass dates in project.json
```

`--record` only adds dates; it never clears one. A gate that later fails (a sheet replaced without a new hash) shows
as open again in the report, whatever date is recorded.
