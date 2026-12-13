---
name: film-blockout
description: "Build measured 3D locations from a film's set and shot data. Plan cameras, people and props, prepare a live camera review, apply the director's exported choices, check approvals and produce layout words and guides for still cards. Use when a room changes between shots, a camera cannot see the action, or a first-frame batch needs a camera check."
---

# Plan locations and cameras

On film 7, 33 of 90 first frames failed on geometry. A chair went into a wall and a
monitor changed position between shots. Test each view in a measured scene before asking
the director for first frames.

Folders: follow `film-project/references/layout.md` sections 2 and 9. Work in
`06-production/blockouts/` with one `L##/` per location. Run commands from the film root.
Here `scripts/` means this skill's scripts and `SKILLS` is the parent of the skill folders.
For a pinned copy keep the whole script tree in `src/blockouts/`. Read
[the formats](references/schema.md) for paths, fields and overrides.

## 1. When to block out

Group sets from the catalog and location books during step 4. For the G4 package, the
single-insert exception and the camera gate use `film-project/references/gates.md`,
“Blockouts at G4, the camera gate before first frames”. C5 camera review can start alongside
C4. Approval of the book alone says nothing about a particular angle.

## 2. Build a location

1. Copy [the geometry](templates/L00.json) and [the shot list](templates/cameras.json)
   to `L01/L01.json` and `L01/cameras.json` under `06-production/blockouts/`. Set matching location and set ids. To migrate a one-file scene use
   `python3 scripts/split_scene.py SCENE.json --blockouts 06-production/blockouts --as L01 --dry-run`.
   Check the mapping before repeating without `--dry-run`.
2. Follow [location rules](references/rules.md) sections 1 to 4 and 7 to 10 for the origin,
   openings, lenses, props, marks, picture sides and exterior setups. Match the active
   catalog and `06-production/shot-inputs.json`. For an impossible view, offer a variant
   such as `S070-ALT` with one question. Record each unmeasured dimension.
3. Write short choices from the question in `06-production/blockouts/review-choices.json`
   using [the template](templates/review-choices.json). Keep variants together.

## 3. Workflow

**Browser work, checked 12 Dec 2026.** The lead builds and renders pages, runs browser
checks and inspects screenshots outside the sandbox. A sandboxed agent prepares the
scene data, runs file checks and hands off the list of views. Never launch a browser there. The Python
scripts need only python3; rendering and the review check need Node 18+, `playwright-core` (`scripts/package.json`)
and Chromium, with Pillow optional (`references/review-page.md`). Where there is no shell, the rules, the schema and
the prompt shape still apply by hand.

```bash
python3 scripts/build_page.py . --check
bash scripts/blockout.sh render --check
```

The first command checks scene and choice data and the vendored library. The second
checks existing guides, cards and scene hashes without rendering. On a new scene expect
missing files. Follow [the review page](references/review-page.md) for the lead's render,
visual checks, interactive review and Export. Keep the original
`film-blockout-review/1` JSON in `06-production/reviews/`.

```bash
python3 scripts/apply_review.py 06-production/reviews/LOCATIONS-20261212-1030.json . --dry-run
python3 scripts/apply_review.py 06-production/reviews/LOCATIONS-20261212-1030.json . --no-render --no-page
```

Use the real export name. Inspect the preview first. The second command applies the
review to `cameras.json`, keeping history. Read `LOCATIONS-*-applied.md` and complete
the six-column record in `DECISIONS.md` from the actual question and answer. Resolve
another-angle choices with the director. Have the lead render changes and rebuild before
checking the batch. Default apply without these flags can launch a browser.

## 4. The gate

```bash
python3 scripts/check_cameras.py . --ids S010 --json
python3 scripts/codex_lines.py . S010 --write
python3 "$SKILLS/film-project/scripts/check_gates.py" . --before-frames S010
```

Replace S010 with the batch ids. The last command must pass G0 through G5 and
the batch camera check with `--cards`: the still card names the guide render. Record the pass in the task. At G6 the camera check covers
all shots on the generated route. A shot without a blockout warns unless `--require-all`
is set. `--no-renders` is diagnostic only.

A covered shot needs a camera, a current `right` verdict, an answer or note for each question and a fresh
guide, whether it gets a first frame or Omni ingredients, and with `--cards` its card attaches the guide
(director, 13 Dec 2026). At G7 `check_gates.py` runs it with `--cards` over every shot, and film-flow's
`make_flow_cards.py` over every paid card. Only the director waives a guide: `"guideWaived": "<his words,
date>"` on the row. Duplicate
ids and mismatched shared cameras block the batch. A still made without an approved camera is not
reviewed. The layout words come from `layout.json`, never retyped or restated from memory. Rendering is
deterministic, so a guide that differs is stale, not noise: render again. For `stillPlanned: false` the gate
skips approval and render checks. Keep the camera for layout review. See
[the handoff](references/codex-lines.md) for the two routes and [lessons](references/lessons.md)
for failure cases. Run `film-project/scripts/check_layout.py` before handoff.

## 5. Coded films

Agree on who stands where, why each move happens and what the camera sees before building.
A coded set can reuse the scene ids, swap in dressed assets and use `cameras.json` as
the base for timed moves. The stock viewer shows the blockout only, and its SwiftShader renders are for review, not
for the film (untested on a code film as of 30 Nov 2026). Keep animation keys
in film data. For frame checks, determinism and native output use `film-code` sections
3 to 7. A pose that clears a desk at each end can still pass through it in motion.
