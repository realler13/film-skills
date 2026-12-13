# The continuity bible and the prop sheets

Film 3's recurring errors included swapped marks, missing props, light running backwards and
layouts changing across angles. Film 4 used one data source for the written bible, checks and
prompts. Build `06-production/continuity/BIBLE.md` from that data.

## What the bible holds

| Section | Entries | Example of an entry |
|---|---|---|
| Places | each room with a fixed layout: what is on which wall, where the door and window are, which side the camera works from | `PL-SHOW`: showroom; wall of sets on the back wall, counter camera-left, door camera-right |
| Light | one line per story hour; the film's day runs one way | `LT-3`: late afternoon, low sun through the door, long shadows toward the counter |
| Props | each object with its sheet, its count and its state per scene | `PR-RING`: plain band, right hand, ring finger, below the knuckle; one, always |
| Costume | per person and scene, word for word as pasted | `CO-A2`: scene 2 look |
| Blocking | who stands on which side in every two-shot; who holds what in which hand | `BL-07`: she is camera-left, the clerk camera-right |
| Reflections and lettering | what mirrors and glass may show; every surface that could grow text stays blank | |
| Timeline | second by second: which place, light, props in which state | |

Rules:

- **Every entry has an id.** Every still prompt and video prompt lists the ids it depends on; make the project builder reject
  missing or unknown IDs before releasing the card. Keep IDs in the data where they might become lettering.
- **The bible is the source of the wording.** A prop's description is written once, in its entry, and pasted. No
  prompt describes the prop in its own words.
- **Counts and states are explicit**: "one remote, in her right hand", "the tub is closed until scene 4". Video
  models invent second objects (a remote in each hand, a second tub); a count in the text is what a reviewer checks
  against.
- **Separate object state from location.** Give a changed state its own ID when appearance changes,
  for example a pair of joined chopsticks. Use `locations.md`, “Fixed props and window views”,
  for the per-view audit. Use `canon.md` section 2 for visible sides.

## One sheet per prop

Four objects on a counter as a single reference led to mixed-up edits. A television changed
proportions across close-ups. Eight of nineteen fixes were for the screens alone.

Use `templates/prop-sheet-prompt.md`. Start with the existing approved image when available.
Record the proportions against a known hand or surface and save by ID. Compare all earlier shots
showing a newly documented prop to its sheet. For repair attach the faulty still first and the
isolated prop second. See `film-stills/references/hands-and-props.md`, “The props continuity check”.

## Forbidden pairs

Until two incompatible sheets agree, register both paths in `templates/props-bible.md.tmpl` and
store a JSON list of pairs in `06-production/never-together.json`, for example

```json
[["07-sheets/out/props/HELMET.png", "07-sheets/out/cast/X02-1.png"]]
```

Three shots combined a smooth helmet and the guards' different helmets. The director chose the
cast sheets. Rebuild the rejected reference before removing a pair. Apply the same test to incompatible
crops. Never-attach and superseded entries also need the catalog flags in `bibles.md`, “Catalog state”.
For commands see `bibles.md`, “Find affected shots”.

## A backup wardrobe

Where the story allows more than one costume, prepare an approved alternate look (`-alt`) in advance.
Film 4 risked losing a shot with no replacement. Show the alternatives together before the run.
A refusal is a stop. Use `real-people.md`, “What follows from them”, before considering any change.

## Lettered props: a registry (film 4)

Props that carry words (cassettes, labels, a deck's lid, a price tag, a shop card) are lettered in the graphics pass
(`film-graphics` section 5), but what each one says is continuity, and it lives here.

- **One title per physical object, unique in the film, the same in every shot.** The director: "the names on tapes
  should not repeat, and we need consistency across all the shots". A hand-kept registry (one row per object: id,
  title, the shots and slots it appears in) supplies the readable table. Have the project check fail on a repeated title
  (compared without case, spaces or punctuation), on a prop that types its own text instead of naming a registry
  row, and on a registered object seen in no shot.
- **One artwork per object for the whole film**: the label never changes inside a shot ("the VHS label changes
  within the one shot; not good") or between shots ("the words need to be consistent for this vcr"). One price, in
  one place ("there must be ONE price, on the TOP label only").
- **Story logic decides**: a tape ejected and put back keeps its title in the rack.
- **The handwriting matches a reference image the director gives** ("Use exactly this"), and a reviewer judges it against
  that image for weight and size, not only for legibility: a thin pen line beside the reference's heavy marker was
  a finding.
- **Every visible object carries its words, or a written reason** in the props inventory; a prop left blank invites
  the question of what it is for.
