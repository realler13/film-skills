---
name: film-director
description: Runs an AI-assisted film, music video or documentary from idea to 4K release and routes to the other film- skills. States the director's 13-stage process (words and treatment with Codex, a Suno song picked by ear, scenario and research from the WAV, the full pre-production package before any generation, sheets, first frames, takes per supplier in budget, code-made pieces, a 720p rough cut then the motion pass, the cut review loop, upscale or native 4K with recipe and journal, Shorts, Buffer drafts) with its twelve director checkpoints, where spending is approved, the fix-in-the-edit-first rule, the final record, and the rules for real people. Use when someone says 'make a music video', 'make a documentary', 'start a film project', 'plan the film', 'what is the next step', 'set up the project', 'where are we', or asks which tool or skill to use for a shot.
---

# Film director

The entry skill for making a film with AI tools: a music video, a narrated piece, a documentary. It holds the map:
the order of work, who decides what and when, how money is approved, and the rules for real people. It holds no
prompt writing and no tool detail; each stage links to the skill that owns it.

Folders: work inside the folder standard of film-project (its `references/layout.md`); this skill writes to the root
files `DECISIONS.md` (checkpoint answers and spending yeses) and `HANDOFF.md`, `00-brief/FIRST-CONVERSATION.md`
(the first conversation's answers), `checkpoints/before-<change>-YYYYMMDD/` (snapshots), `12-notes/` (the notes
parse `parse-vNN.md` beside the director's `NOTES-vNN.md`, the diagnosis file in `reviews/`) and `13-final/FINAL.md`
(the final record); never create new top-level folders; run check_layout.py before reporting done.

The pipeline is the director's own process, stated on 30 November 2026 in thirteen steps. The method comes from
seven films made in November 2026, quoted as labelled worked examples: film 1 "Arch, by the Way" (a code-drawn
graphics pass and an upscale), film 2 "Please Approve" (five regeneration rounds), film 3 "Five Percent (Still
Mine)" (real news footage on generated screens), film 4 (strict reviews, a 4K upload), film 5
"A Pint or Two" (code only, native 4K), film 6 (mixed media, about 82% code, a band tape on CRTs) and
film 7 (the template for depth: steps 1 to 7 done, no video generated yet). Some rules come from the
Claudia films' published method (adapted from the Claudia kit, MIT, claudia.gallery; Claudia is an open,
fictional character). Nothing here assumes that character or those films.

Terms: the **director** is the person who decides. The **production** is the agent or agents doing the work. A
**still** is an image a take starts from; a **take** is one generated clip; a **plate** is a take conformed to its
shot's exact length; a **cut** is the plates end to end over the sound. A **gate** is a set of files on disk that
must exist and pass a check (`film-project`); a **checkpoint** is the director's answer, recorded verbatim.

Paths such as `scripts/`, `templates/` and `references/` are relative to this skill's folder. The scripts need
Python 3 (standard library only) and standard Unix tools; where there is no shell, read them as reference code.

## 1. What kind of film is this?

Ask first, because it decides the order of work and what may be generated at all.

| Kind | What carries it | Starts with | Main risk |
|---|---|---|---|
| **Sung** (music video) | a character performing to a song | the song, picked by ear | lip sync; a face that drifts |
| **Spoken or narrated** | a voice over pictures | the recording, and its word times | pictures that illustrate nothing |
| **Archive-led** (documentary) | real footage, photographs, interviews | the sources log and transcripts | rights; generated material passing as record |
| **Mixed** | real material with generated B-roll or reconstruction | both of the above | labels, consent, provenance |

Separately, ask how the picture is made: **generated** (stills and takes), **code-made** (Three.js, Blender,
Remotion: film 5 had no generated picture at all), or **mixed media** (film 6: coded sets, generated band takes
shown on screens inside them). Mix and match per shot; code-made pieces are `film-code`.

Then choose how each shot moves, from the cheapest and most honest method up. `film-motion` owns the decision.

