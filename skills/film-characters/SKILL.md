---
name: film-characters
description: "Writes the books that keep people, objects and places the same in every shot before any image is made, and keeps them true after: a character bible per role (canon word for word, wardrobe, props, height on one scale, age variants, extras as groups), a scale sheet, location bibles with measured plans and four wall views, a props bible, sheet prompts, a continuity bible, drift checks and the rules for real people. The book wins unless the director decides otherwise. Use for 'design a character', 'write the character bible', 'write the location bible', 'design the sets', 'make a scale sheet', 'make a character sheet', 'make prop sheets', 'update the bible after the sheet', 'keep the face consistent', 'she looks different in this shot', 'the props keep changing', 'write the continuity bible', 'reconstruct a person for a documentary', 'check for drift'."
---

# Film characters

A film holds together when every person, object and place is **written down before it is drawn**, drawn once as a
reference sheet, and checked against both in every still and take. This skill writes the books (character, scale,
location and props bibles, and the continuity bible), the canon and sheet prompts that come from them, and the checks.
It also says which method of holding a face fits which case, and what is allowed with real people.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`06-production/` (`cast/` with `SCALE.md`, `locations/` with `props.md` and `plans/`, `continuity/`,
`CAST-AND-PROPS.md`, `catalog.json`, `never-together.json`, `reviews/BOOK-REVIEW.md`), sheet prompts to
`07-sheets/prompts/`, drift lineups to the `out/` of the stage checked (manifests to its `reviews/`), and consent
records to `04-archive/consent/`; never create new top-level folders; run check_layout.py before reporting done.

Location blockouts live in `06-production/blockouts/<L##>/` (`<L##>.json` with dimensions and walls,
`cameras.json`; renders in `06-production/blockouts/out/`, code from the `film-blockout` skill): three.js scenes built to
scale, one camera per shot, plan views approved by the director before any still, the guide render attached after
the place sheet, and coordinates written out in words in the prompt. `film-blockout` builds and reviews them.

In the director's process this is step 4 (the books, before any generation: gate G4 in `film-project`) and the
back-and-forth of step 5 (sheets made in Codex, checked by Claude, the books updated: gate G5).

Where the lessons come from: ten music videos with an open character called Claudia (her installed skill is
`claudia`), and the later films numbered as in every film- skill: film 2 "Please Approve", film 3 "Five Percent
(Still Mine)", film 4 (the continuity bible as data) and film 7 (the template: 90 shots,
41 active cast sheets, 66 props, 30 sets with four wall views each). They are worked examples. Nothing here assumes
a singer, a music video or that character.

What this skill does not do: it does not generate sheets or stills or run review rounds (`film-stills`), build the
model book or the pages (`film-project`, `film-books`), write video prompts (`film-flow`, `film-seedance`), or repeat
the commands for training an identity model (not used: no images through an MCP, see `DECISIONS.md`).

## 1. Decide first: who is this, and what does that allow?

Ask this before writing a canon or drawing anything: it decides the method, the paperwork and the labels.

| The character is | Allowed | Needed |
|---|---|---|
| **Fictional**: designed for the film, modelled on nobody | Any method in section 8 | A canon that keeps them fictional: no real person's name, face or voice; no celebrity or designer names in prompts |
| **A composite or reconstruction**: stands for a real person or a kind of person in a real event | A designed face that is **not** the real person's, or no face at all (section 12) | An on-screen label when it plays and a line in the credits; never presented as record |
| **A real person who consents** | A sheet built from their own photographs, or a trained identity model | Written, specific, revocable consent before any image is made or any photo is uploaded; labels; the person sees the result before release |
| **A real person who has not consented, cannot be asked, or is a minor** | Their likeness is not generated. Use archive material (see the `archive-footage` skill), or silhouettes, hands, backs, objects and places | An estate's written agreement for someone who has died, and say so in the credits |

The four rules that hold in every case:

