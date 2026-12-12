---
name: film-flow
description: "Writes and runs video takes in Google Flow, the main video supplier, run by hand by the director: Omni (Flash 1.2 or whatever the picker shows) from as few ingredient pictures as the shot needs, or Frames to Video from a still, 720p, 16:9, 4, 6 or 8 s, sound off. Holds the card guide built from the keepers and failures of Post-Quantum and film 7: card anatomy, the rules that worked, the failure table and a pre-flight checklist run on every card. Claude writes every prompt after looking at the pictures; cards and a generate-now list come from the take plan with a budget line. Covers ingredients, start and end frames, Route 2 for drawn faces, continue from a frame, sung lines, naming and regeneration rounds. Use when asked to 'write the Flow cards', 'write Omni prompts', 'write Veo prompts', 'make the Flow prompts', 'ingredients in Omni', 'animate this still', 'run this in Google Flow', 'check these cards', 'why did Flow change her face', 'the take freezes at the end', or 'which downloaded file is which shot'."
---

# film-flow: takes in Google Flow, from ingredients or a first frame

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`09-takes/flow/prompts/` (the take book `FLOW-PROMPTS.md` and one `<ID>.md` prompt per clip, holding only
the prompt text; older films used `.txt`, read the same), `09-takes/generate-now.json`, `09-takes/README.md`
(dated picker facts), `09-takes/reviews/` (repair reasons) and `09-takes/flow/media/` (join frames sent to Flow);
it reads `06-production/shot-inputs.json` and `08-frames/out/current/`; the director saves downloads into
`09-takes/flow/out/raw/` and logs them in `09-takes/log.md`; never create new top-level folders;
run check_layout.py before reporting done.

Flow's Frames to Video is the director's main video supplier in step 7 of the process (November 2026). The director
runs every generation by hand in the browser. Claude's work is everything around that: a prompt written from each
still, a card per clip built from the take plan, the budget, the checks, and matching what comes back. The model
name changes: films 1 and 2 ran Veo 3.1; films 3, 4 and 6 ran the model the picker showed as Omni 1.2; film 7
planned Omni Flash 1.2 at 720p. Wherever this skill says "Veo" or "Omni", read "the frames-to-video model in the
picker today".

Worked examples: **film 1** (53 shots, 73 Veo downloads), **film 2** (about 70 shots, five regeneration rounds),
**film 3** (204 takes, no lip sync by rule), **film 4** (107 clip cards with start and end frames and a strict
review of every take), **film 6** (sung close-ups kept in Flow and placed by the lips), **film 7** (90 shots, a
take book priced from the plan, not yet run). Every rule is written for any character and any film.

**Writing or checking a card? Read `references/card-guide.md` first.** It is the card guide built from the
keepers and the failures of Post-Quantum and film 7 (December 2026): ingredients with no first frame as the default
route, as few pictures as the shot needs with one person or one kind of prop each, each tagged @name with its role, the camera in numbers,
frame 0, the contact and end state in timed beats, the window's view attached in camera, blank screens, the closing
block, a failure table, the pre-flight checklist to run on every card before the director sees it, and dated outside tips for Omni Flash 1.2 (section 8). Where it and
an older section below disagree, the guide is newer and wins.

Not here: choosing the supplier and approach and writing the take plan is **film-motion**; the start and end
frames are **film-stills**; a film that needs real lip sync is **film-seedance**; intake, verdicts and regeneration
lists are **film-takes**; the generate-now page is **film-books**; credit wording is **film-text**.

## 0. Before anything

1. **Gate and yes.** No generation before the pre-production gate (G4) has passed and the director has approved the
   take plan and its credits at C7, as an explicit yes with a number (**film-director**). Silence is not approval.
2. **Read the picker.** The director reads out the model name as shown, the modes it offers (start frame, end
   frame, elements), the lengths, the outputs per generation, whether sound can be turned off, the credits per
   generation or per second, and the credits held. Write it with the date into `09-takes/README.md`. Dated facts
   and the re-check list: `references/flow-facts.md`. The Veo 3.1 tiers listed for retirement on 5 December 2026
   are a dated notice: re-check on the day.