| Rung | Method | Invents pixels? | Use for | Skill |
|---|---|---|---|---|
| 1 | A code-made push, pull or pan on a still | no | photographs, documents, maps; a still when a take fails | `film-motion` |
| 2 | Parallax from a depth map | slightly (hidden areas are filled in) | a photograph that deserves its own shot; say so if it is record | `film-motion` |
| 3 | Motion graphics or a scene drawn in code | no (clearly drawn) | dates, names, sung words; coded sets and CGI | `film-graphics`, `film-code`, `film-text` |
| 4 | Joins and dissolves; a take continued from a frame of the one before | the join: no (a continued take is rung 5) | between stills, between takes | `film-motion` |
| 5 | Image-to-video from a first frame | **yes: everything after frame 0** | generated B-roll, reconstructions, performance | `film-flow`, `film-seedance` |
| 6 | First and last frame | yes | a move that must land on a known picture | `film-stills`, `film-flow` |
| 7 | A lip-synced take from real audio | yes | a fictional or consenting character singing or speaking | `film-seedance`, `film-takes` |

Rungs 5 to 7 are never used on a real photograph or real footage that the film presents as record.

## 2. The pipeline, in order

Thirteen stages, the director's steps of 30 November 2026. Each has a gate Gn on disk (`film-project`) and a
checkpoint Cn (section 3). `references/pipeline.md` has the table with outputs, and worked examples (film 7 at full
depth for stages 1 to 7, film 5 code only, film 6 mixed media, and the earlier films).

1. **Words and first treatment**, drafted with the director in Codex: `film-ideation`, `film-text` (C1).
2. **Song in Suno via MCP**, candidates checked by Claude against the lyrics, picked by the director's ear; the
   director downloads the WAV: `film-ideation` (C2). A song that does not hook is measured, rethought and
   tested cheaply before another round: `film-hook`.
3. **Scenario from the WAV**: Claude works the treatment into a shortlist, suggests additions, researches the
   subject (factual gags, references the audience will know, relevant real clips), writes the shot list on the
   WAV's clock: `film-ideation` (C3).
4. **The pre-production package before any generation**: HTML pages, treatment, research, shot list, character,
   location and prop bibles, the model book, every shot's inputs, every location as a measured three.js blockout
   with one camera per shot (film 7 is the measure of depth): `film-project`, `film-characters`, `film-blockout`,
   `film-books` (C4). Before C4, while the written material is finalised, the lead runs the **skills sweep**
   (`film-project`, `scripts/check_skills.py`): every shot, element and stage mapped to the skill and tool that
   covers it, gaps listed; G4 fails without a current map.
5. **Sheets, props and locations** made in Codex, checked by Claude at full size, the books updated through
   review and fix rounds; the director approves every shot's camera on the interactive locations page:
   `film-stills`, `film-characters`, `film-blockout` (C5).
6. **First frames** (the stills every take starts from), only for shots whose sheets passed and whose camera the
   director approved, each batch after the camera gate (`check_gates.py --before-frames`): `film-stills` (C6).
7. **Video per supplier** (Google Flow now, Seedance, others by model): Claude writes every prompt from its still
   and a take plan (approach, number of generations, length of each) that stays in budget: `film-motion` (the
   plan), `film-flow`, `film-seedance`, `film-takes` (C7).
8. **Code-made pieces and mixed media** (Three.js, Blender, Remotion, HyperFrames): no video generation; screens,
   CGI and effects are post-production: `film-code`, `film-motion` (decided at C7, judged at C9).
9. **720p rough cut, then the motion pass** (motion, screen fill-ins, video and CGI effects, all code tested):
   `film-conform`, `film-graphics`, `film-code` (C8).
10. **The cut review page and the notes loop**: frame, take, shot and iterations on one page; notes routed to
    regenerate stills, add footage or regenerate code: `film-books`, `film-conform` (C9, repeats).
11. **Final**: Topaz upscale for generated picture, native 4K for code, the 4K master, recipe and production
    journal: `film-finish` (C10); the 4K publication package for YouTube and X: `film-launch`, `film-publish`
    (C11).
12. **Shorts after the 4K**: Claude writes every Shorts prompt; real footage of the director or generated; Gemini
    optional for part of the cutting: `film-shorts` (C12).
13. **Posting through Buffer drafts**, one release a week; the director schedules: `film-shorts`, `film-launch`,
    `film-publish` (G13, no checkpoint).

Throughout: pages the director decides from are `film-books`; several agents at once, model roles and keeping long
jobs safe are `film-workflows`.

**Rules of order.**

