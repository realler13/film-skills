# The lip-sync checkpoint

## 1. What the lag measured

Film 8 had 107 s of singing in 24 takes. Several weak correlations, frame warnings and cover edits
left 3.4 s in the cut. In Kdenlive the director kept 19 takes for 60.9 s and hid five. A loose middle
can still leave three useful seconds. A poor score alone is no verdict.

The saved timeline showed a median slide of **+17 film frames** at 30 fps, range −98 to +121.
For 14 of 19 keeps the first layout used a wet window that started 15 to 17 frames before the dry
window sent to the supplier. On the same clock typical differences were +3 to +10 frames. One −100
was a move to an earlier repeat. **Do not apply +17 to another round.** Compare the exact submitted
window and the same occurrence of each phrase before interpreting the sign or size of a correction.

## 2. Who places the takes

Use film-takes sections 5 and 6 for measurement and the lip table. Normally give the director the master
WAV, dry stem waveform and one full-length track per runnable take before cutting around the singing.
Use Kdenlive for dragging, trimming and hiding tracks. For the optional pick page use film-books
section 3 for screening and the lead review. Log every omission, seconds
lost and reason, including failed takes. Compare the kept singing time with the cut to catch silent losses.

The director can explicitly request one lip review on the assembled cut. Record that scope and mark
the lead's placements **pending**. Keep existing director placements locked. A new defect or window conflict
is a decision to raise, never permission to remove, trim, replace or retime a lock. Resolve the verdict
with film-takes section 3 before rendering. A pending arrangement cannot stand in for a director readback.

## 3. The takes file

Write `11-cut/lipsync-r01-takes.json` from the actual job windows, relative to the film root.
Here master sample zero is film frame zero. The editor needs a positive whole film rate.

```json
{
  "fps": 30, "frames": 5460, "width": 1280, "height": 720,
  "master": "01-song/media/master.wav", "vocal": "01-song/out/stems/vocals.wav",
  "cut": "11-cut/out/example-rough-v05.mp4",
  "takes": [
    {"take": "S140-t01", "shot": "S140", "file": "09-takes/seedance/out/S140-t01.mp4",
     "w0": 41.25, "lag": -0.458, "slot": [1230, 1290],
     "r": 0.32, "section": "Chorus 1", "action": "sings at the window",
     "verdict": "PART", "reason": "first phrase clean", "usedSeconds": 0.0, "recommend": "keep"}
  ]
}
```

- `w0` is the start of the submitted audio in master seconds. Positive `lag` means mouth late.
  `start = round(fps × (w0 - lag)) + offset` places take frame zero. The script uses Python rounding.
  Supply an integer `start` instead of the pair for a known placement. `--offset` shifts **all** starts.
- Use unique ids and files. Readback identifies clips by file. FFprobe fills source `fps` and `frames`
  if absent. `slot` sets a film-frame guide and `cut` adds context underneath. Check warnings for takes that
  the editor may clip at the master boundary. Fields from `r` onward are for the pick page.
  The `recommend` field suggests `keep` or `drop`. Only the director decides.
- For `trimIn` and exclusive `trimOut` in take frames, convert each to
  `start + ceil(trim × fps / takeFps)`. The timeline and readback represent 1× playback.

For the optional page, convert the corrected film-takes word table to a flat list in master seconds.
Set `master_start` to the film time of master sample zero. A film opener would otherwise shift every word.

```bash
master_start=0
python3 - "$master_start" "$scratch/pick-words.json" <<'PY'
import json, sys
from pathlib import Path
table = json.loads(Path("03-review/analysis/words.json").read_text(encoding="utf-8"))
words = [w for line in table["lines"] for w in line["words"]]
if not words or any(w["onset"] is None for w in words):
    raise SystemExit("Check missing words before making the pick page")
rows = [{"word": w["w"], "start": w["onset"] - float(sys.argv[1])} for w in words]
with open(sys.argv[2], "x", encoding="utf-8") as out:
    json.dump(rows, out, ensure_ascii=False)
PY
```

Pass `"$scratch/pick-words.json"` to `--words`. Check one repeated line against the master.

## 4. Build, check and read back

Use the variables from film-conform. Change the round for each new layout.

```bash
round=11-cut/lipsync-r01
build=("$round-takes.json" --root . --base "$round.json" --project "$round.kdenlive")
python3 "$conform/lipsync_timeline.py" "${build[@]}" --dry-run
python3 "$conform/lipsync_timeline.py" "${build[@]}"
python3 "$conform/lipsync_readback.py" "$round.kdenlive" --root . --check
```

Expect zero differences before editing. Check the `melt` load result when available, named tracks,
guides and waveform. Initial overlaps are normal. Keep the base and project together. Replacing the
base would make the old placement appear to be a new edit. The builder refuses a changed base.
For the director's session use the full paths and film-workflows section 7.

```bash
bash "$SKILLS/film-workflows/scripts/render_slot.sh" --slot 1 --mem 8G -- \
  bash "$conform/open_lipsync_editor.sh" "$PWD/$round.kdenlive"
```

After the director saves and closes the project, snapshot both files and use a fresh output name.

```bash
bash "$SKILLS/film-director/scripts/checkpoint.sh" before-lipsync-r01-readback "$round.json" "$round.kdenlive"
python3 "$conform/lipsync_readback.py" "$round.kdenlive" --out "$round-edit-01.json"
```

## 5. Read the differences

- A positive slide moves the mouth later. Check each delta, hidden track, missing clip and moved clip.
  Only the first split clip is read. Resolve splits and kept overlaps with the director. Summed seconds
  can double-count overlaps. `--check` compares placements and does not resolve NOTE lines.
- Use `use`, `locked`, trims and film ranges in the next cut. Compare a repeated phrase at both
  occurrences. Two apparent sync faults were the next repeats, 105.7 and 105.3 frames away.
  Moving the picture 106 and 105 frames corrected them without stretching.
- For a reopened shot, compare A (current) and B (measured placement or speed) in the same short
  clip against the master. Record the director's choice, including any cover, hold or speed exception,
  in the cut data. One pick stayed at 1×, four frames earlier with the tail held. Recheck the assembled cut.

## 6. Editor limits

See [cut editors](cut-editors.md#remotion-studio-trimming-only) for the December 2026 Studio test.
For any number control use whole-frame steps and reject fractions. A field once saved 206.0001.

## 7. Future checks

A per-phrase lag curve can locate a good section. A phoneme check could compare closures on m, b and p
and openings on vowels with the dry vocal. Test against held-out director choices and inspect the words
in motion before drawing conclusions.
