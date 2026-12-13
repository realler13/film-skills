# Safe writes for a cut

## 1. Find all names first

A plate once had ten names across active and frozen work. Check every approved input before writing.

```bash
bash "$conform/names_of.sh" "$plates/shot-07.mp4" .
bash "$conform/names_of.sh" --count "$plates/shot-07.mp4" .
```

Exit 3 flags multiple names. A link count above the number found means there are names outside the search.
Inspect the renderer's inputs after a replacement. A safe rename can leave a preview reading the old picture.

## 2. Publish verified files

Use film-director `references/safe-writes.md`, “Preserve every watched version”, for hard links and renames.
A failed count or packet check stops the plate scripts publishing. Use `--replace` only for a working
plate after checkpointing. The kit writes directly to its target. Give it a fresh work directory.
Write temporary files in the destination folder (a rename across filesystems is a non-atomic copy) and name them
with a `.part` ending: `freeze.sh` skips `*.part`.

## 3. Inspect the output path

Read the real command and its defaults. Two render targets once pointed at approved cuts. A verifier
silently replaced the current report. Give each a fresh target and record unsafe defaults in the project.

## 4. Preserve watched versions

Follow [revision names](revisions.md#names) for each export and any current view.

## 5. Checkpoint the inputs

Follow [checkpoint and record](revisions.md#checkpoint-and-record). Keep downloads out of the plate folder
where the next conform can replace them. Bring records out of scratch. A job pointed to a vanished file.

## 6. Check the freeze

Use [freezing](revisions.md#freezing) for manifests and [exact comparison](revisions.md#exact-comparison)
for decoded changes. A successful encode alone cannot tell you whether the approved bytes survived.
