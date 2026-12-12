# Places are bibles too: the location bible and the set sheets

A place drifts exactly like a face: a door swaps sides, a room shrinks, a window moves to the other wall, rain
arrives early. A measured set stops that, because a reviewer can then say "the lever is on the wrong side" and a
prompt writer can say what the lens looks toward. Film 7 is the worked example: seven location groups
(`L01` to `L07`), 31 set entries in the catalog (30 active, one retired), four wall views each, 124 wall files.
Film 4 is the example of the same idea written as continuity data with camera positions
(`continuity-bible.md`).

## The files

- `06-production/locations/README.md`: an index table `Set | Master and dimensions | Coverage (setups)`, the rule for naming
  angles, and links to the props table, the scale file and the pages that show the wall views.
- `06-production/locations/NN-<place>.md`: one file per group of connected spaces (film 7: server and arena, the lab, negotiation,
  the transfer route, city cameras, evening streets, the seminar room). Template: `templates/location-bible.md.tmpl`.
- A plan drawing for any set that is seen from several sides: north up, one grid square per metre. Film 7 drew the
  lab as a small hand-written SVG (920 × 720 px, 70 px per metre) with walls, glazing, the desk, the door swing and
  the ceiling fixtures. A rough plan is enough; what matters is that two angles on the room cannot disagree.
- `06-production/locations/props.md`: the measured props table (`templates/props-bible.md.tmpl`).
- Catalog entries of kind `sets`, one per set, which the builders turn into the model book and the spaces page.

## What a set file holds

