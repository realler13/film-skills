# Frozen media for {{slug}}-cut-{{VERSION}}

Keep this note beside `SHA256SUMS-media`. Fill every field.

| Field | Record |
|---|---|
| Picture | `11-cut/out/{{slug}}-cut-{{VERSION}}.mp4` for {{FILM}} |
| Scope | Picture, plates and sound, {{N}} files |
| Frozen on | {{DATE}} |
| Approval | The director watched and approved this version on {{DATE}} |
| Clock | {{TOTAL_FRAMES}} frames at {{FPS}} fps, zero-based with exclusive outs |

## Manifest and names

Run from the film root with `conform` set as in film-conform. Record the actual inputs below.
Run `make` once. Run `verify` before and after every later pass. A silent exit 0 means unchanged.

```bash
manifest=checkpoints/before-graphics-{{YYYYMMDD}}/SHA256SUMS-media
picture=11-cut/out/{{slug}}-cut-{{VERSION}}.mp4
bash "$conform/freeze.sh" make -C . "$manifest" 11-cut/out/plates 01-song/media "$picture"
bash "$conform/freeze.sh" verify -C . "$manifest"
bash "$conform/names_of.sh" "$picture" .
```

List every name of the frozen film and mark any command that writes there by default.

- `11-cut/out/{{slug}}-cut-{{VERSION}}.mp4`
- {{OTHER_NAMES_AND_WRITERS}}

## While frozen

Follow film-conform `references/revisions.md`, “Freezing” and “Corrections to a frozen picture”.
Record later graphics, captions and promos in their own folders. Keep this manifest for {{VERSION}}.

## If a hash differs

Keep the original manifest. Check the modified file's time with `ls -l --time-style=full-iso` and
identify the command that ran then. Check the other names and the checkpoint for the approved bytes.
Tell the director what changed before restoring anything.
