# Template: reviewer brief (pattern A)

Appended to the shared preamble for each reviewer. The checklist itself comes from the stage's skill (`film-takes`
for takes and sync, `film-characters` for identity, `film-graphics` for graphics over picture).

```text
YOUR NAME: <group name>. YOUR ITEMS: <shot ids or film range [in, out)>.
<Known for your group: <what is already being fixed; what to skip and why>.>

For each item:
1. Open its sheet, then extract full-size frames where anything looks doubtful, into <scratch>/<job>/<your name>/.
2. Judge it on the checklist above, item by item. For each fault give what it is and the frames.
3. <For takes: compare every take of the shot, and the plate it would replace. Choose one, or none.>
4. <For sung or spoken shots: measure as the checklist says, and give the segment: in-frame, out-frame, frames it
   fills, speed. Say what the measurement was.>
5. <For a fault: propose the least costly fix that works, and test it (measure the new range; name the other
   take).>
Separate faults (must be fixed) from choices (for the director).
List every item you checked, including those with no finding.

Return JSON only:
{"shots": [{"id", "film": [in, out],
            "takes": [{"take", "verdict": "usable|flawed|fails", "issues": [{"what", "frames"}]}],
            "chosen": "<take or null>",
            "segment": {"inFrame", "outFrame", "frames", "speed"},
            "reroll": null or {"why", "promptChange"},
            "notes": "..."}],
 "forDirector": ["..."]}
```

Schema to enforce: `review` in `result.schema.json`. For an audit of a finished cut use `auditReport` there
instead (one finding per defect, with severity and a tested fix).
