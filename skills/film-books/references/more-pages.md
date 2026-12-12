# More pages: what films 3 and 4 added

Each page below was built by a small generator in the film's own `tools/` folder, on this skill's rule: one data
file is the source, the page is generated, nobody edits the page. `build_book.py` covers books, boards and review
pages; these are described as shapes to build, with the lessons each one taught. Every builder: `--check`, every
local link checked against the disk, `.part` then rename, no autoplay. In the folder standard
(film-project, `references/layout.md`) each page goes in the `pages/` folder of the stage it serves and names its builder on its
first line; its data stays in that stage folder.

## 1. The generate-now page

After a takes review, the director should see only what to do next, not 119 cards. The list is written by
film-flow (`make_flow_cards.py`, Flow rows) and film-seedance (its rows) as `09-takes/generate-now.json`; this skill renders
it and computes nothing. The current shape and film 6's "Generate in Flow now" are in
`references/preproduction-pages.md` section 4; `scripts/build_production_page.py --generate-now` renders it.

What film 4's own generator added, still worth keeping:

- **Waiting clips are marked** "awaiting repair" until the new still's file is newer than the review that asked
  for it. Status from disk again: nobody clears it by hand.
- **Clips with a kept take are collapsed** at the bottom with the take's name and seconds.
- **A second page keeps the full list**, so nothing is lost.
- The page header states the round's arithmetic: clips, generations, how many can run now.

## 2. The screens board

One row per moment a screen in the picture shows something: `11-cut/motion/screens.json`, from
`templates/screens.json.tmpl`; the board is `11-cut/pages/screens.html`.

- **Top of the page**: counts by status, and the gaps (rows with no source, no track, no check).
- **Per row**: when, which clip, where the screen is, why it is powered, who watches, the kind (archive, card,
  snow, tint, off), the source id and credit, how it is set in (insert or cover), the track, the status; a
  thumbnail of the take's frame and, once built, of the result.
- **Videos never autoplay**: `preload="none"`, a poster frame, the person presses play.
- The source id is the key into the sources log; the board shows the credit exactly as the film will.
- It is the page the director uses to say "use another screen for that one".

## 3. The status board and the production hub

- **A board whose status is worked out, not typed**: each still's and clip's state is derived from the reviews (a
  REDO in the latest review, a pick in the picks file, a file's date) and shown as a chip. A backup still (`-alt`)
  is shown beside its main still.
- **A hub in tabs** (the film root's `index.html`, the only page allowed at the root: brief, treatment, bible, stills, clips, screens, edit, launch) where "nothing is typed": every
  row is read through the other builders' own loaders, so the hub cannot disagree with the pages it links to.
- Build the hub last and cheaply: it is an index, not a second source.

## 4. Reading pages

For research, treatments, reviews: text a person reads for ten minutes. The page goes in the `pages/` folder of the
stage that owns the text (`03-review/pages/treatment.html`; research in `05-research/pages/`).

- Light background, a serif body at about 19 px with a line length near 70 characters, sans-serif headings and
  tables, pill tabs for one document per tab, tables with visible rules and padding.
- No network fonts, no scripts beyond the tab switch, a small built-in Markdown converter (headings, lists, tables,
  code, links) rather than a dependency.
- Local links are checked; a missing file fails the build.

```css
body { background: #faf8f3; color: #1c1b19; font: 19px/1.6 "Noto Serif", Georgia, serif; }
main { max-width: 44rem; margin: 0 auto; padding: 2rem 1.25rem 6rem; }
h1, h2, h3, table, nav { font-family: system-ui, "Inter", sans-serif; }
table { border-collapse: collapse; font-size: 16px; } th, td { border: 1px solid #d9d4c7; padding: .45rem .6rem; vertical-align: top; }
nav a { border-radius: 999px; padding: .35rem .9rem; border: 1px solid #c9c3b3; text-decoration: none; color: inherit; }
nav a[aria-current] { background: #1c1b19; color: #faf8f3; }
```

The dark book stays the page for pictures.

## 5. A sources wiki per film

A small generated site that answers "where does everything in this film come from", in `13-final/wiki/`.

- **Pages**: the references and memes the film borrows from; the creators (their own words copied from their own
  uploads); guest appearances and cameos; the archive clips; how it was made; credits. The same content as Markdown
  and as static HTML.
- **`film.json`**: a machine-readable summary (title, length, links, tools, sources with ids) that a series site
  can aggregate across films.
- **Generated, never edited by hand**, from the sources log (`04-archive/SOURCES.md`, `sources.csv`), the facts
  (`05-research/facts/`), the screens file and the credits (`13-final/FINAL.md`).
- **It fails on a broken link and on any commenter id or permalink.** Private individuals' words may appear;
  their identities may not.
- It is the natural public companion to the film: build it so that it could be published, then let the director
  decide whether it is.

## 6. A viewing room for archive material

One page over the archive folder, `04-archive/pages/watch.html`: each source with a player that does not
autoplay, its row from the sources log, and a cue file per source (`04-archive/<source-id>/cue.md`: the seconds
worth using and why). It turns "I think there was a clip where
..." into a link with a timecode.

## 7. A delivery page

One page per batch of finished videos, with players, covers, copy buttons and the posting schedule: built by
`film-launch` (`scripts/make_launch_page.py`). Rebuild it after every delivery; collapse superseded versions at the
bottom rather than deleting them.

## 8. The cut review page

Replaced by its own reference: `references/cut-review.md` (films 4 and 6), built by `scripts/build_cut_review.py`.