1. No likeness of a real person (face, body or voice; in stills, takes or training photos) without their consent.
2. Generated or reconstructed material is labelled on screen or in the credits.
3. Generated material is never presented as genuine archive.
4. A generated character stays clearly fictional, or is consented.

Read `references/real-people.md` (the shared rules) and `references/likeness-and-consent.md` (cases, consent,
estates, training photos) before working on any character connected to a real person, and fill in
`templates/consent-record.md` (the project's copy is `04-archive/consent/<id>.md`). Every generated person is an adult, with no sexualised framing; a still or take that
drifts younger is rejected.

## 2. The bibles

Every role, object and place the shot list names gets an entry before gate G4. The files (detail in
`references/bibles.md`):

- **`06-production/cast/NN-<role>.md`**, one per principal and one per ensemble group, from
  `templates/character-bible.md.tmpl`: who they are and what they want; the **canon block** pasted word for word
  (section 5); the **wardrobe** word for word, one paragraph per look, every garment that can come into view; the
  **props they own** by catalog id and hand; their **height on the scale** as the catalog's size line; then
  appearance and continuity written as checks, performance by shot ID (including the mouth rule), and coverage with
  the shot range. Film 7's files are about 20 lines each.
- **`06-production/cast/SCALE.md`**: heights, shoulder breadth, build, eye and elbow heights, everyone on one floor; facts a
  reviewer can measure; and a **measuring-only sheet** that is never attached to a generation
  (`references/scale.md`, `templates/SCALE.md.tmpl`).
- **`06-production/CAST-AND-PROPS.md`**: the index. What must match for each reference, the views to make and the shots each view
  must support, the group sheets, the props and graphics, the first batch, decisions inline with their dates.
- **Catalog entries** in `06-production/catalog.json` (its template is in `film-project`): one per cast member, prop,
  set and graphics layer, with a size line and a description. This skill writes the entries; `film-stills` adds the
  sheet paths and hashes; the model book is generated from them and never edited by hand.

Rules that film 7 paid for:

- **Extras are groups.** One file per group; each member a lettered or numbered entry with a size line, one
  distinguishing line, a job and a mark. The group sheet's panel order is the cast key.
- **Age variants are entries of their own** (`C03-Y`, the same person twenty years younger, "the same eyes and
  jaw"), never a sentence on the main sheet.
- **Pending and retired flags, never deletes.** `"retired"` for a cut role, which keeps its file marked "Archive
  only" (film 7 wrote the date and reason as the flag's value); `"pending": true` until the sheet exists, a hold for
  every shot that needs it (the flag of `film-project`'s catalog; film 7 had none).
- **Every role in the shot list has a file.** Film 7 planned a character file for a security group added late and
  never wrote it; the review listed more than a dozen objects and people the shots needed that no entry covered.
- **Story names stay out of prompts.** A name lives in the file title and the pages; prompts describe by look.
  Names come back as lettering.
- **The book is reviewed before any sheet.** Claude reads the whole book against the treatment and the shot list
  and writes `06-production/reviews/BOOK-REVIEW.md`: contradictions inside the book, and missing entries, each with a suggested
  resolution. The director then decides faces, casting and look. Both are G4 items.

## 3. Places are bibles too

A place drifts like a face: a door swaps sides, a room shrinks, rain arrives early. A measured set is what lets a
reviewer say "the lever is on the wrong side". Detail: `references/locations.md`; template
`templates/location-bible.md.tmpl`.

- **`06-production/locations/NN-<place>.md`**, one per group of connected spaces: dimensions with named axes; a **coordinate
  origin** ("the southwest corner is (0,0), x east, y north"); a table `Element | Mark in metres | What must survive
  a cut`; coverage (which shots look which way, where the camera never goes); **registration** (the still the
  director chose as the architectural master of a wall, and what is on that wall read left to right); fixtures with
  coordinates; one line for light, season and weather; **props by placement** with counts; and which graphics layer
  goes on which surface.
- **A plan or floor sketch** (`06-production/locations/plans/<L##>.svg`), north up, one grid square per metre, for
  every set seen from several sides.
- **Four wall views named by the direction the lens looks.** `WORK-S` is the view looking south. A board's direction
  belongs to the building; it changes sides in the picture when the camera turns round.
- **The bible feeds the blockout** (`film-blockout`, part of the package for every film with locations). Every
  dimension and mark is in metres, never "about" and never feet, with the origin and axes the scene file will use
  (x east, y north); each location group is one `L##` folder in `06-production/blockouts/` whose `sets` names the
  catalog sets it holds. The four wall views must agree with the scene: what the blockout shows looking north, east,
  south and west is what each wall line says, opening by opening. When the blockout proves a number wrong, the
  geometry file wins and the bible, the catalog and the model book are corrected in the same commit. A one-shot
  insert with no room around it says "no blockout" here and carries `"noBlockout": "<reason>"` in the catalog.
- **Screens are always blank glass, paper always unprinted**, in every sheet and still. Letters, feeds and alarms
  are drawn in post from a graphics register (`film-graphics`).
- **`06-production/locations/props.md`**, the props bible: size, owner, placement, state, count, shots, sheet
  (`templates/props-bible.md.tmpl`). Owner suffixes split look-alikes (`PHONE-S`, `PHONE-R`); a state that changes
  the picture is its own entry (a peel pile, chopsticks still joined).
- **The set becomes catalog entries**: `dims`, a line for each of the four walls, the shots that use it. One set
  sheet per set, 2 by 2 (north top left, east top right, south bottom left, west bottom right), cut into four wall
  files in `07-sheets/out/walls/` (`templates/set-sheet-prompt.md`). Film 7: 31 set entries (30 active), 124 wall files. A shot attaches the
  one wall its lens looks toward, first in the attachment order.
- **A set's fixed props are fixed for the whole film** (director, 6 Dec 2026). If a prop stands in a set once, it is
  in that set in every shot of it: the lava lamp in Post-Quantum's bedroom, and the set's own view behind every
  porthole and window. The view can be anything the set calls for (a sky, a skyline, a landscape, another room) and
  the location bible names it per window, for example Post-Quantum: day sky in the studio and the opening bedroom,
  night sky in the closing bedroom, the hut's dim inside behind the roof hut porthole. What matters is how it gets
  there: the view goes in during generation, attached as an ingredient so it is in camera, never added afterwards. A
  frame that leaves the window out is fine; a window that shows the wrong view, or a blank white one, is not.
  Only loose furniture named as movable in the props bible (chairs, beanbags) may move or be left out to vary shots.
  Each location bible lists its **fixed** and **movable** props. Before a cut is shown, check every segment by data,
  not by eye: the set from the shot list, the take's ingredients from its card or job record. A take generated without
  a fixed prop or the set's own view is regenerated with it in camera (the view attached as an ingredient), never
  patched in code.

## 4. Books first, pictures second, and the book wins

**Books are written before any image.** Film 7 made sheets and plates while its books were still moving, and the
bibles review found the same faults copied across sheets, plates and stills: a wrist band on the wrong wrist, two
faces for one scientist, a bay with two looks, a door flipped, the season changing, rain too early. A wall view that
drew something its text never said came back in every frame made from it.

**The book wins by default.** A sheet or still that departs from the bible is FIX or REDO, with the repair wording
quoted from the book. A detail the book never stated and the approved sheet settled (the exact helmet, the side of
the hinges) is written into the entry the same day, so no later prompt can contradict the sheet.

**Only when the director decides the picture is better**, recorded in `DECISIONS.md` with its date, does the book
change: first the book (catalog, character or location file, any pass script that holds the text), then a rebuild of
the generated files, then every dependent prompt regenerated from data. Nothing is patched by hand in a generated
file. Film 7: the security lobby sheet came out as a 5 × 5 m lobby; the director kept it and the catalog, model book
and pass document changed to match, with one image edit to lower a desk.

**A change after approval makes dependent approvals stale.** List every shot and prompt that attaches the changed
sheet or quotes the changed words, and send them back for review:

```bash
python3 scripts/book_stale.py --shots 06-production/shot-inputs.json --catalog 06-production/catalog.json --changed SECHALL
python3 scripts/book_stale.py --shots 06-production/shot-inputs.json --text "green negotiator phone"
```

Then grep the outputs for the old words: film 7's shot list kept a phone description after the phone was split in
two, and one character file still names an oval badge where the catalog says square.

### The image model follows the sheet, not the text

A separate rule, not to be confused with the one above. When an attached sheet and the prompt's words disagree, the
model draws the sheet: a canon said "an eight-point star clip", the face sheet drew five points, and the stills had
five. So a disagreement is fixed in the sheet (or the text changes by decision), never left for the words to win.

## 5. The canon: identity in words

The canon is the text pasted, word for word, once into every prompt that shows the character, and into the canon
block of the character file. It is never paraphrased: a reworded identity is a slightly different person, and the
differences add up over sixty shots. Write it from `templates/canon.md.tmpl`:

- **One identity sentence in two lengths**: full for close and medium shots, short for full length and wider (the
  full text made the image model crop in to the face whatever the framing said).
- **Age and ethnicity stated outright.** Age as a number with adult bone structure, never the word "young" (an image
  model drifted the example character toward a teenage face until the text said "a 28-year-old ... with a grown-up
  angular face"). Without ethnicity and skin, twelve plates of the first film changed from shot to shot.
- **Several ages: one canon per age, on one scale**, with a sheet fraction so the sheets line up (one documentary:
  0.62 × height / adult height). For a figure standing for a real person: body, era and wardrobe only, no facial
  features, no photograph attached.
- **Two or three marks that never change**, each asymmetric one with its side written twice ("on her right, the
  viewer's left when she faces the camera").
- **A never-list**: a second copy of a mark, logos or text on clothes, anything that reads under-age, sexualised
  posing, designer or celebrity names, lettering nobody asked for.
- **Looks by id**, naming every garment that can come into view (a look that stopped at the hem got invented tights).

A film changes the canon only in a sentence of its own after it. Detail: `references/canon.md`.

## 6. The sheets: identity in pictures

Every person gets a reference sheet before any shot still. Two ways, both used:

| Way | Fits |
|---|---|
| A **face sheet** (large face-on main portrait, both three-quarters, both profiles, back, a row of expressions; plus a face-and-body sheet) and **one look sheet per look** | A lead in close-ups who changes costume (the Claudia films, films 2 to 4) |
| One **cast turnaround** per person that carries its one look (four full-length views, three expressions, one detail) | A large cast in one costume each (film 7: no separate look sheets) |

When a character in the turnaround way changes costume, add a look sheet (or a second turnaround with its own id) for
each extra look. Prompts (one file per sheet in `07-sheets/prompts/<id>.md`): `templates/sheet-prompt.md` (panels, and the turnaround in its section 7),
`templates/look-sheet-prompt.md`.

- **The main view is upright and face-on.** A tilted main portrait gave every take a permanent neck tilt until it
  was redrawn, nothing else changed.
- **A whole sheet, never one face crop**, and attached even when the character is small or seen from behind: a model
  invents a face it has not been given.
- **Both profiles must be true opposite profiles.** Film 7 found three principal sheets with two right profiles. Do
  not mirror a panel where a badge, buttoning or tie would move.
- **Posture belongs to the sheet, movement to the take.** Upright posture written into every take froze the example
  character.
- **One sheet per prop**, alone on plain grey: two views, or six for an object the camera walks round
  (`templates/prop-sheet-prompt.md`). Never several props on one sheet (film 4: edits that attached a four-prop
  picture mixed the props up). **One sheet per set**, four wall views (section 3).
- **Order of round 1** (made by `film-stills`): the leads, the measuring sheet, the other cast, props, sets.

Show the director the faces and looks before anything is built on them ("Is this them?"). How to build, check and
repair sheets: `references/sheets.md`.

## 7. The rules file and the continuity bible

A small film needs one page every still and take follows: copy `templates/RULES.md.tmpl` to
`06-production/continuity/RULES.md`. Its sections: who is on
screen (anyone else defined by one quoted description, reused word for word); props, each with its sheet; the looks
table; what never changes about the head, with sides in viewer terms; the never-list; pointers to the rules owned by
`film-stills` and the video skills. Detail: `references/rules-file.md`.

A film with several rooms, props and people needs the **continuity bible** (`06-production/continuity/BIBLE.md`)
as data before any prompt (`references/continuity-bible.md`): rooms with fixed layouts and camera positions, light per story hour (one day,
never backwards), every prop with its count and state per scene, costume per person and scene, who stands on which
side in every two-shot, reflections, lettering, a second-by-second timeline. Each entry has an id; every prompt cites
the ids it depends on and the generator refuses one that cites none or a wrong one. Film 4 built every still and
video prompt from the same constants as its bible.

- **Lettered props have a registry**: one unique title per physical object, the same in every shot, checked for
  repeats.
- **Two sheets that show one object differently are never attached together.** Film 7's helmet prop sheet and the
  guards' cast sheets drew different helmets and went into the same jobs; the director made the cast sheets canon.
  List such pairs in the props bible and check them: `scripts/book_stale.py --pairs 06-production/never-together.json`.
- When something goes wrong twice, the fix goes into the book and the data, not only into one prompt (film 2: two
  microphones in two shots, so the microphone became part of each look's text).

## 8. Three ways to hold a face

| Method | What it is | Fits | Weak when |
|---|---|---|---|
| **Reference images on every job** | The sheet travels with each request beside the canon text; the look sheet and the place go with it | A designed, fictional character; image models that take several references; video models with a reference mode | A service's filter declines the sheet; the model has one image slot |
| **A trained identity model** | Trained once on photographs of one person, reused by id | A real, consenting person with 5 to 20 good photographs (8 to 12 is the sweet spot) | No photographs; no consent; it is a still-image route |
| **An approved first frame** | The still is made and checked first; the video model only keeps it | Any image-to-video model with a single start slot | The face is small, or turns away and back |

They combine. The example films make every first frame from the sheet and the canon text, then attach the sheet again
as the second image of every take that shows the face, with a role sentence ("use it only for her face, hair and
skin. It is never shown"). A video prompt carries a short identity and the action; the still carried the full
identity. A trained identity route (`higgsfield-soul-id`) is not used: no image is generated through an MCP
(standing rule of 11 Dec 2026; the director makes images in Google Flow). A provider's decline of a face reference is final on that service: never blur, re-grade or
crop to get it through; ask the director, then re-stage or drop the shot. History: `references/methods-compared.md`.

## 9. Face size is the main lever

A face too small in the first frame is redrawn by the video model, whatever the prompt and the sheet say.

- Film 2 (takes at 1280x720): with the outer eye corners about **38 px** apart the face was redrawn two rounds
  running; reframed from mid-thigh up, face square to the lens, it held. The check became a number: eye corners **at
  least 75 px apart at 1280x720** (about 100 px in a 1664-wide still).
- Start a walk medium-full or closer. A take that starts face-on keeps the face; a turn to the lens mid-take drifts.
- Where the face is large, make the take at 1080p; a 720p take scaled up does not hold a close-up.
- **Identity drift in a take is fixed in the first frame, not in the prompt** (film 4: a new start frame with the
  face larger and anchored to the sheet, plus "exactly as in the first frame; her face does not change"). Mark each
  clip "face: large" or "face: small"; do not cut to a small face for recognition.

```bash
python3 scripts/eye_distance.py 08-frames/out/current/S050-start.png:702,318,801,320
python3 scripts/eye_distance.py --target 1920x1080 08-frames/out/current/S050-start.png:702,318,801,320
```

It scales the distance to the take's size, compares it with the floor (75 px at 1280 wide, scaled; `--floor` changes
it) and exits 1 when the face is too small. The floor is one project's working check in November 2026, not a tested
threshold. Read the points from the still at full size (a pixel-grid copy made with `grid.sh` in `film-books`
works), never from a thumbnail.

## 10. Checks on every still and every take

At full size, 800 px or more on the long side (a screen on 230 px thumbnails missed a third arm). For each still:

1. The face matches the sheet and reads adult beyond doubt; too young is a redo.
2. Every mark once, on the right side **for this framing** (face-on, her right is the viewer's left; in a profile
   only the side toward the camera shows; a mirror swaps both). Video prompts name the visible side too.
3. The look's clothes exactly, and nothing it does not have.
4. Natural anatomy, five fingers, one of the character. Hand and prop faults are REDO.
5. No lettering, logos, drawn border or rounded corners; every corner looked at.
6. The face is large enough (section 9); heights and hands agree with the scale (`references/scale.md`).
7. The place agrees with its wall view and plan; screens blank; the book's light and weather.
8. The shot's own checks from the shot data.

For takes, look at an early and a late frame, and compare shots with each other. A lineup shows drift at a glance:

```bash
uv run --script scripts/face_lineup.py -o 09-takes/out/lineups/C01-faces.jpg --ref 07-sheets/out/cast/C01.png:40,60,700,700 \
    08-frames/out/current/S050-start.png:780,120,220,220 \
    09-takes/flow/out/S050-t01.mp4@0.5:760,110,240,240 09-takes/flow/out/S050-t01.mp4@6:700,100,260,260
uv run --script scripts/face_lineup.py -o 09-takes/out/lineups/C01-walks.jpg --tile 240x400 --cols 9 \
    --manifest 09-takes/reviews/C01-walk-boxes.json
```

A lineup of whole figures showed, in film 2, that the walking shots were not one woman. When a check fails, fix the
source, not the frame: re-roll or edit the still, then re-make everything made from it. Nothing is painted in by hand.
Detail: `references/drift-checks.md`. Review of takes as a process belongs to `film-takes`.

## 11. What breaks identity

| Cause | What happened | Do instead |
|---|---|---|
| Style words naming a country, ethnicity or genre | They overrode the canon and changed the face | Style with wardrobe, set and light |
| A real director's, designer's or celebrity's name | It pulled in a likeness or style nobody asked for | Describe the look in its own words |
| A character's story name in a prompt | It came back as lettering | Names in the books, looks in the prompts |
| A lens or angle phrase that turns the head | An over-the-shoulder twist, a tilted head | Say where feet, hips, chest, shoulders and face point |
| A small face | Redrawn by the video model | Section 9 |
| Stacked mood words | The character read as unhappy, even menacing | One mood word on purpose; describe the action |
| Posture rules in every take | A frozen performer | Posture on the sheet; movement in the take |
| A paraphrased canon | A slightly different person per shot | Paste, do not rewrite |
| The word "young" | A teenage face | A number and adult bone structure |
| A mark with no side written | The model copied or mirrored the sheet's mistake | Both sides, in viewer terms; re-roll, never mirror |
| A wardrobe text that stops at the hem | Invented tights and shoes | Name every garment that can come into view |
| A colour name that is also a word | The word printed across the chest | "plain, no lettering" after the colour |
| Two takes from one first frame | Near-duplicates | Vary the still, unless one take continues the other |
| A chain of takes, each from the last frame of the one before | Each lost palette and likeness | Start again from an approved still |
| Several props on one sheet | Edits mixed the props | One sheet per prop |
| A sheet that draws what the text contradicts | The model followed the picture | Fix the sheet, or change the text by decision (section 4) |
| Two sheets of one object attached together | Two helmets for one guard | Make one canon; never attach both |
| A measuring sheet as an input | Its numbers came back as lettering; its ruler was wrong | Measurement only; the ruler is drawn in post |
| Sheets made before the book settled | Every later image inherited their faults | Books first, reviewed, then sheets |
| Several versions of one character told apart by a graphic | Viewers lost track | Tell them apart by job, prop, costume and posture |
| A costume a video tool may refuse | A blocked clip with no replacement | A backup set of stills (`-alt`) shown beside the main one |

## 12. Reconstructions without a likeness

For a documentary scene with no footage, the honest default is to show no face.

- **Silhouettes, hands, backs, objects and places.** Film 2's second person is only ever one pair of hands, held by
  one quoted description and a prop still.
- A reconstruction character who must have a face is a **designed** character with their own canon, sheet and
  looks, deliberately not modelled on the real person, unless that person or their estate has agreed in writing.
- Period accuracy is a check: list the period cues (clothes, vehicles, signage, technology) in the shot's checks.
- Mark the shot `reconstruction` in the shot data's provenance column (see `film-director`), so the label layer
  (`film-text`) draws its label and the build fails without one.
- Nobody generates a real person saying or doing something they did not say or do.

## Files in this skill

| Read | When |
|---|---|
| `references/bibles.md` | Writing the character files, the index and catalog entries; the book review; how the book changes after a sheet |
| `references/locations.md` | Writing the location bible, the plan, the set entries and set sheets |
| `references/scale.md` | The scale file, the measuring-only sheet, ages on one scale, fit checks |
| `references/canon.md` | Writing or correcting the identity text, looks and never-list |
| `references/sheets.md` | Making, checking or redrawing face sheets, look sheets and prop stills |
| `references/rules-file.md` | Writing a small film's rules file |
| `references/continuity-bible.md` | Several rooms, props and people; one sheet per prop; sheets that must never go together; lettered props |
| `references/methods-compared.md` | Choosing how to hold the face; what failed and why |
| `references/drift-checks.md` | Checking stills and takes; what slips in motion; repair |
| `references/real-people.md` | Any real person: the rules shared by every film skill |
| `references/likeness-and-consent.md` | Any character connected to a real person: consent, estates, training photos, honest reconstructions |
| `references/worked-example-claudia.md` | A complete, labelled example of a canon and its history, with the credit and licence note |

| Template | For |
|---|---|
| `templates/character-bible.md.tmpl` | One character or ensemble file |
| `templates/SCALE.md.tmpl` | The cast scale and the measuring sheet |
| `templates/location-bible.md.tmpl` | One location file: origin, marks, walls, registration, light |
| `templates/props-bible.md.tmpl` | The measured props table and the never-together pairs |
| `templates/set-sheet-prompt.md` | The four-view set sheet, a one-wall repair, cutting the wall files |
| `templates/canon.md.tmpl` | The character's canon |
| `templates/RULES.md.tmpl` | A small film's rules file |
| `templates/sheet-prompt.md` | Face sheet panels, the face-on redraw, and the cast turnaround |
| `templates/look-sheet-prompt.md` | Look sheets, wardrobe sheets, prop stills |
| `templates/prop-sheet-prompt.md` | One sheet per prop: two views or a six-view turnaround |
| `templates/consent-record.md` | A real person's consent, scoped and revocable |

| Script | Does |
|---|---|
| `scripts/book_stale.py` | Lists the shots a changed entry, sheet or wording makes stale; refuses rows that attach a never-together pair. Standard library, read-only |
| `scripts/eye_distance.py` | Distance between two given points per still, scaled to the take's size, against the floor. Standard library |
| `scripts/face_lineup.py` | Crops given boxes from stills or video frames into one labelled sheet. `uv run --script`, Pillow; ffmpeg for video |

## Related skills

`film-project` (the folder layout, the package, `06-production/catalog.json`, gates G4 and G5; its templates point here for the bibles), `film-stills`
(sheet rounds, reviews and first frames made from these books), `film-books` (the model book and spaces pages),
`film-director` (checkpoints, provenance column), `film-graphics` (screens and lettering drawn in post), `film-flow`
and `film-seedance` (takes), `film-takes` (take review), `film-text` (labels), `claudia` (the example character).
