# Changelog

## 2026-12-13: READMEs for every agent; film-festivals keeps building past an unconfirmed entry

- `README.md` rewritten: twenty-two Agent Skills for Claude Code, Codex and Gemini CLI or Antigravity, the method as
  it stands, one install section for every agent, the film links checked. The film-festivals README gains what the
  skill did for film 7 and how to run it.
- `film-festivals`: one entry recorded as submitted without a confirmation no longer stops the whole build; it
  warns once and `check_entry.py` fails that entry (found by a dry run on film 7's data).

## 2026-12-13: silent picture on Omni, lip-sync close-ups on LTX-2.5

- `film-motion`: the routing rule, a new `ltx-runpod` / `ltx-lipsync` route (start and end frame from a locked
  camera, the vocal window, background motion in the prompt, `pod.hardStopMinutes`) checked by
  `check_take_plan.py`; Seedance rows warn that they run only when the credits allow. `film-seedance` and the
  spending reference follow.

## 2026-12-13: the blockout guide on every card in a built set; nested render slots

- `film-blockout`: `check_cameras.py --cards` checks that each card of a shot in a built set attaches its guide
  render; every such shot, Omni ingredients included, needs an approved camera and a fresh guide; `guideWaived`
  on the row is the director's waiver. `film-flow` (`make_flow_cards.py`, the card guide), `film-stills` and
  `film-project` (G7 and `--before-frames`) use it.
- `film-workflows`: `render_slot.sh` run inside a slot no longer waits for the lock its own parent holds.

## 2026-12-13: titles name the characters, Premieres a week ahead, teasers per film

- `film-launch`: titles start with the character series or are the film's name alone, never the channel name
  (the pack check fails one); the Premiere is set up a week before release; a teaser only for a film the director
  approved one for (also in `film-shorts`).

## 2026-12-13: all 22 skills made leaner and brought up to date

- Every skill rewritten shorter (SKILL.md and references about 38% fewer lines), facts checked to 12 Dec 2026, and
  reviewed in seven adversarial rounds; scripts fixed where the review found edge cases.
- New standing rules: a world book for every new film, started at G0; every page shows "built YYYY-MM-DD HH:MM PT"
  (printed on documents that leave the studio too); drawn storyboard panels checked at G4; every long film is a
  YouTube Premiere with a pinned comment (`PINNED-COMMENT.txt`), Shorts neither.
- Setup asks which services the director uses; direct posting is the default and Buffer only when the director has
  it; the director's decision files go in each stage's `reviews/`; agents search the project before asking for a
  file.
- Real people: a generated likeness is allowed only with written consent, labelled, within what the consent covers.

## 2026-12-12: film-launch, the skills credit in every description

- `film-launch`: the YouTube description's credits block ends with one line on its own, on every new film:
  "Made with our open film skills: https://github.com/realler13/film-skills" (director, 12 Dec 2026). In the
  description order, the template and `references/youtube-pack.md`; the check command requires it word for word.

## 2026-12-12: ready for a public copy

- Titles of films not yet released are written as their film numbers (film 4, film 6, film 7) everywhere they
  appeared; private project names became neutral words ("a documentary project", "one of the films").
- `film-festivals` is published in its own repository: `tools/public_tree.py` leaves it out of this tree and writes
  its own with `--skill film-festivals`. New `--forbid-file`: private words checked without being printed.
- `LICENSE`: one licence, MIT, for everything; the paragraph pointing to a separate text licence is gone.

## 2026-12-11: film-books, decisions next to their pictures

- `film-books`: pagekit 1.1. The director's rule, word for word: "when you want a decision, that decision needs to come next to picture, I can't go up and down and up and down to get the number which you've decided to give to a picture." New `choice()` (the decision beside or directly
  under its picture or clip), `pick()` (a choice between pictures as picture cards with "Pick this" on each),
  `decision_bar()`, and `choice=` / `pick=` on `card()` and `review_card()`. `decisions()` now holds only questions
  with no picture and refuses one that names a picture by number or letter; `page()` refuses a repeated decision id.
  Defaults are marked "my call". The demo's review page uses all three; `references/pagekit.md` and
  `presenting-decisions.md` (rule 3) carry the rule. `check_pages.py` now fails a page whose Decide list names a
  picture by number or letter, and the look in SKILL.md checks each decision sits with its picture. A ticked card
  fades with `.card.done:not(.dec)`, so an answered decision card never fades (a trap found on one of the films).

## 2026-12-11: film-books, one page format

- `film-books`: `scripts/pagekit.py` with `pagekit.css` and `pagekit.js`, the page format of one of the films made
  the standard for every page in every project (director, 11 Dec 2026): cards with Copy prompt (textContent) and
  full-size drag pictures, Save as names, runnable cards only with a folded Later list, every question pre-ticked
  with a marked default, Copy JSON and Save .json with localStorage, paused players, light and dark, a phone layout.
  `scripts/pagekit_demo.py` builds an example; `references/pagekit.md` lists the functions.

## 2026-12-11: film-flow, no fixed picture limit

- `film-flow`: the hard "at most 5 pictures" is gone. The card guide now says to attach as few as the shot needs
  (more references raise drift and ignored props), with "5" kept as what film 7 and Post-Quantum measured. New:
  tag each picture as @asset_name with its role in the prompt, Omni Extend takes at most 3 images, and the Agent
  toggle may composite the ingredients into one keyframe first. All dated December 2026, to recheck in the picker.

## 2026-12-11: images only from the director in Google Flow

- `DECISIONS.md` (new): the director's standing rule for every project. He makes the film's images in Google Flow
  from Claude's cards and Claude reviews the downloads; no image generation through the Higgsfield MCP or any
  other MCP; Higgsfield video only for a job he asked for and approved.
- `film-stills`, `film-characters`: the connector and `higgsfield-generate` image routes removed; the rule stated.

## 2026-12-10: film-festivals, the festival pack

