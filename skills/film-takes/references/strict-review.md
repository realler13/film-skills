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
> canon. In a take: no morphing, no popping objects, no changing faces, no extra people or hands, mouths at rest except on the intended words or action.
> "Fine for video" is not a verdict.

## 2. Who reads what

- Four reviewers (by scene or batch) for a film of about 120 clips. None made the stills or wrote the prompts.
- Each reads every start and end still of their group at full size, with their own crops of each hand, ring, clip
  and prop; then every take as frames: a strip for the whole take and full-size frames around each action and at
  the planned in and out points.
- Reviewers read takes as frames and never play them: a played take hides a two-frame third hand. Stutter
  shows in a difference scan (`film-motion` section 6). The lead and the director watch motion at the edit.
- The maker's log and earlier reviews are read after the reviewer's own look, and are not evidence.

## 3. The merged file

One file, written by the lead after a second look at every still the reviewers disagreed on:

1. **Coverage and decisions needed** first. Follow with counts of stills to redo, clips to generate (how many wait for a still, how many can run now), clips
   kept, clips with no take, the director's call.
2. **The director's rejected stills**, each with what is wrong and **why it passed before** (which review, which
   line, what it looked at instead). This is the part that changes the next film.
3. **Why these passed: the honest answer**, as numbered causes (see the opening of `film-stills/references/hands-and-props.md`).
4. **Every clip**: the pick with its seconds, or the reason there is none.
5. **Where this file overrules a reviewer**, each with the frame that decides it.
6. **What changes in the prompts** of the clips to run again: a table of fault and the clause added. Each clause
   names what must stay fixed.
7. **The director's call**: small faults in kept takes, each with the cost of fixing it.
8. **Method and limits**: how it was read, and what was not checked ("a kept window was not checked frame by frame
   in every case, so watch each pick once at the edit").

## 4. The files it writes

Keep the merged findings in `09-takes/reviews/TAKES-rNN.md` and the cross-checker's
decisions in `09-takes/reviews/rNN-takes.json`. For the current verdicts and retries
use `data-files.md` sections 3 to 5. For picks see `verdict-shapes.md`, “Picks and regeneration lists”.
Group still repairs in film order for `film-stills/references/rounds.md` section 2 (wording: `edits.md` section 4).

## 5. Coverage

Report seconds, not clips:

- seconds of generated picture the plan needs;
- seconds covered by a kept take inside its window;
- short windows: picks whose usable window is shorter than their slot, with the stopgap;
- the holes: where, how long, and the stopgap in hand (a spare, a neighbour running long, a still with a code
  move).

Film 3 went from 92% after round 1 to 98.7% after the next, with five holes named. Show an uncovered slot with a labelled placeholder or a kept spare.

## 6. When a clip keeps failing

| After | Do |
|---|---|
| one failed take | use a second approved output if the fault appears random |
| a round failed for one reason | one clause added, naming what stays fixed |
| a second round failed the same way | look at the start frame again: is the fault invited there? |
| three rounds | change the plan: a start frame already mid-action; an end frame to land on; another clip covering the slot; drop the idea |

The director decides whether to change the plan. Bring the options with what each costs.
