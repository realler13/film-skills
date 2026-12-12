# Gags and screen copy: what the viewer reads, and why it is true

Everything a viewer can read is copy: ticker lines, headlines on a screen in the picture, labels, stamps,
dates, statistics, quotes. Two questions decide each string. Will it read in the time it has? And if it says
something about the real world, can we show the page that says so?

Two worked examples, both from November 2026: the ticker of dated facts in film 1 ("Arch, by the Way") and the
news screen in film 2 ("Please Approve"). How the words are drawn and timed is film-text and film-graphics;
this file is about choosing and checking them.

## Contents

1. Jokes that read in a held frame
2. Real things: brands, channels, people
3. Facts: the verification rule
4. The facts file
5. Worked example: a ticker of dated facts (film 1)
6. Worked example: a news screen (film 2)
7. Lessons from the notes column
8. Running the fact check with agents

## 1. Jokes that read in a held frame

A joke on screen competes with the picture and the sound for one or two seconds of attention.

- **Tier it.** Decide for every string whether it must read at speed or rewards a pause, and mark the second
  kind in the data. Film 2's two tiers, in pixels of a 1280 x 720 plate: tier A reads at speed on a phone held
  sideways (cap height at least 16 px, held at least max(18 frames, 6 frames a word) at 24 fps, complete at
  least 6 frames before a cut); tier B reads on pause (cap height at least 9 px, held at least max(36 frames,
  1.5 frames a character) unless marked as a pause gag). The numbers are that film's; the two-tier decision is
  the rule.
- **The punchline is tier A, the evidence is tier B.** The stamp, the title and the name read at speed; the
  footers, ticket lines and queue rows are for the viewer who pauses.
- **One thing at a time.** Film 2's limit: no frame carries more than one log element and one world element of
  story. Film 1's: "Three boxes and a counter is as busy as the reference gets", and its check warns above
  four at once.
- **Never explain a joke twice.** If the lyric or the picture says it, the caption does not. A footnote that
  restated a sung line was cut for exactly this, and so was a chyron that repeated the lyric.
- **A joke is judged on the frames, not in the spec.** A stamp specced where a thumb covers it was moved. A
  headline was cut because the ticker moves 104 px in its 52 frames, "so added copy never enters the display".
  Look, measure, then keep or cut.
- **Every kept joke lists what it adds and what it displaces** (frames, zone, what it pushes out). A joke that
  displaces the story's subject on its beat goes.
- **Keep a "considered and cut" table** with one reason a row. It stops the same idea coming back next round
  and shows the director what was weighed.
- **Plants before payoffs.** A callback is only funny if the audience has seen the thing it calls back to.
- **Written like the world it is in.** A real headline sat in a fictional crawl because it was written in the
  crawl's own register: a subject and its state.
- **Colour means one thing.** Film 1: green only for passing states, red only for a failure.
- **A typed label needs time to type**: about `1 + characters / 2` frames in film 1's label layer, so "a pick
  shorter than a second says little".
- **Give a removable joke a switch.** Any item the director may want out later (it names a real company, it
  will date) gets its own on/off key in the data, on by default, so removing it changes nothing else.

Jokes about people: none at the expense of a real person. The Claudia canon's wording is "no roasts or digs at
real people". See `real-people.md`.

## 2. Real things: brands, channels, people

Unless the director has cleared it in writing:

- no real news channel's name, logo or look-alike; invent nothing that imitates one either (film 2's judge cut
  an invented channel flag because "it invents a brand");
- no real company, product or brand, in copy or in the picture. Ask the image and video models for none, and
  check every take: film 2 found a real logo on a generated vehicle and listed it for the director;
- no real person's name, face or voice;
- nothing that reads as a factual claim about a real company or person beyond what is verified.

When a possible legal or brand problem appears, surface it and let the director decide. Do not decide it, and
do not bury it.

