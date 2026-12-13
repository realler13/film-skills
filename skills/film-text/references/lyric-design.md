# Designing sung words on screen

## 1. Ask first

At the board stage show two or three stills and get a decision on the words, style and switch.
Film 4's proposed bouncing ball did not become a full lyric overlay. The director approved one
switchable Japanese line. In film 8 the director chose karaoke. A recognisable period style can be
part of the story. Test the still, then the timing in one short clip before building the whole film.

## 2. Ways to carry a word

Keep one mode and position per line across cuts.

| Way | For | Example |
|---|---|---|
| On a surface the story already draws | words that are also the scene's text | Film 2: 38 of 338 words live on titles that type on with the voice, a checkbox label, seals, a button label, a chat bubble |
| A quiet line, drawn after | every other line, when the director wants the picture left alone | Film 2: 300 words, one line at a time, low and centred (section 5) |
| Big sung words | a music video whose look is the type | Film 1: heavy display type, one phrase of one or two rows, each word arriving as it is sung, one accent word |
| A hook set huge | the title line, a call and response | Film 1: seven cards drawn by a separate hook layer in a block display face |
| A giant word on a hit | short emphatic lines | Hold for a beat, even when the attack is a single frame. |
| Beside the subject | spoken words | Use an empty field as a cover line. |
| Switchable karaoke | a period performance | Film 8 showed the coming line early and wiped the letters on measured word starts. Keep a clean version. |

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
- Keep the confirmed sung text's punctuation and typographic quotes. The data may hold plain apostrophes; the layer sets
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

- A new phrase close to a cut waits for it. Check short pickups separately. The phrase may arrive
  after the word has finished. Use [the generator's timings](hooks-and-cards.md#the-generator).
- End with the shot after the last word has had time to read. Mark deliberate crossings and check the slot
  on both sides. Film 2 kept 15 of 53 lines across cuts. Use `crossesCut` on text cards. In phrase data
  keep intentional spans and list edits with continuous framing in `--not-cuts`.
- A planned line preview can lead the sound. Time each arriving word or highlight to the recording.

## 8. Reading sizes and holds

Write one standard into the spec, scaled from a 720-high plate. Measure cap height after projection.
The director missed a number and several news captions even though the data contained them.

- **Film 2.** Tier A reads at speed. Allow at least 16 px cap height (about 22 px type) and
  `max(0.75 s, 0.25 s per word)`. Complete the line 0.25 s before a cut it ends on. Tier B is evidence
  for pause. Allow 9 px caps (about 12 px type) and `max(1.5, characters / 16)` seconds.
  `check_text_cards.mjs` checks the time rules for documentary cards. For a sung line keep the minimum
  hold but follow the voice for individual words.
- **Film 3.** At most two essential strings at once, each at least 44 px and still for
  `max(36, 24 + 2 × characters)` frames at 24 fps. Reserve 28 px or larger for records read on pause.
  Scale through seconds. Measure the extra limits in the project even when the card check passes.

Two to twelve frames left screens unreadable. Apply these minimums on every cut, in addition to the spec.
Use film-graphics `scripts/reading_audit.py` with `--bpm` and `--flashes CUT.mp4`. Feed it measured holds.
A sung word `card` holds for one beat (nearest frame, 13 frames at 136 BPM and 30 fps). For a `screen`, sign or
dialog, group contiguous shots of the same display. Hold for at least
`ceil(max(24, 12 + 2.2 × characters) × fps / 24)` frames, including spaces. Inspect each flagged flash
of four frames or less against the source in motion. Record any exception on its row and leave approval
empty until the director signs. Run the audit with `--strict` to fail on pending signatures.
A fast crawl needed that review.

## 9. Check frames

Check legibility on actual frames. Every revision gets a full set, rendered over the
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
- Design for muted playback. Keep generated labels with their shots. For format and cover use film-shorts section 2.
- Film 2: a line wider than 360 plate px in the 405 px window becomes two balanced lines. Its notes record the
  open problem: in the tall crop five lines landed on things the wide solver had kept them off, because the tall
  layout had no slot rule of its own. A re-set needs its own placement check and its own gate.
- Keep a real person's clip out of a promo where, alone, it would read as an endorsement they never gave.

## 11. Fades and paint order

- **A layer fades with the picture only if it is coded to.** Film 1's end fade wrapped only the plates; captions
  and every graphics layer sat outside it and did not fade. Film 2 put every layer under one root fade. The same
  holds for a dissolve between shots: a text layer fades across it only if wired to the dissolve's opacity.
- Decide the paint order and write it in the spec. Film 2: screens and world graphics, then the lyric, then a
  picture-dimming effect, then cards and the log. An effect that dims the picture dims the lyric with it and does
  not count as covering.
- A film-level layer paints over everything mounted before it, including opaque replacement screens.

Check near thresholds. A white roof at luma 0.609 almost triggered the ink change and gave the weakest
read. A thumb covered a planned graphic. Move it or drop it after inspecting the frames. Draw words in
code because a model scattered glass letters across a scene.
