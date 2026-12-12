# The post and the carousel

Worked example: film 3's LinkedIn post with a six-card PDF document. The numbers are that film's; the pattern is
what to copy.

## The post

Kept in `13-final/launch/linkedin.md` (from `templates/POST.txt`); the text as sent goes to `15-buffer/texts/`.

```text
<One or two lines in the maker's own voice. A callback to the last post works: "Last time I promised a darker one,
with more real footage. Here it is.">

"<Title>" is <the film in two sentences: a place, a situation, what the lead has until morning>.

How it was built is in the <N> cards below. <A bridge in his voice>, what I learned this time:

1. <A lesson as an instruction.> <The moment it came from, with one of his own notes quoted.>
2. ...
3. ...
4. ...

Made with <each tool by the name its picker shows, one sentence>.

Fan work: not affiliated with or endorsed by any person, publisher or tool shown or named. The full list is in the
video description.

Full video: [LINK]

#five #or #six #hashtags
```

What made it work:

- **The lessons are the content.** Each is something another maker can use tomorrow, with the evidence that it was
  learned the hard way. "Four treatment drafts are cheaper than one regenerated film."
- **The director's own notes, quoted.** "14 customers does not read as anything." "Where are her thumbs?" They are
  funnier and more credible than a summary.
- **Numbers that can be checked**: 11 clips, each with its source and date on screen.
- **No tool worship and no hype words.** The stack is one sentence near the end.
- **Talk shop, not politics.** No public figure named in the post or on the cards, no "answer to" framing, even
  where the film itself quotes one.
- A first comment carries the earlier films' links, so the post has one link.
- Alt text for the document describes each card in a sentence, including the words on it.

A placeholder link stays in the file until the video exists; the page builder's check refuses to ship it.

## The carousel, card by card

Six cards at 1080x1350 (4:5), one typeface, a cream card and a dark card as the two grounds.

| # | Card | Picture | Words |
|---|---|---|---|
| 1 | Cover | a start frame of the lead, full bleed, darkened toward the bottom | a small chip ("A music video · how it was built"); the title very large; one sentence; "6 cards · Swipe" |
| 2 | The idea | the place, one wide plate | a step label ("1 · The idea"); a headline ("A place, not a prompt"); two sentences; the hook line large; a small line on the treatment and its review |
| 3 | Paper, stills, takes | a strip of character sheets and a strip of prop sheets | four big counts in a grid: treatment drafts, first frames, takes, cuts |
| 4 | Real footage, real numbers | two film frames at master size showing screens with their source tags | one sentence on the rule (real people only as real footage; every number checked) |
| 5 | The stack | none | a two-column list: the craft on the left, the tool on the right, one line each |
| 6 | Watch | a film frame | "Watch the film"; length; the credit line; the fan-work short form |

Type sizes on the 1080 px card: cover title about 138 px; headlines 84 px; the hook line 72 px; counts 96 px;
body 44 px; small lines 32 px; footers 28 px. Nothing under 28 px.

Rules:

- One idea per card. If a card needs a second headline it is two cards.
- Every picture is from the film's own folders. Convert once to JPEG at high quality into
  `13-final/launch/out/carousel/img/` (media lives only in `out/` folders).
- Every count comes from a file: count the drafts, the stills, the takes, the cuts, and write where each came from
  in a comment in the HTML.
- A footer on each card with the film's title and "n / N".
- No QR codes, no logos of the tools, no faces of real people.

## Building it

`templates/carousel.html`, copied to `13-final/pages/carousel.html`, is one HTML file: a `@page` of 1080x1350 px with no margin, each card a `section` that
breaks the page after itself, `print-color-adjust: exact` so backgrounds print.

```bash
scripts/build_carousel.sh 13-final/pages/carousel.html 13-final/launch/out/carousel --pages 6
```

- Headless Chromium prints it to PDF with every network lookup mapped to nowhere, so the build proves the file is
  self-contained (the font is a local file; the images are local files).
- It checks the number of pages and that the page size is 810 x 1012.5 pt (1080 x 1350 px at 96 dpi), then writes
  `card-1.png` to `card-N.png`.
- Keep each version (`carousel.pdf`, `carousel-v2.pdf`); the post's first line says which to attach and the
  document's title.
- Look at each PNG at full size: a line that wraps badly, a picture cropped through a face, a count that changed
  since the card was written.
