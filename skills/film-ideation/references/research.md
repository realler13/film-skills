# Subject research: RESEARCH.md, the audience test, the relevance test

Step 3 asks for "thorough research on the subject: factual things in the gags and references the scene (the
audience) will understand; videos must be relevant." This file says what goes in `RESEARCH.md`, in what shape, and
the three tests every entry passes. `scripts/check_research.py` enforces the shape.

## Contents

1. One file, one format
2. What to research
3. The entry shape
4. Test 1: the claim is true as used
5. Test 2: whose reference is it, and will the audience get it
6. Test 3: a real video is relevant and usable
7. Dropped entries
8. How RESEARCH.md relates to the facts file
9. Worked example: film 7

## 1. One file, one format

`05-research/RESEARCH.md` (the one research file; the layout's `research` path), started from film-project's
template (`film-project/templates/RESEARCH.md.tmpl`). It may open with prose (why this story now, what carries over
from earlier films, how the concept was chosen). Everything the film will state, lean on or show goes in an
**entry** in the shape below. There is no separate research JSON: one source per kind of fact.

## 2. What to research

- **Every factual line or gag**: in the lyric, the treatment, the shortlist, the screen copy to come.
- **Every reference**: a film, a series, a meme, a song, a scene, a public figure's known line, a piece of
  software culture the gag leans on.
- **Every real video** the film quotes, cites, shows on a screen in the picture, or cuts in.
- **The timing**: why this story now, release-window facts (a dated announcement, an event in the scene's
  calendar), and title competition in search.

Research before writing the gag, not after: a specific, checked fact makes a better line than a category
(the warning about generic lyrics in the written workflow page of Claire Vo's How I AI episode of 30 Nov 2026;
idea credited, text not copied).

## 3. The entry shape

A level-3 heading with an id and a short name, then `- key: value` lines. Ids: `C` claims, `R` references, `V`
videos, numbered in the order found. A long value may continue on indented lines.

```markdown
### C01 · A dictionary named the word of the year
- kind: claim
- status: kept
- used in: pre-chorus line 1; S010 phone headline
- source: [University announcement](https://www.example.org/news/word-of-the-year)
- checked: 2026-11-29
- quote: "has named 'human' as its word of the year"
- verdict: verified

### R01 · A late-90s anime about a girl and the network
- kind: reference
- status: kept
- used in: treatment, the crossing from network to street
- source: the series' publisher page or a standard reference work
- whose reference: the director's; it fits the lead, a network presence who studies old media
- audience: partly, anime and metal listeners will know it; the shot works as picture without it
- relevance: the feeling of crossing from network to street, which no newer work carries as well

### V01 · A keynote line the film ends on
- kind: video
- status: kept
- used in: coda, full frame, 3 s
- source: https://www.example.com/watch?v=original-upload
- checked: 2026-11-22
- on topic: yes, the subject of the song speaking about the subject
- recognisable: yes, the scene knows the speaker and the event
- period-right: yes, this year's keynote, the same month as the release
- usable: yes, the speaker's own real footage, unaltered, attributed on screen
- licence: as published by the event; cleared by the director on 2026-11-22
- credit: speaker, event, year, as written on the source tag

### C07 · A forecast figure for the release week
- kind: claim
- status: dropped
- reason: only a search summary; no primary page states it
```

`python3 scripts/check_research.py 05-research/RESEARCH.md` exits 1 on a missing field, a placeholder, a non-URL
source for a claim or video, a bad or future date, a kept claim not verified, a kept video failing a test, a kept
reference the audience will not recognise (unless `- keep because:` says why), or a duplicate id.
`--max-age 30 --fail-stale` before a release re-checks old entries.

## 4. Test 1: the claim is true as used

The rules of SKILL.md section 13 (fact-checking) apply to every claim, wherever it is used:

- A primary source, fetched and quoted. A search summary is a lead, not a source.
- The quote is the source's own words that carry the fact, not a paraphrase.
- `verdict`: `verified` (the source says it), `partly` (it says less; the line must say less too), `unverified`
  or `false` (the line goes, or the entry is dropped).
- **As used**: a lyric is sung once at speed, so it must be true in the words sung, not in a footnote. Film 7's
  verse about a model that "sent you mail from the other side" was bounded in the research to the one evaluation a
  published system card describes.
- **Inference is labelled**: film 7 said of a release-window event "audience reach is an inference" and made sure
  the release did not depend on it.

## 5. Test 2: whose reference is it, and will the audience get it

For every reference write:

- **whose reference**: the lead's (their generation and world), the director's, or the writer's. A reference
  matched to the writer's world and not the lead's is the commonest fault. One film retired four early-internet
  memes because the person in the song would not have laughed at them.
- **audience**: will the scene the film is made for (name it: people who follow AI tooling, metal listeners,
  developers of one platform) recognise it in one viewing without explanation? Answer yes, partly or no, then who
  gets it and what those who do not get it lose. A gag must still work as picture for the viewer who misses the
  reference. If it only works for those who know, it is a pause gag; mark it so in the shortlist.
- **relevance**: what it gives the film that nothing else would. "It is famous" is not relevance.

A reference answered "no" is dropped, or kept with a written `keep because` (the director wants it as a private
joke, and it costs nothing to those who miss it).

## 6. Test 3: a real video is relevant and usable

Every quoted or cited video, and every real clip proposed for a screen or a cut, passes all four:

| Test | Passes when |
|---|---|
| on topic | it is about the film's subject, not adjacent to it |
| recognisable | the audience knows the person, event or moment, or the film tells them in one line |
| period-right | it is from the time the film refers to; a newer or older clip of the same person is a different fact |
| usable | it is that person's or event's own real footage, from the original publisher, unaltered and attributed; never a re-upload, never a generated imitation |

Then log `licence` (what allows the use, and the director's clearance with its date) and `credit` (as it will be
written on screen or in the description). Real people's rules (consent, labels, no fabricated archive) are in
`references/real-people.md`. Clips that will be downloaded go through the installed `archive-footage` skill, which
writes the sources log with creator, date, licence and URL.

Film 1 is the worked example: its coda is a real keynote clip, recorded in its data with which keynote, which
seconds, the black lead and tail and the gain; the source tag and closing caption name that keynote. When the clip
changed from one year's keynote to the next, the tag, the caption and the ticker line changed with it.

## 7. Dropped entries

Every idea researched and not used stays in the file with `status: dropped` and a `reason`. This saves the next
pass from researching it again and shows the director what was cut. Film 1's ticker kept 26 dated lines of 34
researched, with the dropped ones listed with reasons. A research pass with nothing dropped has usually not looked
hard; the checker warns.

## 8. How RESEARCH.md relates to the facts file

`RESEARCH.md` is the research for the whole film, written in step 3. The facts file (`templates/facts.json.tmpl`,
`scripts/check_facts.py`) is the per-string record for text drawn on screen, built when the screen copy is written
(SKILL.md sections 12 and 13). A facts row cites the `RESEARCH.md` id it rests on in its `note`; the source, date and
quote are the same. Write the research once; the facts row points to it.

## 9. Worked example: film 7

Film 7's `RESEARCH.md` (written before this shape existed, as prose with links) held:

- **What carries over**: the earlier film's genre research and one picture lesson (compare successive views of
  the performer side by side to catch identity drift).
- **Why this story now**: a dictionary's word of the year (announced 17 Nov 2026, two primary pages linked; the
  runner-up list gave the crowd scene a private joke); a genre event the weekend before the proposed release
  ("audience reach is an inference"); title competition from two existing songs of the same name, so the search
  title carries the series name.
- **How the choice was made**: the concept scores, preserved as brought.
- **The references in the song**: three research papers behind the first verse, a published system card behind
  one line, a dated proof announcement and its independent checks behind another, each linked.

What it lacked, and this shape adds: a date checked and a quote per claim, the audience and relevance answers per
reference, and the dropped list.
