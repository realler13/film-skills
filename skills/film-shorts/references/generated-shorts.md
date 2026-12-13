# Branch B. Requested new shots

Untested on a Shorts release in November 2026. Try a crop, a kept still with a slow push or a code card first.
A new shot makes sense when the opening needs an unseen action or pose. Ask the director for the idea and
number of shots, usually one to four. If it needs more, ask whether the scene belongs in the film.

## 1. Prepare the stills

1. Add rows to `06-production/shot-inputs.json` (`film-project`). Use unique ids such as `SH03-010`,
   include the Short id and list them in `shots` in the Shorts plan so the checker can trace the picture.
2. Use `film-stills`, “Before the first card” and “Run the stills stages”, for approvals, attachment order and cards.
3. The director makes images in Flow with Nano Banana 3 (checked 12 Dec 2026). Follow `film-stills`, “Review
   and file checks”, before motion. A bad hand or prop persists through a take. The books win: a still that
   departs from a bible or a prop sheet is FIX or REDO, never "fine for a Short".
4. Check framing before spending. A 9:16 crop of a 1280x720 take is 405x720, enlarged 2.67 times.
   Flow supports both aspects (checked 12 Dec 2026). See `film-flow/references/flow-facts.md`, Modes.

## 2. Cost the motion

After looking at each approved still, write its prompt and `take` row per `film-motion` section 2.
Include the still's SHA-256 so a replacement invalidates its prompt. Include the approach, supplier,
picker model, outputs, retries, seconds, dated rate, ceiling and handle. Allow at least edit length plus
handle. Use a start frame alone unless the end is a one-change edit. Run `film-motion/scripts/check_take_plan.py`.

Studio settings (checked 12 Dec 2026) are Omni in Flow (Flash 1.2 or the current picker model) and
Seedance at 720p, with 1080p only on cashback. Price every output using `film-flow/references/flow-facts.md`,
Credits (checked 12 Dec 2026). A flat rate undercounts outputs longer than ten seconds. Confirm the picker quote.
Follow any active studio hold and the approval steps in `film-director/references/spending.md`. Ask separately
for each supplier's ceiling with retries. Higgsfield video requires the director to request and approve
each job, model, length and cost.

## 3. Make and cut the takes

Use `film-flow` sections 3 and 4 or `film-seedance` section 3 for the director's run. Use `film-takes` sections 1 and 2 for intake
and verdicts. Keep failures in logs. Check the final take plan against the approved ceiling.
Conform kept takes per `film-conform` section 3. For a short montage piece use [render-vertical.md](render-vertical.md),
section 8. Follow the main skill's sections 4 to 7, naming the tools
actually used in the disclosure and credits (`film-text`).
