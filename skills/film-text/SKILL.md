---
name: film-text
description: "Score an English lyric draft for singability, time words to the recorded vocal, set hooks and karaoke, check reading time, write lower thirds, quotes and source labels, credit the tools used, and build and verify switchable captions. Use for lyric videos, documentary text, end credits, late words or unreadable type."
---

# Film text

Keep words in data. A label typed in a component survived a shot replacement.
Build timed lyrics and captions from the same corrected words. Make labels and credits from the same shot records.

## 1. Files and decisions

Run examples at the film root. Set `SKILLS` to the absolute directory containing the skills and `scratch` to a work directory.
Use film-project section 3 for the layout and section 5 for the source files. Check the layout before handoff.

```bash
text="$SKILLS/film-text/scripts"
data=src/vfx/data
words=03-review/analysis/words.json
```

The Python tools run with `python3`; `analyze_audio.py` also needs numpy and scipy, `inspect_vocal.py` numpy,
ffmpeg and (for its PNG) matplotlib, or run them with `uv run`. Run the JavaScript checks and writers through
`bash "$text/text.sh" NAME` with Node installed. Each command takes `--help`. See [test coverage and limits](references/verification.md).

Keep short filenames below in `src/vfx/data/`. Flag unplanned lettering or logos for review before
setting text. A generated sign can look like an intended claim.

| Film data | Edit here | Derive or check |
|---|---|---|
| `02-treatment/words/lyrics-vNN.md` | Draft with the director | Score before generation |
| `03-review/analysis/words.json` | Record evidence for each timing fix | Build `cards.json` in `src/vfx/data/`, check hand edits |
| `hookCards.json` and `phrases.json` | Hook ids and phrase layout | Regenerate timing, check drift and word coverage |
| `text-cards.json` | Names, dates, quotes, labels | Match `06-production/shots.json` and source ids |
| `dialogue.json` | Speech, speakers, sound cues, evidence | Generate and validate `film.en.vtt` with the cards |
| `11-cut/credits.md` | Approved names and actual contributions | Check against the cut, carry into `13-final/FINAL.md` |

## 2. Before the song

Score each draft at film-ideation section 1, before asking to generate music. A grid can expose a line that
will be rushed. Compare rewrites and listen to the picks. The numbers have no pass mark.
Use [lyric score, part 1](references/lyric-gate.md) for the dictionary, commands and rewrite loop.
Check factual claims even when sung. Use film-ideation section 1 for sources and section 3 (`references/screen-copy.md`) for screen copy.

## 3. The word clock

Use film-takes section 5 for the chosen recording, stem and first word table.
[Check what was sung](references/word-clock.md), convert to [film frames](references/clocks.md)
and inspect questionable consonants before adjusting the table. Rebuild after a new vocal, offset or edit.

## 4. Timing rules

Write the reading sizes, holds, cut crossings and signed exceptions in the graphics spec.
Text ends with its shot unless its row says `crossesCut`: a leftover label in the next shot reads as a mistake.
[Reading sizes and holds](references/lyric-design.md#8-reading-sizes-and-holds) distinguishes the two
worked standards from the minimum for word cards and screens. Check the actual cut after each change.

## 5. Placement and look

Decide with the director whether to show lyrics, which words and whether viewers can turn them off.
[Lyric design](references/lyric-design.md) covers samples, type, placement, cuts, fades and the vertical reset.
Build [phrases and hooks](references/hooks-and-cards.md) or a line layer. For implementation use film-graphics section 4.
Run the [word coverage gate, part 2](references/lyric-gate.md) on every styled version before rendering.
Check readability and timing on the delivered picture. A logged word can be invisible behind a prop.

## 6. Documentary text

Use [documentary text](references/documentary-text.md) for the card format, lower thirds, slugs, quotes,
source tags and burned subtitles. Check [labels and credits](references/credits-and-labels.md) before export.
For the source log, consent and cue sheet use film-director section 6.

## 6a. Credits wording for the tools

Use the [credit wording table](references/credits-and-labels.md#credit-wording) for every delivery.
Start from [the credits template](templates/credits.md). The same reference covers an optional crawl.

## 7. Captions

[Build, validate and mux captions](references/captions.md). Test both states and the separate upload file.
Check the chosen language, filename and last cue against the exact film being released.
Use film-conform section 8 for export and film-launch section 2 for the upload description.

## 8. Review

For a close creative decision use film-director section 3 and film-books sections 1 and 4. Give the lead the samples
and measured issue for a page with the choice beside the picture. Report the result first, including
unresolved words, label errors or unsigned exceptions. Keep test failures in the working log.
