# The pre-production pages (step 4) and the round galleries (steps 5 and 6)

Film 7 is the depth to aim for: before any image was generated, the director could open one page and
see every shot of the plan with its timing, its set, its attachments and its budget line. Its counts on 30 Nov
2026, as a reference and not a quota: 90 shots on a 178.8 s master, 41 active cast sheets, 66 props, 30 sets with
four wall views each, 11 motion-graphics layers, 12 review stops. Every page below is generated from the
project's data files and never edited. Who writes each data file is in film-project's ownership table; this skill
only reads them.

## 1. The pages and their builders

| Page | Builder | Reads | Shows |
|---|---|---|---|
| Listening room (`01-song/auditions/auditions.html`) | **film-ideation** owns it | the Suno rounds | every round with its prompt and the director's pick; nothing autoplays |
| Shot list (`06-production/pages/shot-list.html`) | `scripts/build_shot_list_page.py` | `06-production/SHOT-LIST.md` (film-ideation writes it, film-project checks it) | every table of the Markdown; the shot table with a sticky paused player, one button per shot that moves the playhead to its first frame, an anchor per shot id, a highlight that follows the playhead |
| Production page (`06-production/pages/PRODUCTION.html`) | `scripts/build_production_page.py` | `06-production/shot-inputs.json`, `06-production/catalog.json`, the master (`01-song/media/`), optionally `09-takes/generate-now.json` | generate now; sheets awaiting approval; the model book (cast, looks, props); sets and spaces; the graphics register; a card per shot in edit order |
| Spaces (`#spaces` on the production page, or its own page `06-production/pages/spaces.html`) | the same builder | the catalog's `sets` (walls, `views`, `plan`, `shots`) | each set once: its four wall views from set centre (N, E, S, W) with the wall text under each, the floor plan, the set sheet, the shots that use it |
| Model book (`06-production/MODEL-BOOK.md`) | **film-project** (`build_model_book.py`) | the catalog | the written book; the production page shows the same entries as pictures |
| Sheet and still round galleries (`07-sheets/pages/`, `08-frames/pages/`) | the round's own publish step (**film-stills**), or `build_book.py` with `templates/board.html` | the round's `picks.json`, tries (`out/tries/`) and hashes | each pick at full size, its tries beside it, its SHA-256 |
| Generate now | the production page's first section, or its own page (`09-takes/pages/`) | `09-takes/generate-now.json` | only the clips to run now, with the credit total |

```bash
# from the film root (film-project's folder standard, references/layout.md); scripts/ is this skill's folder
python3 scripts/build_shot_list_page.py 06-production/SHOT-LIST.md --master 01-song/media/master.wav --fps 30
python3 scripts/build_production_page.py --inputs 06-production/shot-inputs.json --catalog 06-production/catalog.json \
        --master 01-song/media/master.wav --shot-list 06-production/pages/shot-list.html \
        --generate-now 09-takes/generate-now.json          # writes 06-production/pages/PRODUCTION.html
python3 scripts/check_pages.py 06-production/pages/shot-list.html 06-production/pages/PRODUCTION.html \
        --render 06-production/out/page-shots
```

Both builders take `--check` (validate, write nothing), fail on a link to a file that is not on disk, write a
`.part` file and rename it, name themselves on the page's first line, and never autoplay.

## 2. The shot card (production page)

In this order, because this is the order the director asks the questions in:

1. **The first frame**, linking the full PNG; "first frame queued" until the file exists. A repair in progress is
   said in words, never by a stale picture shown as current.
2. **Id, timecode button, length, setup**, and a link to the timed shot on the shot list page. The timecode button
   seeks the master and does not play.
3. **Place and action**, first frame to last.
4. **Status**: `pictureStatus` and the number of still tries.
5. **Set and wall, then the attachments in the fixed order**: place, character sheets, look sheets, props (the
   order film 7 kept for every still). A sheet that is not made yet says so. A measuring sheet (`neverAttach`)
   in a shot's attachments fails the build: its rulers and numbers would come back as lettering.
6. **The take plan line**, read from the row's `take` object (film-motion owns its fields): supplier, approach,
   outputs x seconds, retries, ceiling; "Local edit, 0 paid tries"; "Reuse of ..., 0 tries"; "Code, 0 credits,
   render: ...".
7. **Folded**: the video prompt from its prompt file with a copy button, the post note, the frames, the cut
   motivation, and the still prompt.

Above the cards: the sheets awaiting approval (catalog entries marked `pending`), so the director approves sheets
before anything is built on them. Retired entries are left out of the page and kept in the catalog.

