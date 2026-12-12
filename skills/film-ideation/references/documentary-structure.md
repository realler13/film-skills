# Documentary structure: what is real, what is made, and how the board shows the difference

Read this when the film is built on real people and real material: interviews, archive footage, photographs,
documents, with generated or code-made shots filling what the record does not hold.

**Status of this file.** The two films this skill set was written after were music videos with a fictional
character; neither was a documentary. What follows combines (a) what carries over directly from them and from
the Claudia films cut from real footage, (b) the installed skills for archive work, and (c) ordinary
documentary practice (the paper edit), which we have not yet run through this pipeline. Treat (c) as a
starting method to be corrected by the first real project, and write down what changes.

## Contents

1. Decide what kind of film it is
2. Collect before you design
3. The paper edit: acts from interviews
4. The sound's map without bars
5. What stays real, what may be made
6. Where a reconstruction is honest
7. The pitch and the device for a documentary
8. The board for a documentary
9. Words on screen
10. Checkpoints that change

## 1. Decide what kind of film it is

| Kind | The spine | The board is cut to |
|---|---|---|
| interview-led | what people say on camera | the paper edit's phrases |
| narrated | a written narration, recorded and chosen by ear | the narration's line table |
| archive-led | footage and photographs with their own sound | the footage catalogue |
| mixed, with music | any of the above over cues | phrases, with bars where a cue plays |

The choice sets what "the sound" is in every other rule of this skill. "The sound is chosen by a person's
ear" still holds: the director listens to the narration takes, or to the selects of an interview, before the
picture is designed around them.

## 2. Collect before you design

A fiction film can be boarded from an idea. A documentary can only be boarded from what exists.

1. **Archive and its log**: the `archive-footage` skill downloads material and builds the sources log
   (`04-archive/SOURCES.md` and `04-archive/sources.csv`: creator, date, licence, URL, duration, retrieval date, a
   draft citation). The source id in each file name is the key every later tool keeps. The licence column records
   what the uploader declared; it is not a clearance.
2. **Transcripts**: the `transcript` skill fetches captions or transcribes a local file (`speech.py` writes a
   `.vtt` and per-word times), and `quote.py` finds where a sentence is spoken.
3. **Selects**: the `shotfinder` skill makes timestamped contact sheets of long footage and cuts the chosen
   seconds (`cut.py`), with a log that carries the source id.
4. **The footage catalogue**: every clip with its length, size, true frame rate and cuts, what each stretch
   shows, and contact sheets. Know a source's true picture rate before planning any slow motion, and punch in
   only on the sharpest source.
5. **Photographs and documents**: scanned or photographed as large as possible, each with a source id, a date
   and who holds it.

All of it lives in `04-archive/`: one folder per source, `04-archive/<source-id>/`, with its `cue.md`, the
download in `media/` and what is made from it (transcripts, selects, contact sheets) in `out/`.

Only then write pitches: each pitch can now say what it has and what it would have to make.

## 3. The paper edit: acts from interviews

A paper edit is the film written as a list of quotes before any picture is cut.

1. Read every transcript. Pull each usable statement as a row: speaker, source id, in and out times, the
   words exactly, a topic tag, and a mark for its strength (a fact, a feeling, a turn).
2. Sort the rows into beats: one beat is one thing the audience learns or feels.
3. Arrange beats into acts. A plain shape that works for a short piece: who and where; what changed; what it
   cost; what it means now. Find the turn (the statement after which the film is about something else) and
   put it where the middle ends.
4. For each beat choose the one quote that says it best. Cut the rest, and keep them in the file as spares.
5. Write the bridge each beat needs if no one says it: a line of narration, a date slug, a title. Every
   bridge that states a fact goes into the facts file (`screen-copy.md`).
6. Read the paper edit aloud against a clock. Speech runs roughly 2 to 3 words a second; time it from the
   transcripts' word times, not from a guess.
7. The director approves the paper edit before any board exists. This stands in for C1 and
   C2 in one: the concept and the sound.

Rules for quotes: whole sentences where possible; never join two statements so that they say something the
speaker did not say; never reorder an answer so that it seems to answer another question; when a cut inside a
sentence is unavoidable, cover it with picture and keep the meaning. Find the natural breath before and
after the sentence and widen the in and out to it before cutting with the `shotfinder` skill's `cut.py`.

## 4. The sound's map without bars

- The line table is the paper edit with real times: each statement's start and end from the word times,
  corrected by hand for names and numbers (automatic transcripts garble both).
- Phrases and breaths stand in for bars. A cut lands at a phrase start, at a breath, or on a hard consonant
  that begins a new thought. Where a music cue plays, its beats and downbeats apply as in a music video.
- "A story image arrives with its line": the photograph of a person appears as their name is said, not a
  second after.
- Hold lengths come from content, as always: a face long enough to be recognised and read; a document long
  enough to read the highlighted line twice; a new place a full breath.

## 5. What stays real, what may be made

The rule from the films cut from real footage: **the real thing stays real**.

