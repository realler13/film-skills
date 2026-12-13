# Documentary text

Read [The four rules](real-people.md#the-four-rules). Use film-ideation section 1 for facts,
film-director section 6 for the source log and film-graphics section 4 for layers.

## One data file

Start `src/vfx/data/text-cards.json` from [the card template](../templates/lower-third.json.tmpl).
Use a unique id and absolute film frames `[in,out)`. Recheck all rows when the cut moves.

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

## Lower thirds

- Record the person's spelling and agreed role with their dated consent. A recogniser can misname them.
  For anonymity use a role throughout, including captions, source ids, tags and filenames. Use hands,
  silhouettes or a clearly labelled fictional stand-in. Alter a voice only with consent.
- Set the name and smaller mono role in two lines at most. Use one safe slot clear of faces and
  [captions](captions.md). Identify on first speech and after long absences. Avoid carrying a name onto
  another face. A lower third past eight seconds triggers a warning.

## Dates, places and slugs

Mark factual slugs `"fact": true`. Give a source for the exact claim. Use a range only when supported.
Log the check date and why any lines were dropped. Agree typography once, including dates, separators,
minus signs, thousands and clock formats. False precision can make an invented prop look like archive.

## Quotes

- Match the source word for word, marking omissions with an ellipsis and insertions in brackets.
  Attribute the speaker, occasion and date. Cite the log id plus timecode or page. Mark translations
  and name the translator. A 20-word tier A quote needs at least five seconds.
- Keep the URL, excerpt bounds, speech timings and evidence for clean edges. In a keynote clip the
  automatic transcript lost a word that the publisher's captions and the recording preserved.

## Source tags

- Show holder or publisher, item and date or timecode on the real clip. Use a mono chip with an opaque
  backing. Use tier B for evidence, tier A when the source is the point. Keep attribution in the description.
- A programme lower third belongs on its screen. Put the film's own tag and subtitles outside the glass.
  Check props throughout. A project-specific `clearOfProps` flag is no proof. Avoid a fictional brand or
  notice next to a real source tag or number card.
- End tags with the footage. A keynote swap changed the year and required a new tag, ticker, caption
  and credit. Mark previews that still show the old clip.
- For generated shots use [From shots to labels](credits-and-labels.md#from-shots-to-labels).

## Burned subtitles for a premise line

A viewer on a quiet phone needed to understand a quote. Align the known words against the clip sound,
check by ear and compare the displayed words to the caption cue. Keep attribution beside the speaker.
In film 3, successive cards could not fit 96 characters in six seconds. Building a block phrase by
phrase and holding it to the end gave each phrase time. That film applied the rule to all speech.

## Before export

```bash
bash "$text/text.sh" check_text_cards "$data/text-cards.json" --shots 06-production/shots.json --strict
```

Use integer film frames for `startFrame` and `endFrame` on labelled shots. If the source lists starts only, derive
ends in a check copy from the next start and film length. For different cut boundaries supply `--cuts FILE`.
The check covers fields, tier holds, slots, cuts and label timing. Strict mode also rejects warnings,
including a reconstruction marked credits only. It cannot verify evidence, visual clearance or font size.

Have the director compare names, roles, dates and quotes with the sources. Inspect every row over
delivered frames and test with captions. Check essential text at 360 px wide. Draw at delivery size.
See [reading sizes and holds](lyric-design.md#8-reading-sizes-and-holds).
