# Text in a documentary: names, dates, quotes, sources, labels

In a documentary every word on screen is a statement the film makes. This page is about text that is read, not
sung: who is speaking, when and where, what was said, where material comes from, and what is not a recording.

Fact-checking the copy belongs to `film-ideation` (a source for every dated fact); transcripts to the installed
`transcript` skill; the sources log to `archive-footage`; how layers are drawn to `film-graphics`. This skill owns
the data for the text, its timing, its wording rules and its checks. Read `real-people.md` first.

## One data file

All read text is rows in one hand-edited file (`templates/lower-third.json.tmpl`), on the film clock, checked by
`scripts/check_text_cards.mjs` and drawn by one layer (`templates/LabelLayer.outline.tsx`).

```bash
node scripts/check_text_cards.mjs src/vfx/data/text-cards.json --shots 06-production/shots.json
node scripts/check_text_cards.mjs src/vfx/data/text-cards.json --shots 06-production/shots.json --label-hold 4 --strict
```

| Kind | Needs | For |
|---|---|---|
| `lower-third` | `name`, `role` | a person named on screen |
| `slug` | `text`; `source` when `"fact": true` | a place, a date, a time |
| `quote` | `text`, `attribution`, `source`; `"verbatim": true` | words someone said or wrote |
| `source-tag` | `text`, `source` | where a clip, a photograph or a figure comes from |
| `label` | `text`, `shot` | "Reconstruction · AI-generated" and the like |
| `title`, `credit` | `text` | titles, chapter cards, an on-picture credit |

Optional on any row: `tier` (A: read at speed; B: read on pause), `slot` (two rows in one slot may not overlap),
`crossesCut`, `arrive` (frames a typed-on row takes to complete), `note`.

Why data and not text typed into components: a row is checked on every build, moves with a shot when the edit
changes, and can be listed for the director and for a subject who must approve how they are named.

## Lower thirds

- **The name and the role are the person's to approve.** Spell the name from their own message, not from a
  transcript. Ask how they want to be described. Record the answer, dated, with the consent record
  (`real-people.md`), and put only the approved text in the row.
- A person who must not be named is not named in a lower third, a caption speaker, a file name or a source tag.
  Use a role ("a former neighbour") in all four.
- Two lines at most: the name in the line face, the role smaller in the mono face.
- Up when the person first speaks on camera; again only after a long absence. Tier A hold: at least max(0.75 s, 0.25 s a
  word). It usually leaves once it has been read; the check warns past 8 s.
- One fixed slot for the whole film (bottom left is the convention), inside the safe area, never over the face.
  Captions default to the bottom too: see `captions.md` section 6.
- A lower third does not cross a cut to another person. The check fails a row that crosses a cut without
  `crossesCut`.

## Dates, places and slugs

