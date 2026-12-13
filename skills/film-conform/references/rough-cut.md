# Rough cut, labelled review and notes

## 1. Review size and timing

Start with a playable 1280×720 review. A quick whole cut exposes missing story beats while they are
cheap to change. Keep original media. A code-only film reviewed at 1080p and rendered natively at 4K.
A mixed cut used 720p takes at 24 fps in a 1080p, 30 fps review. Record exceptions in `DECISIONS.md`.
For Seedance, 720p is the default and 1080p is cashback only (checked 12 Dec 2026).

For Omni Flash 1.2 at 720p the November flat rate misses the higher cost after 10 s (checked 12 Dec 2026).
Use film-flow `references/flow-facts.md`, “Credits”, and film-director section 4 before budgeting.

## 2. The edit file

Account for every slot in master order, including explicit gaps. Start `11-cut/edit-decisions.json`
from [the template](../templates/edit-decisions.json.tmpl). If a plan script generates it, edit the plan.
Record film, cut, version, export, fps, size, master path and SHA-256, duration, frames, measured grid,
optional stems, archive and open tables. Keep version notes newest first, naming the round answered.

Number segments from 1. Supply `in` and exclusive `out` in master seconds, section, `cutIn`, lyric as sung,
reason including the note id, and one source. Tile the master with no gaps or overlaps after [rounding](clocks.md).

| Source kind | Fields and use |
|---|---|
| `take` | `file`, `clip`, `take`, source `in`, `out` in seconds and `speed`. Give the reason for the window. |
| `freeze` | `file`, `clip`, `take`, `at` in seconds. Check the actual held frame. |
| `archive` | `archive` id, `in`, `out`, optional `drawCredit` and `creditAt`. Link file, source id and credit in the archive table. |
| `code` | `piece`, `version`, `file` and `in`. Record an optional fallback and resolve it to an existing source before checking. |
| `slate` | `open` id. State what is missing. Dark brown (#12110E in film 4) distinguished a gap from lost picture. |
| `black` | Name the deliberate beat and what will fill it. |

For a crop use `rect: [x,y,w,h]` in source pixels. A 942×530 window avoided a sliding object at
the cost of a softer 1.36× enlargement. Keep credit text clear of existing graphics. Use `label` to
override a misleading review id. Keep `stillSha256` and `codeVersion` where available.

### Validate the timeline

Use the shell variables from film-conform. Omit the picks argument only for a cut with no takes.

```bash
checks=("$edit" --root . --grid 03-review/analysis/beats.json --picks 09-takes/PICKS.csv)
python3 "$conform/check_edit.py" "${checks[@]}"
python3 "$SKILLS/film-takes/scripts/check_windows.py" 09-takes/verdicts.json "$edit"
```

- `--root .` checks files and compares the master hash **when supplied**. Keep the hash in the edit.
  Check the reported number of take windows. Film-takes section 3 owns verdicts and continuous windows.
  `outsideWindow` records why the picks check was bypassed. It cannot override a verdict or a lock.
- Grid `beats` and `cues` are in master seconds. For a graphics beat file convert the film frames first
  using “Beats and levels” in film-text `references/word-clock.md`. Snap to director cues, beats
  or half-beats. The default tolerance is 0.021 s. One slowing tail needed hand measurements.
  Mark intentional exceptions `cutIn: "free"` and explain “free” or “off the grid” in `reason`.
  The checker warns when that explanation is missing.
- Default speed range for takes, archive and code is 0.8 to 1.25. Write “speed” or the actual `1.1x`
  value in the reason for a change. Set agreed bounds with `--speeds LOW HIGH`. The take out check
  allows 0.06 s from `source.in + frames × speed / fps`. A rect must match aspect within 1%.
  Verify the crop fits the actual media and check source lengths separately.

### Render a mixed cut

Use a project renderer for this schema. `render_cut.py` reads the separate shots-and-plates form.

1. Apply the rect before scaling. Box real footage or use an agreed crop without stretching. Convert
   to BT.709 limited. Use the film's frame rate and exact rounded segment counts.
2. Encode and count each part. Two films limited this to three at once. Join with a concat list
   using exact durations and check every packet time as in [clocks](clocks.md).
3. Copy picture and add the untouched master as AAC in a second pass (256k or 320k in prior cuts).
   List approved effects stems with time and gain. One mix used `alimiter` at 0.98.
4. Check codec, size, decoded frames, audio rate and channels. For those AAC reviews compare decoded
   length within two AAC blocks (2048 samples) of the master. Check the actual start and tail.

## 3. The labelled cut

A rejected look once cost a whole build. Show a silent labelled 20 to 40 s excerpt from the edit
first, then the whole cut with sound. Name rough screens and other stand-ins. For an excerpt add
`--offset-frames F` with the film frame of its first picture. Use the same labels on graphics previews.

```bash
python3 "$conform/label_cut.py" --lines "$edit"
python3 "$conform/label_cut.py" "11-cut/out/$slug-rough-v01.mp4" "$edit" "11-cut/out/$slug-rough-v01-labelled.mp4"
```

FFmpeg needs drawtext and either `fc-match` or `--font FILE`. Check segment, source id and window,
speed, section, current lyric, master time and film frame. A note about a moving hand then points to
one source range. Use clean picture for tracking, base frames, finishing and upload.

## 4. Version names

See [revisions](revisions.md#names). An early build error once consumed an export name.
Inspect a scratch build first and publish to a free name only.

## 5. Reuse

`check_edit.py` warns above three appearances of a file or two uses of the same source moment.
A repeated gesture drew a director note even though the timeline passed. Inspect warnings in context.
Keep the table for review with `--reuse-json`.

## 6. iterations.json

After a checked version build, record its inputs for the review page.

```bash
python3 "$conform/check_edit.py" "${checks[@]}" --reuse-json 12-notes/reuse-v01.json --iterations 12-notes/iterations.json
```

The [history](../templates/iterations.json.tmpl) appends version, export, date, edit hash, segment
sources, file hashes and available still hashes or code versions. Identical version and edit hash
add nothing. Changing media under the same name can escape that comparison. Freeze it separately.

## 7. The notes loop as data

Use [notes round](notes-round.md) for watched and answering versions, clicks, diagnosis and corrections.

## 8. Hand-offs

- Give film-code section 3 the slot, dimensions, fps and piece id. Require the version and repeatability check.
- Give film-books section 3 both videos, the response, history and reuse data for each review.
- At C8 pass clean picture, edit, base frames, graphics register and post notes to film-graphics section 0.
- At C10 give film-finish section 1 the same frozen edit and approved frame count.
