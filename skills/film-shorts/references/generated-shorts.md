# Branch B: Shorts made with new generated footage

A Short whose picture does not exist in the film: a moment the film implies, a character beat for a sing-along, a
vertical-first take of a key image. It is made with the film's own pipeline, at a small scale, and then cut like a
Branch A Short (one continuous stretch of the film's sound, cuts on bar lines, cards held to the floor).

**(untested, Nov 2026)**: no film has generated new takes for a Short yet. Films 1, 4 and 5 used the film picture,
stills, earlier cuts, raw takes and code. Write here what the first one teaches.

Contents: 1 when · 2 who writes what · 3 the order · 4 the rows · 5 budget and the yes · 6 cutting it · 7 checks.

## 1. When it is worth it

- The film picture cannot give the Short its first second (no shot holds the character in a tall frame, or the
  moment is only implied).
- A series format needs one new image per Short (for example a canon card with a fresh pose).
- Not when a crop, a still with a slow push, or a code-made card would do: those cost nothing. Ask the director;
  the `source` column of the plan is his decision (the skill, section 3).

## 2. Claude writes every prompt

For a Branch B Short Claude writes all of it, as for the film:

- the still prompts, in the shape and attachment order of `film-stills` (place, character sheet, look sheet, props),
  handed to Codex as a stills task;
- the take prompts, written after looking at each approved still at full size, in the shape of `film-flow` (Flow)
  or `film-seedance`;
- the take plan rows with their budget (`film-motion`);
- the brief for the texts ([texts.md](texts.md)).

The books win: a still that departs from a character's bible or a prop's sheet is FIX or REDO, never "fine for a
Short". Hand and prop faults are always REDO.

## 3. The order

1. The director marks the Short `generated` in the plan and approves its idea and its number of new shots.
2. Claude adds the shots as rows of the project's `06-production/shot-inputs.json` (`film-project` owns the rows), with
   ids that cannot collide with the film's (a prefix for the Short, for example `SH03-010`; the naming is not
   recorded in any project yet) and the Short's id in each row.
3. Stills: a Codex round from `film-stills` `templates/stills-task.md` (task in `08-frames/tasks/`, stills in
   `08-frames/out/`), only for shots whose sheets passed, on the
   director's subscription with no cost limit; the director approves its scope (how many stills). Review at full
   size; verdicts PASS, FIX or REDO.
4. The take plan: a `take` object per row (`film-motion`), with the still's SHA-256 so a changed still makes its
   prompt stale. Check it with `film-motion` `scripts/check_take_plan.py`.
5. The director's yes with a number for the credits (section 5), before any take.
6. Takes: Flow cards from `film-flow` `scripts/make_flow_cards.py` (cards in `09-takes/flow/prompts/`), or Seedance rows from `film-seedance`; the
   director generates them by hand; intake and verdicts in `film-takes`.
7. The Short is cut as in Branch A and checked as every Short.

## 4. The rows

Each shot row carries the usual still fields and a `take` object (schema owned by `film-motion`): supplier, model as
the picker shows it on the day, approach (start frame only is the default; start and end frame only when the end
still is a one-change edit of the start), outputs, retries, seconds per output, the rate with the date it was read,
a ceiling, and the handle. **The generated length is at least the edit length plus the handle**, and the first two
frames of a take never open a Short.

Aspect: Flow made 16:9 takes in every project (November 2026); a 9:16 crop of a 1280x720 take is 405x720, upscaled
2.67 times to 1080x1920. Frame the still so the subject survives that window, or check on the day whether the model
offers a vertical output and record it. A vertical generation mode was not used in any project: not recorded.

In the Shorts plan the Short lists its shot ids in `shots`; `check_shorts_plan.py` fails a generated Short without
them.

## 5. Budget and the yes

- Credit-billed tools (Flow, Seedance) need the director's explicit yes with a number before the first take: the
  total credits at full retries, by supplier, from `check_take_plan.py`. Codex still rounds run on the director's
  subscription: he approves the scope, and the task carries no dollar figure.
- Rates and models are dated: film 7's Flow book used Omni Flash 1.2 at 720p, 3 credits per generated second
  (November 2026). Re-read the rate in the picker on the day.
- Small numbers: a Branch B Short usually needs one to four shots. If a Short needs more, it is a scene, and the
  director decides whether it belongs in the film instead.

## 6. Cutting it

- One continuous stretch of the film's sound (the `bed`), 28 to 34 s, cuts on bar lines, cards held to the floor,
  sung words re-set big where the Short is a sing-along: exactly as Branch A (the skill, section 4).
- Takes are conformed as the film's are (`film-conform`: 1x unless a reason is written). In film 5's packs a montage
  piece a frame or two short of its bars played slightly slower, never under 0.75x; the same floor is a fair start here.
- Generated material is labelled as the film labels it; the credit line names the tools used for the new shots
  (`film-text` owns the wording).

## 7. Checks

The checks of every Short (the skill, section 17), plus: each still passed at full size, each take's verdict is
recorded in `film-takes`, and the take plan check passes with the spend that was approved.
