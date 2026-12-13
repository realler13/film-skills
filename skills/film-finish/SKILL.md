---
name: film-finish
description: "Lock a director-approved final cut at C10, plan a clean-plate Topaz upscale or native 4K render, check frames and levels, make and verify the master, upload file, recipe, production journal and world book, and hand off for release. Use for final export, credit estimates, patch jobs, master checks or documenting a finished film and its world."
---

# Finish the approved cut

Keep the edit, timing, picture content and sound identical to the lock. Work from the film root.
Set `SKILLS` to the directory containing the skills and `F="$SKILLS/film-finish/scripts"`.
Use Python 3, Bash, ffmpeg and ffprobe; `upscale.sh` also needs curl, jq and md5sum, `upscale_check.py` numpy and
opencv-python-headless, `build_pdf.sh` Chromium and poppler (`pdftoppm` for `--pages`), `build_world.py` the film-books `pagekit.py`. Each script accepts `--help`, which lists its needs.

## 1. Final lock

Wait for the director's “final” at C10 (`film-director`, checkpoints). An early upscale can mean a second bill.

1. Compare the final against the approved preview key by key, including edit, base and render props.
   Ask about any difference the director did not request.
2. Fill `13-final/FINAL.md` from `film-director/templates/FINAL.md.tmpl`. Record file, size, fps,
   frame count, duration and SHA-256 of the cut. Hash the edit data, base and render props too.
   Quote and date changes and accepted faults so a later session leaves them alone.
3. Snapshot the sources under `checkpoints/` with `film-director/scripts/checkpoint.sh --hash`.
   Copy mutable files. Hard links share in-place changes.
4. Present the finish plan, time estimate, range and total cap with the lock. Ask for approval
   before any billable step.

## 2. Which path for each element

Follow `references/paths.md` for a generated base, native code or mixed reel. Send only clean
generated video plates to Topaz. Baked type can be redrawn and code frames cost credits needlessly.
Use the approved edit, plate coordinates and tracking for the native 3840x2160 composite.

## 3. Topaz

Use `references/upscale.md` sections 1 to 4 for the silent copy, offline probe, current estimate,
spending guard and resumable job. Section 4 lists historical bills.
For a re-cut use section 8. For documentary material read section 9 first.

## 4. The check

Run `scripts/upscale_check.py` on each reel or plate against its own source. Follow
`references/upscale.md` sections 5 to 7 for limits, per-film luma correction, black and audio.
Keep the report next to the job record. Bring failures and the affected frames to the director.
Record any accepted exception as such. A flat black fade once produced a false 1,970 px shift.

## 5. Master and upload

Use `references/master.md` for encode lines, colour tags, sound, caption pair and the two
`scripts/check_master.py` runs. Check the composite against the lock frame by frame, including
every boundary. Keep media in `13-final/master/out/`, checks and `SHA256SUMS` in `13-final/master/`.
Record the encode commands, jobs, checks and both hashes in `FINAL.md`. Set `finish.master` and
`finish.masterSha256` in `project.json` and check G10 in `film-project/references/gates.md`.

## 6. Recipe and production journal

Use `references/recipe-format.md` for the ten sections, variants, evidence and shared rules.
Follow `references/journal-format.md` for the shorter account in HTML and Markdown.
The HTML templates are print sources. For director review use `film-books` sections 4 and 9
and `film-books/scripts/pagekit.py`. Show kept frames and put each choice by its picture.
Keep failed takes in logs. The lead handles browser work, screenshots and PDF printing.
Use a working Chromium for printing and the director's browser for director pages (Brave Origin in this
studio, checked 12 Dec 2026). Never run a browser inside a sandboxed worker (such as Codex): it has no display.

Set `slug` to the film id and `scratch` to its external scratch directory. Run these commands as the lead.

```bash
R=13-final/recipe
python3 "$F/check_recipe.py" "$R" --slug "$slug" --journal-md 13-final/PRODUCTION-JOURNAL.md --no-pdf
for doc in recipe production-journal; do
  bash "$F/build_pdf.sh" "$R/$slug-$doc.html" "$R/$slug-$doc.pdf" --pages "$scratch/$doc-pages"
done
python3 "$F/check_recipe.py" "$R" --slug "$slug" --journal-md 13-final/PRODUCTION-JOURNAL.md
```

Add `--code` to both checks for all-code films. Inspect every printed page, especially table
breaks, thumbnails, prompt blocks and frame captions. Fix the HTML and print again. Verify facts
against the sources by hand. The checker caught oversized images and a missing tools table,
but cannot tell whether a prompt is genuine.

## 6a. World book

Every film ends with a world book: all characters, locations, props, institutions and lore, facts only
from the project's files, gaps marked PROPOSED for the director. Follow [the world book](references/world-book.md):
fill `06-production/world/world.json` from `templates/world.json.tmpl`, then
`python3 "$F/build_world.py" .` writes `WORLD.md`, `pages/world.html` and the director's
`pages/world-proposed.html`. Send that page with the C11 package; record the answers in `DECISIONS.md`.

## 7. Hand-off

1. Add recipe, journal and world book paths to `FINAL.md`. Report readiness and exceptions first.
2. Route upload checks and copy to `film-launch` sections 1 and 2, release data to `film-publish` section 2
   and Shorts to `film-shorts` section 1. Follow `film-shorts/references/delivery.md` for social
   hard links and `15-buffer/links.json`.
3. With `publish.json` in place, run `python3 "$SKILLS/film-project/scripts/check_layout.py" .`.
   Check the evidence in `film-director/references/checkpoints.md`. Ask for package approval and
   a release slot at C11. Record the answer before checking G11 with `film-project` section 2.
