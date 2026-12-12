---
name: film-publish
description: "Builds one local release page per film from a publish.json data file and posts nothing: status and the release slot read from the posts calendar (never typed in), a one-release-a-week check across every film, a timeline merged with the calendar, the film as a paused player, the 4K master, upload file, FINAL.md, recipe and journal PDFs from film-finish, upload settings as cards, a checklist with real checkboxes, every postable text in a copy block with a live count, Shorts as cards, the Buffer draft state of the film and its posts, and the social folder when one is given. Use when asked to build the publish page, make the release page, what is left before release, is the film in Buffer, or migrate the posting pack."
---

# Film publish

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`13-final/launch/publish.json` and `13-final/pages/publish.html` (and `13-final/launch/youtube/UPLOAD.txt` with
`--upload-txt`); never create new top-level folders; run check_layout.py before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

One page per film or project that answers, at a glance: **what state is it in, when does it come out, what do I
upload and how do I fill the form, what do I paste where, what is still to do, and what is still undecided.** It is
the working page for release day and the record afterwards. **It posts nothing, schedules nothing, plays nothing.**

It complements `film-launch` (the platform pack, the film's X thread, the long post) and `film-shorts` (the
Shorts' texts and calendar), which write the texts and check them. This skill takes those texts, the upload decisions and the calendar's dates and lays them out for the
person doing the upload. A text block in a `<pre>` is a wall: the director called one "not really user friendly".
Settings are cards, thumbnails are pictures, checks are checkboxes, every text has its own copy button and count.

The global posts calendar (one file for every film and channel, see `film-shorts`, section 7) stays the single source
of dates. The page reads it, shows this film's rows, and flags any date in its own data that disagrees. It never
writes to it. Moving a date is done in the calendar, by its own builder, and the page is rebuilt.

## 1. When to use it

- A film is approved and its launch texts exist: build its page before the upload day.
- A film is already out: build a page that records what went up (link, settings as uploaded) and carries its later
  life (re-posts, Shorts with their links and dates).
- A project is in production: a page with the plan so far, placeholders and open decisions, so the release is a
  matter of filling gaps, not starting from nothing.
- An existing posting page shows settings as raw text: migrate it (section 5).

## 2. The data file

`13-final/launch/publish.json` (the `publish` key of `project.json` `paths`), beside the launch texts it points to
(`13-final/launch/youtube/`, `x.md`, `linkedin.md`, thumbnails in `13-final/launch/out/`). The page it builds is
generated, so it goes in `13-final/pages/publish.html`.
Field by field: `references/schema.md`; a filled example: `templates/publish.json.tmpl`. In short:

| Part | What goes in |
|---|---|
| `film` | title, key (the calendar's film key), status, release (date, time, zone, the calendar row of the upload), links |
| `player`, `files` | the player file and any other files; `"expected": "coming"` for one not made yet |
| `finish` | from `film-finish`: the 4K master, the upload file, an X encode if X refuses the 4K file, `FINAL.md`, the recipe and the production journal (PDF, HTML, Markdown) |
| `buffer` | the ledger to read and the row ids whose Buffer state to show (by default the release row and the film's X and LinkedIn rows) |
| `socialDir` | the social folder, relative to publish.json or absolute; no default (or pass `--social`) |
| `upload` | the form as key/value settings, the disclosure answer with its reason, captions, thumbnails, end screen |
| `youtube` | titles with reasons, description, tags (as `{"file": ...}` so the pack's text files stay the source), link |
| `x`, `linkedin`, `posts` | threads and posts; an item names its calendar row (`"calendar": "x-film"`) for its date |
| `submissions` | chart and channel sites with their form fields |
| `shorts` | per Short: key, file, cover, status, YouTube texts and link, X texts; dates come from the calendar by key |
| `checklist`, `decisions`, `missing` | what to do, what is decided or open (who, when), what does not exist yet |
| `timeline` | steps that are not posts (upload, render, check); the calendar's rows of this film are added |
| `calendar` | where the posts calendar (and the Shorts calendar) and their pages are; the film key; extra row ids; `releaseKinds` for the weekly check |
| `include` | JSON files a project's own builder generates, merged in (keys of publish.json win) |

## 3. Build it

```bash
python3 scripts/build_publish_page.py 13-final/launch/publish.json --check          # validate, write nothing
python3 scripts/build_publish_page.py 13-final/launch/publish.json                  # writes 13-final/pages/publish.html
python3 scripts/build_publish_page.py 13-final/launch/publish.json --upload-txt 13-final/launch/youtube/UPLOAD.txt
python3 scripts/build_publish_page.py 13-final/launch/publish.json --social ../social   # the social folder for this build
```

Without `--out` the page goes to `<final>/pages/publish.html` of the film found above publish.json (`project.json`
`paths` `final`, default `13-final`), so the generated page always sits in a `pages/` folder; its second line says
which builder made it. Links on the page are relative to the page, paths in publish.json relative to publish.json.

The social folder (the one folder of hard links the director uploads from, see
`film-shorts/references/delivery.md`) is given by `--social` or by `socialDir` in publish.json. There is no default:
without either, the header says "Social folder: not configured" and every file shows its own path. With it, every
file shows its hard link there, found through the folder's `social-map.json`, and the Buffer ledger is read from its
`buffer/` folder unless `buffer.ledger` names another. The script reads publish.json, the files it names, the
calendar, the social folder and the ledger, and nothing else; it writes only the page (and `--upload-txt`).

`--upload-txt` writes the upload settings and the checklist as plain text, for a pack that keeps an `UPLOAD.txt`
(`film-launch`), so the cards and the text file cannot drift. `--strict` also fails on warnings.

It fails on: a file named that does not exist (unless `coming`), a text file that does not exist, a calendar row id
that does not exist, a status that is not one of the four, no title, a `socialDir` that does not exist. It warns on:
a text over its limit, a placeholder left in a text (`[... link]`, `[to write]`, TBD), a date that differs from the
calendar, a release date typed into the page without its calendar row, two film releases in one ISO week anywhere in
the calendar, a recipe PDF of 7.5 MB or more or a journal PDF of 7.9 MB or more (MB = 1,000,000 bytes). Placeholders are
counted per kind, because before release every link placeholder is expected.

A project that already has its own pack builder (checks, Markdown copies, a calendar export) keeps it: let it write
the generated parts to `13-final/launch/publish.generated.json`, list that in `include`, and call this builder last
(the pack builder itself lives in `tools/`).

## 4. Fill it from a film's repository

Read before writing; put nothing in the file that the repository or the calendar does not say.

1. **The film**: the approved cut (`11-cut/out/<slug>-cut-vNN.mp4`) or the upload file and its facts (`ffprobe`: size, frames, duration, frame rate, colour tags). The
   file facts on the page must be true of the file named, today: a "COMING" note about a master that now exists is a
   bug the page must not repeat.
2. **The pack**: `13-final/launch/youtube/` (`TITLE.txt`, `DESCRIPTION.txt`, `TAGS.txt`, the old `UPLOAD.txt` or
   upload notes), the captions (`13-final/master/out/<slug>.en.vtt`), the thumbnails (`13-final/launch/out/`). Turn each upload line into a `{key, value, note}` setting; the reasons go in `note`.
3. **The posts**: the film's X and LinkedIn texts (`13-final/launch/x.md`, `linkedin.md`). If they live in the calendar, name the row and leave `text` out:
   the page shows the calendar's text.
4. **The Shorts**: the Shorts plan (`14-shorts/shorts.json`) and each Short's text file (`14-shorts/texts/`, renders in
   `14-shorts/out/`); the public ones with their links. Dates come from the
   calendar by key.
5. **The calendar**: the film key and any rows not keyed to the film (the upload row, a community post). The
   release is `film.release.calendar`, the upload row's id: its day and time are the release slot.
   The calendar files live outside the film's repository: take their location from `project.json` `external`
   (film-project, references/layout.md section 5) and write it into `calendar` as a path relative to publish.json;
   never put the calendar, or a copy of it, inside a stage folder.
6. **The finish files**: from `film-finish`, the 4K master and the upload file in `13-final/master/out/` (and an X
   encode if one was made, in `13-final/launch/out/`), `13-final/FINAL.md`, `13-final/recipe/<slug>-recipe.pdf` and
   `.html`, `13-final/recipe/<slug>-production-journal.pdf` and `.html`, `13-final/PRODUCTION-JOURNAL.md`. Mark each
   `coming` until it exists.
7. **Buffer**: from `15-buffer/posts.json`, the row ids of the long film and of the film's X and LinkedIn posts, if `film-launch` pushed them as
   drafts. Leave `buffer.rows` out to use the defaults.
8. **Decisions**: what the director decided, in his words, with the date; what is open, with a proposed answer.
9. **Missing**: everything the page would need that does not exist yet. For a project in production this list is
   most of the page, and that is the point.

## 5. Migrating an older posting page

- Move an old `publish/` folder to `13-final/launch/` (and its page to `13-final/pages/`) only when the director
  moves the film (film-project, references/layout.md section 12); until then the film's `LAYOUT.md` "Deviations"
  maps it, and `--out` names the page.
- Keep the texts where they are (the pack's text files, the posts file); point to them with `{"file": ...}` or
  generate an include. Do not copy a text into two places.
- Turn the raw upload block into `upload.settings`, the checklist lines into `checklist` items with stable ids,
  the "to check" notes into open `decisions`.
- Keep the old builder's checks and Markdown outputs if other files or rows refer to them; replace only its HTML.
- Rebuild, then compare the old page and the new one line by line for anything dropped.

## 6. Rules

- **No autoplay.** The film plays only when pressed: `preload="metadata"` for the film, `preload="none"` with the
  cover as poster for Shorts. Nothing on the page plays, posts or schedules by itself.
- **Every file named exists**, or is marked `coming` and appears in `missing`. The builder checks; the lead also opens
  the thumbnails at full size.
- **Counts as the platform counts.** X: 280 weighted, a link or a `[... link]` placeholder is 23, wide characters 2.
  YouTube: title 100, description 5,000 with no angle bracket, tags 500. LinkedIn: 3,000. The counts update as the
  text is edited on the page, so a last-minute change is still counted.
- **The calendar is authoritative for dates.** The page shows the calendar's date and flags a difference; it never
  edits the calendar. A date change goes through the calendar's builder, then every page is rebuilt.
- **The calendar decides what fits a day.** The caps on X posts and Shorts per day live in the calendar's own config
  and its builder enforces them; they change (the worked example and the current rule are in
  `film-shorts/references/schedule.md`). The page states no cap and adds no date the calendar does not have.
- **One release a week.** The director releases at most one film a week. The release slot (day and time) is the
  calendar's upload row, named by `film.release.calendar`, never typed into the page; a date typed without that row
  is a warning. The builder reads every film release row of the calendar (a row with `"release": true`, or whose
  `kind` starts with one of `calendar.releaseKinds`, default `film upload`) and warns, in a box at the top, when two
  fall in the same ISO week. It moves nothing: the calendar's builder does, then every page is rebuilt.
- **Buffer state is read, never changed.** The Buffer section shows what the ledger last recorded for the long film
  and the film's X and LinkedIn rows (draft, scheduled, missing, not in Buffer) and when it was checked. The page
  asks Buffer nothing; pushing drafts and checking them is `film-launch` and `film-shorts/references/delivery.md`.
- **Post nothing.** The director posts. Placeholders are fine until the day; the checklist says when each is filled.
- **Private stays private.** The page is a local file with relative links and no network request; nothing is
  published from it. The script carries no private path: the social folder is given each time or in the data.
- **Look at it.** Render the page headless at desktop and phone width (section 7) and read every section before
  telling the director it is ready. Rebuild after every change of data, and say so in the handoff file.

## 7. Looking at the page

```bash
chromium --headless=new --disable-gpu --use-gl=swiftshader --enable-unsafe-swiftshader --no-sandbox \
  --hide-scrollbars --mute-audio --virtual-time-budget=3000 --window-size=1280,2400 --screenshot=$SCRATCH/desk.png file://$PWD/13-final/pages/publish.html
```

Repeat at `--window-size=390,2400` for a phone, and both again in dark (add `--force-dark-mode`, or press the theme
toggle in a temporary copy). `$SCRATCH` is the scratch folder named in `CLAUDE.md`, outside the repository:
screenshots never go into a stage folder. Headless Chromium does not scroll to an `#anchor` before the shot, so to see a section further down, render a temporary copy beside the page with every other section hidden (a style
`main>section{display:none} #shorts{display:block}`), then delete the copy. Check: nothing wider than the screen,
the timeline readable, the settings table stacked on a phone, the thumbnails in a grid, the checklist ticks, the
counts present, no section empty.

## Files in this skill

| File | Read or use it when |
|---|---|
| `references/schema.md` | writing or reading publish.json: every field, and how dates are resolved |
| `templates/publish.json.tmpl` | starting a new page |
| `scripts/build_publish_page.py` | building and checking the page (`13-final/launch/publish.json` to `13-final/pages/publish.html`), the weekly release check, the Buffer state (`--help`). Standard library only |

## Related skills

`film-launch` (the texts, thumbnails and Buffer drafts of the long film and its posts), `film-shorts` (the Shorts plan, the posts
calendar this page reads, its caps in `film-shorts/references/schedule.md`, the social folder and Buffer delivery), `film-finish`
(the 4K master, upload file, FINAL.md, recipe and journal), `film-director` (the final record; nothing is spent or posted without
the director), `film-books` (other local pages),
`film-workflows` (the lead's own look; the handoff file), `film-text` (the caption file).
