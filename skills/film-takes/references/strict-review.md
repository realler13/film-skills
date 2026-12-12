# The strict review of every take

An independent review of all the takes of a batch, read as frames, by a standard written down before anyone looks.
It replaces "the maker says they are fine" and "the first frame matches".

Worked example, film 4: the director rejected ten start frames at sight after reviews had passed them. Four
reviewers then read every start and end still and all 186 takes. The merged file sent 30 stills back, listed 42
clips to generate again (26 waiting for a new still, 16 runnable at once), kept 76 clips with their take and
seconds, and put 7 small faults on a list for the director.

## 1. The standard, at the top of the brief and of the merged file

Write it for the film; this is the shape.

> Five plausible fingers in a pose a real hand can make; hands that belong to a body in frame; the natural gesture
> for the action; each worn mark exactly as its continuity entry; every prop as its sheet; the character as the
> canon. In a take: no morphing, no popping objects, no changing faces, no extra people or hands, mouths closed.
> "Fine for video" is not a verdict.

## 2. Who reads what

- Four reviewers (by scene or batch) for a film of about 120 clips. None made the stills or wrote the prompts.
- Each reads every start and end still of their group at full size, with their own crops of each hand, ring, clip
  and prop; then every take as frames: a strip for the whole take and full-size frames around each action and at
  the planned in and out points.
- Takes are read, never played, by reviewers: a played take hides a two-frame third hand. The lead and the director
  watch motion later, at the edit.
- The maker's log and earlier reviews are read after the reviewer's own look, and are not evidence.

## 3. The merged file

One file, written by the lead after a second look at every still the reviewers disagreed on:

1. **Counts** first: stills to redo, clips to generate (how many wait for a still, how many can run now), clips
   kept, clips with no take, the director's call.
2. **The director's rejected stills**, each with what is wrong and **why it passed before** (which review, which
   line, what it looked at instead). This is the part that changes the next film.
3. **Why these passed: the honest answer**, as numbered causes (see `film-stills`, `references/hands-and-props.md`).
4. **Every clip**: the pick with its seconds, or the reason there is none.
5. **Where this file overrules a reviewer**, each with the frame that decides it.
6. **What changes in the prompts** of the clips to run again: a table of fault and the clause added. Each clause
   names what must stay fixed.
7. **The director's call**: small faults in kept takes, each with the cost of fixing it.
8. **Method and limits**: how it was read, and what was not checked ("a kept window was not checked frame by frame
   in every case, so watch each pick once at the edit").

## 4. The files it writes

| File | Shape | Read by |
|---|---|---|
| `09-takes/PICKS.csv` | `clip,take,in,out,note`; in and out in the take's own seconds, out exclusive; the first row per clip is the pick, later rows spares | the edit (`film-conform`), the generate-now page (clips with a pick are collapsed) |
| `09-takes/regen-NN.json` | per clip `reason`, `why`, `add`, `wait`, `takes`, `length`, and the `note` or `verdict` it cites (`templates/regen-N.json.tmpl`; film-takes is its only writer) | film-flow's cards and `09-takes/generate-now.json`, which film-books renders |
| `09-takes/verdicts.json` | per take: verdict, clean `windows` in take seconds, why, faults (`templates/take-verdicts.json.tmpl`) | film-conform's build (`scripts/check_windows.py`), the review page |
| a stills paste | one text block for the stills agent (`film-stills`, `templates/round-paste.txt`) | the stills agent |
| `09-takes/reviews/TAKES-rNN.md` | the merged file above | the director, the next session |

Film 3 used a fuller vocabulary in a `VERDICTS.csv` (one row per take with the seconds to use): KEEP, USABLE,
REJECT, REGEN-FLOW (a new take from the same still), REDO-STILL (the still is at fault), DROP-CLIP (the idea goes);
plus `ACTIONS.csv` (what to do per clip) and `MATCH.csv` (intake). Either works; map them to this skill's USE, PART,
ALT and FAIL when the JSON check is used.

## 5. Coverage

Report seconds, not clips:

- seconds of generated picture the plan needs;
- seconds covered by a kept take inside its window;
- the holes: where, how long, and the stopgap in hand (a spare, a neighbour running long, a still with a code
  move).

Film 3 went from 92% after round 1 to 98.7% after the next, with five holes named. The film can be cut and shown at
any coverage if the holes are named.

## 6. When a clip keeps failing

| After | Do |
|---|---|
| one failed take | a second take, same prompt (chance) |
| a round failed for one reason | one clause added, naming what stays fixed |
| a second round failed the same way | look at the start frame again: is the fault invited there? |
| three rounds | change the plan: a start frame already mid-action; an end frame to land on; another clip covering the slot; drop the idea |

The change of plan is the director's decision. Bring the options with what each costs.
