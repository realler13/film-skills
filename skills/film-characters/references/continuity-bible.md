# The continuity bible and the prop sheets

The rules file holds a small film. A film with several rooms, a dozen props and more than one person needs its
continuity written down as data before the first prompt, because an image model keeps nothing between pictures and
a video model morphs whatever differs between two of them.

Worked examples: film 3's reviews kept finding the same faults (marks on the wrong side, props drifting, light
going backwards, room layouts that disagreed between angles, end frames that changed more than one thing, signage
appearing by itself). Film 4 opened its manual with that list and wrote a bible first.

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

- **Every entry has an id.** Every still prompt and video prompt lists the ids it depends on; the generator refuses
  a prompt that cites none, or cites one that does not exist.
- **The bible is the source of the wording.** A prop's description is written once, in its entry, and pasted. No
  prompt describes the prop in its own words.
- **Counts and states are explicit**: "one remote, in her right hand", "the tub is closed until scene 4". Video
  models invent second objects (a remote in each hand, a second tub); a count in the text is what a reviewer checks
  against.
- **Sides are stated for every framing** a mark or prop appears in: face-on, each profile, from behind, in a mirror.
- **Layouts are drawn once** (a plan view, even a rough one) so two angles on a room cannot disagree.

## One sheet per prop

The rule, and what broke without it: a single picture of four props on one counter was the only reference for all
four. Edits that attached it mixed the props up, and the wall televisions, which had no sheet showing one set alone,
came out in different proportions in close-ups. A props check later found eight television faults among nineteen
fixes on seventeen stills.

How each sheet is made (`templates/prop-sheet-prompt.md`):

1. **Cut it out of the picture where it already exists**, so the sheet is the same object the stills already show.
   Only invent a new sheet when no picture exists.
2. **One prop, alone, on plain grey.** No hand, no counter, no second object, no lettering unless the lettering is
   part of the prop and will be drawn in code.
3. **Two views side by side**: front and three-quarter. Accept the sheet only if both views are the same object:
   count buttons, legs, vents, ports; compare outline and proportions first, then parts.
4. **Name it by its bible id** (`07-sheets/out/props/PR-TV-WALL.png`), and record its proportions in the entry (a screen's aspect ratio,
   a remote's length against a hand).
5. **Attach it second** in any edit that repairs the prop: the still first, the single-prop sheet second, "change
   only the <prop> so that it matches the second image; keep everything else exactly as it is" (`film-stills`).

A sheet made after stills have passed is run back over all of them: every still that shows the prop is cropped and
compared with the new sheet (`film-stills`, the props continuity check).

## When the sheet and the text disagree

Two separate rules, not to be read as one:

- **The image model follows the sheet over the text.** A canon that said "an eight-point star clip" travelled with a
  face sheet that drew five points in most panels; the image model drew five. A sentence in the prompt does not
  overrule an attached picture, so do not leave them disagreeing and expect the words to hold.
- **The book decides which one is right.** By default the book wins: the sheet is FIX or REDO and is redrawn to the
  text. Only when the director decides the picture is better (dated in the decisions) does the text change, first in
  the book and then in every prompt built from it (SKILL.md section "Books first, pictures second, and the book
  wins"). Telling reviewers to judge a count as a note is a third, temporary choice, written down as such.

## Two sheets of one object are never attached together

When two sheets show the same object differently, a job that attaches both gives the model two objects to choose
between, and it mixes them. Film 7's helmet prop sheet showed a smooth shell with two rivets per side; the guards'
cast turnarounds showed their own helmet. Three shots attached the cast sheets and the helmet sheet together. The
director made the cast sheets canon, and the helmet entry was rewritten to describe the cast sheets' helmet.

The rule: until one of the two is made canon and the other redrawn to match, the pair is listed as never attached
together (the props bible has the table, `templates/props-bible.md.tmpl`), and `scripts/book_stale.py --pairs`
refuses any shot that attaches both. The same holds for a superseded sheet beside its replacement, a measuring sheet
beside the sheets it measures (`scale.md`), and two cuts of one combined picture that disagree.

## Several versions of one character

When a film shows one character more than once (younger and older, a double, a sister who shares the face), give
each version a job, a prop, a costume and a posture of their own in the bible, and let those tell them apart. A
label drawn over the picture is not a substitute.

## A backup wardrobe

If a costume is one a video tool might refuse, make a second set of stills with a more modest cut before the takes
(`<id>-alt.png`) and show both on the board. The director of film 4: "let's try flow on both, if it refuses, then
we'll have a backup". A refusal is then a switch of file, not a new round of stills. Never alter an image to get it
past a filter.

## Lettered props: a registry (film 4)

Props that carry words (cassettes, labels, a deck's lid, a price tag, a shop card) are lettered in the graphics pass
(`film-graphics`, `references/tracking.md`), but what each one says is continuity, and it lives here.

- **One title per physical object, unique in the film, the same in every shot.** The director: "the names on tapes
  should not repeat, and we need consistency across all the shots". A hand-kept registry (one row per object: id,
  title, the shots and slots it appears in) generates the readable table, and a check fails on a repeated title
  (compared without case, spaces or punctuation), on a prop that types its own text instead of naming a registry
  row, and on a registered object seen in no shot.
- **One artwork per object for the whole film**: the label never changes inside a shot ("the VHS label changes
  within the one shot; not good") or between shots ("the words need to be consistent for this vcr"). One price, in
  one place ("there must be ONE price, on the TOP label only").
- **Story logic decides**: a tape ejected and put back keeps its title in the rack.
- **The hand matches a reference image the director gives** ("Use exactly this"), and a reviewer judges it against
  that image for weight and size, not only for legibility: a thin pen line beside the reference's heavy marker was
  a finding.
- **Every visible object carries its words, or a written reason** in the props inventory; a prop left blank invites
  the question of what it is for.