- **New skill `film-festivals`**: the method (sweep on official pages, a second reader and the stricter reading,
  laurel-mill signals, premiere, online-release and AI rules, skips with `reason_holds` re-audited, status only from
  a confirmation, prepare and never submit, the filmmaker's yes for every outward step) and twelve scripts ported
  from one film's festival tools with every constant moved into `film.json`: packages, upload folder, the
  price-first submissions page, PDF form fill without personal fields, festival thumbnails, stills and posters at
  each spec (300 dpi sets), dialogue list PDF, subtitle translation check, link lifetimes, skip audit, entry check.
- Proof: rebuilt from data, the first film's 41 packages, 41 upload pages, its submissions page and the cards file
  are byte-identical to the ones its own tools made; the upload folder links the same 129 files.
- `tools/public_tree.py` never copies `DENIS.md`.

## 2026-12-07: film-launch thumbnails

- `film-launch` section 4: the lead's face on every thumbnail ("face sells"), the Slop Tape logo small in a corner,
  and the face frame picked by the director from about 8 candidates before type is set.

## 2026-12-07: film-shorts, release Shorts

- `film-shorts`: release Shorts reuse what exists (the film, its kept takes, its code pieces); no `generated` Short
  unless the director asks in his own words. Section 12: the cover is built into the Short; no cover stills, also not
  on the plan page (Buffer cannot take a video thumbnail).

## 2026-12-07: a shared Topaz key file

- `film-finish`: `upscale.sh` now falls back to the machine's shared key file `~/.config/film-secrets/topaz.env`
  (folder 700, file 600, only the `TOPAZ_API_KEY=` line) when the film's own `.env` does not hold the key, so a new
  film no longer passes another film's `.env` by path. `references/upscale.md` says the same. The key is still never
  printed or copied into a project.

## 2026-12-06 (night): `film-veo` is now `film-flow`, with the card guide

- **Renamed `film-veo` to `film-flow`** (director, 6 Dec 2026): Flow's main route is now Omni ingredients, not only
  frames to video from a Veo still. Every reference in the other skills, the installer, the README, the plan and the
  release page follows; the old trigger words (Veo, Omni, Flow prompts) still load it. Reinstall with `install.sh`;
  remove an old `film-veo` copy by hand (its marker names the old source).
- `references/card-guide.md` (new): the card guide built from the keepers and failures of film 8 (Post-Quantum) and
  film 7: the routes (ingredients, frames to video, Route 2, start and end frame for an action that never
  happens), the card anatomy, the rules that worked with their reasons, a failure table, how to read what came back,
  a pre-flight checklist for every card, and an example card. SKILL.md points to it first and lets it win over older
  sections.
- `film-characters`: a set's window views are fixed props; the view can be anything the set calls for and goes in
  during generation, never composited. `film-graphics` screens.md: a view through a window is not a screen job.

## 2026-12-06 (evening): film 8's screens rollout in `film-graphics`

Written for the next screens agent (film 7), from film 8's afternoon laying one code-drawn dialog on every
blank screen once the director approved the look ("new look is amazing", S010 r3).
- `references/screens.md`, section 5f (new): what made the approved look work, as five steps (blank glass in the
  take, content as a flat tape; the ground filling the glass with the UI 4 % inside; the near-invisible look; the
  outline read by eye on a 4x crop; tape events in take frames), the rollout per screen, the repair order for a
  broken track, and code on takes with no screen (a fingertip-tracked button, a lights-out with silhouettes).
- `references/traps.md`, "From film 8": the fitter on a small LCD, sheets that label tiles not frames, dark code
  tapes cropped as letterbox, qc-bleed witness B on glare, a lit window lighting whoever stands in front, takes
  with cuts inside.
- `scripts/screens/comp-screens.py`: a tape's `"bars": false` and the look's `"levels": false`, as film 8 ran them
  (documented in `references/screens-tools.md`, section 4, with film 8's look values).
- `scripts/screens/inset-tape.py` (new): a code piece's RGBA frames as a tape, on a ground that fills the glass,
  the UI inset. Copied from film 8's `tools/pq-screen-tape.py`; `--help` run, the tool itself ran on film 8.

## 2026-12-06: the tools of films 4 and 8 in the skills, the skills sweep, short descriptions for the Claude app

The director: "write down the tools usage into the skills so we could have it". Tools that solved real problems on
film 4 and film 8 ("Post-Quantum Now") lived only in those films' repositories, and agents on the next
film rebuilt them badly. They are now in the skills, generalised, with their usage; a new gate makes every film
map itself to the skills before any generation.

**`film-graphics`: the screens pipeline**
- `scripts/screens/`: film 4's screens pass, algorithms unchanged: `make-mattes.py` (BiRefNet on the CPU, alpha
  cached per take frame; variants lite, general, portrait, matting), `fit-glass.py`, `fit-region.py`, `fit-free.py`,
  `snap-glass.py`, `track-wall.py`, `comp-screens.py` (out = plate + glass x (1 - matte) x (picture - clean glass)),
  `qc-geom.py`, `qc-bleed.py`, `qc-lk.py`, `qc-report.py`, and the libraries `screenkit.py` and `qckit.py`.
  Generalised: the project paths, frame rate and size are options read by `screenkit.py` (`--project`, `--edit`,
  `--screens`, `--rough`, `--cache`, `--fps`, `--size`, or `SCREENS_*` variables), defaulting to the numbered layout
  and to the edit's own `fps` and `size`; `make-mattes.py --take` takes a file path; `qc-lk.py` has a real
  argument parser. The edit format is `film-conform`'s `edit-decisions.json` unchanged.
- Tested on film 4's own data (written to a scratch cache; the film's files untouched): `--help` on every tool;
  `make-mattes.py` lite on two frames (6.64 s a frame, model load 6.4 s); `comp-screens.py` on two frames (the
  remote in front of the set kept; output bytes identical before and after the fps/size change);
  `fit-region.py --report`, `fit-free.py` (no write), `snap-glass.py --look`, `fit-glass.py --overlay`,
  `qc-lk.py` against the stored track (errors under about a pixel) and identity (a drift of up to 7.6 px in y by frame 18, as the camera moves);
  `qc-report.py --strict` failing on a wildcard answer and passing on a named one. `track-wall.py`, `qc-geom.py`,
  `qc-bleed.py` and `comp-screens.py --pilot` need a whole shot's mattes and were run for `--help` only.
