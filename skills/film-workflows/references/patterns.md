# Six ways to divide the work

Use `model-split.md` section 3 for assignments. Group items that share a set, look or problem. Reserve
one agent per item for a heavy comparison such as several sung takes with sync measurements.
Measure coverage in code, log counts between stages and pass missing reports forward by name.
Mark a missing response as “no report” in the next brief. An empty reply once passed as a clean review.
Use the write permissions in `film-project/references/layout.md` section 7. For lead-owned files,
return the checked draft from scratch for the lead to file.

## A. Reviewers and a cross-checker

1. Scout the complete list. Split sung shots from silent ones so lip measurement gets time. Film 2 used
   two to five take reviewers and split a 70-shot motion audit into thirds. For a full frame review,
   film 1 used eleven groups of about 500 frames. In film 4 groups of about 30 stills or 45 takes
   per person allowed full-size checks. Reduce the group if a reviewer cannot open every pick.
2. Review at the sheet stop, after the first clips' opening frames and per batch. Use `film-stills`,
   “Review and file checks”, or `film-takes` section 2. Reviewers work only under `<scratch>/<job>/<name>/`.
   Require `review` results for takes or `auditReport` for cut defects.
3. For a take review use `templates/workflow-skeleton.json` as a JSON list of assignments. Replace
   the example with the scouted groups. Save each reply as `<group>.json` in a common results directory,
   one file per group. The lead can copy them there from the exclusive scratch directories.
   Use `film-takes` section 2 and `film-takes/scripts/check_verdicts.py` for the content and frame
   checks. Pass its output to the cross-checker. Run the first command below from this skill for group
   coverage. Run the second after step 4 on the final decision list.

```bash
python3 scripts/check_review.py "$groups" "$replies"
python3 scripts/check_review.py "$groups" "$replies" --final "$final"
```

4. Give all reports and the missing IDs to the cross-checker. Have them audit gaps from the originals,
   verify each finding and inspect risky passes. Use `templates/crosschecker-brief.md`. Even one
   disputed shot needs its neighbours and an exact range check. A frozen actor under moving rain can
   pass a whole-frame test. Check the actor's region and say what the scan missed. Recheck recovered
   reviews with the take checker. A complete set of IDs cannot clear an invalid segment.
5. Name one final file in the stage's `reviews/` or `12-notes/CHECK-vNN.md`. Record overturned verdicts
   and why earlier checks missed them. The lead confirms each REDO before listing a reroll and never
   waives a hold for time. Keep the current plate provisional where no new take passes.

`scripts/check_review.py` fails a group whose reply does not hold exactly its assigned IDs, and any ID repeated or
filed under another group. A cross-check can recover a missing ID: with `--final`, the `use` and `reroll` lists must
cover every planned ID exactly once. Coverage alone cannot certify quality.

## B. Designers and a judge

Have one person list every beat or item to place or drop. Without a common inventory, comparisons missed
different parts of the brief. Give two or three designers independent angles on the entire problem and
one reference outline with a sample of the required precision, such as zones in pixels and motion in frames.
Ask what the next stage needs while a blank screen or eyeline can still be changed cheaply.

Film 2 compared interface, typography and tracked in-world treatments. Score the proposals with
`templates/judge-brief.md`. The judge drafts one complete proposal, with conflicts and suggested choices.
Ranking alone leaves the difficult merge undone. Keep work in scratch until the director has reviewed it.
Then file the approved spec in its stage, for example `11-cut/motion/SPEC.md`. Stop before building.

## C. Writers, critic and assembler

Split entries by group. Give one writer the shared assets. Film 2 used six place groups plus one shared
writer for 30 shots. Each saves a separate JSON file in scratch. Subtract returned IDs from decided IDs
and pass gaps to the critic. Use `templates/critic-brief.md`. A complaint about inconsistent wardrobe
became actionable only with the old words and the exact replacement.

After one critique, the assembler logs accepted and rejected fixes, checks the data in a temporary file,
then gives the lead the validated data for the next `09-takes/regen-NN.json`. Use `film-takes` section 4.
Include the expected page count. If the critic failed, hold the draft in scratch marked unreviewed
and list the failure. Stop there.

## D. Build with an integrator

1. Snapshot the work. Have the integrator establish the shared interfaces and an ownership table in
   the spec. Name one owner per folder or data file. In film 2 just one tracker owned the face boxes.
2. Give each builder only its own paths, for example `src/pieces/<piece>/` or a layer under `src/vfx/`.
   Builders request shared changes in `integration_todo`. Pass earlier reports to dependent roles.
   Film 2's three tracking jobs fed four layer builders. Running the layers first would lose that evidence.
3. The integrator reviews requests, explains rejections, connects parts, runs the type, data and
   determinism checks (`film-code` section 3) and updates instructions. Get proof frames from the lead
   for any browser render. The integrator inspects the frames before review.
4. Give separate verifiers the data, picture and code checks in `templates/verifier-brief.md`.
   Run one repair pass on confirmed blockers, major issues and safe minor fixes. Skip it only if
   verification completed and found no issues. Recheck changed frames independently. Return each
   open issue with an owner. A failed verifier leaves its part unverified.

## E. Research by source

Assign one primary source per researcher. Keep private details out of requests. Each returns `research`
with claim, page, date read, quoted or inferred status and gaps. Prices, quotas and names changed
within weeks on the early films. Have a separate reader reopen doubtful claims. Return a recommended
route, runner-up and steps for each. Researchers write to scratch only. Stop for the director's choice.

## F. Notes round

Assign diagnosis, build, independent review, finishing and export to separate roles. Follow
`film-conform/references/notes-round.md` sections 1 to 6 for files and checks. Tracing a missing thumb
saved a regeneration with a punch-in. A skipped review missed uneven credit motion.
Stop when the lead has inspected the new preview. Keep motion questions open until checked in motion.
