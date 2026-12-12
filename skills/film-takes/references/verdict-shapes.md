# Verdict shapes

Every review returns data, never prose. Three shapes are used; all count frames from 0 and
write ranges as [in, out) with out exclusive.

## 1. A take's verdict (the takes log)

| Verdict | Means | Carries |
|---|---|---|
| `USE` | usable | the usable window |
| `PART` | usable only inside its window | the window, the issue, what goes wrong after it and when |
| `ALT` | a usable alternate to the chosen take | the window and its trade-off |
| `FAIL` | no usable window | the issue, with frames |

USE, PART and ALT with a window in the take's own time are the Claudia films' takes log
(their examples: "USE 0.0–4.3: bullet-time orbit; 4.5–5 = a cut to a top view (never
use)"; "PART 0.0–1.3: from about 2 s the car turns into another car"; "ALT 0.0–1.5: a cut
at 1.6 to a generic head-on (use take 2)"). A take may have more than one window. FAIL is
this skill's addition, so that a rejected take is recorded with its reason. Film 2 used
`usable | flawed | fails`; read those as USE, PART or ALT, and FAIL.

Rules:
- The window ends before the first wrong frame: a cut, a drifted face, invented set,
  lettering, an open mouth where it must be shut.
- Write down what goes wrong after the window, and when, so nobody stretches it later.
- Never include the take's first two frames.
- Windows are enforced: the edit draws only inside them. `check_verdicts.py` checks the
  chosen segment against the window; film-conform's data should keep the window beside the
  take.

## 2. A reviewer's result (one round)

`templates/verdict.schema.json` is the schema; give it to the agent call as the enforced
result shape. An illustrative example, modelled on film 2's round 4 (the issue texts are shortened and partly invented):

```json
{"reviewer": "walks",
 "shots": [{
   "id": "20", "film": [735, 796], "sung": false,
   "takes": [
     {"take": "Woman_walking_26d5bc78.mp4", "verdict": "USE", "window": [[2, 192]],
      "issues": [{"what": "In profile the streak shows only as an edge; faint later.",
                  "frames": "src 120-140", "kind": "character", "severity": "minor"}]},
     {"take": "Woman_walking_ef570fce.mp4", "verdict": "FAIL",
      "issues": [{"what": "Head turns to the lens and the face changes.",
                  "frames": "src 31-60", "kind": "character", "severity": "blocker"}]}],
   "chosen": "Woman_walking_26d5bc78.mp4",
   "segment": {"inFrame": 24, "outFrame": 85, "frames": 61, "speed": 1.0},
   "reroll": null,
   "notes": "Film = src + 711, so film 735 is src 24 and film 795 is src 84."}],
 "continuity": [{"between": "19-20", "note": "Same racks and light; she is 6% smaller."}]}
```

The fields that make it checkable:
- `frames` in a segment equals the shot's film length; `speed` = (outFrame - inFrame) / frames.
- Every issue has `frames` with a number in it.
- A re-roll quotes the exact change: the text to replace in the video prompt or the still
  prompt, and the replacement. "Make her more consistent" is not a change. (Writing the new
  prompt belongs to film-flow, film-seedance and film-stills; the review only says what must
  change and why.)
- `notes` gives the frame mapping in one line ("film = src + 711").
- `provenance` on a take (`generated`, `reconstructed`, `archive`, `shot`) is optional in a
  film of generated takes of a fictional character, and required as soon as real people or
  archive material are involved: the label on screen or in the credits is made from it
  (film-text), and a generated take is never recorded as `archive`.

## 3. The verdict is computed in code

```bash
python3 scripts/check_verdicts.py 09-takes/reviews/r03-walks.json 09-takes/reviews/r03-sung.json --shots 20 47 48 \
        --out 09-takes/reviews/r03-computed.json
```

It prints `use`, `reroll` or `INVALID` per shot and exits 1 on any invalid shot, uncovered
shot or empty review. Its speed bands are options; the defaults are film 2's house rules
(sung 0.9 to 1.15x with anything but 1.0x flagged; other shots 0.9 to 1.3x, the upper bound
from the Claudia films' "a motion take may run up to about 1.3x"). It proves a review is
complete and consistent. Whether it is right is the cross-checker's job, by looking.

## 4. The cross-checker's final list (the project's review file)

```json
{"use":    [{"id": "20", "take": "...", "inFrame": 24, "outFrame": 85, "frames": 61, "speed": 1,
             "note": "Confirmed at full size at src 24, 54, 84. Film = src + 711."}],
 "reroll": [{"id": "05", "why": "Both takes lose the still's face by src 12; the face is 65 px tall.",
             "promptChange": "Replace '...' with '...'",
             "stillChange": "Re-make as a medium-full shot; replace '...' with '...'"}],
 "sung":   {"placed": ["22", "25"], "needAnotherRoute": ["50", "51"],
            "summary": "Single hooks land within 3 frames at 0.91-1.14x; the fast line does not."},
 "alternates": {"03": [{"take": "...", "inFrame": 16, "outFrame": 61, "speed": 1, "note": "4 frames earlier: eyes on the lens before the glance."}]},
 "missing": ["33a"],
 "warnings": ["A real logo on the van in shot 11, src 40-60: for the director."]}
```

Keep one such file per round in the project (`09-takes/reviews/r02-takes.json`, `r03-takes.json`), with the
reviews kept under a `reviews` key and a dated `applied` line once the round is cut in.
Evidence (extracted frames, strips) stays in scratch; copy into the project only what a
later session will need.

## 5. An inherited cut (per shot)

```json
{"id": "28", "verdict": "regenerate", "severity": "blocker",
 "issues": [{"what": "The tap should open the gate; the barrier swings shut and mist puffs out.",
             "where": "film 1165-1182 / take frames 48-56", "kind": "story"}],
 "still_ok": false, "fix": "New still with the right sleeve; the gate opens on the tap.",
 "confidence": "high"}
```

Verdicts: `keep`, `fix-in-edit` (say exactly how: take and source frames), `regenerate`
(say whether the still must change too), `new-footage`. Severity: `blocker`, `noticeable`,
`minor`, `none`. Kinds: `story`, `continuity`, `character`, `people`, `artifact`, `edit`,
`sync`. Then a second array of notes across shot boundaries: `{"between": "28-29", "note"}`.
See `inherited-cut.md`.

## 6. The project's verdict file (film 6)

The per-round shapes above are merged into one current file, `verdicts.json`, keyed by take name,
with the clean seconds of each take as `windows` in the take's own seconds
(`templates/take-verdicts.json.tmpl`). Film 6 wrote KEEP, PARTIAL and REJECT; read them as USE,
PART and FAIL. `scripts/check_windows.py` stops a cut build when a segment reaches outside them.
Frames convert to seconds at the take's own fps (the Flow takes of films 1, 2 and 6 were 24 fps; check each with
ffprobe). Full rules: `data-files.md` section 3.

## Picks and regeneration lists (films 3 and 4)

A hand-run film with one clip per still does not need the per-shot JSON for every take. Two flat files carried the
same decisions: `PICKS.csv` (`templates/PICKS.csv`; the first row per clip is the pick, later rows are spares, in
and out in take seconds) and a regeneration list per round (`templates/regen-N.json.tmpl`; film-takes writes it, film-flow reads it). Film 3's
`VERDICTS.csv` used KEEP, USABLE, REJECT, REGEN-FLOW, REDO-STILL and DROP-CLIP. See `references/strict-review.md`.
