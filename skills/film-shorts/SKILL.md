---
name: film-shorts
description: "Plans, cuts, writes, checks, schedules and delivers the Shorts of a film after the 4K master, and posts nothing itself. Per Short the director picks the source: cut from the film (about 30 s on bar lines, cards held to read, sung words re-set big), newly generated (Claude writes every still and take prompt and the take rows with budget), or his own real footage (talking head or screen recording: hook candidates, cuts on silences in the waveform, punch-ins under an agreed limit). 9:16 and 16:9 from one edit file, Claude or Gemini as editor, the plan as data with a checker, formats kept, texts on Fable, link audit, calendar caps, Buffer drafts. Use when asked to 'plan the Shorts', 'cut a Short from my recording', 'talking-head Short', 'punch-in cut', 'vertical and horizontal versions', 'write the Shorts prompts', 'schedule the Shorts', or 'Buffer drafts'."
---

# Film shorts

The whole Shorts workflow of a release in one place: which Shorts to make and from what, how each is cut and
rendered, what each says, when each goes out, how it reaches the director's scheduling tool, and what must be true
before he sees it. **It posts nothing**: every post arrives as a draft, and the director presses schedule.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `14-shorts/` (`PLAN.md`, `shorts.json`, `FORMATS.md`, `edit-notes.md`, the real-footage edit files `<id>.edit.json`, `texts/`, `tasks/`, `reviews/`, `pages/`, renders in `out/`), `15-buffer/` (`posts.json`, `texts/`, `links.json`) and `src/shorts/` (vertical compositions), reads the director's recordings in `14-shorts/media/` and the final in `13-final/`; never create new top-level folders; run check_layout.py before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

The rules come from the Shorts packs of films 1, 2, 4 and 5 (November 2026), each from a director's note or a fault
that shipped, and from his process of 30 Nov 2026 (step 12: Shorts after the 4K; step 13: drafts in Buffer, one
release a week). The real-footage branch adds ideas from Claire Vo's How I AI episode of 30 Nov 2026, credited in
[references/real-footage.md](references/real-footage.md). Platform and tool behaviour (X's count, the scheduler's
API, caps) is as observed then: re-check it.

What it does not hold: the film's own thumbnails, YouTube pack and long post are `film-launch`; the release page is
`film-publish`; reading floors and credits wording are `film-text`; the overlay layers and the bleep-and-bar layer
are `film-graphics`; the 4K master is `film-finish`.

## 1. When, and the order of work

**After the 4K master is approved** (`film-finish`), never before: every Short cut from the film is cut from the
delivered picture and sound, so a fix to the film after the Shorts means rebuilding them.

1. The director sets the number of Shorts and the mix of kinds (section 2), and the source of each (section 3).
2. Claude writes the plan as data, `14-shorts/shorts.json` (section 11), with each Short's idea and its beat table
   (below) in `14-shorts/PLAN.md`, and runs the checker. For real footage: the recording plan first.
3. The director approves the plan (checkpoint C12, `film-director`). Any credit spend for Branch B gets its own yes
   with a number before the first take.
4. Build: Branch A, B or C per Short (sections 4 to 6), both aspects where asked (section 7), rendered (section 10).
5. Texts from a brief (section 13), the link audit (section 14).
6. QC (section 17), then the Shorts page in `14-shorts/pages/` (`film-launch`, its page with players and copy
   buttons).
7. Into the calendar (section 15), then drafts in the scheduling tool (section 16), recorded in `15-buffer/`.

### The beat table, one per Short

Before any cut, each Short in `PLAN.md` gets a small table, one row per beat:

| Frame | Verb | Object of attention | Visible change |
|---|---|---|---|
| 0 | she turns to camera | her face | the Short opens on her, no fade |
| 45 | the card lands | the card's words | a new card over a new shot |
| 120 | the chorus starts | her mouth and the big words | the cut on the bar line, words turn to accent colour |

- **Frame** counts from the Short's first frame, at the Short's rate (`shorts.json` keeps film frames for Branch A;
  the table is for reading, not a second source of times). Row 0 is the cover (section 12).