A real name that the director did ask for (a company in a headline, a public figure's dated quote) is a fact,
and goes through section 3.

## 3. Facts: the verification rule

Every real-world statement drawn on screen is checked against a primary source on a recorded day, and the
source sits beside the line in the data.

1. **Primary first.** The organisation's own announcement, a regulator's filing, a release tag in the project's
   own repository, the original post or recording. A search summary, a timeline or an encyclopedia article is a
   lead, not a source. Where only a secondary page exists, record that as medium confidence and say so.
2. **Fetch the page and quote it.** `says` holds the sentence that carries the fact. A page that will not load
   has not been checked.
3. **Unverified means off screen**, or the line carries no figure. Never soften a number to make it safe.
4. **Write the line to be true for as long as the film is watched.** Prefer a state that stays true ("now
   public") to a figure that dates (a price). A film with a story day checks the line against that day.
5. **Record what was verified and kept off**, what could not be verified, and what the brief had wrong.
6. **Record dropped candidates with the reason**, in the same file.
7. **A new line needs the same check.** So does an old line before a re-release: `check_facts.py --max-age`
   lists rows whose check is older than N days.
8. **Quotes**: exact words, cut only at the start or end of a sentence, never joined across a gap; note where
   the cut is.

## 4. The facts file

One JSON file per topic, `05-research/facts/<topic>.json`, edited by hand, checked by script
(`templates/facts.json.tmpl`):

| Field | What |
|---|---|
| `id` | stable |
| `text` | the words exactly as drawn |
| `date` | the date of the fact: `YYYY`, `YYYY-MM` or `YYYY-MM-DD`, as precise as the source allows |
| `says` | the source's own words |
| `sources` | URLs, the primary one first |
| `checked` | the day the pages were fetched |
| `verdict` | `verified`, `unverified`, `wrong`, `dropped` |
| `confidence` | `high`, `medium` (secondary sources only), `low` |
| `on_screen` | true only for a verified row |
| `switch` | the data key that turns the line off, if it has one |
| `kept_off` | what was verified but left out, and why |
| `note` | traps: date precision, conflicting dates, what a page refused |

`dropped` is a list of `{candidate, reason}`.

```bash
python3 scripts/check_facts.py 05-research/facts/ticker.json                       # every on-screen row verified, sourced, dated
python3 scripts/check_facts.py 05-research/facts/ticker.json --copy src/vfx/data/ticker.json   # and each on-screen text is in the drawn copy
python3 scripts/check_facts.py 05-research/facts/ticker.json --max-age 30 --fail-stale   # before a re-release
```

`--copy` catches drift between the facts file and what the layer draws: someone edits the ticker, and the
facts row no longer matches. Film 2's checker had the mirror rule as well: an item in the copy that is a
real-world item must have a facts entry.

Run it with the other data checks before every export (film-graphics lists them).

## 5. Worked example: a ticker of dated facts (film 1)

The film's HUD has a ticker along the bottom: 26 lines, each a real, dated fact, in order. Its data file holds
for each line `date`, `display` (the only field drawn), `source`, `source2`, `evidence` (quoted), `confidence`
and `note`. The file's own header says: each line was checked "against the page in its source field" on one
recorded day, and "to add a line, check it against a primary source first and record the source here".

Beside it is the research file: all 34 researched facts (32 high confidence, 2 medium where the main source was
secondary: an encyclopedia article, a press article) and a `dropped` list. The two dropped candidates and their reasons:

- an in-joke's origin: "No datable, sourced origin"; a reference site says the exact origin is unknown and
  other dates found were unsourced;
- a "1.0 release" of a project: no such tag or release exists in the repository; the earliest tag is a later
  version. The other dates for that project were kept.

When the film's ending changed in a later cut, the ticker gained a line for the new closing clip, checked the
same way, and the source tag and the closing caption were changed to match.

## 6. Worked example: a news screen (film 2)

The director asked for a screen in the picture to show the evening news, with "some other news maybe" and one
real event: a real company's stock listing. The brief carried figures from a web search and marked them "NOT
verified". The judge of the design panel (`design-panel.md`) did the check and wrote a facts section:

- **A table of sources**, each fetched that day: the company's own two announcements, the regulator's filing,
  the exchange's notice, with what each states.
- **On screen**: three words, "<COMPANY> NOW PUBLIC". True from the first trading day, true on the film's own
  story day, and true for as long as the shares trade. No price, symbol, exchange, date or proceeds.
- **Verified, and kept off**: the price, the symbol and the dates. The line needs none; a price "is Wednesday's
  news on Monday's crawl" and "can be read as a quote"; the symbol cost six characters the shot did not have.
- **Not verified, and kept off**: an opening price that a search summary credited to a page which timed out on
  fetch; any first-day move or superlative.
- **Wrong as briefed**: the amount raised. The brief's figure was the base deal's size before an option; the
  closing announcement gives a larger one.
- **The rest of the news is the film's own fiction** and had to agree with the film's ledger (the one data file
  every number on screen comes from).
- **The adjacency**: on a pause, the real headline runs under one of the film's fictional dialogs. The film's
  own tally stands between the real headline and the crawl's darkest fictional item on every frame, and nothing
  in the copy links the headline to the dialog, so no frame reads as a claim about the company, and the headline has a switch: off, the crawl falls back to a second string
  without it.
- **No channel name, logo or look, no real person, no other real company.**
- **The check**: the build fails if a real-world item of the crawl has no facts entry with a check date and at
  least one source, or if a facts entry's text is not in the crawl.

The facts entry it wrote has `text`, `gag` (the switch), `checked`, `trueFrom`, `says`, `sources` and
`keptOff`; the template in this skill is that shape with film 1's `date`, `confidence` and `note` added.

## 7. Lessons from the notes column

Film 1's `note` fields are a catalogue of how a "fact" goes wrong. Each of these happened:

- **Date precision.** A launch that sources date to a press preview some days before the public show: "month
  precision is safest".
- **Which event is the date?** A first upload, a first announcement and a first release were three different
  days: "'released' is fair but 'announced' is not". Choose the verb the source supports.
- **Time zones.** A mailing-list post stamped on the 25th in one country was sent on the evening of the 24th
  where its author was; an upload date counted in UTC put a talk a day late.
- **The author's own later account differs.** A blog post dated a day after the release; some timelines repeat
  the wrong day. The release record wins.
- **"The first X"** is rarely simple: an earlier product was renamed into the line later, so the copy names
  the specific model instead of claiming "first" alone.
- **A page that refuses automated reading** (403) or returns 404: take the date from another primary record
  (a tag or release API) and say so in the note.
- **An attendee's account against the official recap**: where they disagree on a detail, leave the detail out.
- **A quote** cut only at the start of its sentence, with the speaker's own later paraphrase noted.
- **Line length is a constraint on truth**: when the precise wording does not fit the ticker's width, shorten
  to something still true, or use two lines; never to something merely close.

## 8. Running the fact check with agents

- Fact checking runs on Opus (finding and reading the sources, then a skeptic who tries to disprove each fact);
  the final verdict on what goes on screen is Fable's, as the judge. Models: see film-workflows references/model-split.md.
- Give the checker the candidate lines and the rule "primary source or no figure". It returns the facts file.
- A second agent that did not write the lines re-fetches a sample of the sources and tries to refute them.
- Save every fetched page's key sentence in `says`, so the next reader can check without the web.
- Research fan-out for many facts (one researcher per topic, then one who re-checks doubtful ones) is a
  film-workflows pattern.
