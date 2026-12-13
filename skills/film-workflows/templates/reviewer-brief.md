# Template: reviewer brief (pattern A)

Appended to the shared preamble for each reviewer. The checklist itself comes from the stage's skill (`film-takes` sections 2 and 6, `film-characters` section 10 or `film-graphics` section 9).

```text
YOUR NAME: <group name>. YOUR ITEMS: <shot ids or film range [in, out)>.
<Known for your group: <what is already being fixed; what to skip and why>.>

For each item:
1. Open its sheet, then extract full-size frames for every pick and doubtful region into <scratch>/<job>/<your name>/.
2. Judge it on the checklist above, item by item. For each fault give what it is and the frames.
3. <For takes: compare every take of the shot, and the plate it would replace. Choose one, or none.>
4. <For sung or spoken shots: measure as the checklist says, and give the segment: in-frame, out-frame, frames it
   fills, speed. Say what the measurement was.>
5. <For a fault: propose the least costly fix that works, and test it (measure the new range; name the other
   take).>
Separate faults (must be fixed) from choices (for the director).
List every item you checked, including those with no finding.

Return JSON only. Cite your frames and measurements in evidence. List open decisions in forDirector.
```

For takes use `film-takes/templates/review-brief.md` and its `film-takes/templates/verdict.schema.json`.
The `review` entry in `result.schema.json` references that file and adds the two arrays above.
If a runner cannot follow relative schema links, supply the take schema directly and check the arrays
separately. An earlier list of verdict words failed the take checker.

For a cut audit use `auditReport` in `result.schema.json`. List all inspected shots under `shotsChecked`
and provide one finding per defect, including severity and a tested fix.