## 3. The spaces section

Film 7 drew each set from one centre point, four walls named by compass direction, with the wall's contents
written in the location bible. The page shows, per set: the four views in a 2 by 2 grid in N, E, S, W order with
the wall text under each; the plan when one exists (film 7 had one floor plan as SVG); the set sheet; the shots.
A missing view is a box that says "N view not made". The builder warns when a set has no wall text for one of
the four directions. Prop dimensions and the cast scale belong on the same page when the catalog carries them
(the `size` field of each entry is shown on its tile).

## 4. The generate-now page

What the director runs today, and nothing else. Film 6 had it as the first section of its
band-tape page, "Generate in Flow now" (read 30 Nov 2026): written from the director's notes on the last cut,
"Nothing already done is here". It opened with the still repairs (a Codex task at no credit cost), then a table
of the Flow takes in run order (id, first frame ready or "wait for the still", outputs, credits, save names),
with two totals: "200 credits ready now" (4 Flow generations, 10 outputs at the planning figure of 20 an output)
and 240 credits for all 5 once the 3 still repairs pass. One card per take: the first frame, the prompt with its
word count, model and settings and a copy button, the slot in the cut, the named risks, which seconds of the take
the cut will use, the save names, and the take checks. "Nothing is spent without your yes."

- **The list is computed elsewhere.** film-flow's `make_flow_cards.py` (and film-seedance for its rows) writes
  `generate-now.json`: with a regeneration list from film-takes it holds only those clips, each with its reason
  and the note or verdict it cites; without one, every paid row with no take on disk. A clip whose start frame is
  not on disk has `wait: true`; a still whose SHA-256 changed since its prompt was written is `stale`.
- **The page renders it.** Clips that can run now first, waiting clips after them, marked. The total is the sum
  of the `ceiling` of the clips that can run now, as the take plan gives them, beside the file's own first-pass
  and with-retries totals and the date the rates were read. The page prices nothing itself.
- Prices are planning figures with a date; the picker on the day is the price.
- **Only GO stills reach the list.** A still that failed its check is not "ready to run" because its file exists:
  the stills verdict (film-stills) decides, and film-flow leaves it off the list.

## 5. Round galleries

One gallery per round of sheets or first frames (film 7 published one per batch of first frames): each pick at
full size, its earlier tries folded beside it, its SHA-256, a link to the round's stills log. A replaced pick is
never overwritten: the old file is kept under its hash and the gallery of that round still shows it. Contact
sheets are for overview; hands, faces and lettering are judged on the single image at full size.

## 6. The page check (film 7's stop 4)

After every rebuild of a page the director will open:

```bash
python3 scripts/check_pages.py 06-production/pages/PRODUCTION.html 06-production/pages/shot-list.html \
        06-production/pages/spaces.html --render 06-production/out/page-shots
```

It fails on a missing local file, an anchor that names no element (also across pages: `shot-list.html#S040`), an
`autoplay` attribute, an image or script loaded from the network, a base64 image, and a Decide list that names a picture
by number or letter ("take 2", "picture B": the choice belongs next to the picture, see `pagekit.md`); it reports the HTML size and
the images shown, and warns above `--max-mb`. `--render` writes screenshots at 1440 and 390 px, light and dark,
with headless Chromium, into the stage's ignored `out/` folder. Look at all four: the check proves the links, only looking proves the page (a card that overflows at
phone width, a player hidden under a sticky bar, a decision far from the picture it is about). Film 7's own checker also checked that every catalog entry had
an article, every set four wall files and every shot a card and a full-size frame; those package checks belong to
film-project's gate checker.

## The locations page (film-blockout)

`06-production/pages/locations.html` is one of the director's step 4 pages, and the only interactive one: for each
shot a question band (shot, setup, place, last first-frame verdict, Right and Wrong, quick answers), a live plan with
the camera cone, a live camera view and the first frame beside it (wipe, onion, blink). He drags the camera or its
aim, edits height, tilt, roll and lens, marks right or wrong, answers, writes notes and exports one JSON file. It is
built by film-blockout's `build_page.py` from the blockout files, not by a builder here, and it replaces any PNG
camera plan: the director's words on film 7 were "it needs to be interactive, not a png, that needs to be code, and
I should be able to choose the angle". Its own acceptance run is film-blockout's `review_check.mjs` (desktop and
390 px, light and dark, a throwing localStorage, the served page and `file://`); `check_pages.py` adds the link
check. Link it from the production page and the hub; never edit it by hand.
