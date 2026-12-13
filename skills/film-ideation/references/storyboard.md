# The storyboard: from the sound to an audited board

Use the same shot IDs and clock for stills, takes, the edit and graphics. The board tests the plan
before a take is made. The page the director sees has a drawn panel per shot, never a stick figure or grey box
(film-books, book-patterns.md, “Storyboard panels”; checked at gate G4). Every new film makes one, starting with
the shot list at stage 3 (director, 13 Dec 2026); films already past G4 keep the boards they have.

Where the rules come from: the Claudia wiki's storyboard guide (claudia.gallery, read November 2026; adapted
with credit), which records ten music videos with their directors' notes, and the two films this skill set was
written after ("Arch, by the Way", 53 shots in 190 s; "Please Approve", 71 shots in 151 s). They are worked
examples. A different film may set different numbers, but it should set them on purpose.

## 1. Write these before any shot

- **The treatment**: one paragraph on what the film is. Build it from who is on screen and what their job in
  this world is.
- **The device**: one object or surface that every shot carries and that escalates (`SKILL.md`, step 0).
- **The chapter map**: the sound's sections grouped into chapters, each with its set, its light and its accent.
- **The story's levels**, if it has worlds inside it (a memory, a dream, a simulation; in a documentary: now,
  then, and the reconstruction): how each level looks, so the viewer always knows which one they are in.
- **The footage catalogue**, if real material is cut in: every clip with its length, size, frame rate and
  cuts, what each stretch shows, and contact sheets. A board that names a source time must be checked against
  the sheet: one film's judge checked "that those times show what the board says".
- **Plants and payoffs**: the gesture or object of a payoff appears before it pays off.
- **Open questions for the director**: likenesses, taboos, anything you added yourself.

## 2. The sound's map

The picture follows the sound, so measure the sound first and write shots against the measurements.

| File | What it holds | Who makes it |
|---|---|---|
| line table | each sung or spoken line with its real start and end, read from the vocal stem's level, not from a recogniser's guess | `film-takes` section 5 |
| beat map | `beats` and `downbeats` in seconds, sections with their bars. The tempo drifts: never derive beats from one BPM | an audio analysis of the master |
| hits | the declared accents a cut or a graphic may land on (a snare, a drop, a response line) | the same analysis, then picked by ear |

Use the paper edit for narration and interviews (`references/documentary-structure.md` sections 3 and 4).
Follow phrases and breaths between music cues.

State the measured facts once at the top of the board or spec so nobody re-derives them. Film 2's spec opens
with "Bar 1 beat 1 falls on frame 9.6. A beat is 11.28 frames and a bar is 45.1 frames. The snares fall on
beats 2 and 4."

## 3. The hook

People meet a film muted, in a feed, and decide in about a second.

1. The frame at 1.0 s shows the lead's face (or the subject) and one readable line that states the premise.
2. No black frames and no slow title card first.
3. The premise is on screen by 3 s.
4. Each bar brings one new piece of information; nothing sung appears early.
5. The first joke (or the first surprising fact) lands by about 10 s.
6. If the sound has a cold open, its words are on screen from 0:00.
7. The freeze-frame test: if the key line cannot be read on a phone, enlarge it before changing anything else.

A director's note that set the rule: "theres no compelling intro or story here, the opening should already
introduce part of the story ... we always need a hook." An opening that is a mood is not a hook.

Rule 2 can be broken on purpose and in writing: one film opened on two seconds of black and a single drawn
line because its director asked for "restraint to build it up", and the build paid off at 0:15 on the first
full hit.

## 4. Cut rhythm and the bar map

**Rates seen** (shots a minute, to calibrate, not to copy):

| Kind of film | Examples | Rate |
|---|---|---|
| long sung takes | 27 shots in 3:54; 34 scenes in 3:19; 49 shots in 4:03 | about 7 to 12 |
| lyric video with motion design | 141 shots in 306 s (mean 2.17 s) | about 27 |
| film 2 of this set (sung and story shots) | 71 shots in 151 s | about 28 |
| a hype edit, by the director's explicit request | 183 shots in 189.6 s | about 58 |

**Rules.**

1. Aim within 0.03 s of a beat or declared hit. Log editorial exceptions in `cut_note`. If a word would straddle a cut, move the cut.
2. Section changes go on downbeats or impacts.
3. Match the cut rate to the sound's energy section by section. One project put its busiest picture on its
   quietest music and had to be re-animated ("very off pace and off vibe with the song").
4. Hold longer on sung or spoken close-ups: lip sync needs 2 to 4 s to settle and to be checked.
5. **Linger.** "Linger!!! instead of cutting, always linger and build on the scene if you can." One scene
   carries a whole phrase and builds inside the shot (the camera, new layers, escalation). The music's accents
   go into moves and actions inside the shot, not into cuts. A fast tempo is not a cut rate.
