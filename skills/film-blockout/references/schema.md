# Blockout formats

Two source files per location, plus generated outputs and review data. Every number is in metres unless it says otherwise. Fields marked
"(page)" only change the drawing. The renderer is forgiving: a missing optional field takes the default named here,
and a misspelt field is silently ignored, so read the card after every edit.

## 1. Geometry: `06-production/blockouts/<L##>/<L##>.json`, schema `film-blockout/1`

### Top level

| Field | Meaning |
|---|---|
| `schema` | `"film-blockout/1"`. Convert legacy one-file scenes with `scripts/split_scene.py`. |
| `location` | The location id, equal to the folder name (`L03`) |
| `sets` | The catalog set ids this location stands for (`["PASSAGE", "FREIGHT", "CAB"]`); `check_cameras.py` uses it to know which shots need a camera here |
| `set` | Optional display id shown on plans and cards (defaults to `location`) |
| `name` | Display name |
| `catalog` | `{dims: [x, y, z], ref, sheet}`: which catalog entry and set sheet it was built from |
| `units`, `axes`, `north`, `facing` | `"m"`, `{x: "east", y: "north", z: "up"}`, `"+y"`, the compass convention in words |
| `origin`, `originShort` | The origin in words, long and short (the short one is printed on plans) |
| `light` | `{key: [dx, dy, dz], centre: [x, y, z]}`: direction and aim of the one shadow-casting key light |
| `planBounds` | `[minX, minY, maxX, maxY]`: plan crop; needed when `rooms` is empty |
| `exterior` | `{ground: colour}`: a 200 m ground plane for exteriors |
| `rooms` | Array, below (may be empty: an exterior built only from objects) |
| `objects` | Array, below |
| `setups` | `{SU##: {props: {ID: overrides}}}`: prop and opening positions per setup |
| `assumptions` | Every number nobody wrote down, one line each |

### Rooms

`id`, `label`, `x: [x0, x1]`, `y: [y0, y1]` (inside faces), `h` (ceiling height), `wall` (colour), `walls`
(`{N|E|S|W: colour}` per side), `floor`, `skirting`, `wallThickness` (default 0.12), `omit` (sides with no wall:
shared with another room, glass partition built as an opening, open side), `ceiling: false` (exteriors and open
sets), `ceilingColor`, `planFill` (page), `openings`, `book`, `assumed`.

### Openings (inside a room)

| Field | Meaning |
|---|---|
| `id`, `tag`, `label` | Id; short plan tag (`D1`, `W2`); description |
| `side` | `N`, `E`, `S` or `W`: the wall of its room |
| `kind` | `door`, `doubledoor`, `window`, `glass` (a glazed partition), `opening` (a doorway with no leaf), `shutter` |
| `from`, `to` | Extent along the wall: x for N and S walls, y for E and W walls |
| `z` | `[bottom, top]`: sill and head for a window, floor and head for a door |
| `hinge` | `from` or `to` (doors) |
| `open` | Swing angle in degrees, into the room (default 0, closed) |
| `leverZ`, `lever: false` | Lever height (default 0.98) or no lever |
| `casing`, `casingColor`, `color` | Door casing width (default 0.08) and colours |
| `vision` | A vision panel in the leaf |
| `blinds` | Windows: fraction of the height covered (`true` = 0.35) |
| `mullions`, `mullionWidth`, `transom`, `frame` | Glass: mullion positions along the wall, width (0.06), transom height, frame colour |
| `shutterBottom`, `housing` | Shutter: bottom rail height (raised = top of the opening), housing depth (0.3) |
| `book`, `assumed` | What the book says; what was added |

### Objects

| Field | Meaning |
|---|---|
| `id`, `tag`, `label` | `tag` appears on the plan; `label` in the words and tooltips |
| `kind` | `box` (default), `cyl`, `dome`, `light` (emissive, dashed on the plan), `mark` (plan only, never built), or a preset that builds detail from `size`: `desk` (top and legs, or `panel: true`), `chair` (`seat`, `back` heights), `locker`, `radiator`, `crt` (`screenCentre`), `cradle` (`displayYaw`) |
| `pos` | Centre of the base `[x, y, z]` |
| `size` | `[sx, sy, sz]` before rotation (sx across the front, sy front to back) |
| `yaw` | Compass direction the front faces |
| `color` | A colour name (`wall`, `tile`, `floor`, `wood`, `honey`, `steel`, `graphite`, `black`, `glass`, `screen`, `white`, `beige`, `paper`, `red`, `ivory`, `silver`, `kraft`, `green`, `orange`, ...) or `#hex` |
| `parts` | `[{shape: box|cyl|dome, at: [x, y, z], size, color, yaw, noEdges}]` in the object's own frame: any film prop that has no preset |
| `only` | Shown only in these shots |
| `hidden` | Not built (usually set per setup or shot) |
| `say: false`, `plan: false` | Left out of the words, or of the plan |
| `emissive`, `glass` | Material switches |
| `tagAt` | Plan label offset `[dx, dy]` (page) |
| `book`, `assumed` | Provenance of the numbers |

