# The documentary chain

Use the real record first. Ask the director about any gap that needs illustration or reconstruction.
Read [The four rules](real-people.md#the-four-rules) and [What follows](real-people.md#what-follows-from-them)
before choosing a treatment. These production rules also apply to real inserts in fiction.

## Carry a source ID from collection to export

Where the `archive-footage`, `transcript` and `shotfinder` skills are installed, steps 1 to 3 use them (collect
and log, quotes with word times, contact sheets and clips); otherwise do the same by hand.

1. Collect each original into `04-archive/<source-id>/media/` at the best available quality. Keep the ID
   in filenames, `04-archive/SOURCES.md` and `04-archive/sources.csv`. Record creator, title, upload date,
   URL, retrieval date, duration, frame size, stated licence, basis, draft credit, SHA-256 and retrieval method.
2. Read captions or transcribe the interview with word times. Check names and numbers by hand. Listen
   across both ends of a quote. A six-second select dropped qualifiers at both ends and needed the
   speaker's next sentence to restore the meaning.
3. Find selects on timestamped contact sheets. Save each clip to `04-archive/<source-id>/out/` and log
   ID, source and in/out seconds (out exclusive) in `04-archive/<source-id>/clips.csv`. Keep handles.
4. Carry `sourceId` into the shot data, cut and visible source tag. The licence column records the uploader's
   statement. List unresolved rights for the director or a qualified reviewer. Keep an original fallback.
   A source the director names overrides the production's pick, every time: update the select and citation
   together. One link had to be supplied twice.

## The provenance column

Give each shot in `06-production/shots.json` one value. For the data shape see `film-project/templates/shots.json.tmpl`.

| Value | Required data | Treatment |
|---|---|---|
| `archive` | `sourceId` | Recorded footage or sound. Preserve meaning through cuts, crops and retiming |
| `interview` | `sourceId` | Cut on natural breaths. Keep the recorded voice and mouth. Use the same times for captions |
| `photo-move` | `sourceId` | Move only original pixels in code to reveal a detail or follow a gaze (`film-motion` section 3) |
| `generated-broll` | `label`, `tool`, `promptFile`; `references` when input images were used | Illustrative material. Use the credits-only exception solely as defined in the four rules |
| `reconstruction` | The same generated fields and any required consent records | Label on screen and in credits. Check period dress, vehicles, signs and technology |
| `graphic` | Checked source per dated fact | Draw maps, timelines and highlights in code (`film-graphics` section 4; their words: `film-text` section 6) |

If a process invents pixels, including a parallax fill, an upscaler that redraws detail or a redrawn face, keep
the original separate. Flag the change to the director rather than choosing the kinder word, classify the new imagery and label it. A source tag alone implies record.
Use the top-level `people` table and list person IDs on shots. Set `real: false` for designed characters.
Keep real people in their own attributed footage. Hold any proposed generated likeness for clarification
(`film-characters/references/likeness-and-consent.md`, “Keep the two records separate”). For inherited
generated material depicting a real subject, the checker expects `consent` to point to a nonempty
`04-archive/consent/<person-id>.md`. Passing this check cannot establish scope or authorise new use.

## The check

From the film root with the skill directory and credits file set, run the applicable checks.

```bash
check="$SKILLS/film-director/scripts/check_provenance.py"
python3 "$check" .
python3 "$check" 06-production/shots.json --root . --sources 04-archive/sources.csv --credits "$CREDITS"
python3 "$check" . --strict --sources 04-archive/sources.csv --credits "$CREDITS" \
  --cue-sheet "11-cut/$SLUG-cut-v03-generated-material.csv"
```

A project argument reads `project.json` paths `shots` and `sources` or the standard paths. An absent default
log skips membership checks. Pass `--sources` explicitly for real material and include an `id` column.
With `--credits` the check looks for credits-only labels. It fails on missing or duplicate IDs, invalid
provenance or a reversed or empty numeric range, missing labels or source IDs, unknown people and missing required consent files.
Strict mode also fails on overlaps, gaps, a credits-only reconstruction, generation fields on real material
and missing tool or prompt fields on generated shots. Inspect the labels in the picture and credits.

`--cue-sheet` writes one row per generated or reconstructed shot on success (`templates/cue-sheet.csv`).
Supply `fps`, `startFrame` and exclusive `endFrame` yourself. Missing ranges can escape the check. Track the sheet beside cut data and
the final copy beside `13-final/FINAL.md`. Keep private records out of publication. This is a studio form.
Check a broadcaster's or festival's own requirements.

## Real material in a fiction film

- For a screen inside generated footage keep the surrounding shot's provenance. Record the insert separately
  on the screens board with its own `sourceId` (`film-books/references/more-pages.md` section 2). Other
  creators' work on a screen is theirs: same treatment, and a credit.
  Overlapping it as a second primary shot would break the timing check. Verify the board against the log too.
- Leave the display blank for tracking. Film 3 set eleven news clips into televisions and kept the original
  broadcaster graphics visible. See `film-graphics/references/screens.md`, “Real news on a set”.
- Credit each select with publisher and date or artist, title and year. List timestamped links in appearance
  order. Use `film-launch` sections 2 and 10 and `film-text` sections 6, 6a and 7 for source cues, labels and
  disclosures.
  Check labels survive vertical crops. Fail any public page containing a private commenter's ID or permalink.
- Recheck real-world inserts at lock. A dispute on a sign had ended before release. Replace stale claims
  and keep a fallback. Ask about tone once and carry the decision into signs and launch copy.
