# Set sheet prompts: four wall views per set

One sheet per set, four panels, each the view the lens has when it looks toward one wall. The wall lines come from
the set's catalog entry (`walls.N`, `walls.E`, `walls.S`, `walls.W`) word for word, so the book and the sheet say the
same thing. See `references/locations.md`. Making, logging and reviewing the image belongs to `film-stills`.

Film 7's shape, run for every set in its model book (November 2026). Replace everything in `{{...}}`.

## A. The four-view sheet (film 7's shape)

Attach, in order: the location plate or earlier sheet whose architecture must be kept, if one exists; then any prop
sheet that stands on a wall (status panels, doors). With no picture yet, attach nothing.

```text
Wide 2-by-2 four-view photographic set continuity sheet, four separate EQUAL landscape panels divided only by thin straight lines, no words or legends. All four views depict ONE {{set name}}, design envelope {{W}} × {{L}} × {{H}} m. Top left: camera looks NORTH: {{walls.N}}. Top right: camera looks EAST: {{walls.E}}. Bottom left: camera looks SOUTH: {{walls.S}}. Bottom right: camera looks WEST: {{walls.W}}. Eye level fixed, one orthogonal direction per panel, no four copies of one picture; distinguish every elevation, carry repeated objects in appropriate adjacent edges. Preserve architecture from refs. Original film aesthetic, all screens blank and paperwork unprinted; no people or new doorways. {{One or two sentences from the description: what stays where, e.g. "Fixtures and openings stay on their assigned wall."}} {{Light and season line from the book.}} {{MEDIUM, e.g. "Photographic, natural colour." or "Use hand-drawn anime throughout."}}
```

For an exterior, replace "design envelope" with "exterior working envelope" and say "Four views describe the
surroundings at the actor marks."

## B. Repair one wall (an edit, one change)

Attach: first the set sheet (or the one wall file); second, if the repair copies an object, its prop sheet.

```text
Edit the first image. In the {{top left | top right | bottom left | bottom right}} panel only, where the camera looks {{NORTH | EAST | SOUTH | WEST}}: {{ONE change, pointing at what to match rather than sizing by ratio, e.g. "lower the guard desk to a low desk about 75 cm high, so a seated guard reads from the waist up"}}. Change nothing else: the other three panels, the light, the eye level and every other object stay exactly as they are. No people, no lettering, screens blank.
```

Point at a reference view instead of giving a ratio: a remake prompt that asked for a bar "three times as long"
forced the wrong shape, and one that said "windows on the right" rotated the room. Re-read every repair wording
against the book before it is sent.

## C. One wall view on its own (written for this skill; test on one wall first)

When a set needs a fifth angle, or one wall must be remade from the plan without disturbing the others.

```text
A single landscape photographic set reference of ONE {{set name}}, {{W}} × {{L}} × {{H}} m. The camera stands at eye level {{1.5}} m at the {{south}} side of the room and looks straight {{NORTH}}: {{walls.N}}. Viewer's left is {{west}}, viewer's right is {{east}}: {{what is at each edge, from the plan}}. One orthogonal view, level horizon, vertical lines upright. All screens blank and paperwork unprinted; no people, no new doorways, no lettering or logos. {{Light and season line.}} {{MEDIUM}}.
```

Attach the set sheet first so the new view keeps its architecture.

## Cut the sheet into four wall files

The quadrants are top left N, top right E, bottom left S, bottom right W. With ImageMagick (the crop order was checked
on a placeholder image; look at the four results at full size before using them):

```bash
cd 07-sheets/out/walls   # the set sheet pick is 07-sheets/out/sets/SET.png
magick ../sets/SET.png -crop 2x2@ +repage +adjoin SET-%d.png
mv SET-0.png SET-N.png; mv SET-1.png SET-E.png; mv SET-2.png SET-S.png; mv SET-3.png SET-W.png
```

If the divider lines show at the edges of a quadrant, trim them (for example `-shave 4x4` after `+repage`). A wall
file is cut again every time its sheet changes (first move the four old wall files to `07-sheets/out/prior/`,
keyed by SHA-256, as for any replaced pick); a wall is never repaired on its own and left out of the sheet.

## Accept only if

- [ ] four different elevations, one direction each, the same eye level
- [ ] every wall shows what its line says, and nothing it does not say (no people, no extra doorway, no second object)
- [ ] fixed elements agree across views where they meet a corner (a window on the east wall appears at the right
      edge of the north view, if the line says so)
- [ ] the plan's proportions hold: measure a door or a desk against the room
- [ ] screens blank, paper unprinted, no lettering, logos, flags or brand badges
- [ ] light, season and surface state as the book says (dry, if the book says dry)
- [ ] saved under the set's catalog id in `07-sheets/out/sets/`; the four wall files cut into `07-sheets/out/walls/`
      and named `<SET>-N/E/S/W`