- A date or place on screen is a fact: `"fact": true` and a `source` id from the sources log or the fact file
  (`film-ideation`'s copy check). An unverified date stays off screen, or is worded as what it is ("early 1990s").
- Keep the form fixed across the film: one date format, one separator. Film 1's ticker held only dated facts, each
  checked against the page in its `source` field on a recorded day; the lines that were dropped, and why, were
  kept in a file beside it.
- Do not add a date stamp, a channel bug or period styling to generated material: that is fabricating archive.

## Quotes

- **Word for word.** A quote on screen matches its source exactly, including what is awkward. An omission is
  marked with an ellipsis, an insertion with square brackets.
- **A source for each.** The row's `source` is the id in the sources log plus a timecode or page. The quote's
  attribution on screen names the speaker, the occasion and the date.
- Check the words against the best available source, and say which in the note. Worked example, film 1's closing
  clip of a public figure at a conference keynote: the record keeps the URL, the exact seconds used, the word
  times from a recogniser on the excerpt, the levels that show the excerpt starts and ends in silence, and the
  fact that the publisher's own captions carry the line as spoken where automatic captions dropped a word.
- **Never generate a real person saying something**, in type or in sound. A quote is text the person produced.
  No synthetic voice reads it in their voice (`real-people.md`).
- A translated quote is labelled as translated, with the translator.
- A quote card needs time: tier A holds apply to the whole text, so a 20-word quote stays at least 5 s.

## Source tags

A source tag says where the picture or sound on screen comes from, while it plays.

- Form: holder or publisher · item · date or timecode. Film 1 tagged its closing clip with the event, the session
  and the timecode into the session, in the mono face on an opaque chip, typed on over a few frames.
- Every clip of real material from someone else carries one, or is listed in the credits, as the rights and the
  director decide. Rights are not this skill's subject: the licence column of the sources log records what an
  uploader declared and is not a clearance (`archive-footage`).
- A tag is tier B unless it is the point of the shot: at least max(1.5 s, 1/16 s a character).
- When a clip is replaced, its tag, its caption and its credit line change together. Film 1's ending changed from
  one year's keynote to the next: the tag, the closing caption and the ticker line were all updated, and the cut
  notes say which previews still show the old clip.
- Keep a real person's clip out of a promo where, alone, it would read as an endorsement they never gave.

## Labels on generated and reconstructed shots

Full rules: `credits-and-labels.md`. In short: the shot data's provenance column says what every shot is; each
`reconstruction` and (unless the director moved it to the credits) each `generated-broll` shot has a `label` row
with the shot data's own wording, up from the shot's first frame; the check fails the build when one is missing,
late, short or worded differently.

## Reading sizes

For a 720-high plate (scale for others): tier A text has a cap height of at least 16 px (type of about 22 px),
tier B at least 9 px (about 12 px). Anything a viewer must read to understand the film is tier A. Evidence a
viewer may pause on (a source tag, a footer) is tier B. Render at delivery size; never upscale type with the
picture. Check on a phone-sized view: film 2's spec asks for every tier A string to be spot-checked at 360 px wide.

## Typing rules worth fixing early

Film 2's copy rules, as an example of the kind of decisions to write down once: a real minus sign for negative
numbers; a comma in thousands; no exclamation marks; one clock format per kind of surface. A documentary's list
will differ. Having one is what matters.

## Anonymity

A subject who must stay anonymous can be represented by a silhouette, hands, an empty room, or a clearly fictional
designed stand-in, labelled as such on screen (for example "Not the person described"). Their voice is altered only with their
consent, and the caption does not name them. Check file names, source ids and the caption's speaker field as
carefully as the picture.

## Before export

1. `check_text_cards.mjs --shots` passes.
2. `film-director`'s provenance check passes and writes the cue sheet.
3. Every name, role, date and quote has been read by the director against its source, and each named person has
   seen how they are named.
4. Stills of every text row over the delivered picture have been looked at, with captions on for at least one.
5. The credits (`templates/credits.md`) state what was generated and with which tools.

## Subtitles burned in for the premise line (film 3)

When the story depends on something a real person says from a screen, a viewer on a phone with the sound low must
still get it. The director asked for the words on the picture.

- **Word for word as the caption file has it.** One source; a check compares the drawn text with the caption cue.
- **Timed from the clip's own sound** by forced alignment of the known words, then checked by ear.
- **Phrases build up and stay.** Shown one after another, 96 characters in six seconds could not hold the reading
  floor; shown as a block that grows phrase by phrase and stays until the quote ends, each phrase is on screen long
  enough.
- **Beside the screen that speaks**, in a zone clear of props, never on its glass.
- **Attributed**: the speaker and the source stay visible with it.
- The rule this produced for the film: no speech is heard without its words on screen.

## Tags over takes

- A tag's zone is clear of props on every frame it shows (film 3 kept a `clearOfProps` flag per row that the check
  reads).
- A tag belongs to its footage: it never runs on over the next, fictional shot.
- A fictional notice or brand never shares a frame with a source tag or a number card.