1. **Dimensions**: width, length, ceiling, with the axes named ("6.40 m east-west × 7.20 m north-south with a
   3.10 m ceiling").
2. **A coordinate origin and axes**: "Use the southwest workroom corner as (0,0), x increases east and y north."
3. **An element table** `Element | Mark in metres | What must survive a cut`. Film 7's lab rows: the north desk and
   board (x 2.00 to 4.40, top 0.75, board lower edge 1.22), the west glass partition, the east windows (sill 0.92),
   the staff door on the south wall (centre x 3.15, lever 0.98, top pencil mark 1.62), the monitor station, the bay
   behind the glass. The third column is the one reviewers use: "Clear glazing runs continuously from finished floor
   to the 3.10 m ceiling"; "Same peg and same photo through H630".
4. **Coverage**: which shots look which way, and which frames repeat a camera ("H070 sets the high corner looking
   toward the south staff door. Use that frame for H220, H230 and H560"). Say where a camera never goes ("never
   shoot through the other side of that door").
5. **Registration**: the still that is the **architectural master** of a wall, chosen by the director (film 7: one
   approved first frame was selected as the master of the lab door; its clean plate supplies the earlier shots), and
   the order of things along that wall read left to right ("metal peg, one framed archival photograph, height marks
   on the left oak casing, oak door with silver lever on the left and hinges on the right, then the silver-framed
   return TV").
6. **Fixtures with coordinates**: lamps, vents, anything on the ceiling that a reverse angle shows ("Two parallel
   120 × 14 cm opal fluorescent strips ... centres at (2.10, 3.60) and (4.30, 3.60) m").
7. **Light, time and weather**: one line for the whole film where possible. Film 7: one late-autumn evening, dry
   everywhere until a bead of water is added in post at one frame. Film 4: interiors only, no weather, light per
   story hour, the day never running backwards.
8. **Props by placement**: what stands where, with counts ("Two guards stand at separate panes, 0.40 m from glass";
   film 4's showroom ends with a counts line: 26 screens, 4 seats, 2 decks, 1 doorway, 1 lift, 0 windows).
9. **What is drawn in post**: every screen, panel and sheet of paper is blank glass or blank paper in generation;
   the letters, feeds and alarms are graphics layers placed by shot (`film-graphics`). The set file says which
   layer goes on which surface and names it from the graphics register.

Exteriors get the same treatment as a **working envelope**: overall size, the four views describing the
surroundings at the actor marks, and the features that tie a close-up to its wide ("On the outside route each cut
names a feature that ties the close-up to its wide").

## Angles are named by what the lens looks toward

"A board's direction belongs to the building. It changes sides in the picture when the camera turns around. Every
angle in the gallery is named by **what the lens looks toward**." So `WORK-S` is the view looking south, at the
south wall. In a still prompt, name the direction the lens looks and then say left and right as the viewer sees
them for that camera. Film 4 kept compass words in the bible only and wrote every prompt in viewer's left and right
for a named camera position (`CAM-W`, `CAM-B`); either works, as long as one prompt never mixes the two without
saying so.

## The set in the catalog

```json
{"id": "SECHALL", "name": "Union security lobby", "kind": "sets", "size": "5 × 5 × 2.9 m", "dims": [5, 5, 2.9],
 "walls": {"N": "Security post: row of five blank square status panels at 2.10 m above a 75 cm-high graphite guard desk, red strobe beacon above the row",
           "E": "Grey steel security double doors to the lab wing, two narrow wired-glass vision panels, small blank lock lamp above",
           "S": "Raised shutter over a 2.4 m opening into the separate long internal corridor",
           "W": "Pale tiled wall with two red beacons at 2.40 m and one plain grey locker"},
 "shots": ["H320", "H330", "H340", "H350", "H445", "H513", "H516", "H596"],
 "description": "Square security lobby at the end of the separate long internal corridor. ..."}
```

(Film 7's entry, the source field left out.) Every set entry has `dims`, all four `walls`, the `shots` that use it
and a description. Each wall line is what the set sheet prompt says for that panel, so the book and the sheet are
written from the same words.

## One sheet per set, four wall views

Film 7 made each set as one 2-by-2 sheet: top left the camera looks north, top right east, bottom left south,
bottom right west. The four quadrants were then cut into `07-sheets/out/walls/<SET>-N`, `-E`, `-S`, `-W`, and a shot attaches
the one wall its lens looks toward, first in the attachment order (place, character sheet, look sheet, props). A
fault in a wall is a fault in the sheet, so a wall is repaired as an edit of the sheet or of that quadrant and the
four files are cut again (the old four go to `07-sheets/out/prior/` first). The prompt shape and the cut: `templates/set-sheet-prompt.md`.

Rules from film 7's set sheets:

- **One orthogonal direction per panel at a fixed eye level**, and four different elevations, never four copies of
  one picture.
- **Nothing the wall line does not say.** A wall view that draws a crowd, a card or a second object is copied into
  every frame made from it. No people and no new doorways on a set sheet.
- **Screens blank and paper unprinted**, on every wall.
- **Hold the plan.** Film 7's lab plates measured 3.7 to 4.0 m wide by door and board scale, against 6.40 m in the
  plan. Either remake the plate or change the plan, and write which in the decisions.
- **One look per place.** The cradle bay existed as an industrial concrete hall in some pictures and a clean white
  room in others; every still that used the wrong one went back. Choose one and retire the other files.
- **A place reused is said to be reused.** Film 7's hearing is the negotiation room re-dressed; its wall lines had to
  be rewritten for the new dressing rather than copied.

## Faults to look for in a location review

- A door or a lever on the wrong side in some stills (film 7: the lab door flipped in a run of stills while the
  book, the plate and the wall view agreed).
- Two looks for one place, or two places that should differ drawn alike (film 7: a shot meant for one side's
  eight-monitor room showed the other side's six-screen room).
- Real-world look-alikes: flags, signal-flag patterns, brand badges on screens and cars.
- Weather and season drift: wet glass before the rain, bare winter trees beside summer leaves. One global line in
  the book, and a check in every review.
- Sizes that do not fit the people: walk the scale file through the doorways and clearances (`scale.md`).

## Blockouts

A location that many shots use also gets a blockout in `06-production/blockouts/<L##>/`: a three.js scene built to
the plan's measurements (`<L##>.json`), one camera per shot (`cameras.json`), renders in
`06-production/blockouts/out/`. The director approves each camera on the interactive review page before any still;
the guide render is attached after the place sheet; the prompt gives the positions in words. The location bible
stays the source for what a place looks like; the blockout is the source for its geometry, and when they disagree
the bible and the catalog are corrected in the same commit. `film-blockout` holds the rules, the schema, the
scripts and the gate.

What the bible owes the blockout, so the scene file is typed from it and not guessed:

- **Metres throughout**, with the origin named as a corner at finished floor level and the axes x east, y north.
  A number the bible does not give becomes an `assumed` line in the scene; fewer assumptions means a better bible.
- **The element table's marks are the scene's coordinates**: openings with their wall, extent along it, sill and
  head; furniture with its footprint and height; fixtures a reverse angle shows.
- **The four wall views agree with the scene.** Read each wall line against the blockout camera looking that way:
  the same openings in the same order left to right, the same furniture against that wall. Film 7's crossing showed
  the same facade on both sides until front and rear were placed in one frame; one location `L##` holds every set
  that is one journey.
- **Sizes from the catalog, unrounded** (a 42 x 42 x 41 cm CRT, a 177 cm man), so people and props in the scene are
  the sizes the sheets will be judged against.
- **A one-shot insert with no room around it** is the only set without a blockout: say so in its bible entry and
  give the catalog entry `"noBlockout": "<reason>"` (film-project's G4 check reads it).
