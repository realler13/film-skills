# Writing the build brief

Fill [the template](../templates/codex-build-brief.md). The project layout calls it
`06-production/tasks/CODEX-BUILD-BRIEF.md` regardless of the builder. Use `CODEX-BUILD-BRIEF-passNN.md`
beside it for later passes. Give each builder exclusive source paths and use `film-workflows` section 12
for the handoff. Name the lead for browser work (`film-code` section 1).

## Build order

Each step has an acceptance check in the brief. Film 5 exposed mistakes before they spread across 66 shots.

1. **Measure the clock.** Paste the expected shot table and counts. Check the parsed timeline against them.
   A beat tracker once counted from the wrong downbeat. Confirm the bar phase against the recording.
2. **Render the skeleton.** Show a coloured card with set, shot ID, title and time for every missing shot.
   Check five named frames plus full duration, rate, count and audio start. Film 5 could render all
   4,941 frames before any set existed.
3. **Test the hardest section.** Pick a sequence with the most dependencies. A chorus needed every lead,
   the band, a prop handoff and a reverse angle. Specify what must appear at each acceptance frame.
   Compare forward and reverse renders, then rebuild the whole timeline with that sequence.
4. **Build in order.** After each set check the start and middle of each new shot and rerun timeline and
   whole-film checks. A working shot can still be one frame late in the cut.

## Later passes

Use new IDs for additions. A `base` field can derive a variant without changing tables read by earlier IDs.
Hash proof frames of existing clips before and after. A shared mesh change can silently alter an approved shot.
Name the existing look and files to match and prohibit new logos. Specify contact distances in millimetres
(nothing floats unless the shot is about it, checked in the per-frame geometry audit),
head and tail handles and the first action frame relative to the master cue. Require the actual frame and
reason for any change. Prioritise the clips the cut is waiting for. Show the poster and start, middle and
last frames for each addition, with a full-size check of anything that must read. From the second pass on the
builder adds a section per pass to its own notes file.
