# Documentary structure

Start from available material. The archive examples came from music videos. Treat the paper edit below
as a proposed documentary method until a full production tests it. Record what changes.

## 1. Choose the sound

For an interview cut to selected phrases, for narration to the recorded line table, and for an archive-led
film to the footage catalogue. For a mixed film mark where music cues introduce a beat grid.

## 2. Collect before pitching

- Use `film-director/references/documentary.md`, “Carry a source ID from collection to export”.
  Keep cue notes in `04-archive/<source-id>/cue.md`. Test each clip with `references/research.md` section 6.
- Automatic captions garbled names and numbers. Check them by ear. Catalogue the true frame rate, cuts
  and visible content. Check the claimed action at the source time before promising it. Plan slow
  motion within the source rate and punch in only on sharp material.
- Scan documents and photographs at the best available resolution. Record the date and holder.
- Pitch with `templates/pitch.md`. Find the device in the material, e.g. a photograph revisited a little
  closer each time, a growing map, or a document highlighted as it is read. Identify the one statement
  the film exists to deliver.

## 3. Paper edit and approvals

1. Pull one row per usable statement with speaker ID, source ID, IN, OUT, exact words, topic and
   strength (fact, feeling or turn).
2. Group rows by what the audience learns. Try who and where, what changed, what it cost and what it
   means now. End the middle with the statement that changes the story.
3. Choose one quote per beat. Keep spares. Write missing bridges as narration or date slugs. Source
   every fact, including lower thirds, with `references/screen-copy.md` section 4.
4. Prefer whole sentences. Preserve the question and every qualifier. For a necessary speech cut,
   widen the select to natural breaths, cover the join with picture and check that the meaning holds.
   Never splice a new claim or an answer to a different question.
5. Read aloud against a clock. Two to three words per second is a rough estimate. Replace it with
   transcript timings. Obtain C1 for the paper edit, then C2 for the heard selects or narration.
   Record both even if the director reviews them together.

## 4. Map phrases to pictures

Let breaths, phrase starts and consonants that introduce new thoughts stand in for bars. Use the music
map only under a cue. Bring in a portrait on the name. Hold a face for recognition, a document long
enough to read its highlighted line twice, a new place for a full breath.

## 5. Classify each shot

Follow `film-director/references/documentary.md`, “The provenance column” and “The check”, and
`references/real-people.md`, “What follows from them”. Keep recorded interviews intact, trim archive
within its actual content and move photos or documents with code. Depth fills and generated motion
can invent detail. Draw maps, timelines and highlights as graphics, never dressed up as a period artefact;
give a reconstruction no period grain, date stamps or channel logos that let it pass as archive. For motion see `film-motion` section 1.

For each reconstruction, put the supporting statement or document in `why`. If unsupported, cut
it or explicitly identify it as illustration. Make reconstructions visually distinct by palette or frame.
Use hands, backs, silhouettes, objects or empty rooms for anonymity. Film 2 kept the same pair of hands
for its unseen listener. Use `film-characters` sections 6 and 7 for the
hand sheet and continuity.
Check period clothes, vehicles, signage and technology on each frame.

## 6. Audit and hand off

On `templates/board.json.tmpl` rows, map `lines` to the paper edit. Fill `provenance`, `sourceId`
for real material and `label` for generated B-roll and reconstructions. Run the documentary audit in
`references/storyboard.md` section 9, then transfer rows, people, tool and prompt records to the project
shot data for `film-director/scripts/check_provenance.py`. Define the subject and a screen-time target
or explain why none applies. Report real, reconstructed/generated and graphic shares by screen time.

At C3 show the source log with the plan. For later checkpoints carry consent and provenance onto
reconstruction cards (at C5 and C6 ask whether the subject or their family should see them before
generation), outstanding rights costs into the plan and visible labels into the first excerpt.
Check spellings with the subject or family. Give corrected word times to `film-text`, “Documentary text”.