- **Each stage agent loads the skill for its stage before working**, and before inventing a method checks the
  skills and the earlier films for the same problem (the skills map names where; a gap needs the director's yes).
  The skills exist so that nothing is redone and no tokens are burned on solved problems.
- **The skills sweep runs before G4 and again whenever the treatment or shot list changes materially**
  (`film-project` `references/skills-sweep.md`).
- **No image or video generation before G4 passes.** The song is the only thing generated before it. Film 7's
  lesson: books written after the first images passed their faults on to every later image.
- **Claude reviews the written book** for contradictions and missing entries before any sheet (film 7's review
  found 22 contradictions inside its own book), and the director's decisions on faces, casting and look are
  recorded first.
- **The book wins by default.** A picture that departs from the bible is a fix or a redo. Only when the director
  decides the picture is better (dated, in `DECISIONS.md`) does the book change first; prompts follow by rebuild.
- **Everything is first made at 720p.** The upscale or native 4K render comes only at stage 11.
- **The rough cut is approved before the motion pass**, and **nothing is upscaled before the final cut is approved.**
- **A code piece enters the rough cut only after its determinism and frame-hash check passes** (`film-code`).
- **Keep the film rendering end to end at every stage**: stills or placeholders stand in for what is missing.
- **Shorts come after the 4K master. One release a week.** Claude posts nothing: posts go to Buffer as drafts.
- **Fix it in the edit first.** A note on a cut is traced to its shot, take and take frame, and gets the smallest
  fix that will hold: a trim, a slower stretch, a punch-in, a freeze on a repaired still, a small paint-out. A new
  generation is the last resort. On film 3, six of eight notes on a preview needed no new take
  (`references/fix-in-the-edit.md`; the moves are in `film-motion`, the edit keys in `film-conform`).

To answer **"where are we?"** or **"what is the next step?"**: read the project's `HANDOFF.md` and `DECISIONS.md`,
run the gate check (`film-project`'s `check_gates.py`, which also runs `check_layout.py`), find the last checkpoint that passed, and name the next stage and the one
thing the director owes. If there is no handoff file, write one before doing anything else.

## 3. The twelve checkpoints

A person decides at twelve points. Between them the production works without asking, except when a paid service
fails, a step needs a person (a sign-in, a download, pressing Create on a service that forbids bots), or the
decision is theirs: taste, money, a real person's likeness, a possible legal or brand issue.

| # | Show | Ask (with a default) | Passes when |
|---|---|---|---|
| C1 Words and treatment | the lyric draft and first treatment, drafted with Codex | "Go to Suno with these words? Default: yes." | a yes, then the Suno yes (section 4) |
| C2 Song, by ear | the candidates on a listening page, with Claude's lyric check | "Which take? Default: none, another round." | the director names a take and downloads the WAV |
| C3 Scenario and research | the shortlist, suggestions, research with sources, the checked shot list | "Notes by shot id? Default: approve." | approved, or every note applied |
| C4 Package | the pre-production pages, bibles, model book, Claude's book review, the skills map with its gaps | "Decisions on faces, casting, look; start sheet round 1 (N items)?" | decisions recorded; the round's scope approved |
| C5 Sheets, props, locations, cameras | the sheets at full size with Claude's verdicts; the locations page with every shot's camera on the plan and through the lens | "Approve on the page; right or wrong for each camera, then Export; first frames for these N shots?" | approved sheets; the cameras of the scope approved and applied (`check_cameras.py` passes); the first-frame scope approved |
| C6 First frames (board) | one card per shot with its first frame | "Notes by shot id? Default: approve." | approved, or every note applied |
| C7 Take plan and cost | prompts, approach per shot, generations and seconds, sums per supplier | "These N takes, S seconds, about X credits. Go?" | an explicit yes with the number |
| C8 Rough cut | a 20 to 40 s excerpt first, then the 720p cut | "Accept, or what is wrong?" | "accept"; the motion pass may start |
| C9 Cut review rounds | the review page: frame, take, shot, iterations; the cut with the motion pass | "Notes on this version?" | no open notes |
| C10 Final cut and upscale | the final cut, the free Topaz estimate, the native 4K plan | "Final? Upscale for about N credits, cap N?" | "final" and a yes with the cap |
| C11 4K package | the 4K master, upload file, texts, thumbnails, recipe and journal | "Approve the package? Release slot?" | approved; the slot set |
| C12 Shorts plan | the Shorts list, branch per Short, prompts and texts | "Approve the plan? Default: approve." | approved |

Gates G1 to G12 cannot pass without the matching answer in `DECISIONS.md`. G0 (the brief) and G13 (posting) have
no checkpoint: G13 passes when every planned post is a Buffer draft or is marked as the director's own.

The camera review may start as soon as the blockouts are built (beside C4); it must be finished, exported and
applied (`apply_review.py`) for a shot before that shot's first frame. Film 7's director asked for it: "I want to see
the camera angle for the shots on the plan of the location and to be able to say if it's right or wrong", then "it
needs to be interactive, not a png".

C6 may be one review of every first frame once all are done, instead of batch by batch (the director chose that on
film 7, 30 November); record the choice. C2 is always a listen: one film locked its song from a written description
and was shot twice. C8 starts with an excerpt: one film was rejected for its look after the whole film was built.

- **Silence never approves spending.** A waiting window approves only a board, and only if the director set one.
- **One artefact and one question with a default** at each checkpoint.
- **Pictures, not descriptions** (`film-books`). **Review in the medium of the result**: anything that moves is
  approved from a playing clip with its sound, never from stills. A sound the director must judge goes in the main
  mix, not a side file.
- **"Done" is counted in slots of the cut, not in approved looks** (`film-graphics`).
- **Record every answer verbatim and dated** in `DECISIONS.md`; a later decision supersedes, never edits, an
  earlier one. A change after an approval makes the approval stale.
- **A long note becomes a parse** (`templates/notes.md.tmpl`, saved as `12-notes/parse-vNN.md`): the note verbatim, each point mapped to its shots,
  and routed by kind: edit (`film-conform`), still (`film-stills`), take (`film-takes`, the regeneration list),
  code (`film-code`), graphics (`film-graphics`) or text (`film-text`). The kind is a field in `film-conform`'s
  response file (`12-notes/response-vNN.json`). After the rough cut, change only what was flagged.
- **Open nothing that plays unless asked; never autoplay.** List the path.
- **While the director is away**: spend nothing, play nothing, post nothing; render, check, leave paths and
  questions.

**The final record.** When the director calls the cut final (C10), write one `13-final/FINAL.md`
(`templates/FINAL.md.tmpl`; `film-finish` fills the master section): what the cut is (edit and base hashes),
what changed since the approved preview, **what the director accepted as it is** (each fault knowingly kept, with
the fix that was not made), the upscale record (`13-final/master/`), the 4K master and upload file hashes
(`13-final/master/out/`), and the recipe and journal paths (`13-final/recipe/`, `13-final/PRODUCTION-JOURNAL.md`). It stops a later session from "fixing" a decision.

The first conversation is one message of questions, each with a default: `templates/first-conversation.md`; the
answers go in `00-brief/FIRST-CONVERSATION.md` and `DECISIONS.md`.
Detail, documentary additions and the notes file: `references/checkpoints.md`.

## 4. Spending

**Nothing is spent without the director's yes, and the yes comes before the spend**, never at the review of what
was made. Where each yes is asked:

| What | Asked | The yes names |
|---|---|---|
| Suno generations | right after C1, before any generation | the number of generations, and credits, or "on the subscription" |
| Codex sheet rounds | at C4 | the scope (which round, how many items); no dollar figure |
| Codex first frames | at C5 | the scope (which shots); no dollar figure |
| Flow, Seedance, other video suppliers | C7 | outputs, seconds and credits per supplier, from the take plan |
| Topaz upscale | C10 | the free estimate's credits, and the cap the runner gets |
| Any voice or sound tool | per item, when proposed | a credit figure per item |

Codex still and sheet tasks run on the director's subscription and say "runs on the director's subscription, no
cost limit"; they carry no dollar estimate, cap or stop (the director's standing rule since 29 November 2026).
Every credit-billed tool needs a yes with a number. Whether Suno bills credits per generation is not recorded:
ask.

The rules that stay:

- **Estimate from the take plan**: planned outputs x seconds x the supplier's rate, plus planned retries, summed
  per supplier, with the arithmetic and the date of the rate. Film 7's Flow book: 304 generated seconds and 912
  credits first pass, 1,206 credits with every planned retry, at 3 credits per second (November 2026, re-check).
- **Quote real spend only from the provider.** A local ledger said $97.28 for a $93.15 bill.
- **Put a cap in the job runner**, so a submission that would pass it is refused.
- **A quality complaint stops all spending at once**, in every workflow that can spend.
- **Try a new method on one shot first**, several ways, side by side, before the film.
- **Free first**: fix in the edit, move a still in code, reuse a spare take. Then fixes, reshoots, re-lights.
- **One take per job**; re-roll only failures; record each paid job's id so a restart does not pay twice.
- A filter's decline is free and final on that service; never alter an image to get it past one.
- **A refused spend is a stop, not an obstacle.** Prepare everything up to it and wait. Never look for another
  route to the same spend.
- **Ask what a tool does with uploads** before choosing it, and record the answer per tool.

Billing routes, dated prices (November 2026, re-check), the Suno, Flow, Seedance and Topaz lines, ledger versus
bill: `references/spending.md`.

## 5. Setting up the project

Project start is `film-project`: the folder layout (the standard `numbered-v1`, `00-brief/` to `15-buffer/`; from
stage 4 on the folder number is the stage number + 2), naming and shot IDs, the stage gates and `check_gates.py`,
the data-ownership table (one writer skill per file), and a template for every project document (the operating
manual, the handoff file, `DECISIONS.md`, the shot data). The `init_project.py` of `film-project` makes the
folder. Start there, then come back for the checkpoints.

Two scripts stay here:

```bash
SKILL=<where this skill is installed>
$SKILL/scripts/checkpoint.sh -C <folder> before-<what> 06-production 11-cut src    # snapshot before a risky change
python3 $SKILL/scripts/check_provenance.py <folder>    # 06-production/shots.json, 04-archive/sources.csv, 04-archive/consent/
python3 <film-project>/scripts/check_layout.py <folder>    # the folder standard; exits 1 on any violation
```

Hard links, write-then-rename and frozen revisions: `references/safe-writes.md`. Never export over a cut someone
has watched; a new name every time.

## 6. Real people and provenance

Four rules, in every stage (`references/real-people.md`):

1. **No likeness of a real person without their consent**: face, body or voice; in stills, takes or training.
   Written, specific, revocable before release; the estate for someone who has died.
2. **Label generated or reconstructed material**, on screen as it plays and in the credits.
3. **Never fabricate archive presented as genuine**: no generated "newsreel", "photograph" or "document" shown as
   record, no fake period damage or logos.
4. **Keep generated characters clearly fictional or consented.**

And one that follows: never generate a real person saying something.

They are made checkable by a **provenance column** in the shot data. Every shot is one of `archive`, `interview`,
`photo-move`, `generated-broll`, `reconstruction`, `graphic`. Real material carries a `sourceId`; generated material
carries a `label`, and a consent record for any real person shown (`04-archive/consent/<person-id>.md`). `scripts/check_provenance.py` fails the build
when one is missing and can write the generated-material cue sheet (`--cue-sheet`). Run it before C6, before C8
and before every export. Values, labels and the cue sheet: `references/documentary.md`.

**Real material inside a fiction film** (a news clip on a television in the shot, a talk clip from the research,
a comment on a screen) follows the same rules and a few more: take it from the maker's own first post, never a
reupload; log every select with its seconds, licence field, basis and hash (`04-archive/SOURCES.md` and `sources.csv`); credit every source on screen and in
the description; blur commenters' handles and keep their words; write the basis of use as the director's stated
basis, never as a clearance; never give a real person words. The list and the log's columns:
`references/documentary.md`, "Real material in a fiction film". Setting footage into a generated screen:
`film-graphics`.

## 7. Routing: what was asked, which skill

| The request sounds like | Skill |
|---|---|
| "start a film project", "set up the project", "which files must exist before we generate", "check the gates", "who writes this file" (data ownership) | `film-project` |
| "skills sweep", "which skill covers this", "are the skills installed", "map the film to the skills" | `film-project` (`scripts/check_skills.py`) |
| "write the lyrics", "first treatment", "make the song in Suno", "check the Suno takes", "work the scenario", "research the subject", "write the shot list" | `film-ideation` |
| "the song is boring", "it doesn't hook", "make the chorus catchier", "which take is catchier", "rethink the song" | `film-hook` |
| "score the lyrics", "fact-check the on-screen text", "lyrics on screen", "subtitles", "write the credits" | `film-text` |
| "write the character bible", "location bible", "the props keep changing", "keep the face consistent", "check for drift" | `film-characters` |
| "block out the locations", "where is the camera", "camera plan", "review the cameras", "apply my camera notes", "coordinates for the image prompt" | `film-blockout` |
| "make the sheets", "write the Codex task", "make the first frames", "fix this still", "make a last frame" | `film-stills` |
| "plan the takes", "how many generations", "which approach for this shot", "animate this photo", "join these takes" | `film-motion` |
| "write the Flow prompts", "Omni prompts", "run this in Google Flow", "which download is which shot" | `film-flow` |
| "make her sing this line", "lip-sync a take", "elements in Seedance" | `film-seedance` |
| "review the takes", "which take is best", "is the lip sync right", "what needs regenerating" | `film-takes` |
| "build it in Three.js", "render in Blender", "a hologram", "HyperFrames", "code-made shots", "mixed media" | `film-code` |
| "conform the takes", "make the rough cut", "replace shot 12", "freeze this version", "route these notes" | `film-conform` |
| "the motion pass", "add motion graphics", "build the HUD", "replace the screen", "put the news on the TV" | `film-graphics` |
| "build the shot list page", "the production page", "a contact sheet", "the cut review page" | `film-books` |
| "upscale", "Topaz", "the 4K master", "write the recipe", "the production journal" | `film-finish` |
| "write the YouTube description", "make thumbnails", "the X post for the film", "LinkedIn post", "prepare the 4K upload" | `film-launch` |
| "the release page", "is one release a week kept", "what is scheduled" | `film-publish` |
| "plan the Shorts", "Shorts from the film" (cut from the 4K master) | `film-shorts` |
| "a Short from my recording", "punch-in cuts", "talking to camera" (real-footage branch) | `film-shorts` |
| "generated Shorts", "Shorts prompts", "a Gemini brief for the Shorts", "push the drafts to Buffer" | `film-shorts` |
| "which model for this", "run this as a workflow", "use subagents", "resume the build", "the session crashed" | `film-workflows` (`references/model-split.md` for model roles) |
| "the director has notes on the cut", "can we fix this without regenerating" | this skill (`references/fix-in-the-edit.md`), `film-conform` |
| "download this footage", "build a sources log" | installed `archive-footage` |
| "transcribe this interview", "find the part where ...", "cut that clip out" | installed `transcript`, `shotfinder` |
| the Claudia character herself, or running the Claudia kit as shipped | installed `claudia` |

A request that spans stages ("make me a music video about ...") starts here: section 1, the first conversation,
`film-project`, then stage by stage with a checkpoint at each gate.

## 8. The documentary chain

Real material first, generated material only where there is no record and the director has agreed to it:

1. `archive-footage`: collect and log every source (creator, date, licence, URL, retrieval date) in
   `04-archive/` (`SOURCES.md`, `sources.csv`, media in `04-archive/<source-id>/media/`). The source id in each
   file name is the key every later step keeps.
2. `transcript`: read interviews and find the seconds where a sentence is spoken.
3. `shotfinder`: find and cut the seconds, with a clip log that carries the source id.
4. The `film-` skills: the board (`film-ideation`), photographs moved in code (`film-motion`), designed characters
   or silhouettes for reconstruction (`film-characters`), B-roll from approved stills (`film-stills`, `film-flow`,
   `film-seedance`), dates and names drawn in code (`film-graphics`, `film-text`), then conform, labels, captions
   and export.

Every shot row keeps its `sourceId` or its `label`; the provenance check runs before each showing. The licence a
source declares is not a clearance: list what is uncleared for the director and decide nothing.
`references/documentary.md` has the table of provenance values and the hand-offs.

## Files in this skill

| File | Read it when |
|---|---|
| `references/pipeline.md` | planning the order of work; wanting a worked example (films 7, 5, 6 and earlier) |
| `references/checkpoints.md` | preparing a checkpoint, the first conversation, or parsing notes |
| `references/spending.md` | quoting a cost; choosing a billing route |
| `references/documentary.md` | any real material, reconstruction or label |
| `references/real-people.md` | any real person, voice or brand |
| `references/safe-writes.md` | before overwriting, exporting or snapshotting anything |
| `references/fix-in-the-edit.md` | notes arrive on a cut; before asking for any new take |
| `templates/` | `FINAL.md.tmpl`, `notes.md.tmpl`, `first-conversation.md`, `cue-sheet.csv` |
| `scripts/` | `checkpoint.sh`, `check_provenance.py` (each has `--help`) |

## Related skills

Every stage has an owner: `film-project`, `film-ideation`, `film-hook`, `film-text`, `film-characters`,
`film-blockout`, `film-stills`, `film-motion`, `film-flow`, `film-seedance`, `film-takes`, `film-code`,
`film-conform`, `film-graphics`, `film-books`, `film-finish`, `film-launch`, `film-publish`, `film-shorts`,
`film-workflows`.
