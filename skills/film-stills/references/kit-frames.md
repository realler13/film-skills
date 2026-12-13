# Inspect an inherited stills book offline

Use this only to reconcile existing files. The old command-line generator is outside the studio image
route. Never submit an image, retry an uncertain job or copy credentials from an old project.

## Read the old records

An inherited Claudia kit book (MIT, claudia.gallery) can have a `stills` object keyed by ID. Paths
are relative to the book's directory. Without `file` the local output is `frames/<id>.png`. For an
edit, `from` is the source ID or path before the ordered `images`. Keep the source, output and
sidecar together. The earlier book expanded subject, look and world placeholders from its own fields.
Recover the resolved wording and check it against the current bible before making a fresh card.

```bash
python3 "$SKILLS/film-stills/scripts/stills_status.py" 08-frames/out/kit/book.json --frames-dir frames --json
python3 "$SKILLS/film-stills/scripts/contact_sheet.py" 08-frames/out/kit/contact-01.jpg 08-frames/out/kit/frames
```

The paths above describe a film's existing archive. Preserve previous numbered files and their checks.
Map IDs and verified hashes to the stage's picks. Keep the prompts in the tracked prompt files, since
`out/` is ignored. Use `references/task-file.md` for any missing work.

## Historical notes, unverified

These are dated notes for interpreting old records, never a quote or a current model choice.
The November 2026 test listed jobs and previewed costs without making a paid still. A shared ledger
included video, so its total alone could not establish the actual image charge.

- About $0.13 a still at high quality for GPT Image 2.6 at list price (November 2026; re-check before quoting).
- List prices in the code (Replicate, November 2026; re-check): low $0.05, medium $0.09, high $0.128, xhigh $0.25, max
  $0.50 an image. The ledger holds estimates at list price, not invoices.
- Older Midjourney prompt endings included `--ar 16:9 --v 8.2 --raw --hd`. Parameters and version numbers
  are as of November 2026; re-check. Do not paste these switches into a Flow card.
