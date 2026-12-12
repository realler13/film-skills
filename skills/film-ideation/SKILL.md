---
name: film-ideation
description: Takes a film from nothing to an approved scenario, steps 1 to 3 of the director's process. Writes the Codex task for the lyrics and first treatment and reviews each draft (lyric score, facts), writes the Suno style prompt, checks every Suno candidate against the lyrics, builds the listening page, records the ear pick and measures the master WAV, then builds the scenario shortlist from the treatment with marked suggestions, researches every gag, reference and video, and writes the shot list. Also pitches, the device, the treatment review, design panels, gags and fact-checking. Use when asked to 'write the lyrics with Codex', 'make the song in Suno', 'pick the song', 'work out the scenario', 'research the gags', 'pitch concepts', 'write a treatment', 'storyboard this song', 'plan the shots', 'run a judge panel', 'structure the documentary' or 'fact-check the on-screen text'.
---

# Film ideation: from nothing to an approved scenario

This skill covers steps 1 to 3 of the director's process (30 Nov 2026): the words and the first treatment, the
song, and the scenario with its research and shot list. It ends at gate G3, where film-project's pre-production
package starts. Nothing here generates an image or a take. The only spend in this stage is the Suno round, and
only on the director's yes.

Folders: work inside the project layout of film-project (references/layout.md); this skill reads `00-brief/` and writes
to `02-treatment/` (new files only), `01-song/`, `03-review/`, `04-archive/`, `05-research/` and, for the shot list,
`06-production/`; never create new top-level folders; run check_layout.py before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

It works for any character and any film. The examples come from the films this set was written after: film 1
"Arch, by the Way", film 2 "Please Approve", film 3 "Five Percent (Still Mine)", film 4,
film 5 "A Pint or Two", film 6, film 7 (the template for depth), and from the Claudia films'
published method (claudia.gallery; text adapted from the Claudia kit, MIT). They are examples, never assumptions.

Terms: **the director** decides. **The sound** is the song, narration or interview the picture is cut to; **the
master** is the chosen WAV. **The lead** is whoever the film is about on screen. **The device** is the one object or
surface every shot carries. **[S]** marks a time the song service estimated, **[W]** a time measured on the WAV.

## Where this sits

| Need | Skill |
|---|---|
| the whole pipeline, the checkpoints C1 to C12, spending, routing | film-director |
| the package, its templates (SONG.md, RESEARCH.md, CUES.md, SHOT-LIST.md), gates G0 to G13 | film-project |
| the lyric score, the word clock, credits wording | film-text |
| a song that does not hook, takes compared by their lift, new directions and a cheap test | film-hook |
| which model does what; designers, judges and critics as agents | film-workflows |
| the listening room is here; every other page (shot list, production, review) | film-books |
| vocal stems and word times on a stem | film-takes |
| the character's canon, bibles and sheets (step 4 onwards) | film-characters |
| how each shot will move, and the take plan | film-motion |
| code-made pieces (Three.js, Blender, Remotion as picture) | film-code |
| downloading real clips with a sources log | the installed `archive-footage` skill |

## Order of work

| Step | What | Who writes | Gate | Checkpoint |
|---|---|---|---|---|
| 0 | The brief (`00-brief/`): first conversation, three pitches, the device | Claude, the director picks | G0 | none |
| 1 | Lyrics and first treatment | Codex with the director; Claude writes the task and reviews | G1 | **C1** words and treatment |
| 1b | The Suno yes: how many generations, what they cost | Claude asks | | (before any generation) |
| 2 | Song in Suno; Claude checks each candidate; listening page; ear pick; intake | Claude; Suno; the director picks and downloads | G2 | **C2** song by ear |
| 3 | The scenario pass from the WAV: shortlist, suggestions | Claude (Fable; models: see film-workflows references/model-split.md) | | |
| 3a | Subject research into `05-research/RESEARCH.md` | Claude | | |
| 3b | The director's pick from the shortlist; Claude writes and checks `06-production/SHOT-LIST.md` | the director; Claude | | |
| 3c | Review of shortlist, research and shot list | the director | G3 | **C3** scenario and research |

Rules of order:

- **A yes comes before the spend.** The Suno round is approved after C1, never at C2 (C2 reviews what was made).
- **Nobody picks a song from a description.** One film was shot twice because its song was locked from a written
  account. The director listens.
