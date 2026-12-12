# The pipeline: thirteen stages, with worked examples

Contents: the thirteen stages (the director's process of 30 November 2026); worked example 1, film 7,
stages 1 to 7 at full depth; worked example 2, film 5 "A Pint or Two", code only and native 4K; worked example 3,
film 6, mixed media; then the earlier examples (film 2 as it ran, the Claudia recipe, film 3 from
treatment to launch) and what they all share.

## The thirteen stages

| # | Stage | Output | Gate / checkpoint | Owner skills |
|---|---|---|---|---|
| 0 | Brief | the ask and the first conversation's answers, verbatim | G0 (no checkpoint) | `film-director`, `film-project` |
| 1 | Words and first treatment, drafted with the director in Codex | lyric draft scored for singability and facts; first treatment | G1 / C1 | `film-ideation`, `film-text` |
| 2 | Song in Suno via MCP; Claude checks each candidate against the lyrics; the director picks by ear and downloads the WAV | the song page with every round; the WAV with its hash; the cue file header | G2 / C2 | `film-ideation`, `film-hook` (a song that does not hook) |
| 3 | Scenario from the WAV: shortlist from the treatment, Claude's suggestions, research on the subject (factual gags, references the audience knows, relevant clips), the shot list on the WAV's clock | treatment revised, research with sources, cues, shot list that passes its check | G3 / C3 | `film-ideation` |
| 4 | The pre-production package before any generation: pages, bibles, books, model book, every shot's inputs, the location blockouts with one camera per shot; Claude reviews the written book | the package; the book review; the skills map (`film-project` `check_skills.py`); the director's decisions on faces, casting, look | G4 / C4 | `film-project`, `film-characters`, `film-blockout`, `film-books` |
| 5 | Cast, prop and location sheets in Codex, checked by Claude at full size; fix rounds; bibles updated; the director approves each camera on the locations page | approved sheets, each logged with its job and SHA-256; approved cameras applied to `cameras.json` | G5 / C5 | `film-stills`, `film-characters`, `film-blockout` |
| 6 | First frames, in batches, only for shots whose sheets passed and whose camera is approved (camera gate before each batch) | one approved first frame per generated shot, agreeing with its blockout | G6 / C6 | `film-stills` |
| 7 | Video per supplier: approach per shot (start frame only, start and end, elements, reuse, code), prompts written from each still, count and length of generations in budget; takes run, matched, judged | the take plan in the shot inputs; generated takes; verdicts | G7 / C7 | `film-motion`, `film-flow`, `film-seedance`, `film-takes` |
| 8 | Code-made pieces and mixed media (Three.js, Blender, Remotion, HyperFrames); no video generation | deterministic renders with frame hashes | inside G7 to G9; a piece enters the cut only after its determinism check | `film-code`, `film-motion` |
| 9 | 720p rough cut, then the motion pass (motion, screen fill-ins, video and CGI effects) | the rough cut; then the cut with the motion pass | G8 / C8 | `film-conform`, `film-graphics`, `film-code` |
| 10 | The cut review page and the notes loop: frame, take, shot, iterations; notes routed to stills, takes, code, graphics, text or the edit | each version with its answer file | G9 / C9 (repeats) | `film-books`, `film-conform` |
| 11 | Final: Topaz for generated picture, native 4K for code, the 4K master, recipe and production journal; the 4K publication package for YouTube and X | `13-final/FINAL.md`, master and upload hashes, recipe and journal, the package | G10 / C10; G11 / C11 | `film-finish`, `film-launch`, `film-publish` |
| 12 | Shorts after the 4K: from the film, from real footage of the director (punch-in cuts), or generated; Claude writes every prompt; Gemini optional | the Shorts and their texts | G12 / C12 | `film-shorts` |
| 13 | Posting: Shorts and, where Buffer can, the full film as Buffer drafts; one release a week; the director schedules | drafts; the release page | G13 (no checkpoint) | `film-shorts`, `film-launch`, `film-publish` |

Each stage writes in its own folder of the film-project standard (`numbered-v1`): stage 0 `00-brief/`, 1
`02-treatment/`, 2 `01-song/`, 3 `03-review/` (with the libraries `04-archive/` and `05-research/`), and from stage
4 on the stage number + 2: `06-production/`, `07-sheets/`, `08-frames/`, `09-takes/`, `10-code/`, `11-cut/`,
`12-notes/`, `13-final/`, `14-shorts/`, `15-buffer/`. Media only in `out/` or `media/` folders; no agent adds a
top-level folder.

Pages the director decides from at every stage: `film-books`. Several agents at once and model roles:
`film-workflows`.

Rules of order:

1. **No image or video generation before G4.** The song is the only thing generated before it.
2. **The written book is reviewed before any sheet**, and the director's face, casting and look decisions come
   first. The book wins by default; a picture changes the book only by the director's dated decision.
3. **Everything is first made at 720p**; 4K comes at stage 11, by upscale or native render.
4. **The rough cut is approved before the motion pass; nothing is upscaled before the final cut is approved.**
5. **Keep the film rendering end to end at every stage.** Stills or placeholders stand in for missing takes.
6. **Shorts after the 4K master; one release a week; Claude posts nothing.**
7. **Fix it in the edit first** (`fix-in-the-edit.md`).

## Worked example 1: film 7 (stages 1 to 7, the template for depth)

Read from the project on 30 November 2026. It is the measure of how much is written and drawn before any video is
generated; no video had been generated when it was read.

| Stage | What film 7 made | Counts |
|---|---|---|
| 1 | Lyric drafts and the treatment with Codex (the treatment reached its sixth pass), research with every factual gag and reference sourced | 12 commits on the first afternoon |
| 2 | Suno rounds on a listening page with every prompt; the director picked Round 3 Take 2 by ear; WAV kept out of git with its hash | master 178.8 s, 5,364 frames at 30 fps, 52 sung lines with onsets |
| 3 | A brief for the shot list and a self-contained copy of it for another model; the cue file; the shot list on the master's clock with its verifier | 90 shots, IDs H010 to H860 in steps of ten, inserts slotted between and never renumbered; 69 cuts on a measured landmark, 21 editorial |
| 4 | Cast and props list, one bible file per role with a scale sheet, location bibles with coordinates and a plan, the catalog and the model book built from it, every shot's inputs, the production page, the spaces page, the shot list page | 137 active book entries; 41 active cast sheets, 66 props, 30 sets with 4 wall views each (124 wall files), 11 motion-graphics layers; model book 1,063 lines |
| 5 | Codex sheet rounds; Claude's full-size review with crops; a fix round; an action pass (the director's change of temperature as data); approval checks | bibles review of 266 items: 89 PASS, 110 FIX, 67 REDO, and 22 contradictions inside the written book |
| 6 | First frames in batches of about 12, attachments in a fixed order (place, character sheet, look sheet, props) | batch 01: 11 shots and one insert plate; 13 GO, 6 FIX, 2 REDO |
| 7 | The take plan in each shot row (supplier, tries, seconds), the Flow prompt book, the budget on the production page | 69 of 90 shots with a planned take; first pass 69 outputs, 304 s, 912 credits; with retries 91 outputs, 402 s, 1,206 credits (Omni Flash 1.2, 720p, 3 credits per second, November 2026) |

