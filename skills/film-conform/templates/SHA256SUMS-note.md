# Frozen media: {{slug}}-cut-{{VERSION}}

Put this note beside the manifest (for example `checkpoints/before-graphics-{{YYYYMMDD}}/README.md` next to
`SHA256SUMS-media`). Fill every line; delete nothing.

- **What is frozen:** the picture version {{VERSION}} of {{FILM}}: the film `11-cut/out/{{slug}}-cut-{{VERSION}}.mp4`,
  its plates, its sound. {{N}} files.
- **Frozen on:** {{DATE}}
- **Approved by:** the director, after watching `11-cut/out/{{slug}}-cut-{{VERSION}}.mp4` on {{DATE}}.
- **Manifest:** `SHA256SUMS-media`, made with
  `freeze.sh make -C <project> checkpoints/before-graphics-{{YYYYMMDD}}/SHA256SUMS-media 11-cut/out/plates 01-song/media 11-cut/out/{{slug}}-cut-{{VERSION}}.mp4`
- **Check:** `freeze.sh verify -C <project> checkpoints/before-graphics-{{YYYYMMDD}}/SHA256SUMS-media`
  (or, from the project folder, `sha256sum -c --quiet checkpoints/before-graphics-{{YYYYMMDD}}/SHA256SUMS-media`).
  Silent means unchanged. Run it before and after every later pass.
- **Clock:** zero-based film frames at {{FPS}} fps, out points exclusive; {{TOTAL_FRAMES}} frames.

## While this is frozen

- Nothing in `11-cut/out/plates/`, `01-song/media/`, `09-takes/` or `checkpoints/` is rewritten.
- `11-cut/out/` only receives new files, under new names.
- Later passes (graphics, captions, promos) write only into their own folders.
- The conform and the cut are not run. Running them is a decision to change the picture: it is taken with the
  director and starts with a new checkpoint.

## Other names of the frozen film

List every name the film has (`names_of.sh 11-cut/out/{{slug}}-cut-{{VERSION}}.mp4 <project>`), and which of them
are also the default output of a command:

- `11-cut/out/{{slug}}-cut-{{VERSION}}.mp4`
- ...

## What may still change, and how

- A correction the next pass needs (an offset, a reframed take) is made by a separate script that reads the
  frozen plates and writes a new base film under a new name. It never writes into the frozen files.
- A changed shot makes a new revision: new plates by rename, a new film name, a new manifest and a new copy
  of this note. This manifest stays as the record of {{VERSION}}.

## If the check fails

1. Do not "fix" the manifest.
2. Find which file changed and when (`ls -l --time-style=full-iso`), and what ran then.
3. Check whether the file has other names that still hold the approved bytes (`names_of.sh`), and whether the
   checkpoint made at the freeze does.
4. Tell the director what changed before restoring anything.
