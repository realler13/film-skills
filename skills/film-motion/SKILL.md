---
name: film-motion
description: "Choose how a shot moves, plan takes and check supplier budgets. Use for ingredients or frames, lip sync routing, camera moves on stills, designed pieces, joins, continuations, loops, motion and physics reviews, or repairing a shot before ordering another take."
---

# Plan and check motion

Decide what has to move, when it must land and what must stay true to the source.
A long push on a person read as a photograph. An 18-frame insert with no person worked
after three failed video takes.

Folders: use `film-project/references/layout.md` sections 2 and 17. Run examples from the
film root with `scripts/` pointing to this skill's scripts. Substitute actual ids and paths.
Use frame 0 as the first frame, include the in-point and exclude the out-point.
A still is one picture. A take is a source clip. A plate fits the shot's exact length.

## 1. The ladder of motion

- For new work start with the [motion ladder](references/ladder.md). It separates moving the
  view of an existing picture from inventing what happens next.
- For real people and documentary sources use section 7 before choosing a method.
- For a coded sequence agree on staging, interactions and the camera before building.
  Check the render with `film-code` sections 3 and 6. A plausible pose at each end can hide
  a path through solid furniture between them.

### 1a. The edit ladder

For an existing take, trace the fault to the source and try the [edit ladder](references/edit-ladder.md)
first. Six of eight preview notes on film 3 needed only an edit.

## 2. Decide by shot type

Match the method to the visible action. A singing close-up needs a timing test even when the face holds.

### 2a. Supplier and approach

Choose the [approach and inputs](references/suppliers.md) before commissioning any frames. The routing rule
(director, 13 Dec 2026): silent picture is Flow Omni, a lip-sync close-up is LTX-2.5 on RunPod, Seedance only when
the credits allow.

### 2b. The take plan

After G6 complete the `take` object in each row of `06-production/shot-inputs.json`.
Copy the relevant fields from [the examples](templates/take-plan.json.tmpl).
[The take plan](references/take-plan.md) covers fields, budgets, C7, retries and batch order.

```bash
python3 scripts/check_take_plan.py
python3 scripts/check_take_plan.py --batch 1 --takes 09-takes
```

Read the totals with retries. Resolve missing quotes and review the actual inputs before
showing the plan. Only the supplier skills build cards. For motion references, video edits,
cut-outs and other special cases see [model methods](references/model-methods.md).

## 3. Make a code move or a designed piece

Pick a detail to reveal, a gaze to follow or a face to reach on a name. Otherwise hold or cut.
Use the exact frame count from the edit. A shape mismatch requires a deliberate crop or pad.

```bash
bash scripts/photo_move.sh 08-frames/out/current/S020-start.png 10-code/out/moves/S020-push-v01.mp4 --move push --frames 150
```

[Code moves](references/code-moves.md) gives focus, pan, oversampling, ffmpeg, Remotion,
vertical crops and a fix for blank lit screens. [Designed pieces](references/designed-pieces.md)
covers timing, physical sound, render choices and review in motion.

## 4. Joins and loops

If the take stops early, choose the last good frame by eye. Use the [join plan](templates/join-plan.md)
and [join instructions](references/joins.md) for extraction, the continuation, frame counts,
dissolves and ambient loops. Give the new clip
in `09-takes/<supplier>/out/` its own name and review it as a new source. Record both inputs
and the command in `11-cut/edit-decisions.json` so the cut can be rebuilt.

## 5. Check the cut

Inspect both sides of each join. A dissolve can hide a seam but leave a frozen gesture.

## 6. Motion and physics review

Use [the motion audit](references/motion-audit.md) and [review brief](templates/audit-brief.md).
Check individual regions too. A noisy background masked a freeze in a scan test.
Step through fast action and cuts, then judge them at speed with sound.
Record the finding, frame range and smallest tested fix in `12-notes/reviews/`.
Keep working frames in scratch. Run `film-project/scripts/check_layout.py` before handoff.

## 7. Reconstructions and archive

Before using a real person or record, read [the four rules](references/real-people.md#the-four-rules)
and the [documentary cases](references/documentary-motion.md). Keep source ids with the edit.
For charges after a refusal use `film-director/references/spending.md`, “Quote before the run”.

## Dependencies

All scripts accept `--help`. The plan checker uses the Python standard library. The shell
scripts and `scripts/join_takes.py` use ffmpeg and ffprobe. Install NumPy and Pillow for
`scripts/motion_scan.py`. The join and scan scripts adapt tools from film 2.