Twelve review stops ran between the shot-list check and the batch 01 check. What it teaches:

- **Write the books before any image.** Film 7's books were partly written after a first image pass, and those
  faults passed into every later image. Its own checklist now puts every document first.
- **One source per kind of fact.** Markdown and HTML pages are built from the catalog and the shot inputs, so a
  rename goes through the builders, never by hand.
- **The book wins by default.** Where the director decided a built set was better than its bible, the book was
  changed first and the prompts rebuilt from it; that was his dated decision, not a drift that was accepted.
- **Decisions are recorded in several places**: the next task prompt ("the director's decisions", numbered), the
  fix-round log, the data inline with the date, the shot list's departures and action-pass sections, the commit
  message, and the project's plain-language story file.

Stages 8 to 13 were not reached in film 7; for those, see examples 2 and 3 and the earlier films.

## Worked example 2: film 5, "A Pint or Two" (code only, native 4K)

A ska song from Suno and a music video made entirely in Three.js: no generated images, no generated video, no
footage. Read from the project's own story file (28 November 2026).

| Stage | What happened |
|---|---|
| 1 to 3 | Suno rounds (Round 14 won) and a hard-stop master; a treatment with two looks; Claude wrote the shot list (66 shots) and a character bible (34 characters) |
| 4 | On 27 November the plan with generated footage on the pub's televisions was replaced by a code-only plan; the old shot list was archived, not deleted |
| 5 to 7 | Skipped: nothing was generated, so no sheets in Codex, no first frames and no takes. Claude wrote the build brief; Codex built and rendered the film |
| 8 | One deterministic engine; the master WAV (164.680 s) is the clock: 4,941 frames at 30 fps, the WAV never written to, 20 ms of silence added only when muxing; every frame hashed; a geometry audit rejects bodies passing through props |
| 9 and 10 | Eight review cuts, each under a new name; v8 re-rendered 4,135 reviewed frames in reverse order and every PNG matched byte for byte |
| 11 | A native 3840x2160 master at a pixel scale of 2, not an upscale; resumable from per-frame checkpoints under a lock; BT.709 tags kept. No Topaz spend |
| 12 | 15 portrait Shorts cut on bar lines, then 22 more cut from the 4K master (37 in all) |
| 13 | Scheduled public on YouTube for Sunday 29 November 2026 |

