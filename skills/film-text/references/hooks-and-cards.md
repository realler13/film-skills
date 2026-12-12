# Cards, phrases and hooks: film 1's word data, as a worked example

How the music video "Arch, by the Way" (film 1; 30 fps, 5,847 frames, 52 lyric cards, 311 sung words, November
2026) kept its sung words: three files with strict ownership, a generator that never destroys hand work, and a
separate layer for hooks. The scripts in this skill are generalised from it.

## Three files, three owners

In the film-project layout all three live in `src/vfx/data/` (film 1 predates the layout and kept them under
its own graphics folder).

| File | Written by | Holds | Never |
|---|---|---|---|
| `cards.json` | hand (first built from the word clock) | what is sung and when: one card per lyric line, word-level film frames | edited for the look: the caption track is built from it |
| `phrases.json` | `make_phrases.mjs`, with hand-set fields kept | what is on screen at once: at most two rows of big type | hand-edited in its timing fields |
| `hookCards.json` | hand | ids of the cards the sung-word layer skips, because the hook layer sets them huge | |

### `cards.json`

```json
{"note": "Sung words on the film clock (zero-based frames at 30 fps, out exclusive). ...",
 "cards": [
  {"id": 2, "in": 538, "out": 622, "rows": [[
    {"t": "Tokyo", "in": 538, "out": 557}, {"t": "Night.", "in": 560, "out": 572},
    {"t": "Look", "in": 575, "out": 582}, {"t": "close", "in": 582, "out": 595},
    {"t": "at", "in": 597, "out": 602}, {"t": "the", "in": 604, "out": 607}, {"t": "screen.", "in": 607, "out": 622}]]}]}
```

A card's `rows` are the lines of its caption cue. Template: `templates/cards.json.tmpl`.

### `phrases.json`

```json
{"id": "02a", "card": 2, "text": "Tokyo Night.", "rows": [[0,1]], "place": "bottom-left", "accent": 1, "in": 538, "out": 575, "end": "cut"},
{"id": "02b", "card": 2, "text": "Look close / at the screen.", "rows": [[2,3],[4,5,6]], "place": "bottom-left", "accent": 6, "in": 575, "out": 630, "end": "fade"}
```

| Field | Owner | Meaning |
|---|---|---|
| `id`, `card`, `text` | script | the card id plus a letter when a card has several phrases |
| `in`, `out`, `end` | script | film frames, out exclusive; `end` is `cut` or `fade` |
| `rows` | hand | word indexes into the card, one array per row, one or two rows |
| `place` | hand | one of six: bottom-left, bottom-right, middle-left, middle-right, top-left, top-right |
| `accent` | hand | index of the one word in the accent colour; null for a tail split off only to clear the picture |
| `size`, `dx`, `dy` | hand, optional | a smaller size for a word that cannot fit; a nudge in plate pixels |
| `span` | hand, optional | `{in, out, end}`, any of the three, to overrule the script's timing |

Schema with the ownership written into every field: `templates/phrases.schema.json`.

## The generator

```bash
node scripts/make_phrases.mjs --cards src/vfx/data/cards.json --hooks src/vfx/data/hookCards.json --cuts src/vfx/data/shot-map.json \
     --not-cuts 229,244,537,2615,2674,3680,5619 --first 208 --out src/vfx/data/phrases.json
node scripts/make_phrases.mjs --cards src/vfx/data/cards.json --hooks src/vfx/data/hookCards.json --cuts src/vfx/data/shot-map.json \
     --not-cuts 229,244,537,2615,2674,3680,5619 --first 208 --out src/vfx/data/phrases.json --check
```

- **Re-running rewrites timing and keeps the hand-set fields.** Tuning a row break or a place is never lost when a
  word time changes.
- `--check` changes nothing and exits 1 if the file is out of date or unsound. It belongs in the project's checks.
- `--fresh` forgets the tuning and splits every card again.
- A card that is **new**, or whose word count no longer matches its phrases, is split automatically and
  **reported**, so it can be tuned: rows of at most 18 characters, broken at `. ? !` and never ending on a small
  word (a, the, of, to and the like), two rows to a phrase, the accent on the phrase's last word.
- It writes beside the target and renames into place.

Checked for this skill: with film 1's cards, hook list, shot map, its seven "not cuts" and `--first 208`, the
generalised script reproduces the film's 89 phrases from 45 cards exactly.

### Timing rules (frames at 30 fps)

