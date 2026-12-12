# Designing sung words on screen

How words that are sung (or narrated) are set on the picture: the decision to show them at all, the ways to carry
them, placement that keeps them off faces, the rules for cuts, and the frames to look at before export.

Worked examples: film 2 ("Please Approve", 24 fps, 1280×720 plates delivered at 1920×1080; its lyrics addendum is
quoted throughout), film 1 ("Arch, by the Way", 30 fps; see `hooks-and-cards.md`) and the Claudia films' published
notes (claudia.gallery). Numbers in plate pixels are for a 720-high plate.

## Contents

1. Ask first: a lyric video is a question, not a default
2. Ways to carry a word
3. Three type voices
4. Type rules that held in every film
5. The quiet line (film 2), in full
6. The slot solver: keeping words off faces and marks
7. Words and cuts
8. Reading: sizes and holds
9. Check frames
10. Vertical re-sets
11. Fades and paint order
12. What failed

## 1. Ask first

Putting every sung word on screen is a design decision the director makes, not a default. Nine of ten Claudia
films did it; one showed only the words its pages print. Ask at the board stage (`film-ideation`), with two or
three stills of what it would look like.

If the answer is yes, the bar is: **composition, not karaoke.** Words belong to the picture. They do not bounce,
and they are not highlighted syllable by syllable under a ball. The one exception is a period look the director asks
for by name: film 4 is set in 1988 and its karaoke line is part of that world (section 2).

## 2. Ways to carry a word

From the Claudia toolkit's lyric modes and the two films. A line keeps one mode and one position across cuts.

| Way | For | Example |
|---|---|---|
| On a surface the story already draws | words that are also the scene's text | Film 2: 38 of 338 words live on titles that type on with the voice, a checkbox label, seals, a button label, a chat bubble |
| A quiet line, drawn after | every other line, when the director wants the picture left alone | Film 2: 300 words, one line at a time, low and centred (section 5) |
| Big sung words | a music video whose look is the type | Film 1: heavy display type, one phrase of one or two rows, each word arriving as it is sung, one accent word |
| A hook set huge | the title line, a call and response | Film 1: seven cards drawn by a separate hook layer in a block display face |
| One word per frame, on the hits | short emphatic lines | A Claudia film slams one giant word per frame on measured vocal onsets |
| Beside the subject, in the empty field | spoken lines | "coverline" in the toolkit's modes |
| A period karaoke line | a film set in the 1980s | Film 4, the director's ask: "like the retro 80s karaoke, was it with the ball?": a heavy wide face with a hard outline, a ball landing on each sung onset, the word filling from the left as it lands; it runs on through real news shown on a set |

A string is never set twice on the same frames. Where a quoted string lives on a surface, the quiet line carries
only the narration around it.

**Graphics explain the words**, built from real things (real data, real interfaces, boxes from a real tracker).
"Nothing decorative." One film's overlay of tags drew the note "it felt lazy like we were adding tags".

## 3. Three type voices

A type system of three voices recurs across the films:

1. a **condensed or block display face** for the hook;
2. a **bold sans** for the sung lines;
3. a **mono** for readouts and real data (dates, sources, counters, labels).

No fourth face. Ship the fonts with the project and hold the render until they are loaded (`film-graphics`); a
fallback font changes every width the layout was tuned for.

## 4. Type rules that held in every film

