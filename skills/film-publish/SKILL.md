---
name: film-publish
description: "Build or migrate a local release page from publish.json. Check calendar conflicts, files, credits, upload settings, draft status and the checklist without posting anything."
---

# Build the release page

## 1. Gather approved material

Use `film-launch` §§2-8 and §10 for the pack, disclosures, social links and calendar, `film-finish` §§5-7
for delivery and PDF checks and `film-shorts` §§2, 6-7 for openings, text and delivery.
The director controls publication. This builder only reads local records. The page includes
private copy paths. Keep it local.

## 2. Fill the film's data

Adapt `templates/publish.json.tmpl` in `13-final/launch/publish.json`. Follow
`references/schema.md` for fields, calendar precedence, counts and status. Template paths name
film inputs to replace. Reference the existing text files so a correction reaches every copy block.

- Start with the release row ID, current status and what the director still needs to decide.
  Read external calendar locations from the film's `project.json`. A duplicate date can go stale.
- Check the actual upload file with `ffprobe` for duration, frame count, frame rate and colour tags.
  A master once stayed marked coming after it existed. Check the file behind each setting.
- Use one setting per row. Put the reason in `note`. Include only viable thumbnail choices.
  Fill open decisions with a recommendation and dated decisions with the director's words.
- Match each Short to its stable key. Remove old cover paths so the player shows frame zero.
  Name the external post rows for the Buffer ledger. A saved tick cannot establish publication.

## 3. Build from the film root

Set `SKILLS` to the directory containing the skills. The builder imports the sibling
`film-books/scripts/pagekit.py`. For a separate installation put its scripts directory on `PYTHONPATH`.

```bash
builder="$SKILLS/film-publish/scripts/build_publish_page.py"
data=13-final/launch/publish.json
python3 "$builder" "$data" --check --upload-txt 13-final/launch/youtube/UPLOAD.txt   # the link to the file it will write
python3 "$builder" "$data" --strict --upload-txt 13-final/launch/youtube/UPLOAD.txt
```

Use `--social DIR` to override the social folder, `--out FILE` for a mapped layout.
Default output is `13-final/pages/publish.html` in a numbered film. Omit `--upload-txt`
unless the pack needs a generated text checklist. Run the pack builder first if it supplies
an `include`. Edit the sources and rebuild. Never hand-edit the generated page.

## 4. Resolve findings

`--check` writes no outputs. Missing inputs, invalid statuses and unresolved explicit calendar IDs
fail. List future files in `missing` and mark their entries `expected: "coming"`. During drafting
review warnings for placeholders, credits, counts, dates, weekly conflicts and PDF sizes.
Use `--strict` for release so unresolved warnings stop the build. Correct scheduling at its source.

## 5. Migrate an older page

Keep the mapped film layout until the director authorizes a move. Preserve the existing checks,
Markdown outputs and checklist IDs so links and ticks survive. Move generated values into an
include, convert raw form lines to settings, and compare old and new sections for omissions.

## 6. Review before handoff

Follow `film-books` §§6, 8-9 for decisions, serving and visual review. Have the lead check the
timeline, paused players, narrow settings table, thumbnail picks, editable counters, copy buttons,
tick reset and export, open and missing states and both themes. A browser edit changes only the
current copy. Record decisions, update source text and rebuild. Run `film-project/scripts/check_layout.py`
on the film and record the result in the handoff.
