# pagekit: the one page format

Since 11 Dec 2026 every page made for the director, in every project (generate-now pages, review pages, decision
pages, pick pages), uses one format: the one first built for one of the films. The director asked why two films'
pages looked different; the answer is one kit. A page that does not use it is out of date.

The kit is three files in `scripts/`: `pagekit.py` (the builder functions), `pagekit.css` (the look) and
`pagekit.js` (the behaviour). `scripts/pagekit_demo.py --out <folder>` builds an example generate-now and review page
from made-up data: the pattern to copy, and the page to screenshot after any change to the kit.

## Using it from a project

Install all three files together using the main skill's section 4. Pinning a project copy keeps unrelated
skill updates from changing the film mid-round. To use the current kit directly, set
`PYTHONPATH="$BOOKS/scripts"` for the builder.

```python
import pagekit as K
body = K.header("Film · review", "Pick the opening", "Both clips passed the technical checks.")
body += K.pick("opening", "Which opening?", [
    {"value": "wide", "src": "../out/wide.mp4", "why": "The door is visible immediately."},
    {"value": "close", "src": "../out/close.mp4", "why": "The face fills the frame."}
], "wide")
bar = K.decision_bar(project="film", page="opening", checkpoint="review")   # built: K.stamp(), now
page = K.page("Opening", body, store="film:opening", generated_by="tools/build_opening.py", decisions=bar)
```

Use `styles=` and `script=` for page-specific controls like a frame counter. Keep the shared theme and
decision controls. Screen the source list before passing it to the kit. `failed(row)` detects explicit
failure, retirement and replacement flags. It cannot infer quality from a file name.

## Every page says when it was built (director, 12 Dec 2026)

"please don't forget date-time stamp for all the htmls": two builds of one day could not be told apart by a date.
`page()` puts `built YYYY-MM-DD HH:MM PT` (Pacific time, `K.stamp()`) at the top and exports the same stamp as
`pageBuilt`; it refuses a date without the time. `public=True` (a copy that leaves the studio) prints it too and
adds a `<meta name="built">` tag (director, 13 Dec 2026: documents that leave the studio print the stamp). A page made without the kit (film-blockout's locations page) shows
and exports the same stamp. `check_pages.py` fails a page with no stamp, a date-only stamp or a date-only pageBuilt.

## Where the answers are kept (director, 13 Dec 2026)

The JSON the director copies or saves from a page goes in the stage's `reviews/` folder, named after the page and
the date (`06-production/reviews/production-2026-12-13.json`). Record each decision in `DECISIONS.md` with his
words; a note beside a choice is his instruction and is applied, not only filed.

## Decisions sit next to their pictures (director, 11 Dec 2026)

Use the controls below. A question list cannot point back to “take 2” or “picture B”.
`decisions()` rejects numbered references, but “pick a or b” can escape the check. Read the page.
Use unique decision ids and supply a bar whenever a choice is present. `page()` rejects both omissions.
Preselect the recommendation. A spend question defaults to waiting for approval.

## What the kit provides

| Part | Function | Rule |
|---|---|---|
| Header | `header(eyebrow, h1, lede_html, how)` | eyebrow: project · round · page (the built stamp is above it, from `page()`); a how-to list (route, order, saving) |
| Ticks | `tick_bar("made")` | a tick per card marks it made (dims it); kept in localStorage; Clear ticks |
| Card | `card(id, title, settings=, refs=, prompt=, save_as=, save_copy=, tags=, notes=)` | settings line, numbered attachments, Copy prompt, Save as with Copy name, the prompt folded with its word count |
| Attachments | `refs=[{"src", "label", "copy", "use", "tag", "missing"}]` | `src` is the original file, drawn small by CSS only, so a drag carries the full-size picture; never a thumbnail; `tag` is the `@name` the prompt uses |
| Copy prompt | built in | copies the prompt's `textContent` (line breaks kept), never `innerText`; a fallback attempts local copy, test it in the target browser |
| Runnable only | `split_runnable(cards, missing)` then `later(...)` | only cards whose files all exist are shown; the rest go into one folded "Later (N cards, waiting for: X)" list |
| Choice on a picture | `choice(id, question, options, default, media=)`, `card(..., choice=)`, `review_card(..., choice=)` | beside or directly under its picture or clip; pre-ticked with my call; a note box |
| Pick between pictures | `pick(id, question, items, default, also=)`, `review_card(..., pick=)` | each picture or clip is a card with "Pick this" on it; the chosen card is outlined; one column on a phone |
| Decisions bar | `decision_bar(project=, page=, checkpoint=, built=)` or `decisions(items, ...)`, passed to `page(..., decisions=)` | the fixed bar: N of M answered, changed from my call, Copy JSON, Save .json, Reset to defaults; answers in localStorage. `decisions()` adds a Decide section for questions with no picture only |
| Review | `review_card(...)`, `tries([...])`, `player(src)`, `picture(src)` | my verdict first; tries side by side (one column on a phone), my pick outlined; videos in paused players (no autoplay, one plays at a time); pictures open full size |
| Text | `md(text)`, `table(head, rows)` | the project's own Markdown; tables scroll sideways on a phone |
| Page | `page(title, body, store=, generated_by=, decisions=, built=)` | the built stamp at the top; light and dark from the system; phone layout under 700 px; `store` keys the ticks and the bar's project and page key the answers, so keep both stable across rebuilds |

The JSON a page copies: `{project, page, checkpoint, pageBuilt, savedAt, decisions: [{id, question, answer, note,
isDefault}]}`. Nothing is sent anywhere: the director pastes it back or saves the file.

## Checks

- Run `python3 "$BOOKS/scripts/pagekit_demo.py" --out "$DEMO"` in an empty demo directory, then screenshot both pages at 1440 and 390 px, light and dark: the top, a card with its
  prompt open, the Later list open, the decisions with the JSON box, the review with its pick cards, a choice under a picture and one beside a picture.
- Check every decision about a picture sits beside or under it, and a pick has "Pick this" on each picture card.
  `check_pages.py` fails a page whose Decide list names a picture by number.
- A project's own CSS that fades ticked cards must leave decisions alone: `.card.done:not(.dec)`, or answered
  decision cards fade out (found on one of the films).
- Click Copy prompt and compare with the prompt's text; check every attachment's `src` is the original file; check
  every question opens ticked; reload and check a changed answer and a tick survive.
- A page is done only when those screenshots have been looked at (section 9 of SKILL.md).
