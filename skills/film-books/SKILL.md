---
name: film-books
description: "Build local director pages with pagekit. Use for a timed shot list, production book, generation queue, storyboard, round gallery, lip-sync picks, cut review, notes, contact sheets, strips, grids or page checks. Put each decision with its picture and keep failed takes in logs."
---

# Film books

Show the director what is ready and which decision is needed. Build each page from the film's records.
Editing a generated page loses the correction when files arrive and the page is rebuilt.

## 1. One format and one source

Use [pagekit](references/pagekit.md) for **every director page**, including project-specific builders.
Different page designs made the director relearn the controls between films. Put the result or question first
and fold technical detail. The page shows runnable work and kept material only. Failed takes remain in logs,
including their names, prompts and thumbnails. Never hide a rejected clip inside a fold or a page's JSON.
Show a moving option as a playing clip with its sound in each aspect, and a still as an image, never in a
player: the director could not approve stills for a moving thing. Approved pieces stay visible, grouped by
type, after their question is answered: the question goes, the record of what was chosen stays.

Work from the film root. Set `BOOKS` to this skill directory. Use `film-project`, `references/layout.md`
for stage paths. Keep inputs in their owning stage, project builders in `tools/`, generated HTML in the stage's
`pages/` and media in `out/`. Every builder, project ones too, has `--check` (validate, write nothing), fails on a
broken local link, writes a sibling `.part` then renames, and never autoplays. Every page shows `built
YYYY-MM-DD HH:MM PT` at the top and exports it as `pageBuilt` (director, 12 Dec 2026: a date alone could not tell
two builds of one day apart); pagekit's `page()` does both, `check_pages.py` fails a date-only stamp. Keep links relative.
One writer assembles the data so simultaneous changes cannot erase each other.

## 2. Choose the page

| Decision or task | Source and builder |
|---|---|
| Pick the song by ear | `film-ideation` section 2. Update `01-song/pages/takes.html` in place, newest round first. Use the Suno embed iframe and download only the pick (checked 12 Dec 2026). |
| Check timing against the song | `scripts/build_shot_list_page.py` reads `06-production/SHOT-LIST.md` and the master. Shot buttons pause and seek. |
| Review cast, looks, props, walls, sheets and shots | `scripts/build_production_page.py` reads `06-production/shot-inputs.json` and `06-production/catalog.json`. See [preproduction](references/preproduction-pages.md). |
| Approve cameras before first frames | `film-blockout`, locations page. One wall view hid the reverse angle. |
| Run a round | Use section 4 or add `--generate-now 09-takes/generate-now.json` to the production page. |
| Review a stills round | Use `film-stills`, “Review and file checks”, then a board of kept picks at full size. |
| Pick sung takes or review a cut | Use section 3. |
| Read research, review screens or trace sources | [Other page patterns](references/more-pages.md) includes `templates/screens.json.tmpl`, the hub, archive and wiki. |
| Deliver videos | `film-launch` section 8, or `film-publish`, section 3 for the film. |

