# Scale: one floor for everyone, and a sheet that is only for measuring

An image model has no idea how tall anyone is. Without a written scale, a lead is a head taller in one shot than the
next, a prop doubles in size in a close-up, and a doorway fits a cart in one frame and not in the next. Film 7
fixed this with one scale file, a size line in every catalog entry, measured props and one paired height
study that was never fed to a generator.

## `06-production/cast/SCALE.md`

One table per group, everyone standing in flat shoes on the same floor (template `templates/SCALE.md.tmpl`):

| Role | Height | Shoulder breadth | Build | Eye / elbow |
| --- | ---: | ---: | --- | --- |
| Lead A (C01) | 162 | 37 | slight, compact | 152 / 100 |
| Lead B (C02) | 177 | 44 | medium, long forearms | 166 / 109 |

(Film 7's two leads.) Eye and elbow heights are given for the people who share frames at close range (leads and
officials); extras need only height, shoulders and build. Give each extra in a group a different height and build,
so a lineup reads as different people.

Below the tables, write the scale facts a reviewer can measure in a picture. Film 7's:

- "At the jamb [the lead's] hair meets the 162 cm mark. The scientist stands 15 cm taller with both shoes on the same
  floor."
- Hand sizes for close-ups: "Her hand from wrist crease to middle fingertip is 17.2 cm; use her 22 mm cuff and the
  14 cm takeaway bowl to judge close-ups."
- Clearances against props: "An adult visitor's elbow is above the cradle grip at 94 cm."
- What costumes add: "Helmets add about 4 cm, and a guard's armoured shoulder silhouette adds about 6 cm overall."

## The size line travels with the entry

Every cast catalog entry starts with the same size line the scale file gives (`162 cm tall · 37 cm across
shoulders · slight, compact`), and every cast turnaround prompt pastes it (`templates/sheet-prompt.md`, section 7).
Props carry design dimensions in their entry and in their sheet prompt (`43 × 16 × 3 cm`), sets carry `dims`. One
number, written once, pasted everywhere.

## The measuring sheet is never an input

Film 7 made one paired height study (`C06`): the two leads on one baseline, hands open and empty, the space between
them left free for a ruler. It is for people: a reviewer measures a still against it, the director sees the pair
together. It is never attached to an image or video job, for two reasons film 7 learned:

- **Numbers come back as lettering.** A ruler or height labels on an attached sheet reappear as text in the shot.
- **A generated ruler is wrong.** The first version's ruler skipped 70 (80, 60, 50 ...), so every label below 80
  was 10 cm off, and the heads reached about 188 and 175 against 177 and 162.

So the ruler is not generated: it is drawn and registered over the picture afterwards in code (film 7 had a small
script for it), labelled every 10 cm with nothing skipped, with short marks at each lead's height. Film 7's
attachment rules resolved the measuring sheet to the two individual lead sheets whenever a job named it, and
refused any prompt that told the artist to attach it. Mark the entry `"neverAttach": true` in the catalog (the flag
`film-project`'s attachment checker enforces) and "measurement only" in the character file.

## Ages on one scale

Give each adult age its own canon on the common scale. To align sheets, choose a baseline fraction of
the page for the reference height. One study used `0.62 × height / reference height`. Film 7's age variant (the security-director character twenty years younger) is a
separate catalog entry with its own sheet, and the drawing she measures in a photograph is a prop with its own
height (104 cm), drawn in post rather than generated.

## Walk the scale through the set

Before sheets, check that people and objects fit the places at the stated sizes. Film 7's transfer route gives the
cradle's size, the doorway and the lift car, then the margins ("At the doorway leave 0.49 m either side and 0.87 m
overhead"), and ends with a check order for every still: "wheel contact, grip to elbow, lid to ribs, monitor below
eye, doorway around the narrow end". A larger object in the foreground is plausible only if the clearances at the
threshold still read.

## Checks with numbers

- Two people in one frame: the height difference matches the scale (15 cm between film 7's leads), feet on the same
  floor.
- A close-up: the hand against its known size, the prop against the hand.
- A set: a door 0.90 × 2.05 m against a person; a room's width by its door and board.
- A face that must hold in a take: the eye distance floor (`drift-checks.md`, “Face size”).