- **The master is never edited or re-encoded.** It is the film's clock.
- **Research before the gag.** A line or gag with no kept `RESEARCH.md` entry is not ready.
- Every answer goes into `DECISIONS.md` (root) verbatim and dated; a later answer supersedes, never edits, an
  earlier one.

For a documentary, steps 0 to 3 start from collected material and a paper edit: read
`references/documentary-structure.md` first. For a code-only film (film 5) the song stage is the same; the
shot list feeds a build brief instead of sheets (film-project, film-code).

## 0. The brief

The first conversation (film-director has the questions): the subject, why now, the audience (the scene the film
is for), taboos, budget per supplier, the release slot, whether real people or real footage are involved. Then
three pitches (section 6) and the device (section 7). The director names one; that is the brief Codex writes from.
The director's ask is `00-brief/brief.md` and the first questions with his answers are
`00-brief/FIRST-CONVERSATION.md`; that folder is the director's, and Claude reads it.

Film 7 came with a scored shortlist from an earlier session: five concepts, each scored out of 100, the chosen one
at 86 and not the top score (94). Keep such scores as brought; do not give them new precision.

## 1. Lyrics and first treatment, with Codex (C1)

Codex drafts the lyrics and the first treatment with the director. Claude writes the task and reviews each draft.
Detail: `references/sound-stage.md` sections 1 to 3.

1. **Claude writes the Codex task** (`templates/codex-lyrics-task.md`, saved as
   `02-treatment/tasks/CODEX-TASK-words-rNN.md`, frozen once handed over): the subject and why now; the pitch and its
   device; **the facts list** (only facts with a `RESEARCH.md` id; a line that needs another fact asks for it);
   the structure (sections with arrangement notes in bracketed tags, length, tempo, metre, voice, where the band
   drops out); the singability rules from film-text; "specific, not generic"; the deliverables (`01-song/SONG.md`
   draft NN with `## Lyrics` and `## Suno style field`, the lyric also kept as `02-treatment/words/lyrics-vNN.md`;
   `02-treatment/treatment.md` first pass with a `Target | On the record | On screen` table); the director's
   decisions block last. It says "runs on the director's subscription, no cost limit" and carries no dollar figure.
2. **Claude reviews each draft** before the director takes it further:
   - the lyric score (`film-text/scripts/lyric_score.py score`): scansion and assonance per line and per song,
     compared with the last draft; no pass mark; rewrite candidates go back to Codex as suggestions;
   - every factual line against `05-research/RESEARCH.md` (`scripts/check_research.py`), checked like screen copy:
     true as sung, no figure the line does not need, words that stay true for the life of the film;
   - every reference through the audience test (`references/research.md`);
   - the treatment review on the first treatment (section 8): the strongest objection first.
3. **C1**: one message with the score, the facts status, the objection and its answer, the open questions. The
   director approves the words and the treatment.

Writing the lyrics from a list of facts (her changelog's features) is an idea from Claire Vo's changelog song (How I
AI, "5 AI video workflows I actually use", 30 Nov 2026), credited here; none of her text is used. Checking those
lines like screen copy is this skill's own rule. In her video Claude writes
the lyrics; in the director's process Codex drafts them with him.

## 2. The song in Suno, checked, picked by ear (C2)

Detail: `references/sound-stage.md` sections 4 to 10.

1. **The Suno yes, right after C1**: "Round 1: N generations of draft NN, 2N candidates; billing: [as the account
   states]. Go? Default: yes, round 1 only." Whether the account bills credits or runs on a plan is not recorded;
   read it from the account. Each further round is its own yes.
2. **Claude writes the style and structure prompt** (`templates/suno-brief.md`, saved as
   `01-song/tasks/suno-brief-rNN.md`): genre, tempo, metre, length,
   voice, then per section what changes, naming the lyric words it happens on, and the ending. Film 7 asked for
   148 BPM; Suno's estimate of the pick was 152 [S]. Measure; never assume the prompt's tempo.
3. **Generate a small number of candidates** through the Suno MCP. Its tool names, parameters and return shapes are
   **not recorded, check the MCP's own tool list** before the first call; never guess a tool name. Each request
   returned two takes in every recorded round (Nov 2026).