What it teaches: a code-only film skips stages 5 to 7 entirely and its 4K costs no credits; determinism is proved,
not assumed; an audit only covers the sets it tests (the director's three notes on v7 were all in sets the audit
had not covered).

## Worked example 3: film 6 (mixed media)

About 82% of the picture is code (a factory, a control booth, a bedroom arcade, a clock room: 71 shots in all);
the other 18% is a band tape, generated, that plays only on CRT televisions inside the coded sets. Read from the
project's story file (28 and 29 November 2026).

| Stage | What happened |
|---|---|
| 1 and 2 | Fifteen Suno rounds; Round 15 take D won by ear; an audio edit kept the guitarist's rhythm and put the first sung word at exactly 0:07.000, the tail matching the take sample for sample with its hash recorded |
| 3 | Treatment and a scored storyboard; the shot list with frame-exact in and out points: 5,443 frames at 30 fps; research clips of real people cut with handles, checked against captions and logged as research reference only |
| 4 to 6 | Band-tape stills only: nine reference sheets and ten first frames plus twelve period B-roll frames, made in Codex from one task file with three review stops |
| 7 | Flow by hand (Frames to Video, Omni 1.2, 8 s, first frame only); planned 600 credits for 30 band outputs and 900 with B-roll, nothing spent without the director's yes; 53 takes matched back to setups by first frame at 48x27 pixels; lip sync done in Flow and placed by lip closures, Seedance dropped |
| 8 | First built in Blender on a second machine (Eevee chosen over Cycles: about 3 to 10 s against about 75 s per 1080p frame), then rebuilt as one deterministic Three.js engine after the director's notes; screens exported as separate layers; band takes dropped into footage slots on the CRTs |
| 9 and 10 | A "footage first" cut of whatever existed, the edit as data (a plan file snapped to the beat grid, conformed with ffmpeg, a labelled copy, a review page); cut at 1920x1080 with the band takes at 720p |
| 11 to 13 | Not reached when read: no upscale yet. For a mixed film the plan is to upscale only the generated picture and render the code natively at 4K (untested, Nov 2026; `film-finish`) |

What it teaches: mix and match per shot; generated material can live inside code-made screens; keep the edit as
data so the cut can be rebuilt at 4K from the same file; a whole first build (Blender) can be replaced when the
director's notes say so, without touching the song or the shot list.

## Earlier example A: film 2, "Please Approve" (a 2:31 music video, November 2026)

This is one production as it ran, not a template. It started from a 70-shot cut assembled by another agent from 91
hand-made Veo takes, and ended at 71 shots after five regeneration rounds in about a day and a half: 30 shots
re-made or added, 24 fixed in the edit with no new footage.

