# The pre-production pages (step 4) and the round galleries (steps 5 and 6)

Before generation show each shot's timing, set, inputs and planned ceiling. An earlier production had
thirty sets and four views per set. The views helped catch reversed walls. Counts vary by film.

## 1. Build from the film root

See the main skill's section 2 for the source map. Use `film-project/scripts/build_model_book.py`
for the written catalog. Omit optional inputs until they exist. The lead handles browser checks.

```bash
# Run from the film root. Only the lead runs --render, outside the Codex sandbox.
python3 "$BOOKS/scripts/build_shot_list_page.py" 06-production/SHOT-LIST.md --master 01-song/media/master.wav --fps 30
python3 "$BOOKS/scripts/build_production_page.py" --inputs 06-production/shot-inputs.json --catalog 06-production/catalog.json \
        --master 01-song/media/master.wav --shot-list 06-production/pages/shot-list.html \
        --generate-now 09-takes/generate-now.json          # writes 06-production/pages/PRODUCTION.html
python3 "$BOOKS/scripts/check_pages.py" 06-production/pages/shot-list.html 06-production/pages/PRODUCTION.html \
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

Film 6 once grouped four runnable generations with a fifth that depended on repairs. The old planning
figure of 20 credits per output (30 Nov 2026) produced two totals, 200 ready and 240 including the
blocked work. Keep this as an arithmetic example only. Never quote either as today's rate.

- For new stills or repairs, prepare pagekit cards under `film-stills`. The director generates the images.
- For motion use `film-flow/scripts/make_flow_cards.py` or `film-seedance/scripts/build_web_pack.py`
  to update `09-takes/generate-now.json`. Start with GO stills and the approved regeneration list.
  The lead must verify verdicts even when the exported row omits them.
- Pass the file to `scripts/build_production_page.py --generate-now`. Show runnable cards in order with
  original inputs, settings, prompt, reason, save names for stills, usable range and checks. Video downloads keep
  the supplier's names (ingest names the take). Use the Seedance pack itself for its full ordered inputs.
- Missing files, an altered first-frame hash, `wait`, `stale` or a pending verdict prevent a run.
  Fold new dependencies under Later. The supplier’s `waiting` rows stay off the page. Regenerate after changes.
  Show the runnable ceiling per supplier and unit. Label the source plan's first-pass and retry totals
  separately with their rate date. Use `film-director` section 4 before any spend.

## 5. Round galleries

Show kept picks at full size with their SHA-256. Archive replacements by hash in the internal log.
Keep failed tries off every review page. Inspect hands, faces and lettering on each original.

## 6. Verify the package

Use the main skill's section 9. Check each active catalog entry, all four wall files and a full-size frame
for each shot due at this gate (`film-project`, gates). A valid hyperlink cannot show that a set is complete.

## Locations

Link `06-production/pages/locations.html` from the production page and hub. A PNG prevented the director
from trying another angle. Use `film-blockout/scripts/build_page.py` and its `scripts/review_check.mjs`
for the interactive plan, aim, height, tilt, roll, lens, comparisons, notes and JSON export. Check both
served and local modes, including storage failure.