4. **Claude checks every candidate** before the director hears the page (step 2 says "generate and check
   results"): `scripts/song_intake.py FILE --json` (duration, loudness, peaks and clipping, head and tail silence,
   the last two seconds) and `scripts/lyric_diff.py 01-song/SONG.md HEARD` (dropped, added and changed words against a
   transcript or the service's aligned lyrics); sections present and in order; the ending. Write **"Listening
   checks I could not make"** for each. The diff points to where to listen; it does not judge.
5. **The listening page** (`templates/listening-room.html`, filled in as `01-song/auditions/auditions.html`, with
   the candidates in `01-song/auditions/auditions.json`): one local page, newest round first, every candidate
   with a player that never autoplays, its checks, a one-line note, and the round's lyric and style prompt folded
   underneath.
6. **The ear pick (C2)**: the director listens, picks and downloads the WAV himself into `01-song/media/`. The pick, the
   losing takes and the round go into `DECISIONS.md`. If he says the song does not hook, or every take of a round
   fails the same way, do not retune the same request: `film-hook` measures why and rewrites from scratch.
7. **Intake**: `python3 scripts/song_intake.py 01-song/media/<slug>-<round>-<take>.wav --fps 30` prints the master
   block for `01-song/SONG.md` (template `film-project/templates/SONG.md.tmpl`; the same numbers go in
   `01-song/master.json`) and the header for `03-review/analysis/CUES.md` (template
   `film-project/templates/CUES.md.tmpl`): SHA-256, rate, channels, samples, loudness, peaks, tags, and the frame
   math (frame 0 = sample 0). It never touches the file. Every time in `CUES.md` is tagged [S] or [W]; the file ends
   with "Listening checks I could not make". Separate a vocal stem (`film-takes/scripts/separate_stems.sh`, into
   `01-song/out/stems/`) only when the film needs lip sync or vocal levels.

## 3. The scenario pass, from the WAV

The WAV goes to Claude on Fable, at high effort for the pass the director picks from; the shot list is Fable work
too (models: see film-workflows references/model-split.md, dated). Detail and film 7's rules: `references/scenario.md`.

- **Start with the recording**: picture on the master's frames; the treatment's times were guesses, so keep its
  story and reshape its durations; read the measured landmarks first; a repeated line gets a fresh picture beat;
  cover the opening before the first word and the whole tail; guesses about rests are listening checks.
- **The shortlist** (`templates/shortlist.md`, saved as `03-review/shortlist.md`): every item the treatment
  names, in master order, each with the idea, the line it comes from, its bar or time range from
  `03-review/analysis/CUES.md` with its tag, how it serves the device, its tier and cost, the `RESEARCH.md` ids it
  rests on, its risk, and keep or drop with a reason. The song's own landmarks (a stop, a scream, a held note, a
  spelled hook) each get an item or a reason.
- **Claude's suggestions** go in their own table, marked SUGGESTION, each with why it is worth adding. A suggestion
  that changes the story is a question, not a row.

## 4. Subject research: 05-research/RESEARCH.md

"Thorough research on the subject: factual things in the gags and references the scene will understand; videos
must be relevant." Shape and tests: `references/research.md`; checker: `scripts/check_research.py`. Longer reports
go in `05-research/reports/`, raw notes in `05-research/notes/`.

- **Every factual gag or line**: a claim entry with the source URL (primary), the date checked, the source's own
  words quoted, and a verdict. Unverified stays out of the film.
- **Every reference**: whose reference it is (the lead's world, the director's, or the writer's), whether the
  audience (the scene) will recognise it in one viewing and what those who do not get it lose, and why it is
  relevant. A gag must still work as picture for the viewer who misses it.
- **Every quoted, cited or shown video**: on topic, recognisable, period-right, and usable: the subject's own real
  footage from the original publisher, unaltered, attributed; never a re-upload or a generated imitation. Log the
  licence, the director's clearance and the credit in `04-archive/SOURCES.md` and `04-archive/sources.csv`. Real
  clips are downloaded with the `archive-footage` skill into `04-archive/<source-id>/media/`.
- **Dropped items stay**, with the reason, so nobody researches them twice.

`python3 scripts/check_research.py 05-research/RESEARCH.md` exits 1 on any gap. It runs before C1 (for the lyric's
facts), before C3, and with `--max-age 30 --fail-stale` before any release.

## 5. The pick, the shot list, C3 and the handoff (G3)

1. **The pick**: one message with the shortlist, the suggestions and the research counts (kept, dropped,
   failures), and one question with a default. The answers go into `DECISIONS.md`.
2. **The shot list**: Claude writes `06-production/SHOT-LIST.md` in film-project's format
   (`film-project/templates/SHOT-LIST.md.tmpl` and its brief) and runs film-project's `check_shot_list.py` until it
   passes. Every cut is tagged measured or editorial with its source. The board rules of section 9 apply to the
   shots. Film 7: 90 shots on a 178.8 s master, "69 cuts on a measured landmark, 21 editorial".
3. **C3** (film-director): the shortlist with the pick, the research status and the checked shot list, asked as
   "Notes by shot id? Default: approve." It passes when approved or every note is applied.
4. **G3 passes** when `02-treatment/treatment.md` (with any later pass `03-review/treatment-vNN.md`),
   `01-song/SONG.md` with its master block, `03-review/analysis/CUES.md`, `05-research/RESEARCH.md`
   (`check_research.py` 0), `03-review/shortlist.md` with the recorded pick and `06-production/SHOT-LIST.md`
   (`check_shot_list.py` 0) all exist; film-project's `check_gates.py` reads them. Step 4 (the full-depth
   package) starts there.