| # | Phase | What it produced | Skill that now holds the method |
|---|---|---|---|
| 1 | Review the inherited cut: five reviewers, a catalogue of spare takes, a lip-sync measurement | a decisions file: keep, edit, regenerate or new, per shot | `film-takes`, `film-workflows` |
| 2 | Edit-only fixes first (16 shots; two folded into neighbours), behind a checkpoint, the old cut kept under another name | a better cut at no cost | `film-conform` |
| 3 | Write the rules file and the regeneration list: every still prompt, attachment order, video prompt and check; reference sheets (looks, props, places) to make first | the rules file, the list as data | `film-characters`, `film-stills` |
| 4 | Another agent (Codex with GPT Image) makes every still from one task file | stills, a contact sheet, a log | `film-stills` |
| 5 | The director generates takes by hand in Google Flow from an offline HTML book with copy buttons | takes under any name | `film-flow`, `film-books` |
| 6 | Match, sheet, review, cross-check each batch of takes | a review file per round: chosen take, in and out frames, speed, re-rolls with exact prompt changes | `film-takes` |
| 7 | Cut the round in: checkpoint, link takes into the conform folder, edit the decisions, conform, render, keep the previous cut under a round name | the next cut | `film-conform` |
| 8 | Sung shots go to Seedance with the song's own vocal stem (learned on the sung shots: Veo sings too slowly), run by hand on a website from prepared packs, placed by measurement and verified by reading lips against the stem | sung takes that sit on the song | `film-seedance`, `film-takes` |
| 9 | Rounds 3, 4 and 5 repeat 3 to 7 with ever smaller lists (5 stills, 4 stills, 1 join) | | |
| 10 | Graphics in parallel: beat inventory, three competing treatments, a judged spec, foundation, trackers, layers, an integrator; then two judged addenda (lyrics and jokes; a news screen) | the code-drawn pass | `film-ideation` (the panel), `film-graphics`, `film-text` |
| 11 | A motion audit of the whole cut after the director spotted a frozen second; the fix was a join with a dissolve | one joined take | `film-motion` |
| 12 | Still ahead when this was written: re-track the shots changed in rounds 3 to 5, integrate lyrics and news, upscale the base to 1080p, the two-pass overlay export with captions | | `film-graphics`, `film-conform` |

What the order teaches:

- **Fix in the edit before paying for anything.** Phase 2 repaired 16 shots for nothing.
- **Rules before stills, stills before takes.** The inherited cut's walks "were not one woman" because each still was
  written from text; the fix was first frames made from the character's sheet.
- **Rounds shrink.** Each round's list is what the review of the last round found, and nothing else.
- **Graphics can run in parallel** with the picture, but tracked layers must be re-measured on every shot that is
  re-cut afterwards.
- Not confirmed from that project's files: the motion audit's final report, and the upscale and final export as run.

## Earlier example B: the Claudia recipe (ten earlier music videos)

Adapted from the Claudia kit, MIT, claudia.gallery. Claudia is an open, fictional character; the steps are the
current method for a sung film, with the kit command for each where there is one. The checkpoint numbers in
this table are the kit's own six, not C1 to C12. Model versions named in the
recipe are November 2026's: check the provider's catalogue the day you start.

| Step | What | Kit command | Checkpoint |
|---|---|---|---|
| 1 | Brief: the first conversation, its answers verbatim | | |
| 2 | Concept: three pitches | | 1 |
| 3 | Lyric: spelled as sung, scored for how it sits on the beat | `lyric` | |
| 4 | Song: 2 to 3 rounds of takes; the person picks by ear | | 2 |
| 5 | Stems and the song map: the beat and bar map; the line table, every sung line's true start and end read off the lead stem's level | `songmap` | |
| 6 | References: the face-on sheet, the look for this film, worlds and plates, a first frame or two to check the face | | 3 |
| 7 | The board and the shot book: shots on the bars, each naming the lines it sings; a first frame for every shot; audio windows, prompts and jobs; the lint | `shotbook` | 4, then 5 |
| 8 | Takes: one take per job, re-roll only failures, a spend cap | `run` | |
| 9 | Sync: each take's own soundtrack aligned to its window, as a path | `sync` | |
| 10 | Cut: takes laid on the song along their paths, the song laid back over, loudness to -14 LUFS, the flash check, a 9:16 cut | `cut` | |
| 11 | Review: one sheet per shot, two fresh-eyes reviewers, the person watches the first cut | `cut sheets` | 6 |

