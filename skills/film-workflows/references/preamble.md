# Build the shared brief

Complete `templates/preamble.md` once. Keep common facts identical. Add only role-specific assignments
and write permissions at the end. Film 2 began in another film's folder. Without an explicit project
root the workers would have read the wrong instructions and used identically named old tools.

## Eight parts

1. **Scope.** Name the job and film root. If the session starts elsewhere, verify the intended project
   before working. Use resolved paths locally and project-relative paths in saved briefs.
2. **Read first.** Follow `film-project/references/layout.md` section 1. Name the relevant spec,
   current decisions, stage instructions and last review in order. Say why each matters.
3. **Inputs.** Give IDs, files, versions, dimensions, fps, frame counts, clocks and excluded material.
   For example, at 24 fps film frames [1183,1298) include 1183 and exclude 1298. Label source frames
   separately. Identify the new base and the obsolete folder to avoid checking yesterday's cut.
4. **Facts.** Include word onsets, measurements, failed frames, intentional stillness and stale data
   with owners. A take that moved until source frame 107 and then parked is a testable claim.
   Give known director decisions without telling a skeptic what to conclude.
5. **Checklist.** Name the relevant section and give observable tests. For example, count a single
   clip on the visible side, check a screen stays unobstructed for 111 frames and test a proposed
   retrim. Use `film-takes` sections 2 and 6, `film-characters` section 10 or `film-graphics` section 9.
6. **Writes.** State the stage target even if the role has scratch access only. Name any project file
   the role may change. A scratch-only instruction and permission to write the final file cannot both
   apply to the same person.
7. **Constraints.** Supply the exact applicable commands from `operations.md` and the evidence tests
   in `evidence.md`. Specify who will supply browser captures. Give the source of any applicable
   real-person rule and the project summary ID. Keep private agreements out of briefs.
8. **Return.** Select one shape in `templates/result.schema.json`. For documents require nonempty
   text with a conclusion, evidence and open questions. Include the assigned IDs even on a clean pass.

## Before launch

Read the combined text as a new worker. Use `ls` on the inputs, compare ranges to the current edit,
verify write boundaries and remove private details. Save the exact assignment for recovery.
Use the worker name for the scratch directory, report label and progress display.
