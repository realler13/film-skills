# pagekit: the one page format

Since 11 Dec 2026 every page made for the director, in every project (generate-now pages, review pages, decision
pages, pick pages), uses one format: the one first built for one of the films. The director asked why two films'
pages looked different; the answer is one kit. A page that does not use it is out of date.

The kit is three files in `scripts/`: `pagekit.py` (the builder functions), `pagekit.css` (the look) and
`pagekit.js` (the behaviour). `scripts/pagekit_demo.py --out <folder>` builds an example generate-now and review page
from made-up data: the pattern to copy, and the page to screenshot after any change to the kit.

## Using it from a project

```python
import sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / ".claude/skills/film-books/scripts"))   # the installed skill
import pagekit as K
```

Or copy the kit into the project once (`python3 pagekit.py --install <project>/tools`) and import it from there, so
the project's pages do not change when the skill does. Each lead's builder keeps only its data and words.

## Decisions sit next to their pictures (director, 11 Dec 2026)

The director's words: "when you want a decision, that decision needs to come next to picture, I can't go up and down and up and down to get the number which you've decided to give to a picture."

- Every decision about a picture or clip sits beside it or directly under it: `choice(id, question, options,
  default, media=[...])` puts the picture or paused player on the left and the choice beside it (under it on a
  phone); `card(..., choice=)` and `review_card(..., choice=)` put it directly under the card's pictures.
- A choice between pictures is a set of picture cards with the choice on each card: `pick(id, question, items,
  default, also=[...])`, or `review_card(..., pick=)`. Each card has its own "Pick this"; the answer is the card's
  file or take id; answers that are not a picture ("Redo both") sit under the cards.
- No question list refers to pictures by number or letter. `decisions()` is only for questions with no picture
  (spend now, what to make next); it refuses a question or option that names one ("take 2", "picture B"). The check
  is a guard, not a proof: "pick a or b" still gets through, so read the page.
- Every decision is pre-ticked with my call, marked "my call"; ids are unique on the page (`page()` refuses a
  repeat, and a page with choices but no bar). A page whose choices all sit on pictures passes
  `decisions=decision_bar(...)`.

## What every page has

| Part | Function | Rule |
|---|---|---|
| Header | `header(eyebrow, h1, lede_html, how)` | eyebrow: project · round · page · built time; a how-to list (route, order, saving) |
| Ticks | `tick_bar("made")` | a tick per card marks it made (dims it); kept in localStorage; Clear ticks |
| Card | `card(id, title, settings=, refs=, prompt=, save_as=, save_copy=, tags=, notes=)` | settings line, numbered attachments, Copy prompt, Save as with Copy name, the prompt folded with its word count |
| Attachments | `refs=[{"src", "label", "copy", "use", "tag", "missing"}]` | `src` is the original file, drawn small by CSS only, so a drag carries the full-size picture; never a thumbnail; `tag` is the `@name` the prompt uses |
| Copy prompt | built in | copies the prompt's `textContent` (line breaks kept), never `innerText`; a fallback works on `file://` |
| Runnable only | `split_runnable(cards, missing)` then `later(...)` | only cards whose files all exist are shown; the rest go into one folded "Later (N cards, waiting for: X)" list |
| Choice on a picture | `choice(id, question, options, default, media=)`, `card(..., choice=)`, `review_card(..., choice=)` | beside or directly under its picture or clip; pre-ticked with my call; a note box |
| Pick between pictures | `pick(id, question, items, default, also=)`, `review_card(..., pick=)` | each picture or clip is a card with "Pick this" on it; the chosen card is outlined; one column on a phone |
| Decisions bar | `decision_bar(project=, page=, checkpoint=, built=)` or `decisions(items, ...)`, passed to `page(..., decisions=)` | the fixed bar: N of M answered, changed from my call, Copy JSON, Save .json, Reset to defaults; answers in localStorage. `decisions()` adds a Decide section for questions with no picture only |
| Review | `review_card(...)`, `tries([...])`, `player(src)`, `picture(src)` | my verdict first; tries side by side (one column on a phone), my pick outlined; videos in paused players (no autoplay, one plays at a time); pictures open full size |
| Text | `md(text)`, `table(head, rows)` | the project's own Markdown; tables scroll sideways on a phone |
| Page | `page(title, body, store=, generated_by=, decisions=)` | light and dark from the system; phone layout under 700 px; `store` keeps ticks and answers across rebuilds, so keep it stable |

The JSON a page copies: `{project, page, checkpoint, pageBuilt, savedAt, decisions: [{id, question, answer, note,
isDefault}]}`. Nothing is sent anywhere: the director pastes it back or saves the file.

## Checks

- Run `pagekit_demo.py`, then screenshot both pages at 1440 and 390 px, light and dark: the top, a card with its
  prompt open, the Later list open, the decisions with the JSON box, the review with its pick cards, a choice under a picture and one beside a picture.
- Check every decision about a picture sits beside or under it, and a pick has "Pick this" on each picture card.
  `check_pages.py` fails a page whose Decide list names a picture by number.
- A project's own CSS that fades ticked cards must leave decisions alone: `.card.done:not(.dec)`, or answered
  decision cards fade out (found on one of the films).
- Click Copy prompt and compare with the prompt's text; check every attachment's `src` is the original file; check
  every question opens ticked; reload and check a changed answer and a tick survive.
- A page is done only when those screenshots have been looked at (section 9 of SKILL.md).
