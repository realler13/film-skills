# Gags and screen copy: what the viewer reads, and why it is true

Everything a viewer can read is copy: ticker lines, headlines on a screen in the picture, labels, stamps,
dates, statistics, quotes. Two questions decide each string. Will it read in the time it has? And if it says
something about the real world, can we show the page that says so?

The examples use the ticker in film 1 and the news screen in film 2 (November 2026).

## 1. Jokes that read in a held frame

A joke on screen competes with the picture and the sound for one or two seconds of attention.

- Mark what must read at speed and what rewards a pause. Follow `film-text` section 4 for timing.
  Film 2 had just 2.17 seconds for its news screen. Keep to two short strings at speed.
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

## 2. Real things, brands and people

Apply `references/real-people.md`, “What follows from them”. Flag brand or rights questions for the
director. A vehicle acquired a real logo, and even an invented channel flag implied a broadcaster.
Check every name the director requests as a fact. Keep fictional notices separate from sourced figures.

## 3. Facts: the verification rule

Every real-world statement drawn on screen is checked against a primary source on a recorded day, and the
source sits beside the line in the data.

1. **Primary first.** The organisation's own announcement, a regulator's filing, a release tag in the project's
   own repository, the original post or recording. A search summary, a timeline or an encyclopedia article is a
   lead. If only a secondary page exists, log medium confidence and keep the claim off screen.
2. **Fetch the page and quote it.** `says` holds the sentence that carries the fact. A page that will not load
   has not been checked.
3. **Unverified stays off screen.** A shorter claim needs its own evidence. Never soften a number to make it safe.
4. **Write the line to be true for as long as the film is watched.** Prefer a state that stays true ("now
   public") to a figure that dates (a price). A film with a story day checks the line against that day.
5. **Record what was verified and kept off**, what could not be verified, and what the brief had wrong.
6. **Record dropped candidates with the reason**, in the same file.
7. **A new line needs the same check.** So does an old line before a re-release: `check_facts.py --max-age`
   lists rows whose check is older than N days.
8. **Quotes**: exact words, cut only at the start or end of a sentence, never joined across a gap; note where
   the cut is.

## 4. The facts file

Use `templates/facts.json.tmpl` for each `05-research/facts/<topic>.json`. The examples use dummy URLs.
Give each distinct wording its own row. For a number, include unit, period, geography and source on the
card. Name the speaker in `by` and explain the wording in `why`. Keep a forecast visibly a forecast.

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
python3 "$SKILLS/film-ideation/scripts/check_facts.py" 05-research/facts/ticker.json                       # every on-screen row verified, sourced, dated
python3 "$SKILLS/film-ideation/scripts/check_facts.py" 05-research/facts/ticker.json --copy src/vfx/data/ticker.json   # and each on-screen text is in the drawn copy
python3 "$SKILLS/film-ideation/scripts/check_facts.py" 05-research/facts/ticker.json --max-age 30 --fail-stale   # before a re-release
```

`--copy` catches drift between the facts file and what the layer draws: someone edits the ticker, and the
facts row no longer matches. Film 2's checker had the mirror rule as well: an item in the copy that is a
real-world item must have a facts entry.

Recheck real inserts on picture lock day. Run the script with `film-graphics` section 9 before each export.
Review `says` yourself. Its absence is only a warning. For `--copy` supply the actual file the layer draws.

## 5. Worked example: a ticker of dated facts (film 1)

A ticker kept 26 dated lines out of 34 researched. One joke had no datable origin. A proposed
“1.0 release” had no such tag in the repository. Drop the unsourced event and keep the supported dates.
When the coda changed, the ticker, source tag and closing caption had to change together.

## 6. Worked example: a news screen (film 2)

A search summary gave a company's opening price. The page timed out. Two company announcements,
a filing and an exchange notice confirmed the listing. The closing announcement included an option the
brief had missed. The correct headline was “<COMPANY> NOW PUBLIC”. It fit the story day and needed
no price, proceeds, ticker symbol or date. A price could read as a live quote.

Check the whole frame on pause. In the crawl a neutral item separated the headline from a fictional
joke. Nothing linked the company to the joke. A switch restored the alternate text. Check both states
and confirm that every fictional number agrees with the film's ledger.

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

Use `film-workflows/references/patterns.md`, pattern E, for many facts. Give a second reader the
candidate lines. Reopen a sample of primary sources and try to disprove the claims, especially doubtful
ones. Return the evidence and unresolved questions to the director.
