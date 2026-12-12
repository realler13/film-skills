# The build spec: outline and reasons

The spec is the contract between the design (`film-ideation` runs the competition and the judge writes it) and the
build. A layer author should be able to build from it without asking a question. Template:
`../templates/SPEC.md.tmpl`.

Contents: 1 what a spec must be precise about · 2 the sections · 3 music-locked and gesture-locked events ·
4 what a take must leave clean · 5 reading tiers · 6 addenda · 7 what the two films' specs looked like.

## 1. Build precision

A treatment says "a status bar along the top". A spec says "chips at y 30 to 57 from x 54, mono capitals,
letter-spacing 0.08em, on film [208, 5676)". Everything in the spec is one of: a number in plate pixels, a number
of frames, a named token, a file path, or a rule a checker can test.

## 2. Sections, in order

| # | Section | Holds |
|---|---|---|
| 0 | Scorecard (when a judge wrote it) | scores, "taken from / cut, and why" |
| 1 | What the cut is | the brief in a paragraph; what the pass adds; what it must not do; the base film it is exported over |
| 2 | Ground rules | clock, space, frozen folders, determinism, owners (below) |
| 3 | Zones | a table in plate pixels: each zone, where, what it may hold; the safe area; the film range the graphics may use |
| 4 | Type voices | at most three: face, weight, case, tracking, what each is used for. Shipped, freely licensed fonts only |
| 5 | Colour | tokens in one file; one accent; which colours carry meaning (film 1: green only for a passing state, red only for a failure) |
| 6 | Motion | every motion as frame counts at the delivery frame rate, one pure function each |
| 7 | Components | each with its states and its motion |
| 8 | The ledger | the one data file behind every number shown on screen |
| 9 | Beat by beat | per section of the film: film frames, what is drawn, what it lands on |
| 10 | Every gag or fact, and where it lands | placed, or dropped with a reason; each fact with its source |
| 11 | Tracked inserts | per shot: what is tracked, with which tool, which events are read off the picture |
| 12 | What a take must leave clean | section 4 below |
| 13 | Data files and their shapes | one JSON example per file, who writes it (hand, generator, tracker) |
| 14 | Layers, folders and owners | one owner per folder; the shared read-only files |
| 15 | Checking | the checks, the preview commands, the export line |
| 16 | Out of scope | what this pass will not do |

### The ground rules, as sentences to copy

- **Frozen.** Name the folders the pass never writes to (plates, sound, earlier exports, checkpoints, the picture
  pipeline) and the folders new files go to.
- **Clock.** "Zero-based film frames at N fps, out points exclusive. The film is F frames. Composition frame N is
  film frame N." Say where shot ranges come from (a generated shot map).
- **Space.** "Draw in WxH plate pixels inside `PlateSpace`. A layer is `React.FC<{clock: number}>` and places
  itself with `FilmSpan` or `ShotSpan`."
- **Deterministic.** "Every pixel is a pure function of the frame. No `Math.random()`, no `Date`, no state, no
  effects that measure the DOM, no `backdrop-filter`."
- **Type and colour** only from the theme file; fonts loaded by the fonts file.
- **Shared files are read-only for layer authors**: "if one needs changing, say so in your result".
- **Nothing crosses a cut** unless its data row says so. **The overlay fades exactly as the picture does** (film
  1's end fade wrapped only the plates, and the graphics did not fade).
- **Restraint.** Name what must stay legible: faces, working hands, screens, a prop the story needs.

## 3. Music-locked and gesture-locked events (film 2)

Two kinds of timing, kept apart in the data:

- A **music-locked** event lands on a beat, a hit or a sung word. Its frame is in the data and never moves when a
  take changes.
- A **gesture-locked** event lands on something in the picture: a finger touching glass, a lamp coming on. Its
  frame is read off the plate and stored in the track's `events`, with a music target and a window it must fall in.

A measured fact can overrule a wish. On film 1 a belt's "click" was meant to land on a sound; the mix has no such
sound (the nearest sharp sound is a beat every 13.9 frames), so the countdown follows the picture and the track's
note says so.

## 4. What a take must leave clean

A table with one row per shot that carries a graphic. It is written before the shots are generated or
re-generated and it is sent to the people and agents who make stills and review takes.

| Column | Example (illustrative values) |
|---|---|
| Shot, film range | S17, [595, 644) |
| The surface or object | the tablet's screen |
| Minimum size on screen | at least 300 px on its short side |
| Largest angle | no more than about 30 degrees off face-on |
| Corners | all four visible on every frame, or which may leave |
| Hands | fingers may touch the lower third only; the contact window is frames 610 to 622 |
| Calm area | the left third stays plain for a card |
| Face | the face sits right of centre and is never covered |
| If the take misses | scale the interface down; move the card; drop the graphic |

Film 2's lesson: when stills missed the minimums, the interface was scaled down, and a fallback position was kept
in the data until a re-rolled take left the area clean. Build the pass over today's plates with **interim**
rows (a row that waits for a new take is drawn by an interim layer and flips to final when the take lands), so the
film always renders end to end.

## 5. Reading tiers (film 2)

- **Tier A** strings must be read at normal speed: through the track they must project to at least a 16 px cap
  height at delivery size, and they need a hold long enough to read. Check it by measurement, per frame, and quote
  the smallest with its frame.
- **Pause-only** gags are marked as such in the data.
- A hold that is too short because the music fixes it is recorded as a **reviewed waiver** with its evidence, valid
  only while the values it names are unchanged.
- Check every drawn character against the shipped fonts (film 2 found a font with no triangle glyph).
- Readability at phone size and in a 9:16 crop is a requirement, not an afterthought.

## 6. Addenda

A later design question gets an addendum, not an edit scattered through the spec. Film 2's shape: "**0. The
answer**" (the director's question quoted, then the decision); "0.1 The conflicts, decided" (question, design A,
design B, decision, why); "1. What this changes in the spec"; and the sentence "where this file disagrees with the
spec or either design, this file wins".

## 7. The two films' specs

- Film 1: a 59-line first spec (ground rules, how to check your work, the layer table, the track file shape) and a
  97-line second spec for the larger pass (what the cut is, zones, three voices, motion measured from a reference,
  layers and data contracts, checking on the delivered picture). Short specs worked because the data shapes were
  exact.
- Film 2: one spec of about a thousand lines in the sixteen sections above, written by a judge from three designs.
