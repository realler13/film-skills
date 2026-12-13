# Safe writes

One plate on film 1 had ten names, seven in snapshots. Writing through any one of those paths would have
changed the supposedly frozen copies.

## Snapshot before a risky change

Before reconforming, adding a round, rewriting data or starting parallel writers, select the affected paths
relative to the film root. Media ignored by Git still needs protection. Without Git the snapshot may be the
only way back.

```bash
bash "$SKILLS/film-director/scripts/checkpoint.sh" -C . --hash before-cut-v03 06-production 11-cut src
```

The script copies the named paths into `checkpoints/before-cut-v03-YYYYMMDD/` and refuses an existing name.
Preview with `--dry-run`. It omits `.env` and `.env.*`. Exclude other sensitive paths yourself.
Record the snapshot and change in `HANDOFF.md`. Run `sha256sum -c --quiet SHA256SUMS` inside a hashed
snapshot before and after later work.

## Preserve every watched version

- Use a new version for each export (`film-conform` section 6). Before a command that writes a fixed name,
  preserve the old file and record the trap in the project instructions. Keep later passes in their own folders.
- Write beside the target, check length, counts and contents, then rename with `os.replace` or `mv`.
  On failure leave the old file intact. A reader must never see a half-written export.
- `--link` uses GNU `cp -al`. Reserve it for media on the same filesystem whose writers always replace by
  rename. Copy data and code in full. In-place writes such as `cp new old` change every linked name.
  Rename changes only one name. Have the owning script relink consumers or they will show the old picture.
  Inspect with `find . -samefile "$FILE"` and preserve links when copying a tree (`cp -a` or `rsync -aH`).
- A frame batch on RAM-backed scratch lost a session. Use disk scratch and a memory cap (`film-workflows/references/operations.md`, “Scratch on disk” and “Memory and shared load”).
  Read one frame at a time. Bring every required result back into the project before stopping.
- For a paid job the recovery record is the provider ID. See [Ledger versus bill](spending.md#ledger-versus-bill).
