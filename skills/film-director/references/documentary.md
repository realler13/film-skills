# The documentary chain: provenance, labels, the cue sheet

A documentary mixes material of different kinds of truth. The production's job is to keep them apart in the data,
so they stay apart on screen. Read `references/real-people.md` first.

## The provenance column

Every row of the shot data (`06-production/shots.json`, key `shots` in `project.json` `paths`) has a `provenance`. Six values:

| Value | What the shot is | Must have | Motion allowed | Label |
|---|---|---|---|---|
| `archive` | real footage or audio from a logged source | `sourceId` from the sources log | cuts, crops, honest retiming; no generated frames | source tag or credit as the rights holder requires |
| `interview` | a real person speaking, as recorded | `sourceId` | cuts on the natural breath; no generated mouth, no synthetic voice | name slug |
| `photo-move` | a real photograph, document, map or letter moved in code | `sourceId` | push, pull, pan; every pixel is the source | source credit |
| `generated-broll` | generated pictures with no claim to be record: places, objects, weather, hands | `label`; `tool`, `promptFile`, `references` for the cue sheet | any model method | on screen or, by the director's decision, in the credits |
| `reconstruction` | a generated or staged picture of something that happened | `label`; `tool`, `promptFile`, `references`; a consent record for each real person shown | any model method | on screen as it plays, and in the credits |
| `graphic` | code-drawn graphics: maps, timelines, titles, highlighted documents | (every dated fact on it has a checked source: `film-ideation`) | drawn in code | none; it reads as a graphic |

Rules that follow:

- **If any pixel is generated, the shot is not `archive`, `interview` or `photo-move`.** Parallax that fills in
  hidden areas, an upscaler that re-draws detail, a "restored" face: each makes it generated, or needs an on-screen
  note. Ask the director rather than choosing the kinder word.
- **A real person in a `generated-broll` or `reconstruction` row needs consent on file.** List them in the row's
  `people` and give them a `consent` path in the file's `people` table. Designed characters go in the same table
  with `"real": false`.
- **The label layer reads this column** (`film-text` draws it), so a row without a label cannot be drawn correctly,
  and the check below stops the export.

## The check

```bash
python3 scripts/check_provenance.py <project>
python3 scripts/check_provenance.py <project>/06-production/shots.json --root <project> --sources <project>/04-archive/sources.csv --credits <credits text>
python3 scripts/check_provenance.py <project> --strict --cue-sheet <project>/11-cut/<slug>-cut-vNN-generated-material.csv
```

Given the project folder, it reads the shot data and the sources log from `project.json` `paths` (`shots`,
`sources`), or else at the standard's paths `06-production/shots.json` and `04-archive/sources.csv`. Consent paths
in the `people` table are relative to the project root, in `04-archive/consent/<person-id>.md`.

