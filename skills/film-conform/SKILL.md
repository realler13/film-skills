---
name: film-conform
description: "Turn approved takes, archive and code into a frame-accurate cut against the master recording. Place sung takes in Kdenlive, round-trip a frame edit list, conform plates, check clean windows, label a review copy, diagnose notes, protect approved exports and verify picture and sound. Use for rough cuts, lip placement, pickups, editor handoffs and final export checks."
---

# Film conform

Keep the edit in data. A take, its usable window and the frames actually shown are different decisions.
A valid file can still contain the wrong performance. Judge the cut with the approved sound.

Run examples at the film root using film-project sections 3 to 5 for layout and ids. Set `SKILLS` to
the absolute directory containing the skills. Set `scratch` to a work folder on disk, `master` to the
approved sound and `slug` to the film id. The core scripts use Python 3, Bash, FFmpeg and FFprobe.
For heavy jobs use film-workflows section 7.

```bash
conform="$SKILLS/film-conform/scripts"
shots=06-production/shots.json
plates=11-cut/out/plates
edit=11-cut/edit-decisions.json
```

## 0. The rough cut and the notes loop

1. Use film-takes sections 2 and 3 for verdicts and usable windows. For singing, follow
   [the placement checkpoint](references/lipsync-timeline.md) before building around the voice.
   A sync score once excluded almost an entire performance.
2. Build [the rough cut](references/rough-cut.md) with every slot accounted for. Keep clean and
   labelled copies. Use film-director sections 2 and 3 for the stage and decision. A playable
   stand-in keeps the whole film reviewable while a shot is missing.
3. To return an editable timeline use [cut editors](references/cut-editors.md). Prove an unchanged
   round trip before handing over the project. Preserve the director's edits.
4. [Answer notes](references/notes-round.md) against the exact version watched. After C8 hand the
   accepted clean cut to film-graphics section 0. A reopened cut pauses finishing until a new C10.

## 1. One clock

Write frame rate, origin, units and exclusive outs in each file. [Clocks](references/clocks.md)
distinguishes master seconds, film frames, shot-local frames and take frames. One rounding rule for
every purpose put words early and moved cuts.

## 2. Choose the data that drives this film

| Input | Use | Read |
|---|---|---|
| `11-cut/edit-decisions.json` | Mixed sources in master seconds, project renderer | [Rough cut, section 2](references/rough-cut.md#2-the-edit-file) |
| `06-production/shots.json` and `11-cut/selects.json` | One plate per shot with source windows in take frames | [Shots and selects](references/data-files.md) |
| Frame edit decision list (EDL) | Drag and trim with an editor, read back into a fresh file | [Frame EDL](references/cut-editors.md#the-frame-edl) |
| Kit book with sync maps | Map film time directly to the take | [Kit cut](references/kit-cut.md) |

Keep one authoritative edit. Generate other views from it. A snapshot shot map left tracks and words
behind when the plates moved.

## 3. Conform a take to a plate

A plate is silent picture at the shot's exact frame count, size and rate. Start with a dry run.

```bash
selection=(--selects 11-cut/selects.json --takes 09-takes/flow/out --plates "$plates" --shots "$shots")
python3 "$conform/conform_take.py" "${selection[@]}" --dry-run
python3 "$conform/conform_take.py" "${selection[@]}"
python3 "$conform/check_plate.py" --shots "$shots" --plates "$plates"
```

Read [the conform chain](references/conform-chain.md) for crops, repeated frames and interpolation.
Record any loss before asking for approval. For a single replacement follow section 6 first, add
`--shot 12` to both conform commands and use `--replace` only for that working plate. Recheck all
plates. List the invalidated tracks, mattes and picks in `HANDOFF.md`.

## 4. Assemble plates with sound

```bash
cut=(--shots "$shots" --plates "$plates" --sound "$master")
python3 "$conform/render_cut.py" "${cut[@]}" --check
python3 "$conform/render_cut.py" "${cut[@]}" --out "11-cut/out/$slug-rough-v01.mp4" --record 11-cut/cut-v01.json
```

Use [cut and pickups](references/cut-and-pickups.md) for fades, missing plates, sound extensions and
packet-copy repairs. A fade on the plates leaves later graphics bright. Coordinate the fade with
`film-text/references/lyric-design.md` section 11, “Fades and paint order”.

## 5. Verify and review in motion

Set `old` and `new` to the two exports. Replace the example range with the intended changes.

```bash
python3 "$conform/diff_exports.py" "$old" "$new" --expect 4530:4599
python3 "$conform/black_region_scan.py" "$new"
```

- The diff screens 64×36 grey frames with a default mean difference threshold of 2. It can miss
  small or colour-only changes. Compare full-size decoded frame hashes or PSNR across the entire
  cut for exact unchanged spans. Inspect the decoded audio hashes separately. A successful exit
  alone does not prove identical sound or that the intended fix appeared.
- Scan **each** deliverable, including verticals. The default checks every frame for runs of three
  or more dark frames in the whole picture, halves and quadrants. Allow only known spans with
  `--allow A:B`. A review once passed promos with a black lower half.
- Check packet times, frame count and sound. A project verifier rebuilt 192×108 frames from plates,
  fades and captions with mean RGB tolerance 8 and a peak error of 1.714. A missing graphics layer
  was absent from both sides. Check the final composite against its brief as well.
- **Review in motion.** Watch tracked, keyed and composited shots at speed. Use difference strips or
  a stabilised overlay to investigate jitter. Stills passed a swimming dialog and a bouncing window
  detail. Lead with whether the cut plays cleanly, even if the defect count fell.

## 6. Protect every watched version

Before changing edit data or media use [safe writes](references/safe-writes.md) and
[revisions](references/revisions.md). Check hard links, snapshot inputs and verify the frozen files
after the build. A different name can still point at the same bytes.

## 7. Base frames

```bash
bash "$conform/base_frames.sh" "$new" "$scratch/base-frames-v02"
```

Use a fresh directory per revision. The script writes `f00000.jpg` upward with passthrough timing
and records the film hash and frame count in `base-frames.json`. Sheets, trackers and lyric placement
must use the same clean revision. Stream one frame at a time. Loading the whole sequence ended a session.

## 8. Final export

Use [export](references/export.md) for encoding, sound, end screens and delivery checks.
Use film-finish sections 1 and 2 for final lock and the native or upscaled route for each element.

## 9. Provenance survives the conform

Carry source ids and exact excerpt ranges through the edit. Preserve marks and original media because
a transcode can lose embedded credentials. `render_cut.py` copies provenance and labels into its record.
Reconcile it with shot data, especially after a swap or retime. Use film-director section 6 for the
provenance check and film-text section 6 for visible labels. Resolve ambiguous records before showing.