- `references/screens-tools.md` (new): packages, model weights and sizes, CPU times, the project options, the
  edit, plan, rough, cache and QC formats, what was not copied (film 4's renderer and station-mark check).
- `references/screens.md`: section 10, the order of commands with one example per tool and what to look at after
  each; round glass (portholes, ellipses) as the same problem, marked not yet tested.
- `SKILL.md`: near the top, use this pipeline before inventing a compositing, keying or tracking method; never a
  colour or luma key on glass.

**Lip sync placed by the director, review in motion, reading floors** (film 8, 6 Dec 2026)
- **`film-conform`**: the lip-sync checkpoint. Right after the sung takes land, `scripts/lipsync_timeline.py` puts
  every take full length on its own Kdenlive track at its measured lag, over the master and the dry vocal; the
  director places them (`scripts/open_lipsync_editor.sh`); `scripts/lipsync_readback.py` reads the placement back
  as locked data with the slides summarised. Placed takes are locked, the cut builder never removes them, lag and
  sync scores are hints and never gates, and any tool that drops material lists what it dropped
  (`references/lipsync-timeline.md`). Film 8's numbers: 24 takes, 107 s; the automatic filter left 3.4 s; the
  director kept 19 takes, 60.9 s, sliding them a median of +17 frames later than the measured lag. Whether the lag
  correction had the wrong sign or was too small is unresolved. The frame-EDL round trips through Kdenlive and
  Remotion Studio (`edl_to_kdenlive.py`, `kdenlive_to_edl.py`, `edl_to_remotion.py`, `remotion_to_edl.py`,
  `edl_roundtrip.py`, `open_cut_editor.sh`, `templates/cut-editor/`; `references/cut-editors.md`), tested at 0
  differences on a 184-segment cut. Remotion Studio cannot drag prop-timed clips and a double-click opens the code;
  number props need step 1 and integer validation. Section 5: review of tracked, keyed or composited material
  watches motion (short clips, frame-difference strips), and a defect count is never the headline.
- **`film-seedance`**: rule 5 (the director places the sung takes) and the checkpoint in section 9.
- **`film-books`**: `scripts/build_lipsync_pick.py`, the frame-accurate pick page.
- **`film-takes`**: sung takes placed by the director; review in motion.
- **`film-text`**: reading floors: a word card held at least one beat, a screen at least 1 s, longer with more text.
- **`film-graphics`** `scripts/reading_audit.py`: `"kind": "card"` and `"screen"`, `--bpm`, and `--flashes CUT.mp4`
  (picture states of 4 frames or fewer, from film 8's flash audit); its default output is unchanged.

**The skills sweep (`film-project`, `film-director`)**
- The director's reason: the skills are written precisely so that nothing gets redone and no tokens get burned
  reinventing solved problems; the sweep makes every film use them.
- `film-project` `scripts/check_skills.py` (new): checks that every skill in film-director's routing is installed,
  matches its source and has every script its SKILL.md names; with `--map FILM` checks
  `06-production/skills-map.json` (every shot and the stages cut, review, finish, launch, shorts mapped to a skill,
  a tool or reference that exists, and an agent; every gap "no skill: new method" with what was searched and the
  director's yes); `--record` stamps it with the date, the skills result and the hashes of the treatment, working
  treatment, shot list and shot inputs, and writes `06-production/SKILLS-MAP.md`. `check_gates.py` fails G4 (every
  variant) without a current map; a changed treatment or shot list makes it stale. `references/skills-sweep.md`
  (new), `references/gates.md`, `references/layout.md`, `templates/layout.json` (`skillsMap`, `skillsMapJson`).
- `film-director`: the sweep before C4 in stage 4, a C4 item, a routing row, and the rule that each stage agent
  loads the skill for its stage before working and checks the skills and earlier films before inventing a method.
- `install.sh` writes the source folder and commit into each installed copy's `.film-skills` marker, which
  `check_skills.py` compares against.

**`film-workflows`**: a command handed to the director names `~/.claude/skills/film-workflows/scripts/render_slot.sh`
(and `capped.sh`) by its full path; the scripts are not on his PATH.

**Short descriptions for the Claude app**
- The Claude app caps an uploaded skill's description at 200 characters (Claude Code about 1,536, the API 1,024).
  Every skill now has `SHARE-DESCRIPTION.txt` (one line, at most 200 characters; the 21 written for the share copy
  of 6 Dec, three updated for this release). SKILL.md keeps its long description.
- `tools/package.py` fails with the skill's name when one is missing or too long, writes the short one into the
  SKILL.md inside each `dist/<name>.zip`, and with `--share` builds `dist/share/film-skills.zip` (the zips,
  README.md, `release/share/START-HERE.txt`; git-ignored). `tools/public_tree.py` refuses to copy while a zip does
  not carry its short description. `PUBLISHING.md` says how to rebuild the bundle in one command.

## 2026-12-04: film-hook, rescuing a song that does not hook

On 4 Dec 2026 the director listened to film 8's song ("Post-Quantum Now", in production) and said: "it's boring.
it's not catchy, it does not hook you up. check claudia canon and songs, and I don't need the same voice, we can
experiment here." That night the song was measured against film 2, its requests were read line by line, a panel
wrote three new directions and a cheap test was planned. This release makes that method a skill for any film.

**`film-hook`** (new, the twenty-first skill)
- `SKILL.md`: when to use it against `film-ideation` (which writes the first song), getting the audio (a private
  song is refused by the public CDN with 403; an MCP download cost about 1 credit; ask first), measuring against a
  reference hit, the line-by-line read of the lyric and the request, the seven hook rules, the concept and hook
  panels, the cheap test (one request per direction, the first 45 s by ear with four questions, reject on the first
  no, a lift of 7 semitones for the survivors, spend only on the director's yes, the fallback kept), and the
  lessons of the day.
- `references/`: `measure.md` (audio, stems, spans, reading the chart, the pass mark, the numbers that mislead:
  the whole-song range and librosa's tempo grid of 129.2, 123.0, 117.5 BPM; the 4 Dec numbers), `hook-craft.md`
  (the seven rules with the canon and film cases that taught them, what killed film 8's hook, the line-by-line
  read, the prompt words that measured flat, the shape of the styles written that night), `panel.md` (the concept
  and hook panels: shared context, three study agents, five writers, two judges and a critic per direction, the
  synthesis, the 4 Dec scores, the rules every direction met).
- `templates/`: `hook-diagnosis.md`, `directions.md`, `cheap-test.md` and `hook-panel.workflow.js` (the panel's
  structure, generalised from the script run that night; models from `film-workflows` `references/model-split.md`).
- `scripts/vocal_profile.py` (uv: librosa, numpy, matplotlib), tidied from the tool used that night: pYIN pitch on
  a vocal stem; new are the spans (`--spans`), the lift and its pass mark, the band spread, the voice's entry, short
  voiced runs dropped as stray dots, a shared-scale `compare.png`, a Markdown table, librosa's tempo with its grid
  neighbours, a refusal of files that are not audio, and a new output folder that is never overwritten. Re-run on
  film 2's Demucs stem and three film 8 takes (about 20 s): lift +8.7 for film 2, -3.4, +0.5 and +0.5 for the takes;
  band spread 9.7 against 3.6 to 6.6; librosa read 129.2 BPM for all four. It refused the 146-byte XML error the
  CDN had left under an `.mp3` name.
- `scripts/hook_lint.py` (standard library): reads a request for the style's length (FAIL over 1000 characters),
  flat words in the style and tags (negated ones too), an exclude list that bans the answers, no answer inside the
  chorus, a late or rare title, quoted lyric words and syllable directions in the style, long tags, artist
  references. Run on the round 1 to 3 requests (the title after 78 sung words in each, flat words, banned answers,
  15 to 19-word chorus tags) and on the three new directions (one spoken outro tag in two of them, nothing else).

**Wired into the other skills**
- **`film-ideation`**: a "Where this sits" row; at the ear pick (section 2, step 6) a song that does not hook goes to
  `film-hook` instead of a retuned request; a "Related skills" line.
- **`film-director`**: stage 2 names `film-hook`; a routing row ("the song is boring", "it doesn't hook", "make the
  chorus catchier", "which take is catchier", "rethink the song"); the list of owners; the stage 2 row of
  `references/pipeline.md`.
- **`film-text`**: "Related skills" names `film-hook`, whose new lyrics are scored here.
- **`film-takes`**: "Related skills" names `film-hook` as a user of `separate_stems.sh`.
- **`film-workflows`**: "Related skills" names the rethink panel as pattern B with a critic.

README: twenty-one skills, a row for `film-hook`, film 8 in the film table. `plan.json`: the new entry and the
dated UPDATE line.

## 2026-11-30 (late): film-blockout fixes from an end-to-end test

An end-to-end test of the installed skill on a scratch film (two locations, an office with a door and a window and
a street, three shots; render, page, a camera dragged and saved on the page, export, apply, gate, prompt lines)
found these faults, now fixed:
- `review/app.js`: a note could be written into the next shot. When the shot changed while the note box had focus,
  the box's blur handler ran after the switch and saved the old shot's text under the new one. The note now stays
  with the shot it was opened for.
- `codex_lines.py`: after the director moved a camera, the prompt's layout block still pasted the blockout `notes`,
  which describe the old camera ("28 mm, looking north" under a camera line saying 24 mm, 21 degrees). The notes
  are now left out once `review.camera` is `"director"`. A note ending in a full stop no longer gives "..".
- `blockout.js`: "profile" covered facings from 90 to about 107 degrees from the camera on one side only; anything
  just short of 90 was called "three-quarter front". Profile is now |dot| up to 0.3 on both sides. In profile the
  hands line says "hands overlap in depth, anatomical RIGHT (or LEFT) nearer the camera" instead of a picture side
  that only perspective put there. `references/schema.md` says so.
- `check_cameras.py`: reasons no longer repeat the shot id ("S010: S010: verdict none"); a variant's own id is
  still shown.
- `templates/review-choices.json`: the "move the camera east" answer had the id `west`.
- film-project `check_gates.py`: "1 shot", not "1 shots".

## 2026-11-30 (evening): film-blockout, the location checker

The director asked, on film 7: "write down the rules for locations, generate those locations in three.js or an
engine that gives the right size understanding, provide the coordinates as part of the imagegen prompt for Codex; I
want to see the camera angle for the shots on the plan of the location and to be able to say if it's right or
wrong", then "it needs to be interactive, not a png, that needs to be code, and I should be able to choose the
angle". Film 7 built that system in its own folder; this release makes it a skill for any film, inside the folder
standard.

**`film-blockout`** (new, the twentieth skill)
- `SKILL.md`: when to block out a place, ten rules (one geometry source per location, metres and compass axes,
  every assumption listed, a camera and marks per shot, the director approves each camera on the interactive page
  before any still, the guide render attached second after the place sheet, the layout in words, props fixed per
  setup, a still that disagrees with its approved blockout is a REDO, the side rule corrected), the workflow from
  the shot list to approved cameras to prompt lines, the checks and the gate.
- `references/`: `schema.md` (geometry `film-blockout/1`, cameras `film-blockout-cameras/1`, `layout.json` with a
  per-shot `sceneHash`, the review export `film-blockout-review/1`, quick answers, per-film settings), `rules.md`,
  `review-page.md`, `codex-lines.md` (with a worked block), `lessons.md` (the backwards side rule first).
- `templates/`: a starter location (`L00.json`, `cameras.json`) and `review-choices.json`.
- `scripts/`, generalised from film 7 (paths from `project.json`, no film names in the code): `blockout.js`,
  `viewer.html`, `render.mjs` (SwiftShader only; writes to `06-production/blockouts/out/<L##>/`; `--check` lists
  stale renders by `sceneHash`; `--serve`), `build_page.py` (the self-contained page in
  `06-production/pages/locations.html`, three.js r187 vendored with `SHA256SUMS`), `review/` (app, styles,
  skeleton), `review_check.mjs` (the acceptance run, test shots picked from the page's data). New:
  `apply_review.py` (writes the director's export back, refuses a shot whose camera changed since the page was
  built, keeps history, re-renders, rebuilds the page, writes a summary with a DECISIONS.md row; stands alone),
  `codex_lines.py` (per shot: attach list, guide, fixed sentence, layout lines, setup props, answer, make-after
  order), `check_cameras.py` (the gate: exit 1 while a still-bound shot lacks an approved, freshly rendered camera),
  `split_scene.py` (one-file scenes to the split form), `blockout_data.py` (shared library).
- Tested on a split copy of film 7's 23 scenes (97 cameras): renders byte-identical to film 7's own renderer; the
  acceptance run passed at desktop and 390 px, light and dark; an export applied, re-applied (skipped), refused on a
  changed camera; the gate and the prompt lines on approved, unapproved, stale and shared-camera shots.

**Wired into the other skills** (every "full rules will follow from the film 7 pilot" now points to `film-blockout`):
- **`film-project`**: blockouts are part of the pre-production package for every film with locations. `check_gates.py`
  G4 fails on an active catalog set with shots that no location's `sets` lists, unless the entry carries
  `"noBlockout": "<reason>"`, and on a missing `06-production/pages/locations.html` once any location exists. New
  `--before-frames <ids>`: the gate before a first-frame batch (G0 to G5 plus film-blockout's `check_cameras.py
  --ids`); G6 runs the camera check over every shot. The script is found in `project.json` `blockout.scripts`, then
  `src/blockouts/`, then the installed skill beside film-project. `layout.json` gains `blockoutOut`,
  `blockoutChoices`, `locationsPage`, `blockoutPromptPattern` and a flat-to-numbered row for film 7's scenes;
  `layout.md`, `LAYOUT.md.tmpl` (regenerated), `gates.md`, `package.md` and SKILL.md say where each blockout file
  lives and what the gates check.
- **`film-stills`**: attachment order place sheet, guide render, cast, look, props; the prompt pastes the layout
  lines from `codex_lines.py` (`08-frames/prompts/<ID>-blockout.md`); the camera gate before each batch; a still that
  disagrees with its approved blockout is a REDO. **The side rule is corrected** in SKILL.md, `review-doc.md`,
  `hands-and-props.md` and `templates/review-round.md.tmpl`: a profile facing picture LEFT shows the person's LEFT
  side (the old text said RIGHT, the backwards rule film 7's checks had used).
- **`film-characters`**: location bibles feed the scene files: metres throughout, the element table's marks are the
  scene's coordinates, the four wall views must agree with the scene, `noBlockout` for a one-shot insert; the
  location template gains a Blockout line; `canon.md.tmpl`'s profile lines had the same backwards side and are fixed.
- **`film-books`**: the locations page is one of the director's pages (table row, `preproduction-pages.md`
  section); `check_pages.py --render` now writes 1440 and 390 px, light and dark (it wrote 1400 and 480 px, light
  only, and often before a scripted page had drawn: it now waits 8 s of virtual time), to match the visual-check rule.
- **`film-workflows`**: the Codex hand-off is one line given in the chat, "Read <full absolute path> and follow the
  instructions in it."; a first-frames task carries a CAMERA APPROVAL section (template), and
  `check_codex_prompt.py` warns on a stills block that uses blockouts without it.
- **`film-director`**: stage 4 lists the blockouts, C5 includes the director's camera approval on the interactive
  page, stage 6 waits for it, and the routing table sends camera requests to `film-blockout`.
- **`film-code`**: a Three.js film or piece can start from the blockout scene and its approved cameras.
- `film-blockout` itself: G4 and C5 placement, the gate through `check_gates.py --before-frames`, `blockout.scripts`
  and `noBlockout` in `references/schema.md`.

README: twenty skills, a row for `film-blockout`. `plan.json`: the new entry, the wiring in each entry's `revised`,
descriptions synced with SKILL.md (film-workflows' had fallen behind).

## 2026-11-30: the model split, in one place

The director set a new split (30 Nov 2026): Fable for the hardest and most important work (creative design, shot
lists, plans and routing, final judgement, independent checks), Opus for building, frame checks and skeptics,
Sonnet for data work and inventories at low effort. It replaces "Opus by default".

**`film-workflows`**: new `references/model-split.md`, the single place these rules live: the split verbatim, a
table of every task of the 13 stages with model, effort and reason, three chains with a model per stage, the effort
rules, how to set model and effort in a Workflow script and with the Agent tool, precedence (a per-film instruction,
then the split, then convenience) and the anti-patterns seen in these films. `references/models.md` now defers to it
and keeps Codex, Gemini, switching and the history. `SKILL.md` section 5 and the files table point to it. Every other skill's model advice now agrees with it:
`film-workflows` (description, section 5 table and rules, workflow skeleton and the three briefs, patterns),
`film-ideation`, `film-stills`, `film-shorts` and `film-director`. Fable decides (design, shot lists, plans,
verdicts, independent checks, post texts), Opus builds and looks (frame checks, skeptics), Sonnet counts at low
effort.

## 2026-11-30: the folder standard, numbered-v1, as a hard rule

The director asked for one folder structure that every agent works under ("we need to have the folder structure
and any other agent should go and work under that structure"), on the model of films 3 and 4 (`00-brief` to
`06-production`). The flat layout that `film-project` described this morning is replaced.

**`film-project`**
- *Every agent works only inside the standard: never a new top-level folder, each file in its stage folder, and
  `check_layout.py` before finishing.* `SKILL.md` section 3 states it as a hard rule. From stage 4 on, folder
  number = stage number + 2: `00-brief`, `01-song`, `02-treatment`, `03-review`, `04-archive`, `05-research`,
  `06-production`, then `07-sheets` to `15-buffer`; `src/`, `public/`, `tools/`, `checkpoints/` are machinery.
  Media lives only in `out/` and `media/`, both git-ignored at any depth.
- `references/layout.md` is the full standard (every folder's purpose, who may write where, naming, git, variants,
  the flat-to-numbered map, open points); `templates/layout.json` is the same as data (folders, writers, paths,
  allowed subfolders, file-type rules, stage README text).
- New `scripts/check_layout.py`: folders or loose files outside the standard, missing stage folders, READMEs and
  root files, media, pages or code in the wrong place, spaces and non-ASCII in names; exit 1 on a violation. A kept
  older folder is accepted when listed under "Deviations" in the film's `LAYOUT.md`. `check_gates.py` runs it at
  every gate.
- New `scripts/film_layout.py`: the path library. `check_gates.py`, `check_shot_list.py`, `build_model_book.py` and
  `attachments.py` find every file through `project.json` `paths` over the standard's map, never a literal path;
  `MODEL-BOOK.md` now lives in `06-production/` and links relative to it.
- `init_project.py` builds the numbered tree from `layout.json`, writes a `README.md` in every folder (what goes
  there, who writes it, what is never done, when the stage is done), and puts every document in its stage folder;
  `project.json` gets `"layout": "numbered-v1"` and the full `paths` map. Code-only films keep `07` to `09` as a
  README only.
- New `templates/AGENTS.md.tmpl` (read by Codex, Gemini and any agent) and a rewritten `CLAUDE.md.tmpl` (starts
  with `@AGENTS.md`): both open with the layout rule and the visual-check rule (visual work is done only when
  screenshots at desktop and phone width have been looked at). `templates/LAYOUT.md.tmpl` is generated from
  `layout.json` by the new `scripts/layout_md.py` (`--check` for staleness).
- `gitignore.tmpl` gets `**/out/`, `**/media/`, the checkpoint manifests, `public/*` with fonts, and
  `04-archive/consent/`. Every template, `references/package.md`, `gates.md`, `naming.md` and `consistency.md` name
  the numbered paths.
**Other skills, first pass**
- `film-characters`: `SKILL.md`, references and templates name the numbered homes (`06-production/cast/`,
  `locations/`, `continuity/`, sheet prompts in `07-sheets/prompts/`, consent in `04-archive/consent/`);
  `book_stale.py`, `eye_distance.py` and `face_lineup.py` show numbered paths in their usage text.
- `film-motion` and `film-veo`: texts and templates use the numbered paths; `make_flow_cards.py` writes the take
  book to `09-takes/flow/prompts/` and `generate-now.json` to `09-takes/`, with links relative to the book.
- `film-takes`: `SKILL.md` uses `09-takes/` and `12-notes/` (its scripts and references not yet).
- `film-director`: `check_provenance.py` accepts a project folder and finds the shot data and sources log through
  `project.json` `paths` or the standard's defaults; `checkpoint.sh` names numbered folders.
- README: a "Project layout" section with the tree and the rule that every agent works inside it.

**Every other skill, second pass (same day)**
- All eighteen other skills now name the numbered homes in `SKILL.md`, references, templates and script usage,
  and each `SKILL.md` opens with a "Folders:" line: where the skill writes, never a new top-level folder,
  `check_layout.py` before reporting done. Skills that make pages (film-books, film-code, film-finish,
  film-ideation, film-launch, film-publish, film-seedance, film-shorts, film-stills) add the page rule: done only
  when screenshots at desktop and 390 px, light and dark, have been looked at.
- Script defaults moved to the standard: `check_take_plan.py` (finds the plan through `project.json`),
  `check_shorts_plan.py`, `build_publish_page.py` (page in `13-final/pages/`), film-books' page builders (pages in
  `<stage>/pages/` with a "generated by" line; `build_book.py` keeps plate frames in the stage's `out/now/`),
  `check_round.py` and `stills_status.py`, `check_recipe.py`, `upscale.sh` (job record in `13-final/master/`),
  `frame_hashes.py` (record in `10-code/<piece>/`; reads a `frames/` subfolder; refuses an empty folder),
  `export-cut.sh` (cuts in `11-cut/out/`, a tracked record in `11-cut/`, `-captions.en.vtt`, work in `~/.cache`),
  `render_cut.py --record`, `ingest_takes.py` (`<ID>-tNN` names, `takes.json` in `09-takes/`, `--link`),
  `make_launch_page.py` (a "generated by" line), `check_codex_prompt.py` (a Codex prompt must start with the layout
  line), and film-seedance's kit (book keys `takes` and `ledger`; `build_web_pack.py` finds its root from the book).
- Naming: cuts `<slug>-cut-vNN`, checkpoints `before-<change>-YYYYMMDD`, video prompt files `<ID>.md`, the upscaled
  base `<slug>-base-vNN-4k.mov`; supplier downloads stay in `out/raw/` under the supplier's names.
- `shared/real-people.md` names `04-archive/consent/`, so the packager keeps every copy on the standard.
- `layout.json` stage READMEs list the file names the skills settled (`11-cut/selects.json`,
  `12-notes/parse-vNN.md`, the per-Short files in `14-shorts/` and others); `layout.md` section 11 records them.

**Still open**
- Some scripts take paths as arguments with standard defaults but do not yet read `project.json` `paths` through
  `film_layout.py` (film-takes, film-conform, film-finish's `check_master.py`); `layout.md` section 11.
- Small mismatches recorded in `layout.md` section 18, point 5 (hand-written carousel page, wall view format,
  code-move folder name, Seedance request files, `check_pages.py` widths).
- Open for the director: the recipe's location (`13-final/recipe/` against the standing rule's `recipe/`), a
  separate `14-launch/`, moving the cross-film calendar to the shared social repository, and the gaps the seven
  migration plans found (`.mcp.json`, `vite.config.js`, tool caches, nested `node_modules/`, embedded wiki stills,
  negation rules under `**/out/`), recorded in `layout.md` section 18.
- Migration plans for seven existing films were written in each film's own repository (`LAYOUT-MIGRATION.md`);
  nothing was moved.

## 2026-11-30: completeness check against the director's process

A walk through the thirteen steps, the film 7 document list and the Claire Vo adoptions found three small gaps.
- `film-launch` section 4: an optional thumbnail template per series, marked as not adopted until the director
  decides (Claire Vo, credited).
- `film-workflows` section 5: the Gemini row now reads "part of the Shorts work", as in step 12, not only
  real-footage cuts; section 13: once a format is in a skill, the next request names the skill and the plan file
  instead of restating the rules.
- `film-project` `references/package.md`: film 7's first-pass reference list (`references.json`) is named as an
  optional document.

## 2026-11-30: the director's process end to end

The director wrote down his process in thirteen steps (Codex lyrics and treatment, Suno, Claude's scenario and
research, the full written package, sheets, first frames, takes from several suppliers, code-made video, 720p
first with a rough cut and a motion pass, a review page, the 4K finish, Shorts, Buffer). The skills now follow it
step by step. Nineteen skills: three new, sixteen updated. Film 7 is the template for pre-production;
films 5 ("A Pint or Two") and 6 are the worked examples for code-made and mixed-media films.

**New skill `film-project`**: what "creating a project" means.
- *A project is the full pre-production package (song, treatment, research, cues, shot list, cast and props,
  bibles, catalog, model book, shot inputs, pages), and it must pass gate G4 before any credit is spent beyond the
  approved Suno round.* Generating tools call `check_gates.py <project> --require G4`, which exits 1 while G4 is open.
- Stage gates G0 to G13 are tied to the director's checkpoints C1 to C12, read from rows of `DECISIONS.md`. The
  package check from film 7's model book is part of G4 (links and anchors, an article for every entry, four walls
  per set, a card for every shot, the attachment rules); sheet hashes from G5, frame size and picks from G6, a
  determinism record for every code piece at G8.
- Film 7's `verify-shot-list.py`, `attachment_rules.py` and model-book check are now the generic
  `check_shot_list.py`, `attachments.py` (place, cast sheet, look sheet, props; paths from the project root or from
  production/) and `check_gates.py`; `build_model_book.py` builds `MODEL-BOOK.md` from `catalog.json`. Verified
  read-only on film 7: 90 shots, 137 book articles, attachment order clean, one name-in-prompt refusal.
- Templates for every package document, de-named from film 7, plus `project.json` (gate state, budget per
  supplier, 720p cuts then a 4K master) and a project story file. Two variants: `--code-only` (film 5) and
  `--documentary`. Film 7's hard lessons are written as 15 rules.
- Project setup moved here from `film-director` (`scaffolding.md` became `references/layout.md`; `init_project.py`
  and the CLAUDE, HANDOFF, DECISIONS and shots templates moved).

**New skill `film-code`**: video made in code, with no generation, as a whole film (film 5, Three.js), mostly code
(film 6, about 82%) or pieces in a mixed-media film.
- Engine choice: Remotion for flat work, Three.js in headless Chromium on SwiftShader, Blender on a second machine
  under a one-job lock, HyperFrames optional, untested and offline only.
- *The determinism contract: `renderFrame(f)` with t = f/30, no clock, no unseeded random, same frame same bytes.
  A piece enters the rough cut only when two renders of its sample frames are byte-identical (G8).*
- Safe rendering (few pages, shared locks, write-then-rename, per-frame hashes, resume from validated PNGs, version
  names never overwritten), footage slots with a fallback chain, the Codex build brief, native 3840x2160 masters.
- New `scripts/frame_hashes.py`: manifest, verify, resume list, and a compare that reports non-deterministic frames.

**New skill `film-finish`**: the final lock and `FINAL.md` at C10, which path each kind of picture takes, Topaz, the
frame check, the 4K master and upload file, the recipe and the production journal.
- *Nothing is upscaled before the final cut is approved. Topaz for generated picture, native renders for code; the
  mixed-film path (a reel of only the generated segments with handles) is written as untested.*
- Moved from `film-graphics`: `upscale.sh` now needs `--size` (4k, 1080p or WxH) and has a free offline `dry` mode;
  `upscale_check.py` has limits in source pixels and skips flat frames. Spends from the job records: film 1 41
  credits, film 3 32, film 2 25 plus a 2-credit patch, film 4 132 at 3840x2160. The luma offset is measured per film.
- New `check_master.py` (size, fps, frame count against the approved cut, BT.709 tags, faststart, loudness, black
  frames, captions), `build_pdf.sh` and `check_recipe.py`. On ffmpeg n9.1 the colour output options alone left
  primaries and transfer unknown, so the documented encode uses `setparams` or `h264_metadata`.

**`film-director`**: the pipeline is the director's 13 steps, each with its owner skill and gate.
- *The six checkpoints become twelve (C1 to C12). A gate cannot pass without its checkpoint, except G0 and G13.*
- *Every yes comes before the spend: Suno right after C1; Codex rounds approved by scope, on the subscription with
  no dollar figure; Flow and Seedance at C7 with sums per supplier; Topaz at C10 with a cap.*
- *No image or video generation before G4; 720p first; the rough cut approved before the motion pass; no upscale
  before the final cut; Shorts after the 4K master; one release a week; Claude posts nothing.*
- Notes on a cut are routed by kind (edit, still, take, code, graphics, text) to the owning skill. `pipeline.md`
  gains worked examples from films 7, 5 and 6; the first conversation has 19 questions; `FINAL.md.tmpl` covers the
  4K master, the upload hashes, the recipe and the journal.

**`film-ideation`**: steps 1 to 3.
- Codex drafts the lyrics and first treatment with the director; Claude writes the task and reviews each draft
  before C1. *The Suno yes comes right after C1, never at C2.* The Suno MCP's tool names and billing are "not
  recorded, check the MCP's own tool list".
- Claude checks every candidate before the director listens (`song_intake.py`, `lyric_diff.py`); the listening page
  never autoplays; the director picks by ear and downloads the WAV himself. *Intake never touches the master WAV.*
- The scenario pass builds a shortlist from the treatment, with Claude's suggestions in their own table; the
  director picks, Claude writes and checks `SHOT-LIST.md`, and C3 reviews all three.
- *`RESEARCH.md` is the only research format*: claims need a primary source, a date and a quote; references the
  audience test; videos the relevance test. `check_research.py` exits 1 on any gap. Writing lyrics from a list of
  facts is credited to Claire Vo's How I AI episode; none of her text is copied.

**`film-characters`**: the whole step-4 book at film 7 depth: a bible per role and per extras group, `SCALE.md` and a
measuring-only sheet, location bibles with an origin, marks in metres, a plan and four wall views, a props bible.
- *The book wins by default; only a dated decision by the director changes it, the book first, then a rebuild,
  then the prompts.* The image model following the sheet over the text stays a separate rule.
- *Every role in the shot list has a bible file before G4, and Claude reviews the written book before any sheet.
  Two sheets that show one object differently are never attached together.*
- New templates (character, location and props bibles, SCALE, set sheet) and `book_stale.py` (approvals made stale
  by a book change; never-together pairs).

**`film-stills`**: steps 5 and 6.
- Order: G4 passed, round 1 (leads, measuring sheet, cast, props, sets as four wall views), review, fix round,
  follow-up, action pass, C5, first frames in batches of about 12, review, C6.
- Review rounds follow film 7's 12 stops and one document shape (hashes, side rules, verdict tables with crops and
  exact repair wording, a paste-ready Codex prompt that opens with the director's decisions). *Hand and prop faults
  are always REDO.* Never overwrite a pick.
- New `check_round.py`: missing, changed, duplicate, small and blown-up files; it ignores kept copies in tries/ and
  prior/ (`--all-dup` shows them); set `--min` for sheet rounds.

**`film-motion`**: step 7's decision layer.
- One supplier and one approach per shot: Flow start frame only by default; start plus end only as a one-change
  edit; Seedance reference mode for lip sync; code, still moves, local edits and reused clips cost nothing; Omni
  elements and Seedance elements and start-plus-end marked untested (Nov 2026).
- *The take plan is the `take` object in each `shot-inputs.json` row, with no second file.* Every paid row has a
  ceiling, the still's SHA-256 and a prompt file; the generated length covers the edit length plus the handle.
- *Nothing is spent until the director's C7 yes, given as a number per supplier; five clips run first.* New
  `check_take_plan.py` checks the plan against the `project.json` caps and prints the generate-now list. Film 7 is
  the worked example (912 credits first pass, 1,206 with retries, at 3 credits per generated second).

**`film-veo`**: Flow is the main supplier, run by hand by the director, with cards built from the take plan.
- New `make_flow_cards.py` writes `FLOW-PROMPTS.md` and the Flow clips of `generate-now.json` with budget lines,
  lints every prompt and stops on a stale still hash, a short length, a missing end frame or a budget overrun. It
  reproduces film 7's 912 and 1,206 credit totals. Regen clips use film-takes' takes, length, startOnly and state,
  with their own ceiling. It keeps clips of other suppliers already in the file.
- New `references/omni-modes.md` (start only, start plus end, continue, elements untested with a one-clip trial).
  `flow-facts.md` dates every fact; the 5 Dec Veo 3.1 retirement is to be re-checked on the day.

**`film-seedance`**: the second step-7 supplier.
- *Lip sync goes through Seedance with the song's own vocal stem; no HeyGen avatars and no Grok* (the director's
  rule of 25 Nov 2026). Film 6 kept its sung shots in Flow with no extra spend.
- Rows are read from the `take` objects (film-motion's schema); `build_web_pack.py --plan` checks `stillSha256`
  and the cost at full retries, refuses untested approaches, and `--generate-now` merges Seedance clips into the
  shared file. New `references/untested.md` holds the one-clip trial. Fact fix: film 2's take that froze on a
  forced last frame was a Flow take.

**`film-takes`**: intake, verdicts as data, the regeneration loop, the lip table.
- `ingest_takes.py` (film 6's method: frame 0 against every still at 48x27, runner-up from a different shot; copied,
  never moved; weak or close matches flagged LOOK). It reproduces film 6's recorded scores of 0.9893 and 0.9906.
- *A cut build stops when a segment reaches outside its take's clean seconds* (`check_windows.py`, now named in
  film-conform's build). `regen_state.py` gives each regen clip a state from film 4's caution rule; every regen item
  cites a note id or a verdict. `lip_table.py` fits speed and in-point and fails a sung segment with no row.
- *Hand and prop faults on a take are REDO.* Lettering holds through image-to-video only when big in frame.

**`film-conform`**: step 9's first half and the data side of step 10.
- *720p first; nothing is upscaled before C10.* The rough cut is an edit-decisions file with six source kinds
  (take, freeze, archive, slate, black, code), rendered frame-exact against the untouched master WAV, shipped clean
  and labelled. New `check_edit.py` (tiling, speeds, reframes, the beat grid, clean windows, reuse,
  `--iterations`) and `label_cut.py`.
- *A version name is spent on its first write.* The notes loop is data: `NOTES-<ver>.md` verbatim,
  `response-<ver>.json` with kind, status and routedTo per note line; corrections are new rows.

**`film-graphics`**: the motion pass of step 9.
- *It starts after the director accepts the rough cut at C8*, from the graphics register and the per-shot `post`
  notes; built at 720p and re-rendered natively at the master size over the upscaled base.
- New `reading_audit.py`, `check_layer_frames.py` (renders can drop a layer on a frame) and `check_hidden_words.py`
  with `references/bleep-and-bar.md` (a tracked bar, a bleep placed to the sample; only on the director's own or
  cleared footage; untested). `screens.md` gains "real interfaces from real code". The upscale moved to
  `film-finish` and vertical promos to `film-shorts`.

**`film-text`**: Codex drafts the lyrics; Claude scores each draft before the Suno yes. Lyrics from a facts list are
checked like screen copy. *After the ear pick, the words as sung replace the lyric sheet.* New section 6a makes
film-text the one owner of the tool credits wording (the series wording, used word for word by films 5 and 6;
film 1 used shorter forms); "Google Flow with Omni 1.2", never "Veo".

**`film-books`**: pages for step 4 and step 10.
- New `build_shot_list_page.py`, `build_production_page.py` (shot cards with attachments in order and the take plan
  line, sheets awaiting approval, spaces, a Generate now section rendered from `generate-now.json`),
  `build_cut_review.py` (a paused player with a clean/labelled switch, the notes as "You said / Answer", every
  segment, history per shot, lip check, reuse, the pool), `cut_sheets.py` and `check_pages.py`.
- *The pages only render what other skills write.*

**`film-launch`**: the 4K publication package (step 11) and the long film's posting (step 13). It starts from
film-finish's `FINAL.md` and 4K upload file after C10. New `check_upload.py`; `make_covers.py` takes thumbnails
from real 4K frames. New `references/buffer-film.md`: the film, its X thread and the LinkedIn post as Buffer drafts,
*after the director's C11 answer*; the full-video push is an untested one-row trial.

**`film-shorts`**: the full Shorts skill for step 12, after the 4K master. Per Short the source is the film,
newly generated (untested) or the director's own consented footage: cuts on silences (`cut_on_silence.py`),
punch-ins under an agreed limit, 9:16 and 16:9 from one edit file (`punch_in.py`), sample first. Vertical rendering
moved here from `film-graphics`. New references for real footage, generated Shorts, texts and the schedule (the caps
live in the calendar's build; one release a week); `delivery.md` holds no private path.

**`film-publish`**: *the daily caps live in the calendar; one release a week, with the slot taken only from the
calendar's upload row*, and a read-only check warns on two releases in one ISO week. The hard-coded social folder
is replaced by `--social` or `socialDir`. New `finish` and `buffer` sections.

**`film-workflows`**: model roles named and dated (Nov 2026, re-check): Opus by default and for still checks,
Fable when a scenario or research pass needs it and for post texts, Sonnet for easy work, Codex for sheets, stills
and coded builds, Gemini an untested second editor run by the director. *Ask before switching models.* New Codex
hand-off rules (*the prompt a reviewer reads is the prompt Codex pastes*; a dated director's-decisions block) with
`check_codex_prompt.py`; the format-capture rule; Blender on a second machine under a shared lock. Away-mode names
the twelve checkpoints.

**Repository**: README, plan.json and the release texts say nineteen skills; the README's film table adds films 5
to 7 and film 3's link. `tools/package.py` and `tools/public_tree.py` also refuse tilde paths into the home
Projects and bin folders, and into the home .claude folder outside its skills/ folder. film-project's `RESEARCH.md` template now uses film-ideation's entry shape;
film-books' examples use the `production/takes/` and `edit/lip-table-<ver>.json` paths film-takes writes.

## 2026-11-29: film-shorts; motion findings from a documentary's package

**New skill `film-shorts`**: the whole Shorts workflow in one place. Moved out of `film-launch` (its section 7,
`references/shorts.md`, `templates/shorts.json.tmpl`) and extended with what the packs of 26 to 29 November taught:

- scale (about 30 Shorts for a release that should be big, 15 for a normal one) and a mix of six kinds;
- **no cover images**: the Short's own frame is the cover, the best frame's time goes in the text file;
- texts in a fixed order with the film's own link, the X thread shape ("Full film:" the film's X post, then
  YouTube; no "This Short:" line), the weighted count with @handles in full;
- **the link audit** before posting, and editing hard-linked text files in place (a `sed -i` broke a link and left
  the folder the director posts from stale);
- the schedule rules as they now stand (two or three a day on the video platform for a big release, three or four
  X posts a day, a Short on X on or after its video-platform day, freshness over spacing). *This replaces "at most
  two Shorts a day across all films".*
- delivery: one social folder of hard links, drafts through the scheduling tool's API, media by public URL, a
  ledger, a collision check and its false positives, the film's X link as a placeholder (`references/delivery.md`);
- `scripts/check_shorts_plan.py`: length, bed, bar lines, card holds (`max(1.5 s, 1 s + 1 s per 12 characters)`,
  inside one shot), titles, X counts, placeholders.

`film-launch` keeps the long film's pack, thumbnails, the film's X thread, the long post and the page; its
description and section 7 now point to `film-shorts`. `film-director`'s pipeline and routing table name it.

**Motion findings from a documentary in production** (eighteen code-drawn pieces, five review waves, a stills
round reviewed on the stronger model), folded into the skills that own them:

- `film-motion`: new section 3a, "Designed pieces: one thing moves" (hold the set still and move only the hero
  object; slow the key action and give it a seated beat; ease by role; slower by a time map; true proportions;
  look for shapes nobody ordered; labels from data; never a hole where a face is excluded; real 3D in a path
  tracer; sound from the object's real sources; every option as a playing clip), with the evidence in
  `references/designed-pieces.md`; `references/documentary-motion.md` gains archive inside a drawn set, the source
  graphic and the no-hole rule.
- `film-graphics`: new section 13, a package of pieces for an editor's cut ("settled" means built per slot, with a
  slot inventory; every aspect from the first version; a quote's visual is about the quote; nothing generic; a
  layout rule true by construction and proved; real 3D off the desktop); moving things shown as clips.
- `film-stills`: hands by picture side; size by placement, not a fraction; ignored clauses rewritten as positive
  sentences beside what they govern, hidden sides described; reference sheets lend their faults; scripts measure
  and a strong model looks; tolerances written before the round.
- `film-characters`: a canon per age on one scale, as cited data.
- `film-workflows`: picture checks split between scripts and the strongest model; a lock is only as good as its
  cleanup; never message a running workflow agent; source media read-only on disk.
- `film-books`: review pages with a sticky rubric rail, one list for two pages, clips for moving things and images
  for stills, only the kept try, approved pieces kept visible by type.
- `film-director`: review in the medium of the result; "done" counted in slots of the cut.

## 2026-11-28: film-publish, one release page per film

The director on a posting page whose upload settings were a raw text block: "this wall of text is not really user
friendly, make it nice", and a skill for making the film or project publish page with the plan.

- **New skill `film-publish`**: `scripts/build_publish_page.py` (standard library) builds one local page from a
  `publish.json` (`references/schema.md`, `templates/publish.json.tmpl`): status and release date with a countdown, a
  timeline merged with the global posts calendar, the film as a paused player, the upload settings as cards
  (key/value table, thumbnails grid with the recommended one marked, captions, end screen, the synthetic-content
  answer with its reason), a checklist whose ticks persist in the browser, every postable text in an editable copy
  block with a live count (X's weighted count), Shorts as cards, decisions, "not there yet", light and dark, offline.
- **The calendar stays the single source of dates.** The page reads the posts calendar and the Shorts calendar and
  never writes to them; a date in the page's data that disagrees is shown as the calendar's and flagged.
- `--upload-txt` writes the upload settings as text, so a pack's `UPLOAD.txt` is generated from the same data and
  cannot go stale (one had kept saying a 4K master was "coming" after it existed).
- **film-launch**: links to `film-publish`.

## 2026-11-27: what film 4's first cut and the Shorts packs taught

Two days of film 4's first cut (versions v2b to v3i, a room of television sets carrying real and generated footage,
lettered props, station marks, credits on a set) and the next Shorts packs of films 1 to 3 gave 42 lessons, each
with its evidence: 12 change a rule, 30 are new (one of them an open observation, not a rule).

**Rules that changed** (the old rule was wrong or too weak):

- *What stands in front of a screen was "a cut-out, measured per frame"; now it is a segmentation model's matte on
  every frame, never a colour key on the glass*, with repairs for dark hair, black clothes and motion blur.
  (`film-graphics`)
- *A covered screen followed the glass's outline and bulge; now the picture is a flat homography that fills the
  whole glass*, clipped by the outline, never bent ("screens need to feel whole screen space"). (`film-graphics`)
- *A locked television took the median quad; now a lock-off is measured first*, and a moving wall is tracked on its
  rigid frames only, each frame aligned to one reference. (`film-graphics`)
- *The glass checker gated corners on clear frames only; now bleed, geometry and marks are checked on every frame
  of the export, answers name segment and frames, and a wildcard answer is an error.* (`film-graphics`,
  `film-workflows`)
- *The end crawl ran over the silent end screen; now it may run on a set in the last wide*, at the director's speed,
  never padded, the music stepped down under it and faded with the picture on a bar line. (`film-text`)
- *"Composition, never karaoke"; now karaoke is allowed as a period look the director asks for* (a bouncing ball in
  a film set in 1988). (`film-text`)
- *The notes file was a verbatim parse; now it also keeps the screenshots, appends corrections instead of editing,
  and gets a check file that answers every line with how it was checked.* (`film-director`)
- *Reviewer stops covered stills and takes; now every cut gets two independent reviewers by half of the film*,
  judging the export's own frames with tests of their own. (`film-workflows`)
- *Changing a finished agent's prompt re-ran it; so does changing its options* (removing a model override). Embed a
  finished result as a literal instead. (`film-workflows`)
- *The stay-awake inhibitor was a recorded pid that died with the session; now a user service for runs that
  outlive one.* (`film-workflows`)
- *The launch's post was a LinkedIn post and carousel; now the video platform and X are the main channels*: full
  films natively on X, an X thread for every Short, the long post occasional. (`film-launch`)
- *Shorts went out "for example two a day for a week"; now at most two a day across all films*, from one calendar
  with gates. (`film-launch`)

**By skill**

- **film-graphics**: `references/screens.md` rewritten around the room of sets: mattes and their repairs (2a), the
  whole glass (2b), fitting by region and by wall, tracking a moving wall, the four per-frame checkers and the
  answers rule, consistency across a room (one look, one layout, every set lit, one character a wall), real news on
  a set with the broadcaster's graphics, one rule for station marks, TV graphics drawn into the tape;
  `references/tracking.md` 7a, lettered props; `references/traps.md`, the blur trap under the software renderer and
  five traps from film 4; `references/promos.md`, measured display rows, faces, crops that follow the film's cuts,
  panels on a checker, clips from other films.
- **film-characters**: a registry for props that carry words (`references/continuity-bible.md`): one unique title
  per object, one artwork for the whole film, the director's reference hand.
- **film-text**: the end crawl on a set, not padded, the director's speed, the music under it; karaoke as a period
  look; reading-floor waivers signed by the director; lower thirds inside a screen's picture.
- **film-director**: the notes file with screenshots, corrections and a check file; what the director must judge
  goes in the version he watches (the main mix, a labelled preview); generated sound approved per item with the key
  read in place; a source he names overrides the pick; real news on a set.
- **film-books**: the cut review page (one paused player, clean and labelled versions that keep the time, "You
  said / Answer" per note line with jump buttons).
- **film-workflows**: a checker must be able to fail; a FIXED claim is checked on the delivered file; reviewers of
  a cut; resume keys include options; a run stopped by a usage limit; ask before switching models; the stay-awake
  service and session-only schedules; offloading finished media with a checksum check and nothing deleted until
  the director approves; models on the CPU.
- **film-launch**: `references/x-posts.md` (new: threads, 16:9 cuts, the weighted count, submissions); the Shorts
  calendar, checking the channel for what is posted, quotes that need the director's yes, rejected material in
  making-of Shorts, quoted words checked against their files, new versions never rendered over; the 24 fps
  television question recorded as open in the upload notes.

## 2026-11-25 (later): GPU-safe renders; release fixes

- **film-graphics**, **film-workflows**: a new rule from the day of packing. Several agents fired GPU renders
  (Remotion stills and short clips) in bursts on a laptop whose desktop shares that GPU; the driver timed out and
  the whole graphical session ended, with two running workflows in it. Now: `--gl=swangle` (the software
  renderer) on every render and still unless a composition needs the GPU; `--gl=angle-egl` only for one watched
  check, never a batch; two concurrent renders at most, behind the shared render lock; watch `journalctl -k -f`
  and kill the renders at the first burst of GPU timeout lines, because after "Failed to invalidate GPU context"
  the session is lost. `export-cut.sh` (`GL`) and `stills.mjs` (`--gl`) default to the software renderer; the
  shipped render lines, the preamble template and the start-of-job checklist carry the rule
  (`film-graphics/references/traps.md`, `film-workflows/references/operations.md`).
- **film-text**, **film-launch**: the credit block can name a second video tool and what it made ("Seedance 2.5
  on Higgsfield for the sung shots").
- **film-veo**: triggers on "write Omni prompts". **film-text**: description shortened below the limit.
- **film-launch**: `make_covers.py --help` works without Pillow.
- `README.md`: the clone address, links to Anthropic's skills pages. `tools/public_tree.py` leaves out the
  private release notes and lets the repository's own address through.

## 2026-11-25: what films 3 and 4 taught; film-launch added; prepared for publication

The thirteen skills were written on 2026-11-23 from two films. Two more films ("film 3", a story film with real
news footage on its screens, taken to a 1080p master and a launch kit; "film 4", planned from a continuity bible
and reviewed strictly at every stop) proved some rules wrong and added others. About a hundred lessons were
collected with their evidence and worked into the skills. A fourteenth skill, `film-launch`, is new.

**Rules that changed** (the old rule was wrong or too weak):

- *Hands and props were "counted"; now they are checked in six steps at full size, and a fault is a redo, never a
  note.* "Fine for video" is not a verdict. (`film-stills`, `film-takes`, `film-workflows`)
- *One props sheet for several objects; now one reference sheet per prop*, two views, cut from the picture that
  already shows it. (`film-characters`, `film-stills`)
- *Two takes per shot, 8 seconds each; now 4 seconds where the cut is short and the action early, 8 for holds, and
  one take unless the stakes are high.* (`film-veo`)
- *A re-roll forbids the fault; now its one added clause names what must stay fixed.* (`film-veo`)
- *A last frame is used where a move must land; now also: an end frame that drifts is dropped and the clip runs
  start-only.* (`film-veo`, `film-stills`)
- *Identity drift was a prompt problem; now it is fixed in the first frame*: the face larger, anchored to the face
  sheet. (`film-characters`)
- *"Never slow a take" and "never paint frames"; now a ladder of edit repairs comes before any new take*: trim,
  slow the stillest seconds, punch in, freeze on a repaired still, a small paint-out. (`film-motion`,
  `film-conform`, `film-director`)
- *Graphics data held film frames; now rows anchor to clips and a generated shot map resolves them.*
  (`film-graphics`)
- *The caption file never overlaps; now a rich sidecar and a flattened MP4 track are two files from one source.*
  (`film-text`)
- *Review was "reading" for a cheaper model; now hard tasks run on the strongest model and independent reviewers on
  a different one, and the lead looks at every deliverable itself.* (`film-workflows`)
- *Vertical promos of 15 to 25 s; now about 30 s, one stretch of sound, cuts on bar lines.* (`film-graphics`,
  `film-launch`)
- *The upscale was run at 30 fps only; now also at 24 fps*, with the undo filter taken from each film's own
  report. (`film-graphics`)
- *Credits named a model family; now they name the model the tool's picker shows.* (`film-text`, `film-veo`)

**By skill**

- **film-director**: a treatment review before any still; fix in the edit first (`references/fix-in-the-edit.md`);
  the final record (`templates/FINAL.md.tmpl`); a refused spend is a stop; ask whether a tool trains on uploads;
  the director's standing rules and "lessons from the last film" in `CLAUDE.md.tmpl`; numbered stage folders;
  real material in a fiction film (ten rules in `references/documentary.md`); film 3 as a third worked pipeline;
  routing rows for launch, screens and the continuity bible.
- **film-ideation**: section 2a, the treatment review (`references/treatment-review.md`, a template); screens
  planned with their power and their watcher; two classes of on-screen text; number cards name unit, period,
  geography and source, with `by` and `why` in the facts file; re-check inserts on lock day; references matched to
  the character's generation; a package generator that checks itself.
- **film-characters**: one sheet per prop (`templates/prop-sheet-prompt.md`); the continuity bible
  (`references/continuity-bible.md`); the picture wins over the text; marks have sides per framing; identity drift
  fixed in the first frame; short identity in the video prompt; versions of one character; a backup wardrobe.
- **film-stills**: the strict hands-and-props check and the props continuity check
  (`references/hands-and-props.md`); judging at full size with crops; one still, one clip; fixed stops with an
  independent reviewer; held stills stay off the generation list; tries and picks; a paste block per round
  (`templates/round-paste.txt`); never an end frame from a failed start; a real grip on a held phone; phrases
  that part lips; no real material in a still.
- **film-veo**: the method is Flow's frames-to-video and the model's name changes; read the picker, do the sum,
  run five first; take length and take count; start-only clips; clauses that name what stays fixed; the
  generate-only-this page (`templates/regen.json.tmpl`); never reword past a refusal; no lip sync as a design;
  nine new failure rows.
- **film-seedance**: other lip-sync tools as weighed and declined; the two questions to ask of any such tool;
  list-price arithmetic for a whole film.
- **film-motion**: section 1a, the edit ladder (`references/edit-ladder.md`); the physics review of a raw cut;
  snow or a tint on blank lit screens.
- **film-takes**: intake proves the start frame; the strict review of every take
  (`references/strict-review.md`); picks (`templates/PICKS.csv`), regeneration list, the director's call;
  coverage in seconds; a plan change after three rounds; voice lines in the singer's rests.
- **film-conform**: repair keys in the edit data; the fixed rebuild order; a notes round
  (`references/notes-round.md`); verifying an export by what changed (`scripts/diff_exports.py`); a black-region
  scan (`scripts/black_region_scan.py`); the silent end screen; a tag per approval.
- **film-graphics**: real footage on generated screens (`references/screens.md`); rows anchor to clips; the
  overlay rendered in ranges; a rendered-frames gate; whole-pixel motion with a `grid`; the 24 fps upscale;
  stills at master size first; Shorts rules.
- **film-text**: the reading floor and two size classes; no residual chips; source tags clear of props; burned-in
  subtitles for the premise line; the end crawl; credit wording and the fan-work line; flattened captions
  (`scripts/flatten_vtt.py`) and source cues.
- **film-books**: the generate-now page, the screens board (`templates/screens.json.tmpl`), a status board and
  hub, reading pages, a sources wiki, a viewing room (`references/more-pages.md`); every builder has `--check`,
  fails on a broken link and never autoplays.
- **film-workflows**: pattern F, the notes round; reviewers at fixed stops with the standard in words; the lead
  looks; roles per model; render slots (`scripts/render_slot.sh`); two shell traps; cached tool answers.
- **film-launch** (new): the video platform pack and its checker, upload notes, thumbnails, the post, the PDF
  carousel, the Shorts plan, the delivery page; four scripts and eight templates.
- **shared/real-people.md**: real people only in their own attributed footage; the maker's own first post; the
  basis of use never written as a clearance; commenters blurred; fictional brands kept distinct.

**For publication**: a public `README.md`; `LICENSE-PROPOSAL.md` (no licence chosen yet); a privacy pass over
everything that ships; `tools/public_tree.py`, which writes a clean tree without the private notes.

## 2026-11-24

- `film-stills`: the limb-path check; framing and modesty; adult beyond doubt.
- `film-graphics`: cameos and small animated details.

## 2026-11-23

- Thirteen skills written from films 1 and 2 and the published Claudia method.
