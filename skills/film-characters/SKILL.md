---
name: film-characters
description: "Keep a film's cast, props and places consistent. Use to design a character or set, write canon and wardrobe text, build character, location, scale, prop and continuity bibles, prepare reference sheet prompts, review a book against the shot list, measure faces, investigate identity drift, check changed references or document consent for a reconstruction. Covers extras, adult age variants, measured plans, four wall views, fixed props and window views. The director makes generated images from the cards."
---

# Film characters

Folders: follow `film-project` section 3. Work in `06-production/` for books, data and reviews,
`07-sheets/prompts/` for sheet wording and `04-archive/consent/` for private record summaries.
Keep drift lineups in the reviewed stage's `out/` and manifests in its `reviews/`. Read the stage
`README.md` first. Run commands from the film root with `SKILLS` set to the folder containing the skills. The scripts run with
python3; `face_lineup.py` also needs Pillow or ImageMagick 7 (`magick`), and ffmpeg for video frames; the sheet
assembly in `templates/` uses ImageMagick 7.

Start with the shot list. Film 7 drew sheets while its books were changing. One reversed wrist band,
two versions of a room and early rain spread from a single reference to many shots. Write and review
the books before the first sheet. For the package gate and project variants see `film-project` sections 2 and 9.

## 1. Decide who can appear

For a fictional adult, write the canon below. For any connection to a real person, first read
`references/real-people.md`, “The four rules” and “What follows from them”, then classify the case
in `references/likeness-and-consent.md`. Use attributed real material or a clearly labelled
reconstruction without a likeness. Hold any proposed exception for the director. Use
`templates/consent-record.md` to separate private evidence from the project summary.

## 2. Books first

Use `references/bibles.md` to reconcile the index, catalog and shot list. Write one file per principal,
adult age variant and ensemble group, with IDs per member. Include role, goal, identity, wardrobe,
height, owned props and hands, performance, mouth rule, coverage and checks by shot.

| Input | Template | Test |
|---|---|---|
| Cast | `templates/character-bible.md.tmpl` | An extra has a job, position and identifying mark |
| Scale | `templates/SCALE.md.tmpl` and `references/scale.md` | People and carts fit the doors and one another |
| Places | `templates/location-bible.md.tmpl` | Reverse angles agree on openings and fixtures |
| Props | `templates/props-bible.md.tmpl` | Owner, count, state, placement and size agree across cuts |

Write `06-production/reviews/BOOK-REVIEW.md`. Lead with what blocks the sheet round. List contradictions
and missing entries separately, with a recommended resolution for each. Send unresolved creative choices
and the casting, face and look decisions to the director (`film-director` section 3).

## 3. Register each location

Follow `references/locations.md` for measured plans, wall descriptions and the fixed-prop and window
audit. Check each view against the blockout. A view into the next room once got a sky because every
round window was treated alike. Use `film-blockout/references/rules.md` sections 1 to 6 for geometry,
cameras and the first-frame guide.

## 4. The book wins by default

- A sheet or still that contradicts the book gets FIX or REDO. Quote the book in the repair card.
  If an approved sheet settles an unstated detail, such as the hinge side, add it the same day.
- If the director prefers the picture, record the dated exception in `DECISIONS.md`. Change the book
  and source data first, including any builder constants. Rebuild the model book, pages and dependent
  prompts. A 5 × 5 m lobby was kept this way. Retire obsolete builders so they cannot restore old actions.
- A changed reference or wording invalidates dependent approvals. Use `references/bibles.md`,
  “Find affected shots”, then recheck the affected material and request renewed approval.

### The image model can follow the sheet over the text

The book tells reviewers what is right. A sheet with a five-point clip produced five points even when
the words specified eight. Correct the reference before attaching it again. A prompt override alone
leaves the wrong picture in circulation.

## 5. Write the canon

The canon is the fixed identity text copied into prompts. Use `templates/canon.md.tmpl` and
`references/canon.md` for short and full forms, sides, looks, exclusions and data fields.
`references/worked-example-claudia.md` shows how one published character changed over ten films.

## 6. Prepare sheet cards

The director makes the images in Google Flow with Nano Banana 3 (checked 12 Dec 2026).
Use `film-director` section 4 for the no-connector rule and `film-stills`, “Run the stills stages”,
for card order, approvals and logs. Write one prompt per sheet in `07-sheets/prompts/<id>.md`.

| Need | Start here |
|---|---|
| Face and body, or one turnaround carrying the costume | `references/sheets.md` and `templates/sheet-prompt.md` |
| More looks, a costume without a face or a recurring hand | `templates/look-sheet-prompt.md` |
| One isolated prop, two or six views | `templates/prop-sheet-prompt.md` |
| Four wall views and a one-wall repair | `templates/set-sheet-prompt.md` |

Show the director the face before building looks on it. A face pick can still wear the wrong costume.
Give the lead kept images and decisions for `film-books/references/pagekit.md`, “Decisions sit next to their pictures”.

## 7. Keep continuity across scenes

For a small cast, fill `templates/RULES.md.tmpl` using `references/rules-file.md`.
When rooms, lighting, costumes or props change by scene, write the data in
`references/continuity-bible.md` before the first prompt. Use its registry for lettered props
and its forbidden pairs for incompatible sheets. Two versions of a helmet once reached the same job.

## 8. Choose the identity reference

Use `references/methods-compared.md` to choose between approved ingredients, a first frame and a
reference alongside a frame. A small back view may hide a different face until the performer turns.
For a new method, check one representative shot before committing a round.

## 9. Measure face size

Use `scripts/eye_distance.py` as described in `references/drift-checks.md`, “Face size”.
Film 2 used 75 px between outer eye corners at 1280 wide as a working floor. Test it on this film.
A larger export cannot recover an identity lost in the source.

## 10. Check for drift and repair the source

Follow `references/drift-checks.md` for full-size comparisons and `scripts/face_lineup.py` for
face and figure lineups. A figure lineup caught changes of build that passed a face check.
Use `film-stills`, “Review and file checks”, for the strict image verdict and `film-takes` section 2
for the take review. Run `python3 "$SKILLS/film-project/scripts/check_layout.py" .` before reporting done.
