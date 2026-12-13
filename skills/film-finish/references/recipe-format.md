# The recipe: format and rules

The recipe tells another filmmaker, or a festival, exactly how the film was made: what was written, generated,
coded and fixed, with the prompts verbatim and every shot of the final cut. The format is the one the director
approved on film 2 ("Please Approve"); films 1, 3, 4 and 5 followed it. Files:

```
13-final/recipe/<slug>-recipe.html      the source: edit this
13-final/recipe/<slug>-recipe.pdf       generated from the HTML by headless Chromium; under 7.5 MB
13-final/recipe/img/*.jpg               every image the recipe uses: JPEG, at most 1200 px wide
```

Track the recipe images and both PDFs under the exceptions in `film-project/references/layout.md` section 8.

Start from `templates/recipe.html.tmpl` (film 2's structure and CSS, no film content). Fill `{{BUILT}}` with the build
time, `YYYY-MM-DD HH:MM PT` (every HTML carries it, director 12 Dec 2026). It is in the `<meta>` tag and printed
under the title (director, 13 Dec 2026: documents that leave the studio print it too).

## The sections, in order

| # | Section | What goes in it | Example subsections |
|---|---|---|---|
| 1 | Cover (`section.cover`) | the occasion line, the title (h1), one or two sentences of what happens, a still with its film frame, time, shot and how it was made, a key-value table: director, runtime (m:ss, seconds, frames at fps), format, published (date and link), the source files | |
| 2 | Overview | the idea and the visual rules; **the pipeline diagram** (inline SVG, one box per stage with tool and count); **the tools table** (stage, tool, version or settings as recorded, who ran it); recorded spends with their sources | Tools and versions, as recorded |
| 3 | Writing | lyric drafts, song rounds, how takes were ranked, the pick and the director's reason, the style prompts verbatim | Lyric drafts; Suno audition rounds; How takes were ranked; The final take; Two Suno style prompts, verbatim |
| 4 | Look development | sheet and still rounds, what changed and why, image prompts verbatim with kept results | Round 1: text seeds; Round 2: reference sheets first; Three image prompts and their results |
| 5 | Video | supplier and model, rounds, takes made and used, how shots were picked, video prompts verbatim with first frame and result | How shots were picked; Three Flow prompts, verbatim, with first frame and result |
| 6 | Lip sync, or The code build | how sung takes were made and placed, measured how, which shots; for code: engines, determinism, renders | Why the sung shots moved to Seedance; How the vocal stem was used; How sync was measured; the shots in the final cut |
| 7 | Edit and graphics | the conform, what the code draws, review rounds, the finish (upscale or native render, the check, the luma offset and its filter, the master) | Assembly, ffmpeg conform, graphics; Preview rounds; The Topaz upscale |
| 8 | Hand fixes | a table: where, what was wrong, what was done (or "left as is" with the director's dated words) | |
| 9 | Shot table | every shot of the final cut in order: thumbnail (the middle frame of the shot in the checked upload), id and title, in and out timecode and frame count, tool and round, the start of the prompt, the note from the edit data | |
| 10 | Learnings | numbered lessons, one or two sentences each, from the project's own notes; the credit block as published | |

Variants that were used:

- **Lip sync tested, not used** (film 1): section 6 says so in its heading ("Lip sync: tested, not used").
- **No lip sync and no code build** (film 4): section 6 named for what the film did instead ("Real material,
  mattes and fitted glass").
- **Code only** (film 5): Writing, then "Shot list", "Character bible", "The build" and "The reviews" in place of
  Look development, Video and Lip sync; Edit and graphics, Hand fixes, Shot table and Learnings as usual.
  `check_recipe.py --code`.
- **Mixed media**: section 5 for the generated takes, section 6 "The code build" for the
  code pieces; the shot table's tool column says which is which.

## Rules

- **Plain factual English.** No marketing words, no em-dashes.
- **Only facts from the project's files.** Every number, date, tool and prompt is read from a file of the
  project (the journal, the edit data, the job records, `FINAL.md`, the review notes). Name the files on the cover.
  Where a fact was not written down: "not recorded" (`<span class="nr">not recorded</span>`). Film 2's recipe says
  "not recorded" 15 times; that is the format working, not a fault.
- **Prompts verbatim**, in the `.prompt` blocks, exactly as sent. Shorten only in the shot table, with an ellipsis.
- **Spend** only from the provider's own record (the Topaz job record, the account page); otherwise "not recorded".
- Use `film-text` section 6a for tool credits. Credit the actual route recorded for this film.
- **No keys, no emails, no paths outside the repository**, no `file://` links. A path inside the repository in
  `<code>` is fine.
- **Real people**: as in the film's own credits and labels (`film-director` section 6). No private individual named.
- **Images**: JPEG files in `13-final/recipe/img/`, at most 1200 px wide, referenced by relative path; no PNG, no remote
  image, no `data:` image. Film 2's shot-table thumbnails were 240 px wide and its cover 1200 px. Film 2's recipe used 105
  images and printed to 2.35 MB; films 1, 3, 4 and 5 printed to between 2.19 and 2.60 MB.
- **Fonts**: the project's own font files by relative `@font-face` (from `13-final/recipe/`, `public/fonts/` is
  `../../public/fonts/`), or the template's fallbacks.
- **Diagram**: inline SVG, so it stays sharp in the PDF.

## Building it

Extract each shot thumbnail from the checked upload. Set `seconds` to the middle frame time,
`frame` to its number and `upload` as in `references/master.md` section 4.

```bash
ffmpeg -n -v error -ss "$seconds" -i "$upload" -frames:v 1 -vf scale=240:-2 -q:v 4 "13-final/recipe/img/t$frame.jpg"
```

Run the common print and review procedure in `film-finish` section 6.