3. **Do the sum, run five first.** The card builder prints first-pass and with-retries totals. Run the first five
   paid clips and look at them before the rest: a wrong setting or a still problem costs five takes, not ninety.

While the director is away: generate nothing, spend nothing, open nothing that plays.

## 1. Settings and modes

The settings line on every card:

`Frames to Video · Omni 1.2 (the picker's name) · 720p · 16:9 · 4, 6 or 8 s · start frame only · sound off where offered`

| Setting | Value | Why |
|---|---|---|
| Mode | Frames to Video | The first frame carries identity, set and light. Text-only takes do not hold a character. |
| Model | the picker's name, dated (film 7: Omni Flash 1.2) | Check section 0. |
| Resolution | 720p | Everything is made at 720p first; the upscale comes after the final cut (**film-finish**). |
| Aspect | 16:9 | Match the film; a 4:3 tape picture is generated 16:9 and cropped in the edit. |
| Length | 4, 6 or 8 s, at least the edit length plus the handle | Film 7: 55 clips at 4 s, 14 at 6 s. A short take has less time to invent things. |
| Outputs | one by default; two where the stakes are high; x4 only by the director's call | High stakes: a large face, a key beat, an end frame, a caution on the card. Film 6 used x4 on sung clips. |
| Sound | off where offered | The master is the only soundtrack; the cut drops any sound Flow invents. |

The modes (details, sources and the elements trial: `references/omni-modes.md`):

| Mode | Use |
|---|---|
| **Start frame only** | The default for every clip. |
| **Start plus end frame** | Only when the end is a one-change edit of the start (section 5). The take parks; the tail is unused. |
| **Continue from a frame** | A take that froze, or a shot longer than one take (section 7). |
| **Elements or ingredients** | **Untested, November 2026.** No project has used it. One clip first, run beside a start-frame card, with what to record written in `references/omni-modes.md` section 5. |

What comes back: 1280x720 at 24 fps (film 2's Veo takes measured 192 frames for 8 s; film 6's Omni takes are 24 fps
too). Conformed to 30 fps, every fifth frame repeats (**film-conform**). Never show the first two frames.

Plates and sheets never go into Flow in the first three modes: they made the stills. No two clips share a start
frame; if the same picture is needed twice, reuse the clip (a zero-try row in the plan).

## 2. The prompt: Claude writes it from the still

Claude writes every Flow prompt, **after looking at the start frame at full size**, not from the shot row alone: the
still decides which side a mark is on, what is in the hand, which screens are in frame and how large the face is.
The take plan records the still's SHA-256 (`stillSha256`); when a new still replaces it, the builder marks the
prompt stale until Claude has looked again.

60 to 140 words, plain sentences, in this order. Each thing is said once.

1. **What is in frame.** The person by looks and clothes, never by a name. Name the face when it must hold (skin,
   eye colour, jaw, the identity marks and which side faces the camera). Hands-only shots name the cuff.
2. **One action, with a time**, in seconds from the start: "At about 3 seconds the thumb comes down, presses that
   key firmly and stays down." Movement, not posture. Two timed beats are the practical ceiling.
3. **Finish early and hold** (film 7): "Complete the action within the first N seconds; settle and hold the final
   pose for the remaining handle." N is the edit length. With an end frame (film 4): "The move ends on the last
   frame and holds."
4. **What does not move**: "Nothing else moves and the remote does not shift." In a built set, the **locked-set
   clause**: "Keep the set locked to the supplied frame. Ceiling strips, wall lines, door and window marks do not
   drift or morph." (name that set's fixed lines). For a prop that has gone wrong once, name what stays fixed: "the
   remote never leaves her right hand and the left stays empty on the armrest".
5. **The camera**: "Locked-off camera", or one dominant move with a reason, "in one continuous take, with no cuts".
6. **The light**, in a few words, and at most one mood word.
7. **Screens**: "Any visible screen stays completely blank edge to edge for the entire take", keeping the bezel and
   four trackable corners for the post insert.
