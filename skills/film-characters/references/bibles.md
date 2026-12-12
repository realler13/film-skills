# The bibles: every person, object and place written down before any image

The bibles are the written half of a film's casting and art department. They are finished, and reviewed, before the
first sheet is generated (gate G4 in `film-project`). Every sheet, first frame and take prompt is then built from
them, and every review judges a picture against them.

The worked example is film 7: 90 shots, 46 cast entries (41 active), 67 props (66 active), 31 sets
(30 active) with four wall views each, 11 motion-graphics layers, 137 active book entries. Those counts are a depth
reference for a music video with a story, not a quota. Film 4, is the example of a continuity
bible written as data with ids (`continuity-bible.md`).

## Why the order matters

Film 7 made its first sheets and location plates before the books had settled. The bibles review then found the
same faults across sheets, plates and stills at once: a wrist band on the wrong wrist, the scientist drifting into
another face, the cradle bay with two different looks, the lab door flipped, the season changing between plates and
rain long before the rain shot. Each fault had been copied from one early picture into every later one. A wall view
that drew something the text never said (a second cradle in one view, a card on a monitor in another) came back in
every frame made from it.

The rule taken from it: **write the book, review the book, then draw.** A picture made before its entry exists
teaches the image model a version of the object that the book will later contradict.

## The files

| File | Holds | Written by | Hand or generated |
|---|---|---|---|
| `06-production/CAST-AND-PROPS.md` | The index: every reference to make, what must match, the views needed and the shots each view must support | Claude or Codex, edited by Claude | hand |
| `06-production/cast/README.md` | List of character files, links to the scale file, the location bible and the model book | same | hand |
| `06-production/cast/NN-<role>.md` | One file per principal, per age variant worth its own story, and per ensemble group | same | hand |
| `06-production/cast/SCALE.md` | Heights, shoulder breadth, build and landmarks for everyone on one floor (`scale.md`) | same | hand |
| `06-production/locations/README.md`, `locations/NN-<place>.md`, a plan in `locations/plans/` | The location bible (`locations.md`) | same | hand |
| `06-production/locations/props.md` | The measured props table: size, owner, state, placement | same | hand |
| `06-production/catalog.json` | One entry per cast member, prop, set and graphics layer: the data every builder reads | film-characters writes entries; film-stills adds sheet paths and hashes | hand data |
| `06-production/MODEL-BOOK.md` and the pages in `06-production/pages/` | Generated from the catalog by the builders in `film-project` and `film-books` | builder | generated, never edited by hand |
| The continuity bible, `06-production/continuity/BIBLE.md` (optional data with ids) | Light per story hour, counts and states per scene, blocking, lettering, timeline | Claude | generated from its data (`continuity-bible.md`) |

One kind of fact lives in one place. A cast member's size line and description live in the catalog; the character
file tells the story around them and links to the sheet. When the two disagree, the catalog is wrong or the file is
stale, and both are fixed before the next round.

## A character file

Film 7's character files are about 20 lines of prose each, in four parts: who the person is and what they want;
`## Appearance and continuity`; `## Performance`; `## Coverage and checks` with the shot IDs; then links to the sheet
and to the scale file. The template (`templates/character-bible.md.tmpl`) keeps those parts and adds three blocks
that film 7 kept elsewhere (its prompts took the identity and wardrobe text from constants in a pass script):

- **The canon block**, pasted word for word from the canon (`canon.md`): identity sentence in both lengths, age as
  a number, marks with their sides in both terms, the never-list.
- **The wardrobe block**, one paragraph per look, naming every garment that can come into view.
- **Props owned**, by catalog id: what this person carries, in which hand, from which shot to which.
- **Height on the scale**: the size line exactly as in the catalog (`162 cm tall · 37 cm across shoulders · slight,
  compact`).

What the prose parts carry in film 7, and what each is for:

- **Appearance and continuity**: the details a reviewer checks, written as checks ("one stitched yellow cuff on the
  anatomical left wrist"; "the closed smile rising on picture right"), and what never happens ("It never establishes
  a younger version of her").
- **Performance**: what the person does in the shots, with shot IDs ("Take the coat off at H220 and leave it on the
  hook"), and the mouth rule. Film 7: both leads keep their lips closed throughout; officials and people on TV may
  speak naturally, independent of the song.
- **Coverage and checks**: the shot range, the marks to hold through it, what is drawn in post instead of generated
  ("her screen appearances are separate drawn inserts for post"), and who must not carry whose prop ("Keep her yellow
  band off the scientist").

## Groups, variants and special entries

- **Extras as groups.** One file per group (delegation, guards, research teams, city extras). Each person in a group
  is one catalog entry with a letter or number (`X01-1` to `X01-4`, `X05-A` to `X05-L`), a size line and one
  distinguishing line. The group sheet's panel order is the key: "Use the sheet's panel order as the cast key". Give
  every group member a job and a mark ("A grips the attached rear push bar with both hands and B guides by the bolted
  side rail"), so a reviewer can say which person is wrong.
- **Reserve a colour.** Film 7 kept pine green for the scientist alone, so a background extra never reads as him.
- **Age variants are entries of their own.** The security-director character twenty years younger is `C03-Y`, with
  "the same eyes and jaw", its own sheet and the shots that use it. A variant is never made by a prompt sentence on
  the main sheet. On a film that shows one person at many ages, write a canon per age on one scale (`canon.md`).
- **A measuring-only entry.** Film 7's `C06` puts the two leads on one baseline for height. It is never attached to
  a generation (`scale.md`).
- **Retired, never deleted.** A role cut from the film keeps its file, marked "Archive only", and its catalog entries
  carry a `"retired"` flag (film 7's five drawn fans, the flag's value the date and reason: "action pass 29 Nov:
  the imagined arena and its fans are cut"). Builders leave retired entries out of the book; the history
  stays readable.
- **Superseded and never-attach.** A sheet replaced by a newer one keeps its entry with `"replacedBy"`, so a job
  that names it is routed to the replacement; a measuring sheet carries `"neverAttach": true`. Both flags are read
  by `film-project`'s attachment checker.
- **Pending until the sheet exists.** A catalog entry that is specified but has no approved sheet carries
  `"pending": true`. The gate checker and the first-frame batches treat a pending entry as a hold.

## Every role in the shot list has a file

Before gate G4, list every person, group, object and place the shot list names and check that each has a bible
entry. Film 7 planned an eleventh character file for a security group added in the action pass and never wrote it; the
group existed only as a paragraph in `CAST-AND-PROPS.md` and in the catalog. The bibles review also listed more than
a dozen things the shot list needed that no entry covered: a younger version of a principal, a drawing seen in a photograph,
a test sheet, a printout, a portrait, a hearing panel, a reporter, a ministry exterior, a turned display, a peel pile,
a pair of chopsticks before it is split. Each missing entry is a picture the image model will invent.

## Names stay out of prompts

A character has a story name in the books and on the pages, and is described by look in every image and video
prompt. Names come back as lettering, and a real-sounding name pulls in a likeness. Film 7 enforced this with a
script that refused any prompt containing the lead's story name. Write the story name in the character file's title
and nowhere in its canon block.

## `CAST-AND-PROPS.md`: the index

Film 7's shape:

- `## Principal cast`: a table `Reference | What must match | Views to make and why`, the views tied to shot IDs
  ("Put H060, H610 and H650 side by side").
- `## Supporting cast`: `Group sheet | Coverage`.
- `## Props, graphics and continuity`: `Sheet or file | Versions and use`, including the graphics that are drawn in
  post rather than generated.
- `## First batch`: which references are made first and the tests they must pass before anything recurs.
- Decisions written inline with their date: "Her name is Sagi (director's decision, 30 Nov)".

## The book review, before any sheet

Claude reads the whole written book against the treatment and the shot list and writes `06-production/reviews/BOOK-REVIEW.md` with two
tables: contradictions inside the book, and entries the shot list needs that do not exist. The director then decides
faces, casting and look. Both happen before round 1 of the sheets (G4).

The contradictions film 7's review found are the kinds to look for:

| Kind | Film 7 example |
|---|---|
| One object, two descriptions | A folder entry said "unsigned award"; the story needs it signed and dated the week before |
| One entry serving two owners | One green phone for the scientist and for the negotiator, who never meet: split into `PHONE-S` and `PHONE-R` |
| Numbers that collide | Desk top 75 cm plus a 42 cm monitor case is 117 cm; the board above began at 112 cm |
| A part one entry relies on and another's sheet lacks | The brake entry names the cradle's brake; the cradle sheet has no brake pedal |
| A place given two positions | A transformer box "at the brick wedge" in one line and "on the left branch" in another |
| A copied value | Three rooms with the same 5.6 × 7.2 × 2.9 m size |
| An open state | A door open in one wall view and closed in the others |
| Text and source picture disagree | Extras' lines added glasses, hoods and parkas the source people did not have; the sheets followed the text, the crops followed the source |

Write a suggested resolution beside each. The director's answers go into `DECISIONS.md` and inline in the book with
their date.

## After the sheet: the book wins, and how it changes

The full rule is in SKILL.md section "Books first, pictures second, and the book wins". The mechanics:

1. **A sheet that departs from the book** is FIX or REDO, with the repair wording quoted from the book.
2. **A detail the book never stated** and the approved sheet settled (the exact helmet, the number of rivets, which
   side the hinges are on) is written into the entry the same day, so no later prompt can contradict the sheet.
3. **When the director decides the picture is better**, record the decision with its date, change the book first
   (catalog, character or location file, every pass script that holds the text), rebuild the generated files, and
   only then regenerate the prompts that depend on it. Film 7: the security lobby sheet came out as a 5 × 5 m lobby
   with the corridor beyond a shutter; the director kept the image and the catalog, model book and pass document
   were changed to match, with one image edit to lower a desk.
4. **Nothing is patched by hand in a generated file.** Film 7 changed a name by editing each builder's source and
   rebuilding; one old publishing script was marked "do not re-run" because it would have written old shot actions
   back into the shot list.
5. **A change after approval makes dependent approvals stale.** List every shot, still and prompt that attaches the
   changed sheet or quotes the changed text, and mark them for re-review (`scripts/book_stale.py`).
6. **Grep the outputs after a rebuild.** Stale text survives in places nobody rebuilt. Film 7's shot list kept
   "green negotiator phone" after the phone was split, four shot cards still named the measuring sheet, and the
   security-director character file still says "plain brushed oval badge" where the catalog and model book say a
   square badge.
