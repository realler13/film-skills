# Subject research: RESEARCH.md, the audience test, the relevance test

Start checking claims before the lyric. Expand the record for the scenario. Test claims, references
and videos separately. Keep longer reports under `05-research/reports/` and notes in `05-research/notes/`.

## 1. One file, one format

`05-research/RESEARCH.md` (the one research file; the layout's `research` path), started from film-project's
template (`film-project/templates/RESEARCH.md.tmpl`). It may open with prose (why this story now, what carries over
from earlier films, how the concept was chosen). Everything the film will state, lean on or show goes in an
**entry** in the shape below. For the separate per-string facts file see section 8.

## 2. What to research

- **Every factual line or gag**: in the lyric, the treatment, the shortlist, the screen copy to come.
- **Every reference**: a film, a series, a meme, a song, a scene, a public figure's known line, a piece of
  software culture the gag leans on.
- **Every real video** the film quotes, cites, shows on a screen in the picture, or cuts in.
- **The timing**: why this story now, release-window facts (a dated announcement, an event in the scene's
  calendar), and title competition in search.

## 3. The entry shape

A level-3 heading with an id and a short name, then `- key: value` lines. Ids: `C` claims, `R` references, `V`
videos, numbered in the order found. Continue a long value on indented lines. The examples below are
fictional. Replace every sample source and quotation with evidence you read.

```markdown
### C01 · A public announcement
- kind: claim
- status: kept
- used in: pre-chorus line 1; S010 phone headline
- source: [Publisher announcement](https://publisher.example/announcement)
- checked: 2026-11-29
- quote: "The exhibition opens in May"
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
- source: https://publisher.example/keynote
- checked: 2026-11-22
- on topic: yes, the subject of the song speaking about the subject
- recognisable: yes, the scene knows the speaker and the event
- period-right: yes, this year's keynote, the same month as the release
- usable: yes, the speaker's own real footage, unaltered, attributed on screen
- licence: event terms recorded, director stated basis of use on 2026-11-22
- credit: speaker, event, year, as written on the source tag

### C07 · A forecast figure for the release week
- kind: claim
- status: dropped
- reason: only a search summary; no primary page states it
```

Before C1 and C3 run the research command in `references/scenario.md`, “The shot list and C3”.
Before release add `--max-age 30 --fail-stale` and revisit flagged sources. The checker fails on missing
required fields, placeholders, duplicate IDs, bad URLs or dates, rejected kept claims, negative video tests
and unrecognised references without a reason. Compare its counts with the inventory. A heading without
`kind` can go unread, and the checker cannot judge whether the source actually supports the line.

## 4. Test 1: the claim is true as used

Use `references/screen-copy.md` section 3 for source quality and exact quotations.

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

Follow `film-director/references/documentary.md`, “Carry a source ID from collection to export”,
for source logs, original files, rights, attribution and selects. Apply `references/real-people.md`,
“What follows from them”, before committing to the clip.

Film 1 is the worked example: its coda is a real keynote clip, recorded in its data with which keynote, which
seconds, the black lead and tail and the gain; the source tag and closing caption name that keynote. When the clip
changed from one year's keynote to the next, the tag, the caption and the ticker line changed with it.

## 7. Dropped entries

Every idea researched and not used stays in the file with `status: dropped` and a `reason`. This saves the next
pass from researching it again and shows the director what was cut. Film 1's ticker kept 26 dated lines of 34
researched, with the dropped ones listed with reasons. A research pass with nothing dropped has usually not looked
hard; the checker warns.

## 8. How RESEARCH.md relates to the facts file

Use `references/screen-copy.md` section 4 for per-string records. Link each row to its
`RESEARCH.md` ID in `note` and carry over the exact source, date and quote. A linked essay once
left readers unable to tell when claims had been checked or which references had been rejected.
Keep the structured entries even when the file opens with a narrative.
