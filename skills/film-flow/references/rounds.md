# How five rounds ran (film 2, a worked example)

A 2:31 music video, 3,624 frames at 24 fps. It started from a cut another agent had assembled from 91 Veo
takes (70 shots) and ended, after five rounds in about a day and a half, at 71 shots: 30 shots re-made or
added, 24 fixed in the edit with no new footage. The pattern to take away: **each round is smaller than the
last, changes one thing per shot, and ends in a cut the director can watch.**

## The rounds

| Round | List | What changed going in | What it taught |
|---|---|---|---|
| 1. Review | No generation. Five reviewers, a catalogue of spare takes and a lip-sync measurement over the inherited cut produced a decision per shot: keep, edit, regenerate, new. | Nothing yet. | Fix in the edit first: 16 shots were repaired in the edit with no new footage, behind a checkpoint. Only what the edit cannot fix goes on the list. |
| 2. The big round | 30 shots; 35 images (9 reference sheets first: five looks, a hand, a prop, two places; then 26 stills and last frames); 37 Veo takes came back. | A rules file (who is on screen, wardrobe word for word, blank screens, a never-list). Every still of the lead made as an edit from the face sheet, the place and the look. One book page with a card per shot. | Veo again sang too slowly: the sung shots moved to an audio-referenced model. Two walks lost the face (too small). The lens glance turned the head. A reflection became a moon. The gag insert failed. |
| 3. Fixes of causes | 5 new stills, 6 Flow re-rolls. | Stills re-framed closer (mid-thigh up); prompts name the face; the static insert's still re-made without the moon and its prompt says nothing moves; the glance softened to "only her eyes flick to the lens". | The re-framed walk held for all 192 frames. The softened glance still turned the head (four misses of four). The gag failed a third time: replaced by the still with a code push. |
| 4. Last regeneration | 4 new stills, 2 Flow re-rolls, 4 takes on the audio-referenced model. | The glance dropped entirely, with the director's approval ("she never looks into the lens"). Stills corrected by one-change edits (one microphone). A new rule in the rules file: one microphone per shot, written in the look's text. | The walk held. One shot was made both ways (Veo with no words, the other model on the song) and the review compared the routes. |
| 5. One join | 1 Flow take. | The director saw the lead frozen for the last second of a shot made with a forced last frame. A new take started on the frozen frame, joined with a 6-frame dissolve. A motion audit of every shot was started. | A forced last frame parks the take. Continue from the take's own frame, not from a still. |

## What stayed the same every round

1. **Checkpoint, then cut in.** A snapshot folder before the edit data changes; the previous cut kept under
   another name (film 2 used `…-r3.mp4`, `…-r4.mp4`; the folder standard names them
   `11-cut/out/<slug>-cut-vNN.mp4`, with the snapshot in `checkpoints/before-<change>-YYYYMMDD/`); unchanged
   shots verified identical between cuts (film-conform).
2. **New names for new things.** A re-made still is the next try (`08-frames/out/bNN/tries/<ID>-start-rNN.png`);
   takes in `09-takes/flow/out/` are never overwritten; a joined clip is a new file (`<ID>-join-vNN.mp4`).
3. **One data file, one page.** The card at the top level is the current one (`09-takes/generate-now.json`); earlier rounds sit under
   `r3`, `r4`. The page is rebuilt from the file; done ticks are keyed by shot and round (film-books).
4. **A review per batch** with a cross-checker, ending in a small file: per shot the take to use, in and out
   frames, speed and a note; per miss the reason and the exact change to the prompt or the still
   (film-takes).
5. **Stopgaps are named as stopgaps.** A shot whose re-roll is pending gets the cleanest stretch of what
   exists (for the profile walk: the 57 frames before the head turn, stretched to 61), and the note says so.

## How a re-roll is written

From the round-2 review, as a pattern:

- **Why**, in frames: "Both takes lose the still's face by source frame ~12 … framed hair to boots, her face
  is only ~65 px tall, too small for Veo to hold."
- **The prompt change**, exact: either "Replace 'X' with 'Y'" (one clause) or "Replace the prompt with
  (140 words): …" when the framing changed.
- **The still change**, if the cause is in the still: which clause of the still prompt to replace, what to
  keep (her position, the clear third for a graphic), which check to drop.
- **What does not change**: "`useFrom` is unchanged."

One clause at a time matters: when the softened glance failed too, it was clear the glance itself was the
cause, because nothing else had changed.

## When to stop

- Round 4 was declared the last regeneration before it ran. A round needs an end, or the film is never cut.
- A shot leaves the Veo list after three misses, or two for the same reason: it goes to a code move, another
  model, or the edit (SKILL.md section 9).
- The lists shrank 30, 6, 2, 1. If a round's list is not smaller than the last, the cause is upstream
  (stills, rules, the shot's idea), not in the prompts.
- Costs of trying were small per take but real in days of credits and in the director's time at the browser:
  every card run by hand is a few minutes of a person. Batch the cards, and never ask for a re-roll that a
  retrim could replace.

## What films 3 and 4 changed

- **Length per clip is planned**: 4 s where the cut is short and the action early, 8 s for holds and late actions
  (film 4: 69 and 50).
- **One take by default**, two where the stakes are high (a large face, a key beat, an end frame, a caution).
- **Five clips first**, then the rest.
- **The round's list is a file** (`templates/regen.json.tmpl`), and the page shows only that list while it exists.
- **Each added clause names what must stay fixed.** A table from film 4's review, as a pattern:

  | Fault in the takes | Clause added |
  |---|---|
  | a second remote appears | "the remote never leaves her right hand and the left stays empty on the armrest" |
  | the cassette bends | "one rigid cassette throughout" |
  | she steps off her mark | "both feet stay on the spot of the first frame" |

- **An end frame that drifts is dropped** and the clip runs start-only; a clip that keeps inventing gets one.
- **After three failed rounds the plan changes**: a start already mid-action, an end frame, another clip in the
  slot, or no clip.
- **Coverage is reported as a number** after each round (film 3: 92% of the planned seconds had a kept take after
  round 1, 98.7% after the next), with the holes and their stopgaps listed (film-takes).