| Material | How it may move | Never |
|---|---|---|
| an interview | cut on breaths; cleaned sound (check the stem's level) | a generated mouth, voice or sentence; a "restored" face |
| archive footage | trimmed, reframed, slowed only within its true frame rate | generated frames presented as the footage; an upscaler that re-draws detail without saying so |
| a photograph or document shown as record | a code-made push, pull or pan: every pixel is the photograph | image-to-video (everything after frame 0 is invented); parallax big enough to invent anything readable |
| a map, a timeline, a highlighted line | drawn in code, clearly a graphic | dressed up to look like a period artefact |
| a reconstruction or generated B-roll | any method in film-motion | period grain, date stamps or channel logos that make it pass as archive |

The ladder of methods, cheapest and most honest first, is in film-motion. For the board the point is only
this: decide per shot which row it is, and write it in the `provenance` column.

## 6. Where a reconstruction is honest

A reconstruction is honest when the viewer knows it is one, and when it shows what the record supports.

- **Labelled** on screen while it plays, and again in the credits (film-text draws the label from the
  provenance column).
- **Supported**: each reconstructed shot names the statement or document it is built on (`why` in the board).
  If nobody said it and nothing shows it, it is invention; cut it or mark it as illustration.
- **Not the real person's face**, unless that person (or, for someone who has died, their estate) has agreed
  in writing. The alternatives are older than generated video: hands, backs, silhouettes, objects, places,
  empty rooms. In film 2 the "listener" is one pair of hands, the same in every shot, and everyone but the
  lead is "an anonymous, defocused silhouette with no face".
- **A designed character**: a reconstruction figure gets a reference sheet, a look sheet and fixed wardrobe
  text like any character (film-characters), so it is the same figure in every shot.
- **Period cues are checks**: clothes, vehicles, signage and technology of the year, listed in the shot's
  checks and looked for on every still.
- **A different look from the record**: give reconstructions one consistent treatment (a palette, a frame, a
  grain of their own) that is visibly not the archive's, so the film's levels stay legible (the "story's
  levels" item in `storyboard.md`).

## 7. The pitch and the device for a documentary

The pitch form is the same (`templates/pitch.md`), with two more lines a pitch: what is real, and what would
be reconstructed or generated and how it will be labelled.

A device still carries the film: one object or surface in every chapter that escalates. For a documentary it
is usually found in the material, not invented: a recurring photograph revisited closer each time, a map that
fills in, a timeline whose present marker moves, a document whose lines are highlighted as they are spoken, an
object from the subject's life. One Claudia film cut from real footage used a single drawn hairline that
"draws the wall's real edge" and then becomes the ruler and the orbit: a graphic that begins on something real.

"One sincere line" becomes: the statement the film exists to deliver. Know which quote it is before boarding,
and build toward it.

## 8. The board for a documentary

Use the same board file, with these columns doing real work:

- `provenance`: `archive`, `interview`, `photo-move`, `generated-broll`, `reconstruction`, `graphic`.
- `sourceId`: the id from the sources log, on every archive, interview and photo-move row.
- `label`: the words the viewer will see, on every generated-broll and reconstruction row.
- `why`: the statement or document that supports a reconstruction.
- `lines`: the paper edit rows heard under the shot.

Audit with `--require-provenance`. The script fails a row whose provenance is a real picture but whose plan
is a generated take, a real row without a `sourceId`, and a generated or reconstructed row without a `label`.
These are the field names of film-director's shot data: once the board is approved its rows gain `people`
(with consent records), `tool` and `promptFile` there, and film-director's `check_provenance.py` takes over.

The lead-share target does not transfer as a number. Decide what the film's centre is (the subject's face,
their voice over other pictures, a place) and write the target down, or write that there is none.

Add to the board message one line the director of a documentary needs: "X% real material, Y% reconstruction
or generated, Z% graphics", counted from the provenance column.

## 9. Words on screen

Names, roles, dates and places in lower thirds are facts: each goes in the facts file with its source, and
names are checked with the person or the family for spelling. Quotes on screen are exact. Captions come from
the same word times as the paper edit, corrected by hand. film-text owns how all of this is drawn and timed.

## 10. Checkpoints that change

| Checkpoint (film-director) | In a music video | In a documentary |
|---|---|---|
| C1 Words and treatment | the lyric and the first treatment, from a chosen pitch | three pitches, each saying what is real and what is made; then the paper edit |
| C2 The sound, by ear | the song take | the paper edit read aloud, then the narration take or the selects |
| C3 Scenario and research | the shortlist and `RESEARCH.md` | the same, with every clip's source, date, licence and credit logged |
| C5, C6 Sheets and first frames | the character's sheet; the board of first frames | the reconstruction figure's sheet and the consent record if anyone real is depicted; the provenance column on every card; the subject or their family may need to see it too |
| C7 Take plan and cost | the take plan | the same, plus rights still to clear, listed |
| C8 Rough cut | an excerpt, then the cut | an excerpt with its labels on, then the cut |

The order and the rule "silence never approves spending" are film-director's.