| Rule | Value | Why |
|---|---|---|
| `in` | the first word's `in`; if the picture cuts within **3** frames after it, the cut | no word flashes on the tail of the outgoing shot |
| a word earlier than its phrase | comes on with the phrase | the phrase waited for a cut |
| `out`, inside a card | the next phrase's `in` (end `cut`); or the picture's cut when it falls first and the last word has had **8** frames, or is within **2** frames of the replacement | a phrase leaves with its shot |
| `out`, last phrase of a card | the card's `out` + **8**, then a **4**-frame fade (end `fade`) | time to read the last word |
| unless | the picture cuts once the last word has had 8 frames, or the next card arrives | a phrase never stands under the next line |
| not cuts | edits where the framing carries straight on are listed and ignored | film 1 had seven |
| first frame | nothing before film frame 208 | the opener |

Soundness checks in the same run: a known place; one or two rows; the accent is one of the phrase's words; on
screen for some time; no phrase starts while the one before is still on screen (fade included). A row over the
character limit without its own `size` is reported for a look.

For another frame rate convert through seconds: at 24 fps the same rules are about `--snap 2 --back 2 --hold 6
--fade 3 --min-read 6`.

## The look (film 1's constants, 720-high plate)

- A display sans at weight 900 and width 112 %, 72 px: capitals stand 7 % of the frame height, measured from a
  reference film.
- Tracking −0.012 em; leading 0.97 em so rows sit close as one block; word gap 0.235 em; an ink under-stroke of
  0.085 em whose inner half the fill covers.
- Every word is its own masked box and **rises over 3 frames** from behind the mask on the frame it is sung. A
  word not yet sung keeps its room in the row, so nothing moves when it arrives.
- The block is anchored at its **bottom row**: the first row stands on the last baseline until the second row
  starts, then jumps up one row.
- The accent word is in the accent colour from the moment it appears. Nothing is dimmed, lit or highlighted
  afterwards.
- Two passes over the same layout: every stroke first, then every fill, so one word's under-stroke never crosses
  its neighbour's face. Opacity applies to the block as one flattened group.
- `textRendering: geometricPrecision` keeps glyph advances fractional, so the layout is the same at every render
  scale.
- The layer exports a list of **data slips** (a phrase naming a word its card lacks, an unknown place, an
  overlap). It is empty while the data is sound, and the dev bench prints it over the picture.
- One named span per phrase, so the studio timeline reads as the lyric sheet.

Outline to start from: `templates/LyricLayer.outline.tsx` (type-checked against Remotion 4 and React 19 with stub
imports; not rendered).

## Hooks

Seven of film 1's 52 cards are not set as sung words: a separate hook layer draws them huge in a block display
alphabet (the brand's own wordmark grammar, extended to a full alphabet).

- **When** each thing happens comes from the card's word timings. A hook lands on its word's first frame.
- **Where** it sits is one table, `HOOKS`, one row per hook card (`card, cell, x, y`, optional `from, to, cut`),
  "decided per card, by looking at the picture under it". It is the only table to edit.
- The sung-word layer and the phrase builder both read `hookCards.json`, so a card is drawn by exactly one layer.
  The layer's slip list reports a phrase that belongs to a hook card.
- A phrase never stands under a hook: the builder ends a card's last phrase when the next card arrives, hook cards
  included.
- A gate that reads only the phrase data cannot see the hook layer: it counts those words as claimed, and the
  hooks are checked on stills.

Film 1's two hooks, as a pattern: a wordmark that lands solid in the accent on the word's first frame and lets go
letter by letter until only its outline is left; and a title gag where letters fill one a frame on the sung word
and the rest of the line arrives in half-size cells, each word on the frame it is sung.

## Checking placement

Film 1's bench rendered the layer over the delivered picture and tiled the stills: every phrase on its first
complete frame, each with a chip naming frame, phrase, place and accent word, data slips in red. It accepted a
variant phrases file so a layout could be tried without touching the project's data. The generic tools for stills
over base frames are in `film-graphics`; the pattern is in `lyric-design.md` section 9.

## What film 1 would do differently

- Its shot map was a snapshot with no generator: moving a shot moved the plates but not the words. Generate the
  cut list from the edit (`film-conform`) and pass it with `--cuts`.
- It ran no lyric gate. This skill's gate on its data finds five short pickup words that appear after they were
  sung (`lyric-gate.md`).
- Its end fade did not include the words. Mount the layer under the fade, or apply the same opacity.
