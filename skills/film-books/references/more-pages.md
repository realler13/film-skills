# More pages: what films 3 and 4 added

These are project builder patterns. Use pagekit and the stage paths from the main skill, section 1.

## 1. Generate now

See [preproduction](preproduction-pages.md), section 4. A director once had to search 119 cards for the
next job. Keep the round's runnable count at the top and the full history in the project logs.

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

- Derive each status from the latest review, approved pick and file date. Only show kept alternatives.
  An unavailable input becomes a dependency. Failure reasons stay in logs.
- **A hub in tabs** (the film root's `index.html`, the only page allowed at the root: brief, treatment, bible, stills, clips, screens, edit, launch) where "nothing is typed": every
  row is read through the other builders' own loaders, so the hub cannot disagree with the pages it links to.
- Build the hub last and cheaply: it is an index, not a second source.

## 4. Reading pages

For research, treatments, reviews: text a person reads for ten minutes. The page goes in the `pages/` folder of the
stage that owns the text (`03-review/pages/treatment.html`; research in `05-research/pages/`).

Use `pagekit.md(text)` for headings, lists, tables, code and links. Keep reading text near 70 characters
per line, around 19 px, with a local serif face where useful. Inherit light and dark colours from pagekit.
Give each document a tab, use scrolling tables and test every local link. A long treatment is tiring to
read in a wide grid designed for comparing images.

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

Use `film-launch` section 8. Keep superseded versions in the source record only.
The batch player uses the actual opening for Shorts. Film release pages belong to `film-publish`.
