# The production journal: format and rules

The journal is the short companion to the recipe: the steps in the order the film was made, the tool at each step,
what was fixed by hand, and what was learned. The format is the one approved on film 2 ("Please Approve"), used
again on films 1, 3, 4 and 5. Three files carry the same facts in the same order:

```
13-final/recipe/<slug>-production-journal.html    the source of the PDF
13-final/recipe/<slug>-production-journal.pdf     headless Chromium; under 7.9 MB
13-final/PRODUCTION-JOURNAL.md                    in the stage folder, for reading in the repository
```

Start from `templates/production-journal.html.tmpl` and `templates/PRODUCTION-JOURNAL.md.tmpl` (film 2's
structure and CSS, no film content). Fill `{{BUILT}}` as for the recipe.

## The parts, in order

1. **Title** "<Title>: production journal", and one line: director as credited, runtime, size, fps, published
   date, link (or "not published yet").
2. **One still** with its caption: film frame, time, shot and how the frame was made. The same still as the
   recipe's cover is fine. JPEG, at most 1200 px wide.
3. **One paragraph**: what happens in the film, then the sentence that says what the journal is and that missing
   facts read "not recorded".
4. **The steps**: a numbered list (`ol class="steps"`), in the order the work happened. Each step has a short
   title as a verb phrase ("Write the lyric", "Make the song"), what was done with counts from the files, and its
   tool on its own line: `Tool: <tool>.` or `Tool: not recorded.` Film 2 had 14 steps, films 1 and 5 13, film 3 16.
5. **Tools and what they made**: a two-column table, tool and what it made, in `film-text`'s credit wording.
6. **What we fixed by hand**: a list, each item where, what was wrong, what was done; then what was left as is
   with the director's acceptance, as in `FINAL.md`.
7. **Learnings**: numbered, one or two sentences each.
8. The credit lines that must travel with the film, if any.

A typical order of steps in the director's process (keep only what happened): treatment; lyrics; song; research
and scenario; the pre-production package; sheets, props and sets; first frames; video takes or the code build;
lip sync; conform and rough cut; the motion pass; review rounds; the final cut; the upscale or native render;
captions; the master and upload file.

## The Markdown file

`PRODUCTION-JOURNAL.md` holds the same facts. The template uses the same numbered steps with a `Tool:` line, the
`| Tool | What it made |` table, a "What we fixed by hand" heading and a "Learnings" heading. Film 2's Markdown
grouped its steps under Writing, Shooting and Editing headings instead; `check_recipe.py` warns about that form
but does not fail it. It fails a Markdown journal without the tools table (film 4's had none).

Image paths in the Markdown are relative to the journal's own folder, `13-final/` (`recipe/img/cover.jpg`).

## Rules and checks

Use `references/recipe-format.md` under “Rules” for evidence, credit and publication checks.
Reconcile steps with `DECISIONS.md`, `FINAL.md`, job records, review notes, edit data and git history.
Follow `film-finish` section 6 to print and check all three versions together.