8. **The mouth and the words**, closing the prompt: "She does not speak or sing; her lips stay closed." (with a face
   in frame) and **"No dialogue, no singing. No text, captions or subtitles."** as the last sentence.

Under the prompt, the card's **In post** line names what code adds (the screen picture, a label, a cursor, rain),
or "Use the captured action." That line tells the reviewer what the take may leave blank (**film-graphics**,
**film-code**).

Lint every prompt; the card builder does it for every row and stops on a FAIL:

```bash
python3 scripts/veo_prompt_check.py --text "A macro close-up of a right hand ..."
python3 scripts/veo_prompt_check.py 09-takes/flow/prompts/H020.md         # a prompt file of the plan
python3 scripts/veo_prompt_check.py --json OLD-SHOTS.json --key veo.prompt  # an older film's shot file
```

The rules with reasons, the card fields and worked prompts from films 2, 4, 6 and 7: `references/prompt-rules.md`.
Templates: `templates/veo-silent.md` (a person or object, no words), `templates/veo-sung-hook.md` (one short sung
line), `templates/veo-first-last.md`, `templates/veo-continue-from-frame.md`, `templates/veo-repair.md` (a re-roll).

## 3. What never to write

| Never | What happened | Write instead |
|---|---|---|
| A look to the lens from someone not facing it in the first frame | Four takes of a profile walk, four misses: the whole head turned and brought a second clip, an earring, a rounder face. | Where the eyes stay: "her eyes stay ahead; she never looks into the lens". Make the still face-on if the eyes must meet the camera. |
| "teeth" | Naming them draws them. | "her lips stay closed", from a closed-lip first frame |
| "young" | Faces drift younger and rounder. | An adult age, once: "in her late twenties" |
| A colour name with a brand ring to it | Colour names turn into lettering. | The plain colour and "plain, no lettering" |
| Interface, readable text, a headline, a logo | Video models garble lettering; one take drew a real brand. | Blank surfaces in the take; text drawn in code (**film-graphics**, **film-text**) |
| Something in the still that could drift | A "drifting warm reflection" became a moon sliding across a phone. | Remove it from the still; for a static insert, a prompt in which nothing moves |
| A stack of mood and scenery adjectives | They are obeyed literally and they stack. | Fewer adjectives; what the person does |
| A turn across sung words | The face is redrawn on the turn. | Turns between lines |
| The fixed clauses of a whole film pasted into every prompt | Film 7: 43 of 91 prompts (90 shots, one alternative) over 140 words, the longest 230. | Only the clauses the shot needs; held to 60 to 140 by the builder |

The full table with shot type, cause and fix: `references/failures.md`.

## 4. Faces: small faces get redrawn

The main lever for identity is the size of the face in the first frame, not the words.

- A face about 65 px tall in a 720p frame was lost half a second in; with eye corners about 38 px apart the model
  redrew it. The check that followed: **eye corners at least 75 px apart at 1280x720**, face square to the camera.
- Frame larger (mid-thigh up for a walk), or keep the face out of frame (hands, backs, silhouettes, objects), and
  name the face in the prompt plus "Her face stays the face of the first frame."
- Film 4 marked each card *face: large* (it must hold), *face: small* (expect a redraw, never cut on it) or no face.
- A small face that must stay true belongs on a model that takes the face sheet as a reference (**film-seedance**),
  or gets a crop from a closer take in the edit.

Sheets, the measuring script and drift checks are in **film-characters**.

## 5. Last frames

A forced last frame makes the model arrive and then stand still (film 2: the take moved until source frame 107 of
192, then held the last picture for the final second).

- Use one only when a move must land on a known picture, and make it **an edit of the shot's own start frame**,
  same camera, with one named change (**film-stills**). Two separately made frames dissolve or double-expose.
- The model morphs everything that differs between the frames. An end frame that drifted in anything else is
  dropped and the clip runs start-only (film 4 moved four clips to start-only after a round).