- **Verb**: what happens, in a few words. **Object of attention**: the one thing the eye should be on. **Visible
  change**: what is different on screen from the beat before.
- A row with no visible change is not a beat: merge it into the row before. A beat whose object of attention is
  outside the 9:16 window means the window or the beat is wrong.
- **Watch it muted, then listen to it without picture**, on the sample and on the first render. Feeds autoplay
  muted, so the picture alone must carry the beats; the sound alone must still hold together (no jump, no gap).

Why: the table makes a weak Short visible before any render, and it gives the director something to correct in
words before he sees pictures. Idea from MengTo/Skills (MIT), written here in our own words (December 2026).

## 2. How many, and which kinds

- **About 30 Shorts for a release that should be big, about 15 for a normal one.** The director on film 4: "really,
  really big", which set about 30; a normal pack before it was 15. Decide the number with him before planning,
  because it sets the calendar.
- **A mix of kinds**, so thirty are not one Short thirty times:

  | Kind | What it is | Watch for |
  |---|---|---|
  | story moment | a scene of the film, reframed | the character on screen in the first second |
  | sing-along | a chorus or hook with the words set big | the words are the film's own word data |
  | making-of | stills, rejected tries, earlier cuts, the method | each claim names the file it comes from |
  | pause-here detail | something in the frame worth a second look | say where to look in the description |
  | character canon | who the character is, her marks and rules | the canon's words, not a paraphrase |
  | rules or series | a rule of the method, one of a numbered set | a series runs in its order |
  | teaser | before the film is out: curiosity without the reveal | no link that does not work yet; a hidden word gets a bleep and a bar |
  | sting | the shared end card alone, or a very short hook | an extra, never one of the requested set |
  | tips from screen recordings | a real tip shown on the director's own machine (film 1) | checked against the manual and on that machine |
  | the director to camera | him talking about the film or the method (Branch C) | his own consented recording; **untested (Nov 2026)** |

- **Real tips or real moments, never hook loops.** A loop may be an extra; it is not one of the requested set.

## 3. Decide per Short: from the film, generated, or real

Every Short in the plan has a `source`, and **the director decides it**:

| `source` | Branch | Picture | Sound | Rules |
|---|---|---|---|---|
| `film` | A (section 4) | the approved 4K film, reframed | one stretch of the film's sound | bar lines, card holds |
| `generated` | B (section 5) | new stills and takes made for the Short, with film material | one stretch of the film's sound | as A, plus the take plan and its budget |
| `real` | C (section 6) | the director's own recording | the recording's sound | speech cuts, punch-in limit, a length range per format |

Claude proposes a source per Short with one line of why (cost, what the first second needs); he confirms or
changes it in the plan. A `generated` Short costs credits; a `real` Short needs a recording session.

