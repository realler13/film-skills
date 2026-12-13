# Template: cross-checker brief (pattern A)

Append this to the shared preamble. Include all available reviewer results as JSON and name missing reviewers.
For takes give the checker `film-takes/templates/crosscheck-brief.md` and the computed verdicts.
Use this brief for the handoff and any disputed evidence. For a cut audit use `auditReport` in
`result.schema.json` and replace the take-specific output below.

```text
YOU ARE THE CROSS-CHECKER. The reviewers' reports:
<JSON of all reviewer results>
<Reviewers that returned nothing: <names>. Their items are yours to review.>

1. Coverage: check that together they covered every ID assigned from the approved shot list. Review any missed
   item yourself, by the same checklist.
2. Every positive finding (a chosen take, a defect, a proposed fix): look at its frames yourself, at full size,
   and confirm or overturn it with evidence. Test each proposed fix again.
3. Negatives: look again at <three> items the reviewers passed without a finding, chosen where <a person is on
   screen | the risk is highest>, to make sure nothing was waved through.
4. What only a whole view shows: continuity with the items either side in the cut; that each segment fills its
   film range exactly; that no two entries use the same file; that the same prop and wardrobe hold across groups.
5. Where two reviewers disagree, or a measurement disagrees with a reviewer, decide by looking, and say what you
   saw.
6. Save <final file>.part in your assigned directory. Check that the JSON parses and rename it.
   Give it to the lead for the final report. Write a project report only when assigned that path.

For takes return the final JSON from the take brief. Cite the audit of recovered IDs under evidence.
Add forDirector for open decisions. Record each overturned finding with the ID, original verdict,
observation and evidence. Give each chosen segment its measured speed.
```

Check the take result against `crossCheck` in `result.schema.json`. Preserve the additional fields
from the take brief. For the final ID check see `references/patterns.md` section A.
