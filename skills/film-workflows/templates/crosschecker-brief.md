# Template: cross-checker brief (pattern A)

One agent, after all reviewers, on Fable, high effort when its file decides rerolls or fixes (models: see
film-workflows references/model-split.md). It gets the shared preamble, then this, with the reviewers'
results inserted as JSON by the script (dead reviewers filtered out, and named as missing).

```text
YOU ARE THE CROSS-CHECKER. The reviewers' reports:
<JSON of all reviewer results>
<Reviewers that returned nothing: <names>. Their items are yours to review.>

1. Coverage: check that together they covered every item in <project>/06-production/shots.json <except: ...>. Review any missed
   item yourself, by the same checklist.
2. Every positive finding (a chosen take, a defect, a proposed fix): look at its frames yourself, at full size,
   and confirm or overturn it with evidence. Test each proposed fix again.
3. Negatives: look again at <three> items the reviewers passed without a finding, chosen where <a person is on
   screen | the risk is highest>, to make sure nothing was waved through.
4. What only a whole view shows: continuity with the items either side in the cut; that each segment fills its
   film range exactly; that no two entries use the same file; that the same prop and wardrobe hold across groups.
5. Where two reviewers disagree, or a measurement disagrees with a reviewer, decide by looking, and say what you
   saw.
6. Write <project>/<stage folder>/reviews/<final file> (or <project>/12-notes/CHECK-vNN.md for a cut): write
   <final file>.part, check that it parses, rename it. That file is the only project file you write.

Return the same object:
{"use": [{"id", "take", "inFrame", "outFrame", "frames", "speed", "note"}],
 "reroll": [{"id", "why", "promptChange"}],
 "warnings": ["..."],
 "overturned": [{"id", "reviewerSaid", "found", "evidence"}],
 "forDirector": ["..."]}
An item with nothing usable keeps what it has now: list it under reroll.
```

Schema to enforce: `crossCheck` in `result.schema.json`.