**Release Shorts reuse what exists: no new generation.** The Shorts made for a film's release are `film` (or
`real`) by default: the film, its kept takes and its code pieces only. Do not propose a `generated` Short unless the
director asks for one in his own words (director, 7 Dec 2026, on Post-Quantum's 15 release Shorts: "no new
generation please, only reuse what's already available").

## 4. Branch A: cut from the film

| Rule | The note or fault it came from |
|---|---|
| About 30 s each (28 to 34), the end sting included | the first packs ran 15 to 25 s: "really... short" |
| One continuous stretch of the film's sound (the `bed`) | the music must not jump |
| Few cuts; each shot held a bar or two; cuts on bar lines | "cut on cut on cut" |
| Cuts on bar lines inside a steady stretch of the song, not in the middle of a build or a fill | not from a pack yet: idea from huashu-motion's beat tool (MIT), December 2026. A bar line in mid-build still feels off the beat |
| **No loudness jump over 6 dB at any join in the sound** (a second stretch, the sting, a montage piece): measure it | same source, not yet tested on a pack. A join can sit on a bar line and still jump, and the ear hears the jump first |
| Cards big, in a shot of their own, held `max(1.5 s, 1 s + 1 s per 12 characters)`, the whole hold inside one shot | text that could not be read in the time it had |
| **The sung words re-set big**: the whole line while it is sung, each word turning to the accent colour from its measured onset | a film's karaoke band does not survive a 9:16 crop (film 4) |
| Recordings and stills shown large | small panels on black read as a mistake |
| The character on screen in the first second | a feed decides in a second |
| A shared end sting: the last image, the title, one line | so the set reads as one film |
| Nothing half black | a pack shipped with the picture in the top half only, on a checking agent's PASS |

The card rule is the floor for a Short; a film's own reading floor (`film-text`) wins where it is stricter. Never
draw re-set words over a layout that shows the whole 16:9 frame: the film's karaoke is already in it. Shorts led by
cards leave the sung words off. Keep `14-shorts/edit-notes.md` saying why each range and cut is where it is.

**How to measure a join.** The bed is one stretch, so a picture cut alone never changes the sound; the check is for
places where the sound itself is joined. Take the momentary loudness (a 0.4 s window, ffmpeg's `ebur128` filter) of
the last 0.4 s before the join and the first 0.4 s after it, on the rendered file. A difference over 6 dB fails:
move the join to another bar line, or choose another stretch. Write the two values in `edit-notes.md`. The same
check applies to Branch C joins, measured on the speech each side of the join and not on the pause, because a
pause is quiet by nature.

## 5. Branch B: generated for the Short

**(untested, Nov 2026)**: no film has generated new takes for a Short yet. Full detail:
[references/generated-shorts.md](references/generated-shorts.md).

- **Claude writes every prompt**: the still prompts as a Codex task (`film-stills`), the take prompts after looking
  at each approved still at full size (`film-flow` for Flow, `film-seedance`), and the texts brief.
- **The take plan rows, with budget**: new rows in the project's `06-production/shot-inputs.json`, each with its `take` object
  (`film-motion`): approach, outputs, retries, seconds, the dated rate, a ceiling, the still's SHA-256, the handle.
  The generated length is at least the edit length plus the handle.
- **Spending**: Codex still rounds run on the director's subscription with no cost limit (he approves the scope);
  Flow or Seedance credits need his explicit yes with a number before the first take.
- The books win: a still or take that departs from the bibles is FIX or REDO; hand and prop faults are REDO.
- Then cut as Branch A: one stretch of the film's sound, bar lines, card holds.

## 6. Branch C: real footage

Full detail: [references/real-footage.md](references/real-footage.md). Film 1 made tips Shorts from the director's
screen recordings; a Short of him talking to camera is **untested (Nov 2026)**.

- **The director's own consented footage only.** The edit file names each recording, its hash and a consent line;
  the scripts refuse a recording without one. Anyone else in frame needs written clearance, or is masked
  ([references/real-people.md](references/real-people.md)).
- **A recording plan before he records** (`templates/recording-plan.md`, filled as
  `14-shorts/tasks/recording-plan-NN.md`): setup, takes, what must and must not be in
  frame, and the numbers agreed in advance: recording size, `punchInMax`, the length range, captions.
- **The original recording is never changed.** He puts it in `14-shorts/media/`; masks and rate changes go into
  prepared copies in `14-shorts/out/`.
- **Transcript and word times** from the audio (`film-takes` `scripts/word_times.py`, or a whisper-based transcript
  tool). Transcript times say which word is where, not where to cut.
- **Hook candidates**: Claude lists 5 to 10 with times, words and why; **the director picks**. If they miss, he
  names the moments and Claude only assembles them.
- **Cuts on silences found in the waveform** (`scripts/cut_on_silence.py`), with padding (about 0.12 s after the last
  word, 0.08 s before the next) and short audio fades (about 10 ms) at the joins; never inside a word; listen to
  every join. **Never shorten a thought to hit a runtime.**
- **The punch-in limit is agreed before the first cut**; a punch-in is a cut to a tighter crop, not a slow zoom.
  **Corrections come as numbers** ("zoom out by 20%": the crop 20% larger) and are written back into the edit file.
- **The view by what the viewer needs**: the speaker full frame for a hook, a punch line or a reaction; a screen crop
  only while it stays readable; **never a 16:9 player shrunk inside 9:16**.
- **A file of source time ranges per Short**: the edit file (`templates/real-short.json.tmpl`), tracked as
  `14-shorts/<id>.edit.json` while the export goes to `14-shorts/out/`.
- **A short sample first**: the first 10 s in both aspects, shown to the director before the set.
- **A teaser variant** may hide a word with a bleep and a tracked bar that follows the head's tilt
  (`film-graphics/references/bleep-and-bar.md`), only on footage he owns or cleared.
- **Screen recordings**: notifications off, a neutral folder, nothing personal in frame, 2 s holds, pauses between
  presses, every key checked on the machine it is recorded on. Recorders: gpu-screen-recorder or wf-recorder;
  OpenScreen was looked at and not adopted (no Linux arm64 build, December 2026). Log the pointer and the clicks
  beside each take, so punch-ins are placed on clicks from the log, not by eye.
- **Look at frames of the exported file** before the director sees it (section 17), not at the edit's preview.

Branch C skips the bar-line, bed and card-hold rules; it keeps a length range agreed per format.

## 7. Two aspects from one edit file

A Short marked `horizontal: true` gets a 16:9 version from the same data: the same ranges and cards, re-set for
1920x1080. For Branch A the 16:9 version of a range is the film itself trimmed, mainly for X. For Branch C
`scripts/punch_in.py` writes both ffmpeg commands from one edit file, with optional per-key overrides for the 16:9
crop. The director's process asks for both aspects of every real-footage cut; for film Shorts it is per Short.

**The 9:16 frame is filled, always.** Every 9:16 Short is one of two layouts, for every branch and every shot:
- **full height**: a 9:16 window of the 16:9 picture (1215x2160 of a 3840x2160 master), its centre following the
  subject per film cut, faces whole and in frame;
- **stacked**: two 16:9 pictures, one on top of the other, filling the frame together.

Never a 16:9 picture letterboxed in the middle of 9:16, with or without a blurred copy behind it. The director on
the PQ batch 2 plan (8 Dec 2026), shown that layout: "the cuts need to be 9:16 full height, or two on one 9:16 top
and bottom ... that's not nice at all". The plan page shows a real 9:16 frame of each Short as rendered, never a
mock-up, so a wrong layout is visible before he picks.

## 8. Who cuts: Claude, or Gemini as a second editor

- **Claude cuts by default**, from the plan and this skill.
- **Gemini as an optional second editor** (for example in Antigravity), **untested here (Nov 2026)**: the director
  runs it in his own account; Claude writes the brief (`templates/gemini-cut-brief.md`, filled as
  `14-shorts/tasks/gemini-cut-brief-NN.md`) with the same edit data and rules, and installs nothing. Gemini writes
  only into `14-shorts/out/`.
- **Compare on one recording first**: both cuts go through the same checks (ranges file, punch-in limit, length,
  loudness, dark-region scan) and side by side on one page; the director picks. Record the result in `14-shorts/FORMATS.md`.
- Models: see film-workflows references/model-split.md (the plan and the texts on Fable, renders and frame checks on Opus, calendars
  on Sonnet at low effort; Gemini optional).

## 9. Format capture

When the director likes a result, the correction that produced it goes into the project's `14-shorts/FORMATS.md`
(`templates/FORMATS.md.tmpl`) the same day, as numbers, with the file that shows it, and a proposal for this skill
follows. The rule and its proposal template are `film-workflows`' (section 13, `templates/format-entry.md`); this
skill holds the formats file. `check_shorts_plan.py` reads each format's `lengthRange` from the plan's `formats`.

## 10. Rendering

Full detail, the data shapes and the encode line: [references/render-vertical.md](references/render-vertical.md).

| Route | Used on | Choose it when |
|---|---|---|
| Remotion compositions in `src/shorts/`, one per Short | film 1 (promo packs, then tips Shorts) | the film's graphics are Remotion layers to redraw for a tall frame |
| ffmpeg windows of the 4K master, cards drawn as images | films 4 and 5 | the delivered picture carries its graphics; a 9:16 window of 3840x2160 is 1215x2160 |
| the film's own code, rendered tall | film 5's first pack | a code-made film (`film-code`) |
| `scripts/punch_in.py` | Branch C | ranges of a recording with punch-ins |

- **Measure every display row** with the face's metrics before rendering; refuse a row wider than the safe width.
- **Look at the stills for faces**: a card across eyes moves; a crop that loses one of two heads becomes a window.
- **Crops that follow the film's cuts**: each film cut inside a synced segment gets its own window centre, and a card
  may not cross it.
- Safe area x 64 to 940, y 240 to 1420 of 1080x1920 for every word; picture may run to the edges.
- Encode: 1080x1920 at the source rate, H.264 high, BT.709 tags, AAC stereo 48 kHz, -14 LUFS and true peak at or
  under -1 dBTP for the music Shorts; new names only, never over a delivered file:
  `14-shorts/out/<slug>-short-NN-<name>-9x16-vNN.mp4` (and `-16x9-vNN.mp4` where made).
- Overlay layers reused from the film are `film-graphics`; vertical re-sets of words follow `film-text`.

## 11. The plan as data, and the checker

`templates/shorts.json.tmpl`, one hand-kept file per film at `14-shorts/shorts.json` (`project.json` `paths.shortsPlan`),
written by this skill only: the film (frames, fps, bar
lines, the full video's link), the sting, the formats, and per Short an id, a `status` (`plan`, `draft`, `built`,
`delivered`), a `source` (`film`, `generated`, `real`), a `horizontal` flag, a kind, and then:

- `film` and `generated`: the `bed`, the segments with their layouts, the cards, frame 0, the cover frame; a
  generated Short also lists its `shots`;
- `real`: an `edit` file (`templates/real-short.json.tmpl`, `14-shorts/<id>.edit.json`) or inline `ranges`, `punchInMax`, `recordings` with
  consent, and a `format` whose `lengthRange` is agreed;
- every Short: the title, the description, the X post and replies.

```bash
python3 scripts/check_shorts_plan.py                                  # the plan at paths.shortsPlan (14-shorts/shorts.json)
python3 scripts/check_shorts_plan.py 14-shorts/shorts.json            # exit 1 on any failure
python3 scripts/check_shorts_plan.py 14-shorts/shorts.json --strict   # placeholders and missing texts fail too
```

It fails when: a film or generated Short runs outside 28 to 34 s; segments do not cover the bed exactly; a cut is
off a bar line with no written `reason`; a card is under its floor or crosses a cut; a generated Short names no
shots; a real Short has no ranges, no or too low a `punchInMax`, a zoom above it, a recording without consent, or a
length outside its agreed range; a title is 100 characters or more; an X post counts over 280; with `--strict`, a
text is missing or holds a placeholder. Film ranges are film frames, out exclusive; real ranges are seconds of the
recording. Views (crop windows) are estimates until confirmed on stills.

## 12. No cover images

**The Short's own frame is its cover, built into the Short.** Do not make cover PNGs or cover stills for Shorts, and
do not put cover stills on the plan page (director, 7 Dec 2026: "no need for stills, we agreed to put those inside
shorts, as buffer does not support thumbnails delivery").

- Why: X has no cover for a video; the scheduling tool refused a custom thumbnail for a video ("Video thumbnailUrl
  is not supported", Buffer's API, November 2026); only a few apps let the director pick a frame. Covers made for
  every Short were work nobody could upload.
- So **make the opening frame strong**: the character or the card already there at frame 0, never a fade from black,
  never the first two frames of a generated take (`film-motion`).
- **Write the best cover-frame time into the Short's text file** (`14-shorts/texts/<NN>-<name>.md`: "cover frame:
  0:07").
- The long film still gets thumbnails (`film-launch`).

## 13. Texts

Full detail: [references/texts.md](references/texts.md).

- **Fable writes from a brief** (per Short: what is on screen, the cards, the sung lines, the real footage seen,
  quotes and whether they need a yes), **with every claim researched** and its source listed; a composer script adds
  the film link, the credits word for word (`film-text`), the hashtags, the X replies and the cover-frame time, one file per Short in `14-shorts/texts/`.
- **Title** under 100 characters; **description** in a fixed order (own lines, `Full film:` with this film's link,
  real footage seen, disclosure and credits, three to five hashtags last); **X thread**: hook with the video and no
  link, then `Full film:` with the film's X post and `YouTube:` with its link. Count as X counts.
- **Quotes of real people, and of the director's own notes, wait for his yes, quote by quote**, with file, line and
  date and a fallback card. Until then the Short has no calendar row and no draft.
- Claude writes every prompt for the Shorts: still and take prompts (Branch B), the texts brief, the Gemini brief.

## 14. The link audit, before anything is posted

Run it as a script over every text file (`14-shorts/texts/`, `15-buffer/texts/`), the calendar and the drafts
(`15-buffer/posts.json`), and read its report:

1. **This film's own links**: every `Full film:` on the video platform is this film's video, on X this film's X post.
   A text copied from a sister film is the usual fault.
2. **Cross-film lists** ("Before this one") name films that are public on that day, with live links.
3. **No stale placeholder**: `[Short link]`, `[LINK]`, "coming to this channel" for a film already out, "[... X
   post]". The list grows with every one found.
4. **Three copies agree**: the text file, the calendar row and the draft. A row whose text changed after its draft
   was made is flagged, never silently pushed again.

**Edit a hard-linked text file in place**: open it `r+`, write, truncate. Never `sed -i` and never
write-and-rename: both make a new file, the link breaks, and the other names keep the old text. After any edit,
check the link count (`stat -c %h`) and that both names hold the same bytes.

## 15. The schedule

Full detail and the worked example: [references/schedule.md](references/schedule.md).

- **One calendar is the source of truth**, outside the film (named under `external` in `project.json`); pages only
  read it (`film-publish`). The director's own scheduled or
  posted rows are never touched.
- **The caps live in the calendar, and its build enforces them**: it fails on a row of ours over a cap and warns when
  only his rows push a day over. Worked example, the caps approved on 30 Nov 2026 ("X 5/5/4"): planned X rows at
  most 5 a day to 23 Dec and 4 from 24 Dec; YouTube Shorts at most 3 a day from 30 Nov to 13 Dec, then at most 2 a
  day and 1 per film.
- **A Short's X post goes the same day after its YouTube time, or the next day**: plan both slots together.
- **One release a week** (the director's process, step 13, 30 Nov 2026; in December 2026, Thursdays).
- Freshness over spacing near a release; Shorts sharing more than about 15 s of sound go days apart; no Short under
  28 s is reused on X; gates `notBefore` and `waitsOn` per Short; check the channel, not the repository, for what is
  already posted.

## 16. Delivery

Full detail, the API fields and the order of steps: [references/delivery.md](references/delivery.md).

- **Finals are hard-linked into the social folder** (outside the repository, named under `external` in
  `project.json`), one subfolder per project, named in posting order with their
  day, so the director uploads from one place and no disk is spent; `15-buffer/links.json` records original to social
  path.
- **Drafts only, through the scheduling tool's API**: with Buffer, `saveToDraft: true`, a custom due time in UTC, an
  X thread in its thread field, the video platform's metadata. The film's own X and LinkedIn posts can go in the same
  way (`film-launch`).
- **Media by public HTTPS URL**: a public bucket, object names from the file's hash, a lifecycle rule that deletes
  them.
- **A ledger** (calendar row to draft id, kept in `15-buffer/posts.json`) makes a push safe to repeat; **a collision check** against what is already
  in the tool, with the shared credit block removed before comparing texts.
- **Placeholders**: a film's X link does not exist until the film is posted. Texts carry a named placeholder that the
  push refuses, unless the director has allowed that one placeholder in drafts (film 4, 30 Nov 2026); fill it
  everywhere at once when the post is live, and patch the drafts already made (the sync's `--fill`).
- The key lives in one mode-600 file outside every repository and is never printed.

## 17. QC, before the director is told

1. **Watch every Short yourself**, first frame to last, at full size, with sound. Twice a checking agent's PASS was
   wrong.
2. **Frame checks on Opus**, at full size with enlarged crops: hands, props, cards, the sting
   (`film-workflows`). Sizes, lengths, holds and loudness are measured by script.
3. **No black regions**: `film-conform` `scripts/black_region_scan.py` on every file. **No letterboxed 9:16**:
   every 9:16 frame is full height or a stacked pair (section 7); a blurred band above and below a 16:9 picture
   fails QC.
4. **A contact sheet per Short** (`14-shorts/out/sheets/`): the first second, each card, each cut or join, the
   sting. The QC findings go in `14-shorts/reviews/QC-NN.md`.
5. **Frames of the exported file, not the timeline.** Take the frames from the encoded `.mp4` in `14-shorts/out/`
   with ffmpeg, never from Remotion Studio, a preview or the builder's stills: the encode, the crop and the overlay
   order can all differ from what the edit showed. On those frames check:
   - **frame 0 is the cover**: the character or the card already there, no black, no fade, no half-formed first
     frame of a take (section 12);
   - **safe zones**: the box x 64 to 940, y 240 to 1420 drawn over a copy of each frame with a card, and every word
     inside it;
   - **no letterbox**: each 9:16 frame is full height or a stacked pair (section 7), with no band of blur or black;
   - **legibility**: each card frame scaled to 390 px wide (a phone) and read at that size, in the time the card is
     held; if it cannot be read there, the card is too small or too long, whatever the floor says (`film-text`);
   - the measured numbers: length, frame count, loudness, true peak, sound not silent, both aspects at their sizes.
   Details and commands: [references/render-vertical.md](references/render-vertical.md) section 12. Idea of a look at
   the exported frames as its own gate: OpenScreen and MengTo/Skills (MIT), legibility check after onetake; all
   written in our own words (December 2026).
6. The plan check and the link audit pass; for Branch C, `punch_in.py` passes and every join was heard.
7. Then the Shorts page with players and copy buttons in `14-shorts/pages/` (`film-launch`), rebuilt after every
   delivery. Open nothing
   that plays unless asked.

A delivered file is never rendered over: a fix is a new version with a new id, `supersedes` and `changed`; the first
file stays in its folder, never posted. Mark each Short `delivered` in the data.

## Files in this skill

| File | Read or use it when |
|---|---|
| `references/real-footage.md` | Branch C: consent, recording, transcript, hooks, cuts on silences, punch-ins, view, teaser, screen recordings, punch-ins from logged clicks, the look at exported frames |
| `references/generated-shorts.md` | Branch B: prompts, take rows, budget and the yes, cutting |
| `references/render-vertical.md` | rendering: Remotion compositions, ffmpeg windows of the 4K master, words on a tall frame, crops that follow cuts, two aspects, checks, the look at frames of the exported file |
| `references/texts.md` | the brief, the writer's result, the composer, the shape of each text, quotes |
| `references/schedule.md` | the calendar, caps and their enforcement, the worked example of 30 Nov 2026, placing a pack |
| `references/delivery.md` | the social folder, hosted media, drafts, the ledger, the collision check, placeholders |
| `references/real-people.md` | anyone real in a Short (filled from the shared copy by the packager) |
| `templates/shorts.json.tmpl` | starting a film's Shorts plan |
| `templates/real-short.json.tmpl` | one real-footage Short's edit file (ranges, keys, consent, outputs) |
| `templates/recording-plan.md` | before the director records |
| `templates/FORMATS.md.tmpl` | the project's formats file |
| `templates/gemini-cut-brief.md` | briefing Gemini as a second editor |
| `scripts/check_shorts_plan.py` | the plan's checks per source. Standard library |
| `scripts/cut_on_silence.py` | candidate cut points from the waveform, with word times. Standard library and ffmpeg |
| `scripts/punch_in.py` | the 9:16 and 16:9 ffmpeg commands from an edit file; refuses a zoom above `punchInMax`; dry run by default. Standard library |

## Related skills

`film-finish` (the 4K master the Shorts are cut from), `film-launch` (the film's link and X post, thumbnails, the
page with players), `film-publish` (the release page that reads the calendar), `film-graphics` (overlay layers,
bleep and bar), `film-text` (vertical re-sets, reading floors, credits wording), `film-workflows` (Fable for texts,
Gemini as second editor, format capture), `film-stills`, `film-motion`, `film-flow`, `film-seedance` (Branch B),
`film-takes` (word times), `film-conform` (the dark-region scan), `film-code` (code-made films rendered tall),
`film-ideation` (the facts file), `film-director` (checkpoint C12; nothing is posted or spent without the director).