6. A fast edit is the exception and the director says so; record it as overriding rule 5 for that film.

**The bar map** (for a film that should feel consonant with its music):

1. The sound's map first: sections in bars.
2. Each shot is `[bar a, bar b)`, one place per shot, every camera note written in bars.
3. Cuts only on bar lines: at a section's start, a phrase line (2, 4 or 8 bars in), or the downbeat where a
   sung phrase begins, so the image arrives with its line. A cut anywhere else is a choice, written down
   (`cut_note` in the board).
4. Moves start on a downbeat and come to rest on one, a bar before the cut where they can.
5. After every assembly, measure the cuts against the bars and the lines again.

The note behind it: "the audio structure and video structure need to be consonant."

## 5. How long a shot holds

Length comes from what the shot has to show, not from one clock. A film whose draft ran half a bar a shot
everywhere, even through its quietest section, was re-cut by these rules:

1. **No piece under 1 s outside a run.** A run is 3 or 4 simple, centred images on the beat for a musical
   reason, held before and after (`"run": true` in the board).
2. **Length by content**: a face or a simple image from 2 beats; a story scene with one idea 3 beats; a new
   place, a new character, text to read, or action with several subjects a bar or more; payoffs longer.
3. **The rate by section**: a fast passage opens on its musical event, stays fast for its phrase, then
   releases. The quiet section breathes. The climax holds its payoff.
4. **A story image arrives with its line**, on the line's pickup, not a beat into it.
5. **Never a scene "in the middle"** of a performance for its own sake. "We could just stay on her face."

Also: compose like a photograph (thirds, the subject big, nothing clipped at the edge, the lead touching the
world); no two shots in a row from the same setup; no jump cuts inside a scene.

Classify each string for speed or pause using `references/screen-copy.md` section 1. A typed label
can use the whole hold before anyone reads it.

## 6. A shot row

`templates/board.json.tmpl` is the data shape (a valid example that passes the audit), kept as
`06-production/board.json`. In words:

| Field | What |
|---|---|
| time | `t0`, `t1` in seconds, on beats or a declared hit; shots tile the sound |
| lines | the line numbers whose words fall in it |
| set | the place, concretely: "a night market under sodium lamps", not "a market" |
| framing | ECU, CU, MCU, MS, MWS, WS, FS, EWS or OTS |
| action | what happens and the reaction to it, with an end state |
| camera | one move, tied to a sound |
| what moves | the tier (section 7) and, for a paid take, how many seconds it runs |
| plate | the first frame ID when used. For a motion shot with only ingredients see section 7. |
| graphic | what is drawn over it, in one line |
| transition | a cut, or a motivated device |
| provenance | what the shot is (documentary): archive, interview, photo-move, generated-broll, reconstruction, graphic; with `sourceId` on real rows and `label` on generated ones (film-director's field names) |
| notes | the director's notes on this shot, verbatim |

Ids are stable once the director has seen them. A shot added later gets a letter (film 2 added `33a`, `35a`,
`39a` and `67a` for jokes of the brief that had no shot), so earlier notes still point at the right card.

## 7. What moves, and what it costs

Use `film-motion` sections 1 and 2 for method and estimates. The board's
`motion_tier` values are `still` (a code move), `parallax` (depth layers), `graphic` (drawn in code,
including a shortlist's code piece), `footage` (track rights), `motion` (silent take) or `sung`
(lip sync to the voice). Keep screens blank for the fill-in (`film-graphics/references/screens.md`). Record who sees
each screen, why it is on at that story hour and what it carries.

- A take can use ingredients without a start frame. On that `motion` row set `stillPlanned` to false
  and list the ordered reference IDs in `ingredients`. Do not count a start image that will never be used.
- Plan each paid take's length now. In November 2026 sung takes in Seedance 2.5 ran 4 to 15 whole seconds
  and opened in silence before the first word, one or two lines a take. Flow Omni motion takes run 3 to 10 s, 3 to 15 s on a
  paid plan (`film-flow/references/flow-facts.md`, checked 12 Dec 2026). Re-check the
  limits of the model you will use and pass them to the audit (`--sung-range`, `--motion-range`).
- When using a start frame, use it once. To continue a take record `continues` and use its actual
  last frame. Reusing a finished clip is an edit, with no second generation.
- A parallax treatment never repeats on two shots in a row, and "a still with a slow zoom is not a shot":
  give each move a reason (reveal a detail, follow a gaze, land on a face as its name is said).
- Use `--price-per-second` only for a single confirmed rate. The default `--reroll-factor` of 2
  reflects a film that generated 421 seconds for 224 planned. Keep allowances, supplier quotes and
  actual charges separate. Never infer a price from an earlier film.

## 8. The lead's share of the screen

- Default target: the lead is recognisable on screen at least 70% of the runtime (`lead_share_target`). Above
  85%, leave room for inserts. A second main character lowers it.
- Count honestly: only when recognisable (face, figure or back view). Hands and props are inserts.
- No stretch without the lead longer than two bars.
- To raise the share, convert prop inserts (put the prop in the lead's hand), not the lead's shots.
- A film whose star is real material sets its own target and writes it down. One film cut from real footage
  planned 25 to 40%. A documentary sets the target for its subject, or sets none and says so.

## 9. The audit

Run it after every edit to the board. The board does not go to the director until every gate passes.

```bash
python3 "$SKILLS/film-ideation/scripts/check_board.py" 06-production/board.json --beats 03-review/analysis/beats.json
python3 "$SKILLS/film-ideation/scripts/check_board.py" 06-production/board.json --beats 03-review/analysis/beats.json --bars-only   # a film on the bar map
python3 "$SKILLS/film-ideation/scripts/check_board.py" 06-production/board.json --require-provenance                # a documentary
```

| Gate | Fails when | Fix |
|---|---|---|
| tile | a gap or an overlap anywhere | extend a neighbour to the shared beat |
| cuts | a cut more than 0.03 s from a beat, and not a declared hit or a written choice | move it, or write the `cut_note` |
| framing | a shot with no framing or no action | write it |
| windows | a sung take that is not whole seconds inside the range, or that does not open before its first word; a motion take outside its range | move its start into the gap before the first word |
| plates | a missing or reused start, or missing ingredients on a motion shot without a start | supply the inputs in section 7 |
| banned | a taboo word anywhere in the board | rewrite |
| todo | a placeholder left | write it |
| lead share | the lead's seconds under the target | convert inserts; do not relabel |
| budget | planned take seconds or the take count over the budget | merge or demote the weakest motion shots to a code move |
| provenance | a real picture planned as a generated take (always); with `--require-provenance`, a shot that does not say what it is, a real row with no `sourceId`, a generated or reconstructed row with no `label` | fix the row; move real pictures in code only |

It warns without failing on: a shot under 1 s outside a run, four shots in a row of one length, the same
set and framing twice in a row, the same non-cut transition twice in a row, a lead share above 85%, a real picture
planned as parallax.

Gates the script does not run, to check by reading: every sung word has a place on screen if the film sets
lyrics (`film-text/references/lyric-gate.md`). Check the hook, the set and light for each chapter and the
placement of every joke in the brief. Log a reason for each cut.

## 10. The board message and the director's notes

Run `python3 "$SKILLS/film-ideation/scripts/board_to_book.py" 06-production/board.json --fps 24`
with the actual fps. It writes `06-production/board-book.json`. Give `--lines` the line table and
`--stills` the folder of kept frames when available. Use `film-books/references/pagekit.md`,
“Decisions sit next to their pictures”, for `06-production/pages/board.html`. Validate the card data with
`python3 "$SKILLS/film-books/scripts/build_book.py" 06-production/board-book.json --check`. Put one decision at
each shot with its frame, ID, time, line, framing, action, graphic and camera moves (the script copies these;
a sung shot is marked and a paid take shows its length).
Use graded frames when available. Flag a doubtful face internally until reviewed.

Lead with the audit totals (shots, lead share, take count, seconds, dated estimate if known) and
ask for notes by ID. While waiting, do only approved work without cost. Record each note against
its ID, apply the latest instruction and rerun the audit. Reopen changed approvals. Otherwise send
the same board again only on request.

Read the criticism before ordering a new take. A complaint about two heads together needed a new
composition. Another shot needed a stronger graphic. Three consecutive dull shots needed a new beat.

## 11. One writer or several

One writer can work against an independent critic. One board took fifteen revisions against the bar
map before review. For competing proposals use `references/design-panel.md`. In either case have
one writer check continuity across the whole merged board.

## A package generator that checks itself

Worked example, films 3 and 4. Once the board is approved, one generator wrote everything downstream from constants
in one place: the continuity rules, every still prompt, the clip plan, the director's Flow cards for stills and video. This stopped hand copies drifting apart.

Its `--check` failed on, among others:

- a start frame used for two independent generations;
- an end frame that is not a one-change edit of its own start frame;
- a prompt without the closed-mouth clause where the film's rule is "nobody sings on camera";
- a mark on the wrong side for the framing (the character's left and right, stated per view);
- light running backwards through the story's day;
- a video prompt outside that project's agreed 60 to 140 words;
- a banned word (for example "young" anywhere near a person);
- a prompt that does not cite the continuity entries it depends on.

A second script proves the check: it breaks each rule in memory, one at a time (27 rules on film 4), and fails if
the check does not report it. Without that, a check that silently stopped checking looks the same as a clean
package.

When to build one: more than about forty clips, or a second film in the same world. Below that, the board, the
rules file and `check_board.py` usually suffice for this audit.
