# The recipe: format and rules

The recipe tells another filmmaker, or a festival, exactly how the film was made: what was written, generated,
coded and fixed, with the prompts verbatim and every shot of the final cut. The format is the one the director
approved on film 2 ("Please Approve"); films 1, 3, 4 and 5 followed it. Files:

```
13-final/recipe/<slug>-recipe.html      the source: edit this
13-final/recipe/<slug>-recipe.pdf       generated from the HTML by headless Chromium; under 7.5 MB
13-final/recipe/img/*.jpg               every image the recipe uses: JPEG, at most 1200 px wide
```

These are the only images and PDFs git keeps outside an `out/` folder (film-project's `references/layout.md`,
section 8).

Start from `templates/recipe.html.tmpl` (film 2's structure and CSS, no film content).

## The sections, in order

| # | Section | What goes in it | Film 2 subsections, as an example |
|---|---|---|---|
| 1 | Cover (`section.cover`) | the occasion line, the title (h1), one or two sentences of what happens, a still with its film frame, time, shot and how it was made, a key-value table: director, runtime (m:ss, seconds, frames at fps), format, published (date and link), the source files | |
| 2 | Overview | the idea and the visual rules; **the pipeline diagram** (inline SVG, one box per stage with tool and count); **the tools table** (stage, tool, version or settings as recorded, who ran it); recorded spends with their sources | Tools and versions, as recorded |
| 3 | Writing | lyric drafts, song rounds, how takes were ranked, the pick and the director's reason, the style prompts verbatim | Lyric drafts; Suno audition rounds; How takes were ranked; The final take; Two Suno style prompts, verbatim |
| 4 | Look development | sheet and still rounds, what changed and why, image prompts verbatim with their results | Round 1: text seeds; Round 2: reference sheets first; Three image prompts and their results |
| 5 | Video | supplier and model, rounds, takes made and used, how shots were picked, video prompts verbatim with first frame and result | How shots were picked; Three Flow prompts, verbatim, with first frame and result |
| 6 | Lip sync, or The code build | how sung takes were made and placed, measured how, which shots; for code: engines, determinism, renders | Why the sung shots moved to Seedance; How the vocal stem was used; How sync was measured; the shots in the final cut |
| 7 | Edit and graphics | the conform, what the code draws, review rounds, the finish (upscale or native render, the check, the luma offset and its filter, the master) | The Codex assembly; The ffmpeg conform; What Remotion and Claude Code draw; Preview rounds; The Topaz upscale |
| 8 | Hand fixes | a table: where, what was wrong, what was done (or "left as is" with the director's dated words) | |
| 9 | Shot table | every shot of the final cut in order: thumbnail (the middle frame of the shot in the published film), id and title, in and out timecode and frame count, tool and round, the start of the prompt, the note from the edit data | |
| 10 | Learnings | numbered lessons, one or two sentences each, from the project's own notes; the credit block as published | |

Variants that were used:

- **Lip sync tested, not used** (film 1): section 6 says so in its heading ("Lip sync: tested, not used").
- **No lip sync and no code build** (film 4): section 6 named for what the film did instead ("Real material,
  mattes and fitted glass").
- **Code only** (film 5): Writing, then "Shot list", "Character bible", "The build" and "The reviews" in place of
  Look development, Video and Lip sync; Edit and graphics, Hand fixes, Shot table and Learnings as usual.
  `check_recipe.py --code`.
- **Mixed media** (film 6 shape, untested): section 5 for the generated takes, section 6 "The code build" for the
  code pieces; the shot table's tool column says which is which.

## Rules

- **Plain factual English.** No marketing words, no em-dashes (use a colon, a comma or two sentences).
- **Only facts from the project's files.** Every number, date, tool and prompt is read from a file of the
  project (the journal, the edit data, the job records, `FINAL.md`, the review notes). Name the files on the cover.
  Where a fact was not written down: "not recorded" (`<span class="nr">not recorded</span>`). Film 2's recipe says
  "not recorded" 15 times; that is the format working, not a fault.
- **Prompts verbatim**, in the `.prompt` blocks, exactly as sent. Shorten only in the shot table, with an ellipsis.
- **Spend** only from the provider's own record (the Topaz job record, the account page); otherwise "not recorded".
- **Credits** in `film-text`'s wording, the owner of tool credits (for example the video model named as it ran,
  stills credited as made via Codex). Never restate the wording here.
- **No keys, no emails, no paths outside the repository**, no `file://` links. A path inside the repository in
  `<code>` is fine.
- **Real people**: as in the film's own credits and labels (`film-director`). No private individual named.
- **Images**: JPEG files in `13-final/recipe/img/`, at most 1200 px wide, referenced by relative path; no PNG, no remote
  image, no `data:` image. Film 2's shot-table thumbnails were 240 px wide and its cover 1200 px. Film 2's recipe used 105
  images and printed to 2.35 MB; films 1, 3, 4 and 5 printed to between 2.19 and 2.60 MB.
- **Fonts**: the project's own font files by relative `@font-face` (from `13-final/recipe/`, `public/fonts/` is
  `../../public/fonts/`), or the template's fallbacks.
- **Diagram**: inline SVG, so it stays sharp in the PDF.

## Building it

```bash
python3 scripts/check_recipe.py 13-final/recipe --slug <slug> --no-pdf          # while writing
scripts/build_pdf.sh 13-final/recipe/<slug>-recipe.html 13-final/recipe/<slug>-recipe.pdf --pages <scratch>/recipe-pages
python3 scripts/check_recipe.py 13-final/recipe --slug <slug> --journal-md 13-final/PRODUCTION-JOURNAL.md
```

Then **look at every page image**: a table cut across a page, a thumbnail that is the wrong shot, a prompt block
broken over two pages, a caption that says the wrong frame. Fix the HTML and print again. The HTML is the source;
the PDF is generated and may be replaced.

Shot table thumbnails, from the published film at the middle frame of each shot:

```bash
ffmpeg -v error -ss <seconds of the middle frame> -i 13-final/master/out/<slug>-4k-upload-vNN.mp4 -frames:v 1 -vf scale=240:-2 -q:v 4 13-final/recipe/img/t<frame>.jpg
```

## What the checker found in November 2026

Run on the recipes of films 1 to 5, `check_recipe.py` found a 1218 px contact sheet in one recipe, a 1920 px
journal still in another, and one Markdown journal without its tools table. Run it before anyone sees the pages.