Build the books before generating images. Late books copied the first images' faults into later rounds.
For `templates/book.html` (working book), `templates/board.html` (the storyboard: one drawn panel and notes per shot; it
refuses placeholder panels, see [Storyboard panels](references/book-patterns.md#storyboard-panels-director-12-dec-2026))
or `templates/review.html` (film, jumps and notes), use the same builder and [card schema](references/card-schema.md).

```bash
python3 "$BOOKS/scripts/build_book.py" 09-takes/book-r2.json --root . --check
python3 "$BOOKS/scripts/build_book.py" 09-takes/book-r2.json --root . --text 09-takes/book-r2.md
python3 "$BOOKS/scripts/build_book.py" 06-production/board-book.json --root . --template "$BOOKS/templates/board.html"
python3 "$BOOKS/scripts/build_book.py" 12-notes/notes-v4.json --root . --template "$BOOKS/templates/review.html"
```

The default page is `pages/<data-name>.html` beside the data. Use `--out` to choose another name.
The template markers `<!--BOOK:TITLE-->` and `<!--BOOK:DATA-->` insert an escaped title and checked JSON.
The builder supplies the pagekit document. [Book patterns](references/book-patterns.md) explain the design.

## 3. Cut review and lip-sync picks

Use [cut review](references/cut-review.md) for `scripts/build_cut_review.py`, the clean and labelled cuts,
notes, history, strips and verdicts. Keep a separate page for each version. A missing change is easiest to
spot by opening the previous version at the same frame.

For sung work pass a screened list from `film-conform`, `references/lipsync-timeline.md`. Remove failed and
unreviewed takes first. Mark the suggested `recommend` as `keep` or `drop` per candidate. Only a returned
choice is a pick. The lead checks the master, cut and word clock before interpreting a lag. Stems once put
the same line 15 to 17 frames apart.

```bash
python3 "$BOOKS/scripts/build_lipsync_pick.py" "$TAKES" --words "$WORDS" \
  --out 09-takes/pages/lipsync-pick.html --media 09-takes/seedance/out/pick --key film-lipsync-r01 --check
```

Set `TAKES` to the checked JSON and `WORDS` to word timings in master seconds. Omit `--words` and its value
if absent. Remove `--check` to write previews with FFmpeg, ffprobe and fc-match. Use a fresh media folder
when the lag or master changes because previews are reused. Step with comma and period, Shift for five frames,
set IN and OUT (out exclusive), loop the range, mark sync, add notes and copy picks as JSON. Record take and
film frames separately. If the director defers review until final, preserve his locks and mark provisional
placements as the lead's choices awaiting review. A measured lag cannot approve a mouth movement.

## 4. Cards for work and decisions

Use `scripts/pagekit.py` from the skill or install its three files together beside the project builder.

```bash
python3 "$BOOKS/scripts/pagekit.py" --install tools
python3 "$BOOKS/scripts/pagekit.py" --version
```

- On a generation page show the order, settings, original attachments in upload order, copyable prompt,
  exact save name for a still (a video download keeps the supplier's name; ingest names the take, `film-takes`
  section 1), usable range and checks. Explain the fault behind each change. Without evidence the
  team argued the same repair again. Follow `film-director` section 4 for generation and spending.
- Build new still and repair cards for the director in Flow per `film-stills`. For take packs use
  `film-flow` sections 3 and 4 or `film-seedance` section 3. Keep units, first pass, retry ceiling and rate date
  from the approved plan. A tick counts work and cannot authorise spending.
- For choices use `choice` beside the picture or `pick` on each alternative. Only picture-free questions
  go in `decisions`. A detached number made the director scroll back and lose track of which take he saw.

## 5. Status comes from disk

Rebuild on arrival. Use [the state rules](references/card-schema.md) to distinguish missing inputs, runnable
jobs, takes received, other routes and edit-only shots. An arrival does not prove quality. Check verdicts and
hashes as well. A renamed download may need first-frame matching (`film-takes`, intake).
Keep blocked work as dependency text under **Later**, without a runnable prompt or missing image.
Use the internal Markdown list for planning. Record sign-off separately in the project decisions log.

## 6. Present the decision

[Presenting decisions](references/presenting-decisions.md) covers review, returning notes and approved
external copies. Use `film-director` section 3 for checkpoint scope. Ask in one line (through the producer where the studio has one),
with a pre-ticked recommendation. Money requires a separate explicit answer. A default recorded as a decision
before the director saw the page had to be withdrawn.

## 7. Sheets

Use [sheets, strips and grids](references/sheets.md) to inspect the delivered picture. Label each tile with
the clock and frame number, light the used range, and inspect consecutive frames for movement. Use
`scripts/take_strip.py` for a clip, `scripts/cut_sheets.py` for the cut, `scripts/film_sheet.sh` for a run
of base frames and `scripts/grid.sh` before typing coordinates. Open each result. A third arm went unnoticed
in a 230 px tile, so inspect hands, faces, props and text at full size.

## 8. Serving

```bash
bash "$BOOKS/scripts/serve.sh" --check 3104
bash "$BOOKS/scripts/serve.sh" . 3104
```

Check for an existing server first. Exit 3 means the port is occupied. Never replace a running server.
Serve the common film root on loopback only because working pages contain unreleased material. Link image
files directly. One embedded board added 105 MB to searches and symlink mirrors returned each file twice.
Keep a stable address and storage key between builds. Give the director one link. Never open it unasked or
autoplay media. Use `preload="none"` or `metadata` and pause before seeking.

## 9. Page checks

The lead handles browser work, rendering and screenshots. Codex never runs browsers in its sandbox.
Open director pages in the director's browser when requested (Brave Origin in this studio). Use a working Chromium for screenshots, one browser at
a time (studio setup checked 12 Dec 2026).

```bash
python3 "$BOOKS/scripts/check_pages.py" 06-production/pages/PRODUCTION.html
python3 "$BOOKS/scripts/check_pages.py" 06-production/pages/PRODUCTION.html --render 06-production/out/page-shots
```

1. Run the static check after each build. Fix broken links and anchors, embedded images, remote assets,
   autoplay and detached choices. Use `--suno` only on the listening page. Investigate size and preload warnings.
2. The lead inspects screenshots at **1440 and 390 px, light and dark**, including lower sections, open folds,
   tabs, filters, empty states, errors, decisions and the JSON export. Check clipping, legibility, spacing,
   alignment and sticky controls. Verify original attachments, paused players, jumps, copy text, notes,
   reload and reset. Static checks cannot catch overlap or a copy button wired to another card.
   Headless Chromium does not scroll to an `#anchor` before the shot: to see a lower section, raise `--height`
   or render a temporary copy with the other sections hidden, then delete it.
3. Fix the source, rebuild, look again and report which views and states were checked. If a browser is
   unavailable, record the missing review. A static pass alone never establishes visual approval.
