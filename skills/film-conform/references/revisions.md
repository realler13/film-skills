# Revisions

## Names

Use film-project section 4. A watched picture has its own increasing two-digit counter. Take rounds,
song recordings and picture versions drifted apart on film 1. Use `11-cut/out/<slug>-rough-vNN.mp4`
before C8 and `<slug>-cut-vNN.mp4` after. A variant takes the next number. State what it answers in
the edit note. The first write spends the name. Preserve every watched version.

Avoid fixed “current” outputs. Five names once pointed to one approved cut. A rename replaced one of
them and silently split the group. Use a deliberately moved symbolic link for a current view.

## Checkpoint and record

Use film-director `references/safe-writes.md`, “Snapshot before a risky change”. Snapshot before
editing shots or selects, adding a round, correcting one approved shot or integrating a new pass.
In a project without Git these snapshots were the only undo. Exclude `checkpoints/` from searches
for active inputs. For example, protect the plate edit before replacing shot 12.

```bash
bash "$SKILLS/film-director/scripts/checkpoint.sh" --hash before-cut-v03-s12 "$shots" 11-cut/selects.json
```

Keep the export with its [cut record](export.md#the-cut-record), the checkpoint, pinned plates and
sound, a list of changed film ranges and a clean source snapshot for code passes. Record exact build
commands in `HANDOFF.md`. Earlier helper scripts lived only in scratch and left no rebuilding instructions.

## Freezing

Once the director approves picture, record the scope and manifest path in `DECISIONS.md`. Pin the
approved inputs and let later passes write their own new files. In a git project, tag the commit of
each approved preview (`FINAL.md` records the tag). Keep original plates, master, takes
and snapshots intact. Reopening the picture needs a decision and a fresh checkpoint.

```bash
M=checkpoints/before-graphics-YYYYMMDD/SHA256SUMS-media
bash "$conform/freeze.sh" make -C . "$M" "$plates" 01-song/media "11-cut/out/$slug-cut-v04.mp4"
bash "$conform/freeze.sh" verify -C . "$M"
bash "$conform/freeze.sh" verify -C . --new "$M"
bash "$conform/freeze.sh" list -C . "$M"
```

Substitute the actual checkpoint date, media paths and approved version. Include other used inputs.
Use [the manifest note](../templates/SHA256SUMS-note.md) for scope and approval. Verify before and
after later builds, including other writers. `--new` reports additions in represented directories.
`list` shows link counts. The plain manifest also works with `sha256sum -c --quiet "$M"`.
If hashes differ, investigate a reconform, re-encode or in-place write through a hard link.
Recover from the checkpoint after identifying the cause.

## Corrections to a frozen picture

A seven-pixel shift and four letterboxed takes needed correction. Read the old pipeline without
changing it and rebuild in a work directory. Compare frame by frame against the approval. In that
November 2026 run, FFmpeg n9.1 gave at least 44 dB PSNR (median 48). This measured similarity.
Inspect intentional changes separately. Save a new name, SHA-256, tool versions and repeatability
result. Bind new measurements to this corrected base alone.

## Exact comparison

For an unchanged interval set `A` and `B` to its first and exclusive last frame.

```bash
ffmpeg -i "$old" -i "$new" -filter_complex \
  "[0:v]trim=start_frame=$A:end_frame=$B,setpts=PTS-STARTPTS[a];[1:v]trim=start_frame=$A:end_frame=$B,setpts=PTS-STARTPTS[b];[a][b]psnr" -an -f null -
```

For equal decoded formats and counts, `average:inf` indicates equal frames. Alternatively compare
`-map 0:v:0 -f framemd5` output for each export. List every change outside the authorised intervals.
See film-conform section 5 for motion, audio and the limits of the quick comparison.