- Expect a dead tail: `useFrom` ends before it, and intake records the frame where the picture stops moving.
- The reverse also holds: where the model keeps inventing from a start alone, an end frame gives it somewhere to
  land (one of the changes of plan after three failed rounds, section 10).

Template: `templates/veo-first-last.md`.

## 6. Sung lines in Flow

Flow cannot hear the song. Measured in film 2: one short hook lands within about 3 frames when played at 0.91x to
1.14x; a fast eight-word line came out about twice too slow, twice.

- **One short line per clip** (film 6 kept six sung close-ups in Flow at no extra cost): quote the words, give the
  tempo in words and BPM, and **time the mouth shapes on the take's own clock** with the line starting at 1.0 s:
  the jaw on a stressed vowel, the lower lip tucked for F or V, the lips pressed shut for every M, B and P, then
  the lips closed to the end. Template: `templates/veo-sung-hook.md`; worked prompt in
  `references/prompt-rules.md` section 10.
- The take is **placed later by its lips** with one in-point and one speed between 0.90x and 1.15x, never by its
  own sound (**film-takes**).
- Longer or faster lines, back-to-back hooks, or a film that needs lip sync throughout: **film-seedance** (the
  director's rule). Never put a generated mouth on a silent take afterwards.
- **No lip sync at all is a legitimate design** (films 3, 4 and 7): the closed-mouth clause in every frame and
  prompt, and hands, feet and objects carry the sung hooks. Decide it at the board.

## 7. Continue from a frame

When a take stops moving, or a shot must run longer than one take, start a new take on **the earlier take's own
frame at the join**, extracted as it is, never the still it was asked to reach.

1. Extract the join frame exactly (`film-motion/scripts/extract_frame.sh`), or (tested with ffmpeg n9.1):
   ```bash
   ffmpeg -i 09-takes/flow/out/<ID>-tNN.mp4 -vf "select=eq(n\,108)" -frames:v 1 -fps_mode passthrough \
     09-takes/flow/media/<ID>-join-tNN-f108.png
   ```
   The PNG is an input sent to Flow, so it lives in `09-takes/flow/media/` (git-ignored).
2. Frames to Video with that PNG and a prompt in which the person moves "from the very first moment", same camera
   (`templates/veo-continue-from-frame.md`).
3. Join with a short dissolve (6 frames in film 2): `film-motion/scripts/join_takes.py`. The joined clip is a new
   file under a new name in `09-takes/flow/out/` (`<ID>-join-vNN.mp4`); its row in `11-cut/edit-decisions.json`
   names both takes (**film-conform**).

One join per shot, not a chain: chained continuations darken.

## 8. Cards from the take plan

The take plan lives in `06-production/shot-inputs.json`: one row per shot, and in each row a `take` object whose
schema **film-motion** owns (`film-motion/references/take-plan.md`: supplier, model, approach, batch, inputs,
stillSha256, promptFile, outputs, retries, secondsPerOutput, rate, ceiling, handleSeconds, post, render, reuse).
This skill adds three card fields to it: `useFrom`, `continuity` and `checks`. It reads the plan and never writes
it. `scripts/make_flow_cards.py` makes a card for every Flow row and a zero-credit card for every local, code and
reuse row, so the book covers every shot (Seedance rows are film-seedance's), and builds two outputs:

- **`09-takes/flow/prompts/FLOW-PROMPTS.md`, the take book**: a header with the totals, the clips to run first (batch 1 of the plan,
  else the first five paid clips) and the decline rule; then one
  card per clip: the first frame link, master timecode and edit seconds, the budget line, the settings line, the
  end frame or elements where used, the still's SHA-256, the save names, what the cut uses, the continuity ids,
  the lint verdict, the prompt, the In post line and a checklist for each take.
- **`09-takes/generate-now.json`**: the clips to run now, for **film-books** to render (it computes nothing). With a
  regeneration list from **film-takes** (`--regen 09-takes/regen-NN.json`) it holds only those clips, each with its
  reason, the note or verdict it cites, and the one added clause placed before the closing line; without one, every
  paid Flow row with no take on disk. A clip whose start frame is missing, or whose still verdict is not GO, PASS
or APPROVE, is listed with `wait: true`.

The budget line, as film 7 wrote it: **"One 4-second output, up to 2 total. Ceiling 24 credits."** Rows that pay
nothing say so: "Local edit. Zero paid tries or generated seconds."; "Reuse of K012. Zero paid tries."; "Code. Zero
credits. Render: ...". A zero-try row may carry a contingency prompt, printed outside the budget.

```bash
python3 scripts/make_flow_cards.py --inputs 06-production/shot-inputs.json --check --rate 3 --budget 1300
python3 scripts/make_flow_cards.py --inputs 06-production/shot-inputs.json --rate 3 --rate-date 2026-11-30 \
  --takes-dir 09-takes/flow/out/ --out-md 09-takes/flow/prompts/FLOW-PROMPTS.md --out-json 09-takes/generate-now.json
python3 scripts/make_flow_cards.py --inputs 06-production/shot-inputs.json --regen 09-takes/regen-02.json \
  --takes-dir 09-takes/flow/out/ --out-json 09-takes/generate-now.json
```

It stops (exit 1, nothing written) on: a prompt that fails `veo_prompt_check.py`; generated seconds shorter than
the edit length plus the handle; a start-end row with no end frame; an elements row with no inputs; a stale still
hash; a ceiling below the planned outputs; a total over `--budget`; a regen clip that is not a Flow row. A regen
clip runs that list's `takes` at its `length`, with its own ceiling, and waits while its still is being remade. Run on
film 7's rows with `--rate 3 --max-words 240` (its prompts were written before the 140-word cap; the longest is 230
words, and at 140 the build stops with 42 FAILs) it reproduces that book's totals: 69 first-pass outputs, 304
generated seconds, 912 credits; 91 outputs, 402 seconds, 1,206 credits with every retry. For a project
without the package, `--file` reads a standalone JSON of rows in the same shape. The card shape and an example row:
`templates/flow-card.md.tmpl`.

## 9. The hand-run loop

1. **The page.** The director works from the take book or the generate-now page (**film-books**): per clip the
   frames to drag in, the settings line, the prompt with a copy button, the save names, the checks.
2. **The director runs each card**: the settings, the start frame (and end frame or elements if the card names
   them), paste the prompt as written, the number of outputs the card gives.
3. **Save into `09-takes/flow/out/raw/` under Flow's own names**, never renamed. Flow's names come from the prompt
   and sometimes carry a real ellipsis (U+2026), so quote paths. film-takes' ingest makes the id link
   `09-takes/flow/out/<ID>-tNN.mp4`, continuing the number in later rounds (`K001-t03.mp4`), and records the
   mapping in `09-takes/takes.json`. **Log every take** in `09-takes/log.md`: one row per take with kept or not,
   the second the action lands, the second the picture stops moving, and what is wrong. Keep all takes. (Older
   films renamed on save to `<shot>-take<N>.mp4`; the card builder still counts those.)
4. **Intake and review** (**film-takes**): every take is matched to its still by first frame
   (`film-takes/scripts/match_takes.py`), which catches a take run from the wrong frame, then reviewed as frames
   (`09-takes/verdicts.json`, `09-takes/reviews/TAKES-rNN.md`). Hand and prop faults are REDO.
5. **Cut the round in** behind a checkpoint in `checkpoints/`, keeping the previous cut under its own name in
   `11-cut/out/` (**film-conform**).
6. **The next, smaller list** is film-takes' `09-takes/regen-NN.json`; rebuild `09-takes/generate-now.json` from
   it. A re-roll changes one clause, and the clause names what must stay fixed. A fault that shows twice goes into
   the project's rules file (`AGENTS.md` at the film root), not into one prompt. How rounds ran and shrank: `references/rounds.md`.

**If Flow declines a frame or prompt, stop and tell Claude. Do not reword to get past a block.** Claude then tells
the director what was declined; nobody alters a still or a prompt to route around a refusal.

Rules for using a take: never the first two frames; do not slow a take where anything visibly moves (below 1x the
conform repeats frames; film 2 accepted down to about 0.9x only on short hooks); a silent take may run up to about
1.3x so an action lands on its sound (**film-motion**, **film-conform**).

## 10. When to stop rolling

Learned on a gag insert (a hand with one finger too many): three takes, three misses, each differently wrong. The fix
was the still itself with a slow push in code, with graphics carrying the joke.

Stop and switch when the same shot has missed three times, or twice for the same reason after the prompt changed;
when the action is exact and tiny; when the shot is a real photograph or document (never image-to-video); when it
needs text or an interface (always code). The cheaper routes, in order: another in-point or take already on disk, a
punch-in, a freeze or paint-out, a code move on the still, a join, then another model (**film-motion**). After three
failed rounds change the plan, not the clause: a start frame already mid-action, an end frame to land on, another
clip in the slot, or no clip.

## 11. Real people and honest footage

- No likeness of a real person, face, body or voice, without their written consent. A reconstruction's character is
  designed and clearly fictional, or the shot shows hands, backs, silhouettes and places (**film-characters**).
- Never run image-to-video on a real photograph or archive frame that the film presents as record; move those in
  code (**film-motion**).
- Never make a generated take look like archive and present it as genuine. Label generated shots from the provenance
  column (**film-text**, **film-director**).
- Keep provenance marks: Flow outputs carry an invisible watermark (recorded November 2026). Do not strip it.
- Adults only, nothing sexualised, reject takes that drift younger; check every take for real brands. If Flow ever
  offers a likeness, discard the take.

## 12. Credits

Credit wording belongs to **film-text** and is not restated here. The one rule this skill adds: the public credit
names the tool and the model the picker showed, "Google Flow with Omni 1.2", never "Veo" for a film made with Omni.

## Files in this skill

| File | Read when |
|---|---|
| `references/card-guide.md` | writing or checking any card: anatomy, rules that worked, failures and fixes, the pre-flight checklist, an example card (Post-Quantum and film 7, Dec 2026) |
| `references/prompt-rules.md` | writing or reviewing a prompt: the card fields, each rule with its reason, worked prompts from films 2, 4, 6, 7 |
| `references/omni-modes.md` | choosing a mode, outputs per generation, sound; the one-clip elements trial |
| `references/failures.md` | a take came back wrong: failure, shot type, cause, fix |
| `references/flow-facts.md` | planning credits or naming a model: dated facts and the re-check step |
| `references/rounds.md` | planning regeneration rounds or deciding whether another round is worth it |
| `templates/flow-card.md.tmpl` | the card the builder writes, its budget lines, an example `take` object |
| `templates/veo-*.md` | starting a prompt of that kind |
| `templates/regen.json.tmpl` | the short shape of film-takes' regeneration list `09-takes/regen-NN.json` that `--regen` reads (the full one, with `state` and `redoAt`, is `film-takes/templates/regen-N.json.tmpl`) |
| `scripts/make_flow_cards.py` | building the take book and generate-now list from the take plan (`--help`; standard library) |
| `scripts/veo_prompt_check.py` | linting prompts (`--help`; standard library) |

Scripts owned by other skills and used here: `film-takes/scripts/match_takes.py`,
`film-motion/scripts/extract_frame.sh`, `film-motion/scripts/join_takes.py`.

## Related skills

**film-motion** (supplier, approach and the take plan), **film-stills** (start and end frames), **film-takes**
(intake, verdicts, regeneration lists, lip placement), **film-books** (the take book and generate-now pages),
**film-seedance** (lip sync), **film-characters** (faces and sheets), **film-conform** (the cut), **film-graphics**
and **film-code** (what goes in post), **film-text** (credits and labels), **film-director** (gates, C7 and spending).