## 6. The pitch

Three pitches in one message, each at most 120 words (`templates/pitch.md`): **premise** (one sentence a stranger
gets in a second), **the device** (and how it escalates), **the arc** (start, turn, last image), **one sincere line**
(the moment that is not a joke), **one risk** (and how you would know early). End with one question and a default.
Make the three differ in kind (a performance film, a world of its own, a film led by real material), not three
flavours of one idea. An idea that needs more than 120 words is not yet one idea.

## 7. One idea, legible in a second

A film that works has one idea anyone gets in a second, carried by one device through every shot, with the lead at
its centre doing a job in that world. Devices from finished films: a split-flap countdown that clatters onto its
line in the first second; a desktop operating system as the whole film; a phone's notification island that sings
the loudest words; film 2's permission dialog on every surface; film 1's machine-vision pass with a ticker of dated
facts under it.

Tests: it appears in the first three seconds; it changes meaning at least twice; the last shot can be written as
what the device does; it can be drawn or built with the tools at hand. A device that only decorates is chrome.

Also write before any shot: the treatment, the chapter map (sections grouped, each with its set, light and accent),
plants and payoffs, and the open questions for the director.

## 8. The treatment review: break the idea before the pixels

Before the shot list is final and before any still exists, someone who did not write the treatment reviews it with
one instruction: find why it fails. The review is `03-review/review-memo.md`. Film 3's review found that "her
evening is not really at risk" and the treatment went through four drafts; that cost nothing. Shape and brief:
`references/treatment-review.md`, `templates/treatment-review.md`.

- **The strongest objection first**, in one paragraph; then the other issues ranked by cost to the film: where |
  what an audience could infer | the smallest workable rewrite.
- **Measure the sound and correct the treatment's claims about it** once the master exists.
- **For every real person quoted**, check what the extract makes them seem to say, and whether they later said the
  opposite. If so, the film carries that sentence too, or drops the quote.
- **Whose references are these?** Matched to the lead's generation and world, not the writer's.
- The writer answers every row in a new numbered draft (`03-review/treatment-vNN.md`, with
  `treatment-vNN-changes.md` beside it); the director sees the objection and the answer.

## 9. From the sound to the shots

Detail, numbers and the directors' notes behind each rule: `references/storyboard.md`. The shot list's format and
checker belong to film-project; these are the rules the shots must meet.

- **The map**: a line table (each line's real start and end; film-takes measures it on a stem), a beat map (beats,
  downbeats, sections in bars; never one BPM for a whole song), and the declared hits. State measured facts once.
- **The hook**: the frame at 1.0 s shows the lead and one readable line that states the premise; the premise is on
  screen by 3 s; the first joke or surprise lands by about 10 s. A mood is not a hook.
- **Cut rhythm**: every cut within 0.03 s of a beat or a declared hit; section changes on downbeats; linger, and put
  accents into moves, not cuts. Films of long sung takes ran 7 to 12 shots a minute, film 2 about 28.
- **Holds**: no piece under 1 s outside a run of three or four simple images on the beat; a face from 2 beats; a
  story scene 3 beats; a new place, a new character or text to read a bar or more.
- **Tiers and cost**: `still`, `parallax`, `graphic` and code pieces are free; `motion` and `sung` takes are paid per
  second; `footage` costs rights. Estimate paid seconds x today's dated price x 2. Prices and take limits are
  dated (Nov 2026): film-motion chooses the method, film-flow and film-seedance hold the supplier notes.
