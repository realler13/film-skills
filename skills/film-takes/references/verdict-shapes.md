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

Film 6's KEEP, PARTIAL and REJECT read as USE, PART and FAIL.
A take can have several windows. See `data-files.md` sections 3 and 4 for the cut check.

## 2. A reviewer's result (one round)

Use `templates/verdict.schema.json` for each result. Validate the returned data. An illustrative example, modelled on film 2's round 4 (the issue texts are shortened and partly invented):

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
- `frames` in a segment equals the shot's film length. Set `filmFps` on the shot and
  `takeFps` on each take if the clocks differ. See `placement.md` section 1 for speed.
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

It prints `use`, `reroll` or `INVALID` per shot and exits 1 on any invalid shot, shot missing from `--shots` coverage or empty review. Its speed bands are options; the defaults are film 2's house rules
(sung 0.9 to 1.15x with anything but 1.0x flagged; other shots 0.9 to 1.3x, the upper bound
from the Claudia films' "a motion take may run up to about 1.3x"). The checks cover the supplied ids and numbers. The cross-checker inspects the picture.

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

## 6. Merging rounds

Follow `data-files.md` section 3 to convert the reviewed frames into current take seconds.
Probe each source rate with ffprobe. Previous Flow takes ran at 24 fps, even on a 30 fps cut.

## Picks and regeneration lists (films 3 and 4)

Use [PICKS.csv](../templates/PICKS.csv) for the edit. The first row per clip is the pick,
later rows are spares. Use source seconds, exclude the first two frames of exposed generated
starts and end before the first fault. Match `clip,take` to `source.clip,source.take` in
the edit data. For example, `K003,2` identifies file `K003-t02.mp4`. The verdict key is `K003-t02`.

When importing old logs, map KEEP, USABLE and REJECT to USE, PART and FAIL. REGEN-FLOW,
REDO-STILL and DROP-CLIP describe next actions. Preserve the reason and cover for a drop in
the [regeneration list](../templates/regen-N.json.tmpl).