### Setups

`setups.SU04.props` maps an object or opening id to overrides (`pos`, `yaw`, `open`, `shutterBottom`, `hidden`).
A shot inherits its setup's overrides, then applies its own `props` on top.

## 2. Cameras: `06-production/blockouts/<L##>/cameras.json`, schema `film-blockout-cameras/1`

`{schema, location, shots: [...]}`. One entry per shot id; a variant adds a suffix (`S070-ALT`, `S080-PHOTO`): its
first frame and shot-list row are the base id's, and a shot and its `-ALT` share one answer on the page.

| Field | Meaning |
|---|---|
| `id` | Shot id |
| `setup` | `SU##` |
| `camGroup` | Colours the cone on the all-cameras plan (page) |
| `brief` | The camera and action line from `shot-inputs.json` |
| `notes` | What the blockout shows and why the camera stands there |
| `decision` | The question the director answers before the still (omit when there is none) |
| `camera` | `{pos: [x, y, z], target: [x, y, z], focal, roll, up}`: `target` is the point at frame centre; `focal` in mm on a 36 mm wide 16:9 frame (hfov = 2 atan(18 / focal)); `roll` in degrees after aiming; `up` only for straight-down cameras, where aiming alone is undefined |
| `sameCameraAs` | This shot repeats that shot's camera exactly (checked; prompt lines make it wait for that shot) |
| `props` | Per-shot overrides, with the reason in `notes` |
| `people` | Below |
| `planLabel`, `labelOffset`, `coneLength` | Plan aids (page) |
| `review` | Written by `apply_review.py`: `{verdict, answer, note, camera: "director" or "blockout", export, exported, markedAt, applied, cameraApproved}` |
| `history` | Written by `apply_review.py`: earlier cameras and reviews, `{at, camera, replacedBy}` or `{at, review}` |

### People

| Field | Meaning |
|---|---|
| `id`, `tag`, `label` | Catalog cast id (`C02`, `X02-3`), plan tag, words label (a role, never a story name in a prompt) |
| `h`, `shoulders` | Height and shoulder width from the catalog |
| `feet` | `[x, y]`; for a seated person, the point under the hips |
| `z` | Raises the whole figure (steps, a platform) |
| `facing` | Compass degrees |
| `pose` | `stand`, `sit`, `walk`, `run`, `lean`, `crouch` |
| `lean` | Torso lean in degrees (default 28 for `lean`, 12 for `run`) |
| `stride` | `R` or `L`: the leading leg in walk and run |
| `seat` | Seat height (default 0.46) |
| `headTurn`, `headTilt` | Degrees |
| `headwear` | `helmet` or `cap` |
| `arms` | `{R, L}`: a preset (`down`, `forward`, `reach`, `up`, `bent`, `desk`, `hold`, `wave`, `hip`, `pin`, `runF`, `runB`) or `[shoulderDeg, elbowDeg]` (shoulder pitch forward positive, elbow bend forward positive) |

The mannequin is capsules for limbs, a box torso, a head with a nose block (so the facing reads), and hand spheres
(red-brown right, blue left on the card). Proportions are fixed fractions of `h`.

## 3. Generated: `06-production/blockouts/out/<L##>/` (git-ignored, `render.mjs`)

- `plan.png`: the plan with every camera of the location and a legend of tags.
- `<ID>-guide.png`: 1280 x 720, clean. Available for a still composition guide. See [codex-lines.md](codex-lines.md) section 2.
- `<ID>-card.png`: for the director only: title line, brief, single-camera plan with people, labelled view, the
  question, the first 18 layout lines.
- `layout.json`: `{_about, <ID>: {shot, camera (+ yaw, pitch, hfov, vfov), items: [{id, label, u, v, heightFrac,
  dist, cut, where}], people: [{id, label, feet, facing, pose, show, hands, dist, inFrame, u, heightFrac, where,
  cut}], words, brief, notes, decision, setup, sceneHash}}`. `u` and `v` are frame fractions from the left and top.