- **Screens in the picture**: each gets a row (why it can be on at that story hour, who watches it, what it carries).
  Stills leave screens blank; what goes on the glass is set in later (film-graphics).
- **If it doesn't read, it isn't there**: at most two short strings per screen to read at speed; the record is for
  the pause.

## 10. The board audit (lighter films)

Films 1 to 4 planned on a board (`templates/board.json.tmpl`, kept as `06-production/board.json`) rather than a
full-depth `06-production/SHOT-LIST.md`. That
format and its audit still work, and the tier and cost check is useful on any plan:

```bash
python3 scripts/check_board.py 06-production/board.json --beats 03-review/analysis/beats.json
python3 scripts/check_board.py 06-production/board.json --beats 03-review/analysis/beats.json --bars-only --price-per-second <price today>
python3 scripts/check_board.py 06-production/board.json --require-provenance     # a documentary
```

It fails on gaps and overlaps, cuts off the beat with no reason, shots with no framing or action, sung takes out of
range, two takes from one first frame, banned words, placeholders, the lead's share under target, take seconds over
budget, and a real picture planned as a generated take. Its last line is the sentence for the board message.
`scripts/board_to_book.py` turns the board into film-books' card data (`06-production/board-book.json`) for the
board page, `06-production/pages/board.html`. A project that generates
its package from data gives the generator its own `--check` (`references/storyboard.md`).

## 11. Design by competition

For a question with more than one good answer (the scenario itself, the graphics' look, where lyrics go, what a
screen shows), run a panel. Full method: `references/design-panel.md`; briefs `templates/designer-brief.md`,
`templates/judge-brief.md`; plumbing in film-workflows.

1. **Inventory**: every beat on the film's clock with what the viewer must understand and every joke or fact that
   belongs there.
2. **Two or three designers**, each committed to an angle that differs in kind, each placing or dropping every
   inventory item with a reason.
3. **The judge is the final author**: scores each design 1 to 10 on six criteria (story clarity, jokes without
   clutter, legibility including a 9:16 crop, tightness to the sound, feasibility, consistency with canon and brief),
   picks a base, grafts, cuts, and writes the spec opening with the scorecard and a "taken from / cut, and why" list.
4. **Conflicts in a table**: Question | Design A | Design B | Decision | Why (a measurement or a rule, not taste).
5. **Later requests become addenda** (`templates/addendum-outline.md`).

The panel's briefs, designs and spec go in the folder of the stage the question belongs to: a scenario panel in
`03-review/` (briefs in `tasks/`, designs and scores in `reviews/`), a graphics panel in `11-cut/motion/`.

## 12. Gags, screen copy and lyrics from facts

Rules, with the cases they came from: `references/screen-copy.md`.

- Decide for each string whether it reads at speed or rewards a pause; punchlines read at speed.
- One story element at a time on a frame. Never explain a joke twice. Plant before the payoff.
- Judge a joke on the frames it lands on. Each kept joke lists what it adds and what it displaces; cut ideas go in
  a "considered and cut" table.
- No real brand, logo, look-alike or real person unless the director cleared it; no jokes at a real person's
  expense. A possible legal or brand problem goes to the director.
- Anything the director may want out later gets its own switch in the data, on by default.
- All text is drawn in code. Never ask an image or video model for lettering.
- **A lyric line written from a fact is screen copy that is sung**: it has a kept `RESEARCH.md` entry and passes
  section 13 as sung.

## 13. Fact-checking on screen