- **At least 40 px at 1920×1080** for sung type, and never over a face.
- Margins at 1920×1080: left 72, top 56, right 96, bottom 84 (the Claudia toolkit's). Film 2's safe area was 64
  plate pixels each side.
- **One lyric block per frame.**
- Hang type from an axis (left, centre) or from a feature in the frame, not from wherever there is room.
- **Nothing covers the lyric.** Other layers move off it, or are obstacles the lyric moves around.
- The lyric's colour carries no meaning. Film 2: one fixed text colour, never the accent colours, so a lyric never
  counts toward the film's limit on emphasis.
- Keep the sheet's own punctuation and typographic quotes. The data may hold plain apostrophes; the layer sets
  typographic ones.
- A line's print never outlives the shot it is sung in unless it is sung across the cut (section 7).
- Balance line breaks so no last word is orphaned. Break after punctuation where there is a choice.
- Type behind a subject needs per-frame mattes: "tuck an edge, never lose a glyph".
- Text is rendered at delivery size, never upscaled with the picture.

## 5. The quiet line (film 2), in full

The director's request, as recorded in the Claudia notes for an earlier film: "more classical subtle lyrics drawn
in after might be better than adding it into the scene". Film 2's addendum made it exact.

| Property | Value |
|---|---|
| Face | the film's line voice, weight 500, sentence case, the sheet's punctuation |
| Size | 27 plate px, which is 40.5 px delivered: the 40 px floor. Cap height 19.6 px |
| Colour | one near-white, at 100 % |
| Under-stroke and shadow | a 2 px dark stroke under the fill, plus a soft shadow (0 1 px 4 px at 35 %). A **deep** shadow (0 1 px 5 px at 60 %) where the slot's mean luma exceeds 0.45 on any sampled frame (five lines) |
| Ink on pale | where the slot's mean luma exceeds 0.62, dark ink with a pale under-stroke and no shadow (one line, on a pale wall at 0.81) |
| Band | one line: baseline at y 628, box y 604 to 639. Two lines: baselines 596 and 628. Below it, a foot zone the lyric never enters |
| In | half a beat before the first word, with a 3-frame fade. **With the cut** when the first word starts within 0.4 s after the cut, or when its pickup starts less than 0.35 s before the cut and is still sounding there |
| Out | 0.4 s after the last word ends, with a 4-frame fade; or with the first cut after the last word has ended; or at a hand-over |
| Hand-over | in continuous singing the next line comes in no earlier than one frame after the previous line's last sample frame; the old line cuts out on that frame. One line at a time, and every word is seen at its sample |
| Per word | nothing. The whole line is up before its first word. No highlight |
| Opacity | 0 outside [in, out); 1 inside, except the fade frames. Every sample frame falls where opacity is 1 |
| Hold | every line at least 21 frames, against 18 required |

Measured luma under each slot decides shadow and ink: the builder samples the delivered picture under the line's
box on every third frame of its window. That is why the line data is **generated**: when a take is replaced, the
builder runs again and the shadows follow the new picture.

Set a line by its baseline without measuring the DOM: give each line a box exactly ascent plus descent tall, so
there is no half-leading for the browser to round (film 2 measured a 0.8 px error otherwise).

## 6. The slot solver

A slot is a fixed place a line may sit. Film 2's: **C** centred, at most 696 px wide; **L** left-aligned at the
safe edge; **R** right-aligned; **L2 / R2** two lines; a top slot kept in reserve and never used.

- **C is home.** A line moves only when C is blocked on one of its frames.
- A line **keeps one slot for its whole life**, including across a cut it is sung through.
- **What blocks a slot**, tested frame by frame against the line's own ink box:
  - face boxes, grown 12 px;
  - tracked device and screen quads, grown 8 px;
  - finger and hand boxes, grown 24 px;
  - tracked points (lamps, marks), ±40 px;
  - every other graphic's zone that is live on those frames (cards, a log strip, a dial);
  - hand-set **reserves**: a rectangle over a frame range where something must stay clear and no track exists
    yet. Each reserve is deleted when the track that replaces it exists.
- Hand inputs live in one small file (`prefer` slot orders per line, `force` with a reason, `breaks` for two-line
  slots, `reserves` with a reason). The solver's first result: of 50 parts, 35 at C, 7 at L, 5 at R, 3 on two lines.
- The solver's obstacles must be the **layers' real geometry**, not an approximation of it. Film 2's gate found a
  line painted over a graphic that the solver had modelled as a box around a touch point, when the layer drew it
  96 px to the right. The fix was to feed the solver the positions the layer computes.

Without face boxes and tracks, do the same by hand: choose `place` per phrase while looking at the stills, as film
1 did (`hooks-and-cards.md`). The rule is the same; only the labour differs.

## 7. Words and cuts

- **No word flashes on the tail of an outgoing shot.** A phrase due a few frames before a cut waits for the cut
  (film 1: 3 frames at 30 fps).
- **A line sung across a cut** stays put across it, is marked `crossesCut` in its data, and its slot is clear on
  both sides. Film 2: 15 of 53 lines.
- **Nothing crosses a cut unless its data says so.** That is checked, not trusted.
- A phrase leaves **with its shot** once its last word has had time to be read (film 1: 8 frames), not a few frames
  into the next one.
- An edit where the framing carries straight on is not a cut for these rules: list those frames.
- Nothing sung appears early, except a whole line that is designed to come in half a beat ahead.

## 8. Reading: sizes and holds

Film 2's two tiers, stated for a 720-high plate at 24 fps. On a 6.1-inch phone held sideways one plate pixel is
about 0.1 mm.

| Tier | Must read | Size floor | Hold |
|---|---|---|---|
| **A** | at speed, on a phone | cap height at least 16 plate px (a 600-weight sans of about 22 px) | at least max(18 frames, 6 frames a word); complete at least 6 frames before a cut, unless it types on with the voice |
| **B** | on pause, on a laptop | cap height at least 9 px (type of about 12 px) | at least max(36 frames, 1.5 frames a character) |

In seconds: tier A is max(0.75 s, 0.25 s a word); tier B is max(1.5 s, 1/16 s a character).
`scripts/check_text_cards.mjs` applies these to lower thirds, labels and quotes.

A sung line holds as long as the song does, so it is exempt from the per-word rule, but not from the minimum hold.
A string drawn on a tracked surface is measured after projection: its cap height on screen, not in its own
coordinates.

## 9. Check frames

The gate proves presence. Only stills prove legibility. Every revision gets a full set, rendered over the
**delivered picture** (the base film's frames), never over the studio preview:

- one still per phrase or line, on its first complete frame;
- the frames around every word that lives on a surface (a typed title, a label under a finger);
- a bright and a dark picture for each slot;
- consecutive frames tiled into a strip wherever something moves, to read the motion;
- each still carries a small chip: frame, phrase id, place, accent word. Data slips are printed over the picture
  in red (film 1's bench).

A variant data file can be tried without touching the project's: film 1's bench took `PHRASES=FILE`.

The tools that render stills over base frames and tile them belong to `film-graphics` and `film-books`.

## 10. Vertical re-sets

A 9:16 promo is made from the film, not cropped from it: the words are set again for a tall frame. This section is
the type rules only; planning, rendering and checking Shorts and promos is the `film-shorts` skill.

- Film 1: the same face at about 96 px on 1080×1920, at most 14 characters a row and three rows, centred in the
  **safe area**, not the frame. Phrase boundaries and accents come from the film's own phrases.
- Safe area at 1080×1920: every word, title and call to action inside x 64 to 940 and y 240 to 1420. Phone apps
  put buttons down the right edge and titles over the bottom fifth (as recorded November 2026; re-check).
- Feeds autoplay muted: words are burned in, the first frame is the hook, and there is no caption file.
- Film 2: a line wider than 360 plate px in the 405 px window becomes two balanced lines. Its notes record the
  open problem: in the tall crop five lines landed on things the wide solver had kept them off, because the tall
  layout had no slot rule of its own. A re-set needs its own placement check and its own gate.
- Keep a real person's clip out of a promo where, alone, it would read as an endorsement they never gave.

## 11. Fades and paint order

- **A layer fades with the picture only if it is coded to.** Film 1's end fade wrapped only the plates; captions
  and every graphics layer sat outside it and did not fade. Film 2 put every layer under one root fade.
- Decide the paint order and write it in the spec. Film 2: screens and world graphics, then the lyric, then a
  picture-dimming effect, then cards and the log. An effect that dims the picture dims the lyric with it and does
  not count as covering.
- A film-level layer paints over everything mounted before it, including opaque replacement screens.

## 12. What failed

| What happened | Rule |
|---|---|
| The video model built lyrics into the scene as glass letters: "the words are kinda place haphazardly in space" | Draw words in code, after |
| A graphic was specified where a thumb covers it | Judge a design on the frames it lands on; move it or cut it |
| A line sat over a graphic the solver thought was elsewhere | The solver reads the layers' own geometry |
| The tall crop put lines on a phone, a face and a dial | A vertical re-set has its own slots and its own gate |
| A line over a white roof was the weakest read in the film (slot luma 0.609, just under the ink threshold) | Look at the stills near every threshold; a rule's edge is where it fails |
| A label typed into a component was forgotten when a shot changed | Words are data rows, generated and checked |
