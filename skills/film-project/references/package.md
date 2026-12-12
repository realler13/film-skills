# The package: every document, its writer and its shape

The package is what exists before any image, video or song credit is spent beyond the approved Suno round. The
worked example is film 7, the deepest pre-production of the films so far (read 30 Nov 2026: steps 1 to 7
done, first frames batch 01 reviewed, the Flow book priced and not run). Structures below are taken from its files
with the film's content removed. Templates for each are in `templates/`. Every path is in the folder standard
`numbered-v1` (`layout.md`): each file lives in the folder of the stage that writes it, and `init_project.py`
puts each template there.

**Writer rule.** Every document names its writer in its header line (Codex, Claude, the director's decision) and
its date or pass. Film 7 recorded the writer only in commit trailers, so it had to be read from the git log. Every
generated file names its builder and says "do not edit by hand".

## 1. Song and story (steps 1 and 2)

| File | Purpose | Writer | Hand or generated |
|---|---|---|---|
| `01-song/SONG.md` | lyrics and the exact Suno style field; rounds; the pick | Codex with the director | hand |
| `02-treatment/treatment.md` | the story, written before the master, signed off at C1; later passes `03-review/treatment-vNN.md` (film 7 reached a sixth) | Codex with the director | hand |
| `05-research/RESEARCH.md` | every factual gag, reference and real clip with its source; why now; how the choice was made | Codex, then Claude for the subject research | hand |
| listening page `01-song/auditions/auditions.html` | every Suno round with the prompt that made it, one card per take, the director's pick; nothing autoplays | Codex (film 7 built it by hand; film-books for a builder) | page |
| `01-song/media/<slug>-<round>-<take>.wav` | the master, never edited or re-encoded | the director downloads it | file, git-ignored |

**SONG.md shape.** A title line with the draft number; a paragraph on the song's idea; `## Lyrics` as one fenced
block with bracketed section tags that carry arrangement notes (`[Pre · stop-time]`, `[Post · five short band
hits]`); `## Suno style field` as one paragraph (tempo, metre, voice, instrument entries, where the band cuts).

**TREATMENT.md shape.** An opening paragraph; `## What belongs to the picture` (the world, each faction and person
with a motive); a section on the one repeated set-piece; `## The film against the song` (who may speak or sing on
screen, then a table `Target | On the record (lyric) | On screen`); `## What the references contribute`. Target
times are guesses; the shot list replaces them.

**RESEARCH.md shape.** What carries over from earlier films; why this story now; how the choice was made; the
references (each with a source). The template adds a facts table and a real-clips table (source, date, licence,
credit), because research is one file: there is no separate research JSON.

## 2. Timing and shot list (step 3)

| File | Purpose | Writer | Hand or generated |
|---|---|---|---|
| `03-review/analysis/CUES.md` | the master's clock and the vocal landmarks | Codex or Claude, from the WAV and Suno's data | hand |
| `03-review/analysis/<suno-export>.json` | Suno's word aligner and beat grid (estimates) | Suno export | data |
| `03-review/analysis/shot-list-rules.json` | the film's own rules for the checker | Claude | hand data |
| `06-production/SHOT-LIST-BRIEF.md` | the brief the shot list is written from | Codex or Claude | hand |
| `checkpoints/handoff-<to>-YYYYMMDD/` | a self-contained copy of brief, master, song, treatment, research, analysis, built on demand | copy | git-ignored |
| `06-production/SHOT-LIST.md` | the edit and shoot plan on the master's clock | Claude | hand, checked by `scripts/check_shot_list.py` |
| `06-production/pages/shot-list.html` | the same plan as a page with a paused player; a button per shot seeks to its first frame | film-books builder | generated |

**CUES.md shape.** The WAV's length, sample rate, samples per channel, Suno song id, SHA-256. The planning format
(film 7: 1920x1080, 30 fps, 5,364 frames, frame 0 = sample 0, one frame = 1,600 samples at 48 kHz). A table
`Section | Lyric | Onset (s) | End (s) | Onset frame | Source` for every sung line (film 7: 52). Every time tagged
`[S]` (Suno's estimate) or `[W]` (measured on the WAV). An opening and ending note (film 7: the rain may not appear
before frame 5124). A section "Listening checks I could not make".

**Shot-list brief shape** (film 7). Start with the recording (the WAV is unchangeable, picture starts on sample
zero, the planning format, the treatment's durations reshaped to the performance, repeated words get fresh picture,
rests are listening checks, the opening and the tail accounted for). Tell the story on mute (who may sing, what the
audience must understand, the references and what each lends). The delivery list: sequence map, one row per shot,
asset and setup table with early tests, verification.

**SHOT-LIST.md shape.** Header: master, hash, format, counts (film 7: "90 shots, 24 setups, 13 marked repeats ... 69
cuts on a measured landmark, 21 editorial"), source tags. `## 1. Sequence map` (the frame at which the audience
understands each story beat; a section table), `### Measured landmarks`, `### Listening checks I could not make`,
`### Timing departures from the treatment`. `## 2. Shot list`: one row per shot
`ID | IN | OUT | TC IN | Dur | M/E | Cue | Location · medium | Framing · camera | Action, first to last frame | Cut | Setup`.
`## 3. Assets and setups`: `Setup | Name | Medium | Shots | Characters | Continuity | Plates, mattes, elements |
Safe handles | Reuse`, asset groups, early tests. `## 4. Verification`: the checker's report pasted. A later pass
adds its own section with a per-shot change table (film 7: "Action pass, 29 Nov").

## 3. The bibles (step 4)

| File | Purpose | Writer | Hand or generated |
|---|---|---|---|
| `06-production/CAST-AND-PROPS.md` | briefs for every sheet to make, mapped to shots | Codex, edited by Claude | hand |
| `06-production/cast/README.md`, `cast/NN-<role>.md` | one file per role in the shot list | Codex (film-characters templates) | hand |
| `06-production/cast/SCALE.md` | heights and builds on one floor | Codex | hand |
| `06-production/locations/README.md`, `NN-<place>.md`, `props.md`, `plans/<SET>.svg` | the location bible | Codex | hand |
| `06-production/continuity/BIBLE.md` | sides of camera, light per hour, positions, prop states, lettering, timeline | Claude | hand |
| `06-production/blockouts/<L##>/` | every location as a measured grey box: `<L##>.json` geometry (metres, x east, y north, every assumption listed), `cameras.json` one camera and the marks per shot; `review-choices.json` beside them. Part of the package for every film with locations; a set left out carries `"noBlockout": "<reason>"` in the catalog | Claude, with film-blockout | hand data |
| `06-production/catalog.json` | the one source of every cast, look, prop, set and graphics entry | Codex, edited when decisions land | hand data |
| `06-production/MODEL-BOOK.md` | the written dimensions and view bible | `scripts/build_model_book.py` | generated |
| `06-production/reviews/BOOK-REVIEW.md` | Claude's review of the written book for contradictions and missing entries | Claude | hand |

**CAST-AND-PROPS.md shape.** `## Principal cast` as `Reference | What must match | Views to make and why` (with the
shot ids each view must support); `## Supporting cast` as `Group sheet | Coverage`; `## Props, graphics and
continuity` as `Sheet or file | Versions and use`; decisions inline with their date.

**Character file shape** (about 20 lines in film 7): who they are; `## Appearance and continuity`;
`## Performance`; `## Coverage and checks` (shot ids); links to the sheet and `SCALE.md`. **SCALE.md**: tables per
group, `Role | Height | Shoulder breadth | Build | Eye / elbow` in cm. **Location file**: a coordinate origin
("southwest corner is (0,0), x east, y north"), a table `Element | Mark in metres | What must survive a cut`,
coverage and which still is the architectural master; every angle named by what the lens looks toward. The
templates for these belong to film-characters: film-characters/templates/character-bible.md.tmpl,
film-characters/templates/location-bible.md.tmpl, film-characters/templates/props-bible.md.tmpl,
film-characters/templates/SCALE.md.tmpl.

**catalog.json shape.** `{"book": {...}, "cast": [...], "looks": [...], "props": [...], "sets": [...],
"graphics": [...]}`. A cast entry: `id`, `name` (the story name), `kind`, `setup`, `size` ("162 cm tall · 37 cm
across shoulders · slight, compact"), `description` (by look only), `sheet`, `sha256`. A set adds `dims`, `walls`
`{"N", "E", "S", "W"}`, `shots` and, only for a set with no blockout, `noBlockout` (the reason). Flags: `pending` (specified, sheet not made), `retired` (kept, left out of the
book), `neverAttach` (a measuring sheet), `resolvesTo` (the sheets a measuring sheet stands for), `replacedBy`. A
graphics entry: `id`, `name`, `placement`. Film 7: 46 cast entries (41 active), 67 props (66 active), 31 sets (30
active), 11 graphics layers.

**MODEL-BOOK.md shape.** A global-rules intro (film 7: one late-autumn evening, dry everywhere, every screen and
paper blank in generation); `## Cast and extras`, `## Props and furniture`, `## Locations and wall views`, each
entry a `### <ID> · <name>` article with its size line, description and sheet link; sets add four wall lines and a
coverage line; `## Motion graphics register` as `Layer | Master | Placement`. Film 7's book ran to 1,063 lines.

## 4. Generation data and pages (steps 5 to 7; written at step 4)

| File | Purpose | Writer | Hand or generated |
|---|---|---|---|
| `06-production/shot-inputs.json` | one row per shot: setup, set and wall, cast, looks, props, still prompt, post note, the `take` object | rows: film-project; still fields: film-stills; `take`: film-motion | hand data |
| attachment lists | each shot's inputs in the fixed order, after the never-attach rules | `scripts/attachments.py` | generated |
| `06-production/pages/PRODUCTION.html` | book approval block, budget, one card per shot (thumbnail, timecode, setup, set views, attachments, prompts with copy buttons, post note) | film-books builder | generated |
| `06-production/pages/spaces.html` | sets with plates, the prop dimensions, the cast scale | film-books builder | generated |
| `06-production/pages/locations.html` | the interactive camera review: live plan and camera view, drag to move and aim, right or wrong, quick answers, notes, export; the director approves each camera here before its first frame | film-blockout `build_page.py` | generated |
| take book (`09-takes/<supplier>/prompts/`, `09-takes/generate-now.json`) | what to paste per shot, priced | film-flow or film-seedance builders | generated |
| first-pass reference list (optional) | the first reference sheets before the catalog settles, each with its brief and the setups it serves (film 7: `references.json`, 28 entries `id, category, title, setups, brief`; a superseded sheet is routed by a catalog entry's `replacedBy`, which `attachments.py` follows) | Codex | hand data |

**shot-inputs.json in film 7**: 90 rows; always present `id, start, end, tc, place, camera, action, setup, cut,
first, files, prompt, plate, lock, tries, seconds, post, flow, stillTries, backdrops, pictureStatus`. The template
keeps the row fields, names the set, wall, cast, looks and props by catalog id (so `attachments.py` derives the
list), and moves the take fields (film 7's `flow`, `tries`, `seconds`) into one `take` object whose schema
film-motion owns. A row whose `files` list is written out by hand is still checked for order and refusals.

## 5. Depth benchmark (film 7, a reference, not a quota)

| Item | Film 7 |
|---|---|
| Master | 178.8 s, 5,364 frames at 30 fps |
| Shots | 90 (85 before the action pass), ids H010 to H860 |
| Setups | SU01 to SU27, two retired |
| Active cast sheets | 41 (plus 5 retired) |
| Active props | 66 |
| Active sets | 30, each with 4 views |
| Graphics layers | 11 |
| Active book entries | 137 |
| Review stops | 12 |
| Flow first pass, priced | 69 outputs, 304 generated seconds, 912 credits (Omni Flash 1.2, 720p, 3 credits per second; November 2026, re-check) |

`check_gates.py` prints the project's own counts beside these. A small film needs fewer; the point is that every
role, prop, set and graphic the shot list names has its entry before the first sheet.

## 6. Logs that start at step 5

The standard has a home for each; the writing skill owns each. `07-sheets/reviews/FIX-LOG.md` and
`08-frames/reviews/FIX-LOG.md` (decisions table and step reports), `07-sheets/picks.json` and
`08-frames/picks.json` (attempt, file, SHA-256, every try's SHA-256, the check), `log.md` in each stage folder
(every try linked, the pick in bold; every sheet and still job, film 7 logged 186). film-stills writes them.