Every real-world statement a viewer can read has a row in the facts file (`templates/facts.json.tmpl`, kept as
`05-research/facts/<topic>.json`): `text` as
drawn, `date`, `says` (the source's words), `sources` (primary first), `checked`, `verdict`, `confidence`,
`on_screen`, optional `switch`, `kept_off`, `note` (cite the `RESEARCH.md` id). Failed candidates go in `dropped`.

- A primary source, fetched and quoted, or the line carries no figure. Unverified stays off screen.
- Write lines that stay true. Watch date precision, which event a date belongs to, time zones, "the first X".
- A number card names its unit, period, geography and source; a forecast stays a forecast.
- Re-check a real-world insert on the day the picture locks.

```bash
python3 scripts/check_facts.py 05-research/facts/ticker.json
python3 scripts/check_facts.py 05-research/facts/ticker.json --copy src/vfx/data/ticker.json   # the file the layer draws from
python3 scripts/check_facts.py 05-research/facts/ticker.json --max-age 30 --fail-stale
```

Worked examples in `references/screen-copy.md`: film 1's ticker (26 dated lines of 34 researched) and film 2's
news screen (one real headline, verified against four primary pages, shown without a figure, behind a switch).

## Documentaries and real people

- Build from what exists: collect (into `04-archive/`), transcribe, make a paper edit, then pitch
  (`references/documentary-structure.md`).
- Every shot says what it is in `provenance` (`06-production/shots.json`); real pictures shown as record are moved
  in code only; reconstructions are labelled and are not modelled on a real face without consent.
- The rules for real people (consent, labels, no fabricated archive, fictional or consented characters) are in
  `references/real-people.md` and apply from the first pitch. Consent records go in `04-archive/consent/`.

## Files in this skill

| File | Read or use it when |
|---|---|
| `references/sound-stage.md` | steps 1 and 2: the Codex task, the draft review, the Suno yes, prompt, candidate checks, listening page, ear pick, intake |
| `references/scenario.md` | step 3: the scenario pass, shortlist, suggestions, C3, the shot list, G3 |
| `references/research.md` | `05-research/RESEARCH.md`: entry shape, the audience test, the relevance test for videos |
| `references/storyboard.md` | hook, rhythm, holds, tiers, the board audit, a self-checking generator |
| `references/treatment-review.md`, `templates/treatment-review.md` | the treatment exists and no still does yet |
| `references/design-panel.md` | designers and a judge; addenda |
| `references/screen-copy.md` | gags, tickers, headlines; the facts file |
| `references/documentary-structure.md` | interviews, archive or reconstruction |
| `references/real-people.md` | anyone real is shown, named or voiced |
| `templates/codex-lyrics-task.md` | step 1: the task Codex drafts the words and treatment from |
| `templates/suno-brief.md` | step 2: the spend line, the route, the style field, variants |
| `templates/listening-room.html` | step 2: the local listening page |
| `templates/shortlist.md` | step 3: the scenario shortlist and the pick question |
| `templates/pitch.md` | step 0 |
| `templates/board.json.tmpl` | a board for a lighter film |
| `templates/designer-brief.md`, `templates/judge-brief.md`, `templates/addendum-outline.md` | a design panel |
| `templates/facts.json.tmpl` | the facts file for screen copy |
| `scripts/song_intake.py` | measure a candidate or the master; print the SONG.md and CUES.md blocks (`--help`) |
| `scripts/lyric_diff.py` | words sung against words sent (`--help`) |
| `scripts/check_research.py` | the RESEARCH.md check (`--help`) |
| `scripts/check_board.py` | the board audit (`--help`) |
| `scripts/check_facts.py` | the facts check (`--help`) |
| `scripts/board_to_book.py` | board to film-books card data |

The scripts need Python 3; `song_intake.py` also needs ffmpeg and ffprobe. Where there is no shell, apply the same
checks by reading the files against the shapes in the references.

## Done when

- The director has picked a pitch, approved the words and the treatment (C1), said yes to the Suno round before it
  ran, and picked the song by ear (C2).
- `01-song/SONG.md` holds the master block and `03-review/analysis/CUES.md` its tagged times and listening checks.
- `check_research.py` exits 0; dropped items are listed with reasons.
- `03-review/shortlist.md` carries the director's pick, `06-production/SHOT-LIST.md` passes film-project's
  `check_shot_list.py`, and the director approved all three at C3.
- The treatment review's strongest objection is answered in the draft the shot list was written from.
- `DECISIONS.md` holds each answer verbatim and dated.
- `check_layout.py` (film-project) exits 0 on the film folder, and the listening page has been looked at as above.

Then gate G3 and step 4: film-project for the package, film-characters for the bibles, film-books for the pages.

## Related skills

- film-director: the pipeline, the checkpoints C1 to C3 used here, spending, routing.
- film-project: the package templates (SONG.md, RESEARCH.md, CUES.md, SHOT-LIST.md), `check_shot_list.py`, gates G0 to G3.
- film-text: the lyric score before Suno; after the pick, the sung words feed the word clock; credits wording.
- film-hook: a song that does not hook (measurement against a reference hit, a rethink panel, a cheap test); it
  hands the rescued song back here for the listening page and C2.
- film-workflows: model roles (`references/model-split.md`), design panels and research fan-out as agents.
- film-books: every page except the listening room.
- film-takes: vocal stems and word times, when the film needs them.
- film-motion, film-code: the method and the code pieces the shortlist's tiers point to.
