---
name: film-takes
description: "Match video downloads to shots, review generated or inherited takes, record usable windows, plan repairs and measure lip sync. Use for take intake, independent review, picks, missing coverage, regeneration lists, vocal stems, word times, mouth strips or a lip check against the cut."
---

# Review and place video takes

Report which seconds the cut can use, which gaps remain and what needs a director's call.
A good first frame once hid a third arm in motion. Check the action as well as the match.

Folders: follow `film-project/references/layout.md` sections 2 and 17. Keep raw downloads in
`09-takes/<supplier>/out/raw/`, numbered takes beside `raw/`, reviews in `09-takes/reviews/`
and retained sheets in `09-takes/out/sheets/`. Keep temporary frames in disk scratch.
Run `film-project/scripts/check_layout.py` on the project before reporting done.

Run examples from the film root with `scripts/` pointing to this skill's scripts. Replace sample
ids, paths and frame rates. Use `python3` or `bash` and the dependencies listed below.
Count from frame 0. Use `[in, out)` throughout. Keep source frames, film frames and
seconds distinct. [Data files](references/data-files.md) gives the four records this skill owns.

## 1. Match the downloads

Read the `take` objects in `06-production/shot-inputs.json` (`film-motion/references/take-plan.md`).
For shots made from a start frame, run a preview, examine weak or close matches, then repeat with `--apply`.

```bash
python3 scripts/ingest_takes.py --inputs 06-production/shot-inputs.json --takes-dir 09-takes/flow/out \
  --round 3 09-takes/flow/out/raw/
```

Include replaced starts with `--superseded`. [Intake](references/data-files.md#2-takesjson-intake-by-first-frame)
covers scores, manual assignments, copies and the download log. For ingredients without a start frame,
use the card id and job record and verify the content. A missing visual match alone cannot reject
such a take. For continuations and audio matches see [review.md](references/review.md) section 1.

## 2. Review the picture

1. For an existing cut start with [inherited-cut.md](references/inherited-cut.md). It includes
   the spares and the edit-only fixes that reduced 24 reshoots to edits on film 2.
2. Make strips, shot sheets, full-size crops and a cut scan. Follow [review.md](references/review.md)
   sections 2 to 4 for commands, the seven failure classes and the review order. Compare the result
   with the board and its neighbours. A bad prompt can produce exactly what it asked for.
3. Use [strict-review.md](references/strict-review.md) for the first full batch and after a missed
   fault. Give each independent reviewer [the brief](templates/review-brief.md) and
   [the schema](templates/verdict.schema.json). Group shots by place, look or performance.
   For parallel work use `film-workflows/references/patterns.md` section A.
4. Check coverage explicitly. A past review reported success with no results.

```bash
python3 scripts/check_verdicts.py 09-takes/reviews/r03-walks.json 09-takes/reviews/r03-sung.json \
  --shots S020 S047 S048 --out 09-takes/reviews/r03-computed.json
```

Give the [cross-checker](templates/crosscheck-brief.md) the results and original frames.
For a close choice, prefer lips that land on the sound over closer framing.
[Verdict shapes](references/verdict-shapes.md) distinguishes the reviewer's source-frame
`window` from the merged `windows` in take seconds. Report coverage in seconds. A clip count
can hide one long gap.

## 3. Keep the cut inside the verdicts

Merge each round into `09-takes/verdicts.json` and record picks and spares in `09-takes/PICKS.csv`.
Run the window check before every render. A segment must fit one uninterrupted clean interval.

```bash
python3 scripts/check_windows.py 09-takes/verdicts.json 11-cut/edit-decisions.json
```

See [data-files.md](references/data-files.md) sections 3 and 4 for units and checks.
Hand the segments to `film-conform/references/rough-cut.md` section 2. For a joined clip
check the result as its own source. For freezes or suspicious repeats across the cut use
`film-motion/references/motion-audit.md`.

## 4. Request only what still needs work

Try `film-motion/references/edit-ladder.md` first. Write the next `09-takes/regen-NN.json`
from [the template](templates/regen-N.json.tmpl). Cite a verdict or note for every clip.

```bash
python3 scripts/regen_state.py 09-takes/ --inputs 06-production/shot-inputs.json --write
```

Follow [data-files.md](references/data-files.md) section 5 for repair states and supplier handoffs.
A newer file can still show the same bad hand. Review it at full size before releasing a repair.
For retries and approvals follow `film-motion/references/take-plan.md`, “Approval and retries”.

Keep failed takes and evidence in logs. Give the lead only kept alternatives and runnable cards
for director pages. For pagekit, the preselected recommendation and the director’s call see `film-director` section 3.

## 5. Find the words on the approved master

Use [stems.md](references/stems.md) to obtain and measure the voice. A silent separation can
exit successfully. Build [the line and word table](references/line-table.md) once per master.
The recogniser places the first word after a rest early. Measure on the stem and preserve
corrections with [their evidence](templates/line-fixes.json.tmpl). Send sung lines to
`film-seedance/references/windows.md` and display times to `film-text`, “The word clock”.

## 6. Measure, place and listen

- [Lip sync](references/lip-sync.md) compares three signals. Rank takes by word onsets,
  align returned vocal audio by phrase when available, then check actual lip closures
  against the same stem. The [kit commands](references/kit-sync.md) include the flash check.
- [Placement](references/placement.md) covers speeds, in-points, knots, frame mapping and
  alternatives. Match the exact window used for the take. Mixing a wet window and a dry
  window once introduced a false 15 to 17 frame offset.
- Record a [lip check table](templates/lip-table.json.tmpl) for each cut version. Run the fit
  and check in [data-files.md](references/data-files.md) section 6. Watch the complete cut
  with the master sound before final review. A small residual can hide a stuttering retime.

## Dependencies

All Python commands support `--help`. The verdict, window, regeneration and lip table checks
use the standard library. Intake, strips, cut detection and stem levels need ffmpeg and ffprobe
(with drawtext for strips). The optional correlation matcher needs NumPy and Pillow.
Word timing and onset fitting use NumPy and faster-whisper. Separation needs Demucs,
soundfile and the paired torch packages in [stems.md](references/stems.md).
The sync methods adapt the Claudia kit (MIT, claudia.gallery).
