# Locations and the set audit

A door can change sides in a reverse angle, a room shrink or rain arrive early. Give reviewers a
measured plan, a named direction and a line of evidence for each shot.

## Build the location file

Under `06-production/locations/` index sets in `README.md` by master, dimensions and camera coverage.
Write `NN-<place>.md` per connected group with `templates/location-bible.md.tmpl`. Include the props
table, scale and wall-view links. Group every part of a journey that needs one geometry. Two facades
once looked identical until front and rear appeared together.

1. Draw a north-up plan in `plans/<SET>.svg` (one per catalog set, as `film-project` names it), one square per metre, for every space seen from multiple
   sides. Give width east-west, length north-south and ceiling height in metres (never "about", never feet). Name a floor corner
   as origin. Use x east and y north. Note missing dimensions as assumptions in the blockout.
2. Tabulate each element, its mark and what must survive the cut. Give opening limits, sill and head,
   door swing, hinge and lever, furniture footprint and height, glazing and ceiling fixtures.
   For example, put a door centre at x 3.15 m on the south wall with the lever 0.98 m above the floor.
   Convert the unrounded measurements from `scale.md`. Test people and props against clearances.
3. Register the director's chosen view as master for each wall when available. Record details left to
   right, for example peg, photo, door, monitor. Name shots sharing a camera and any prohibited
   reverse angle. List actor marks, distances and counts. Give an exterior its dimensions, four
   surroundings and a landmark joining each close view to its wide.
4. Record the story hour, light, season, weather and surface state. Wet glass before the first rain
   is a fault. Keep generated display surfaces and paper blank. Map each to its graphics layer by
   ID (`film-graphics/references/screens.md` section 1). A screen and a window need different inputs.
5. Follow `film-blockout/references/rules.md` sections 1 to 6 for scene data and camera approval.
   The scene controls geometry and the bible controls appearance. Resolve discrepancies together in
   the plan, catalog and rebuilt book. For a roomless one-shot insert give the reason here and in
   `noBlockout`. See `film-project/references/gates.md`, “Blockouts at G4”.

## Catalog and views

Name each view by the direction the lens looks. `WORK-S` looks south. A fixture fixed to the east
wall changes picture sides when the lens reverses. Give the camera's place and facing in compass words once, then place every object by viewer's left and right;
never give an object's side as a compass direction in the same prompt.
Keep the same wording for each catalog wall and its sheet panel. An example entry under `sets` follows.

```json
{
  "id": "LOBBY", "name": "Entry lobby", "kind": "sets",
  "size": "5 × 5 × 2.9 m", "dims": [5, 5, 2.9],
  "description": "Square lobby at the end of the corridor.",
  "walls": {
    "N": "Five blank status panels over a 0.75 m desk.",
    "E": "Steel double doors with two narrow windows into the lab.",
    "S": "Raised shutter over a 2.4 m opening into the corridor.",
    "W": "Two red lamps at 2.40 m and a plain locker."
  },
  "shots": ["S010", "S020"], "pending": true,
  "sheet": "07-sheets/out/sets/LOBBY.png", "sha256": null
}
```

Use `templates/set-sheet-prompt.md` for panel order, repairs and extracting the four files.
Compare every opening, fixture and adjoining edge to the plan. A lab measured just 3.7 to 4 m
by its door and board against the specified 6.4 m. Follow `SKILL.md` section 4 for a mismatch.
Retire competing looks. If a room is redressed, identify the base room and rewrite the wall lines
for the new dressing. Check screen counts, flags, brand badges and season across the sequence.

## Fixed props and window views

The director's 6 Dec 2026 decision distinguishes set fixtures from personal props and movable furniture.

- Register fixed objects by wall and mark. A lamp beside a clock stays there every time that view
  appears. Only furniture explicitly marked movable, such as chairs or beanbags, can move or be omitted.
  A carried phone follows its owner. A tight insert need not show the rest of the room.
- Register the view through each opening by scene. An opening bedroom may show morning sky, the
  return at night a night sky, a porthole the dim interior of the next room. Attach the appropriate
  view as an ingredient during generation. A shot that leaves the opening out of frame is fine.
- Before showing the cut, join each segment to its shot, set, view and scene. Compare required
  objects and views with the **actual** attachments on the kept take's card or job record.
  Inspect the frames too. A plausible picture once hid missing inputs. Record exceptions by framing.
- If evidence is missing, hold the segment. For a wrong or white window or a missing required prop,
  use a verified matching take or an approved framing that excludes the opening. Otherwise request
  a corrected card with the required ingredients. Never paint in the view afterwards.