It fails when a shot has no provenance or an unknown one; when a generated or reconstructed shot has no label; when
a real-material shot has no `sourceId` (or, with `--sources`, one that is not in the log's `id` column); when a
generated or reconstructed shot shows a real person whose consent file is missing or empty; when a row names a
person who is not in the table; with `--credits`, when a credits-only label is not in the credits text. It warns
(fails with `--strict`) on a reconstruction labelled only in the credits, a real-material shot that names a
generation tool, a generated shot without tool or prompt file, and shots that overlap or leave a gap. Run it before
C6 (the board of first frames), before C8 (the rough cut) and before every export.

It checks the data, not the picture. Someone still looks at the rendered labels on a contact sheet.

## The generated-material cue sheet

`--cue-sheet` writes one row per generated or reconstructed shot (`templates/cue-sheet.csv` shows the columns):
shot, start and end timecode and frame, provenance, label and where it is shown, tool, prompt file, reference
images, people, consent records, note. Keep it in `11-cut/` under the name stem of the cut it describes
(`<slug>-cut-vNN-generated-material.csv` for `11-cut/out/<slug>-cut-vNN.mp4`), and the final one in `13-final/`
beside `FINAL.md`; it is text, so it is tracked, while the film stays in `out/`.

This is this skill set's own proposal, modelled on a music cue sheet. The Archival Producers Alliance publishes a
tool kit for generative AI in documentaries; it was not read in the primary for this skill, so check its
recommended form (and any broadcaster's or festival's) before fixing the columns.

## Labels on screen and in the credits

- On screen, as the shot plays: a lower third or corner slug. Default wording: "Reconstruction · AI-generated".
  Keep one wording and one position for the whole film; hold it long enough to read (the `film-text` skill has the
  timing rules).
- In the credits: a line that says what was generated and with which tools. Film 2's draft credit shows the plain
  form: "AI-generated music and visuals. Editing and motion graphics authored with AI."
- At upload: switch on the platform's AI-content disclosure and name the tools in the post.
- Never add period grain, date stamps, channel logos or film damage to generated material, and never crop a label
  out for a promo. A 9:16 edition carries the same labels.

## Real material in a fiction film

A fiction film can carry real material: a news clip on the television in a generated room, a meme on a phone, a
comment thread on a monitor. Films 3 and 4 did (eleven news clips; memes and their makers' own posts). The rules
above hold, and these were added. They are production rules and the director's own; none is legal advice.

1. **The maker's own first post, never a reupload.** For a video platform: the creator's or publisher's own upload.
   Where something was born on another platform, the director extended the rule to the creator's own post there
   rather than cut from a copy. A compilation or a repost is never a source.
2. **The basis of use is written as the director's stated basis**, in his words, with its limits: for example "short,
   muted or under the song, credited on screen, transformed; this is not a legal opinion, no permission has been
   requested and none is claimed, and a rights holder may still object". Never write that anything is cleared or
   lawful. Keep a fallback for each slot (an original in its place) in case of an objection.
3. **Every select is logged**, one row each: id, creator, title, upload date, URL, in and out seconds (out
   exclusive), frame size, what the upload's licence field states, the basis, a draft credit, a SHA-256 of the
   file, and how it was fetched. The installed `archive-footage` skill writes most of this.
4. **Every source is credited twice**: on screen as it plays (publisher and date, or artist, title and year) and in
   the description with a link at the right second, in order of appearance (`film-launch`). The full source line
   can also be a `[Source: ...]` cue in the caption track (`film-text`).
5. **Commenters are blurred; their words stay sharp.** Handles and avatars on comment screenshots are blurred in
   code. Who wrote what stays in a private log outside anything published; a generated wiki or page fails its
   build if a commenter id or permalink appears (`film-books`).
6. **Real people appear only in their own real, attributed footage, with a visible source tag.** Never generated,
   never imitated, never given words they did not say. Check what an extract makes a person seem to say: one
   review found a six-second quote that began after a qualifier and ended before another; the film then carried
   the speaker's later sentence as well (`film-ideation`).
7. **Fictional brands and notices stay distinct from real ones.** An invented channel look copies no real channel;
   an invented notice names no real utility, company or place, and never shares a frame with a number card or a
   source tag.
8. **Every screen in a generated still is blank.** Real material is never generated: it is set into the glass
   afterwards (`film-stills`, `film-graphics` `references/screens.md`). Real news plays on a set in the room, never
   full frame, with the broadcaster's own graphics and no mark of the film's on it.
9. **Re-check a real-world insert's facts on the day the picture locks.** One sign about a public dispute had been
   overtaken by events and was replaced by a case still open, with a fallback on record.
10. **Tone is the director's call, stated once.** One director's rule for a film that touched public figures was
    "talk shop, not politics": wording was softened on a sign, and the launch cards named no public figure and
    framed the film as nobody's "answer".
11. **A source the director names overrides the production's pick**, every time (he had to repeat one link).
    Other creators' work shown on a screen is theirs: it gets the same screen treatment and a credit.

In the shot data these shots are `archive` rows inside generated shots: give the screen moment its own row or its
own entry in a screens file (`film-books`, the screens board), each with a `sourceId`.

## Real material comes first: the installed skills

The chain for a documentary, each step handing the next a **source id** (the id in square brackets in the archive
file's name):

| Step | Installed skill | What it gives | What carries forward |
|---|---|---|---|
| 1 Collect and log | `archive-footage` | downloads at best quality into `04-archive/<source-id>/media/`; `04-archive/SOURCES.md` and `04-archive/sources.csv` (creator, date, licence, URL, duration, retrieval date, draft citation; optional SHA-256) | the source id; the `clearance` column the director fills in |
| 2 Read and find quotes | `transcript` | captions or a whisper transcription with word times; finds the seconds where a quote is spoken | the quote's in and out times |
| 3 Find and cut the seconds | `shotfinder` | timestamped contact sheets, then frame-accurate clips in `04-archive/<source-id>/out/` with their log `04-archive/<source-id>/clips.csv` | the clip, with its source id |
| 4 Everything else | the `film-` skills | the board, stills, motion, conform, graphics, words, export | `sourceId` in each shot row |

Then, per kind of shot:

- **Photographs and documents**: move them in code (`film-motion`). Give each move a reason: reveal a detail, follow
  a gaze, land on a face as its name is said.
- **Interviews**: found and cut, never generated. Captions come from the same word times, corrected by hand for
  names and numbers (`film-text`).
- **B-roll with no record to draw on**: generate it from an approved still (`film-stills`, then `film-flow` or
  `film-seedance`), as `generated-broll`.
- **Reconstructions**: a designed character with a sheet, or silhouettes, hands, backs, objects and places
  (`film-characters`). List period cues (clothes, vehicles, signage, technology) in each shot's checks.
- **Dates, names, quotes, maps**: code-drawn (`film-graphics`, `film-text`), every fact checked against a primary
  source (`film-ideation`).

Rights: the licence column of the sources log records what the uploader declared. It is not a clearance, and the
uploader is often not the rights holder. Anything in the cut needs the rights holder or a qualified review; the
production lists what is uncleared and decides nothing.