The earlier lyric-video films ran a thirteen-stage order: brief and taste; concept; lyrics; song; listening (stems,
word times checked by ear, beats, hits, sections); the character (canon text, test plates); storyboard with its
audit; plates; clip prompts and the cost; clips with measured sync; edit and motion design; checks and render; master
and post (a 9:16 cut, the posting copy).

The ten mistakes that cost those films the most, each a reason for a rule in this skill set:

1. Locking the song by a description instead of a person's ear (a whole film was shot twice).
2. Audio windows cut on a speech recogniser's times: first words lost.
3. Placing a take by one offset: lips drift after its first pause.
4. Posture rules and mood words in every take: a frozen, cold performance.
5. Identity in words only, no sheet: the face drifts on every turn.
6. A first frame with something over the mouth, or the face turned away, for a sung line.
7. A drawn border or lettering in a still, carried into the take.
8. A continuing take started on a separately made still: the camera jumps at the seam.
9. Spending before the person has read the prompts and the cost.
10. Fixing frames in code instead of making a better frame or prompt.

One caution from the kit, as installed in November 2026: its `cut sheets` command fails on ffmpeg n9.1 because it
passes `-vsync 0`; newer ffmpeg wants `-fps_mode passthrough` (see the `film-books` skill for sheet tools).

## Earlier example C: film 3, "Five Percent (Still Mine)" (a 3:11 story film, November 2026)

One production as it ran. A fictional story with eleven real news clips set into the screens of its world, no lip
sync by rule, a code edit, a 1080p master and a launch kit.

| # | Phase | What it produced | Skill that now holds the method |
|---|---|---|---|
| 1 | Brief, song fixed with hashes and measured cues | the master and its cue file | `film-director`, `film-takes` |
| 2 | Treatment, then a review written to break it (the strongest objection first, then rewrites ranked by cost) | four drafts; a story whose stakes hold | `film-ideation` |
| 3 | A package generator: the rules, every still prompt, the clip plan, the hand-run cards and the task files from constants, with a self-check | one source for every prompt | `film-ideation`, `film-characters` |
| 4 | Stills by another agent, reviewed by group (141 stills: 48 accepted, 73 with a note, 20 redone) | first frames, one per clip | `film-stills` |
| 5 | Takes by hand in Google Flow: the sum first, five clips first, then the rest; a second round from the review | 204 takes | `film-flow` |
| 6 | Takes review with coverage as a number (92% of the seconds kept after round 1, 98.7% after the next) | verdicts, actions, the holes and their stopgaps | `film-takes` |
| 7 | A raw cut in code and a physics review of it, graded visible, only on pause, or none | the smallest fix per fault | `film-motion`, `film-conform` |
| 8 | Graphics previews v3 to v5.3b: real footage tracked onto screens, number cards, source tags, subtitles for the premise line, a credits crawl | the overlay | `film-graphics`, `film-text` |
| 9 | Each round of director's notes: diagnosis file, builder, independent review, finisher, export with gates | six of eight notes fixed without a new take | `film-director` (`fix-in-the-edit.md`), `film-workflows` |
| 10 | Final: the approved preview under its final name, a final record with what was accepted as it is | `FINAL.md` | `film-director` |
| 11 | Master: a free estimate, a credit cap, the upscale of the base, a frame-for-frame check, the overlay rendered at full size | the 1080p film | `film-finish` |
| 12 | Launch kit: the platform pack with a checker, thumbnails, the post and a six-card carousel, the page | texts and files ready to post | `film-launch` |

What the order teaches: review the idea before the pixels; if text does not read it is not there; real people only
as real footage; fix in the edit first.

## What the examples share

- A person decides at a few fixed points and is shown pictures, not descriptions.
- Identity is carried by reference images; motion starts from an approved still.
- Sound comes first and is measured, not guessed; the WAV's clock is the film's clock.
- Everything that can be data is data, generated outputs are rebuilt from it, and a check script can fail the build.
- Money is quoted before it is spent and reported from the provider afterwards.