- `SHOTS.md`: per shot the brief, notes, question, guide and card paths and the words.

`sceneHash`: the first 16 hex of SHA-256 over canonical JSON (sorted keys, no spaces, numbers as JavaScript writes
them) of the geometry without `shots`, a newline, and the shot without `review` and `history`. `render.mjs`,
`check_cameras.py` and `codex_lines.py` compute it the same way. A verdict changes nothing in it; a moved camera or
a moved wall does.

How the words are computed: the projected bounding box centre gives the picture side (under 0.2 "picture left
edge", under 0.4 "picture left", to 0.6 "centre", to 0.8 "right", above "right edge") and third; "cut by the frame
edge" when the box leaves the frame. For a person, the facing vector against the direction to the camera gives
"faces the camera" (dot above 0.82), "back to the camera" (below -0.82), "three-quarter front" (above 0.3),
"profile" (0.3 to -0.3) or "three-quarter back", and the cross product says which side the camera sees. The hands
line projects two points 25 cm either side of the shoulders: "anatomical RIGHT on picture LEFT/RIGHT"; in profile,
or when the two points land within 0.5 percent of the frame width of each other, "hands overlap in depth,
anatomical RIGHT (or LEFT) nearer the camera". Occlusion is not computed.

## 4. The review export, schema `film-blockout-review/1`

```json
{
  "schema": "film-blockout-review/1",
  "page": "locations.html",
  "built": "2026-11-30T21:10:00Z",
  "pageBuilt": "2026-11-30 13:10 PT",
  "exported": "2026-11-30T22:41:07Z",
  "shots": [
    {
      "shot": "S070", "set": "L01",
      "verdict": "wrong",
      "answer": { "id": "S070-ALT", "label": "Use S070-ALT, the north-east corner" },
      "note": "Lower, and keep the door in.",
      "camera": { "pos": [6.10, 6.95, 2.20], "target": [2.60, 2.60, 0.90], "focal": 18, "roll": 0 },
      "cameraFrom": { "pos": [2.45, 7.06, 1.6], "target": [2.8, 3.08, -0.02], "focal": 16 },
      "at": "2026-11-30T22:39:51Z"
    }
  ]
}
```

- Shots with something set are listed, and every shot whose question has a pre-ticked default (its answer
  carries `byDefault: true`); `apply_review.py` skips a shot that carries only that default. `verdict`: `"right"`, `"wrong"` or `null`. `answer`: `{id, label}` or
  `null`. `note`: trimmed text. `set` is the location id.
- `camera`: only when the director saved one; metres to 0.01, roll to 0.1 degree, focal in whole mm, `up` (3
  decimals) only for straight-down cameras.
- `cameraFrom`: the scene camera when the page was built, on every listed shot. `apply_review.py` refuses a shot
  whose `cameraFrom` no longer matches the file (2 mm, 0.5 mm focal, 0.05 degree roll).
- Keep the original in `06-production/reviews/`. Imports use `LOCATIONS-YYYYMMDD-HHMM.json` with a suffix if two exports share a minute.

## 5. Quick answers: `06-production/blockouts/review-choices.json`

`{"_about": "...", "S070": [{"id": "keep", "label": "Keep S070, from above"}, {"id": "S070-ALT", "label": "..."}]}`.
Mark the recommended answer `"default": true`: it shows pre-ticked and an unanswered question exports it
with `"byDefault": true`. At most 8 per shot (the page adds "Other (write a note)"); a shot and its `-ALT` get the same list. An `id` that is
another shot id means "use that camera". It does not approve the old view. The
`other` choice needs an actual note to answer a question.

## 6. Per-film settings: `project.json` "blockout"

Optional: `{"title": "<page title>", "storageKey": "<film>-blockout-review-v1", "exportPrefix": "<film>-blockout-review",
"priorLabel": "first frames"}`. Defaults come from the project's `title` and `slug`. Change `storageKey` only with
a reason: the director's unsaved marks live under it in the browser. `"scripts": "src/blockouts"` names a pinned copy
of this skill's `scripts/` for film-project's `check_gates.py` (it otherwise looks in `src/blockouts/`, then for
film-blockout installed beside film-project).

A catalog set with shots and no blockout carries `"noBlockout": "<reason>"` (a one-shot insert with no room around
it); film-project's G4 check fails on a set with shots that neither a location's `sets` lists nor this field
excuses.
