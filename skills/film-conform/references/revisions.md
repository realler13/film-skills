# Revisions: naming, freezing and proving

## Names

- A **revision** is a picture cut someone has watched. Name files for it as the folder standard does
  (film-project, references/layout.md): `11-cut/out/<slug>-rough-vNN.mp4` before C8, `<slug>-cut-vNN.mp4` after,
  two-digit counters that only go up. The song recording, the take round (`regen-NN`) and the picture version are
  three different counters; film 1 had "Retake 2" (the song recording) and picture cuts R2, R3, R4, and a fixed `r2` token in
  clip names that meant neither. Say in the project's `CLAUDE.md` what each counter counts.
- **A new name for every export.** Never export over a name someone has watched. Film 2 kept each round's cut
  under its own suffix (`-r2edit`, `-r3`, `-r4`, and names for who or what made a variant).
- **Aliases are a trap.** Film 1's approved film had five names (hard links): the revision name, a "public
  cut" name, a "flow assembly" name and two more. Two of them were also the fixed output names of render
  commands. A tool that replaces its output by rename left the approved film under four names while the fifth
  silently became a different film. If you need a "current" name, make it a symbolic link that a person moves,
  and never the output name of a script.
- **A name is spent on first write.** Exports are never replaced, so a build that goes wrong under the version name
  burns it. Build to a scratch name first, look, then build under the name (film 6; `references/rough-cut.md`
  section 4). Film 6's rough-cut versions (`v3k`, `v4c`) counted cuts shown to the director the same way; in the
  standard a variant takes the next number.
- No script should name a revision by default. In film 1 revisions were named and linked by hand with helpers
  that lived in a temp folder, so the steps were recorded nowhere. Keep the commands in the handoff file.

## What a revision consists of

| Part | Where |
|---|---|
| the film | `11-cut/out/<slug>-cut-vNN.mp4` |
| its cut record | `11-cut/cut-vNN.json`, tracked by git (`render_cut.py --record`; `templates/cut.json.tmpl`) |
| the data it was cut from | a checkpoint of `06-production/shots.json` and `11-cut/selects.json`, made before the next change |
| the plates and sound | in place, pinned by a hash manifest |
| what changed since the last one | the list of shots or film-frame ranges, in the handoff file or beside the film |
| the source as exported | for a pass made in code (graphics), a copy of the source tree per exported cut, without keys |

## Freezing

A picture is frozen when the director approves it and later work (graphics, captions, promos) will be laid over
it. From then on:

- nothing in `11-cut/out/plates/`, `01-song/media/`, `09-takes/` or `checkpoints/` is rewritten;
- `11-cut/out/` only receives new files;
- new code and assets go in the later pass's own folders;
- the picture scripts are not run. Running them is a deliberate decision to change the picture, taken with the
  director, and it starts with a checkpoint.

Write these four lines into the project's `CLAUDE.md` when the freeze happens, with the name of the manifest.

```
M=checkpoints/before-graphics-YYYYMMDD/SHA256SUMS-media
scripts/freeze.sh make -C <project> $M 11-cut/out/plates 01-song/media 11-cut/out/<slug>-cut-v04.mp4
scripts/freeze.sh verify -C <project> $M          # silent when nothing changed
scripts/freeze.sh verify -C <project> --new $M    # also list files added since
scripts/freeze.sh list -C <project> $M            # each file with its link count
```

- The manifest is plain `sha256sum` output with relative paths, so `sha256sum -c --quiet MANIFEST` from the
  project folder checks it with no script at all. Film 1 pinned 58 media files this way before its graphics pass.
- Verify before and after every later pass, and after any multi-agent build that had write access to the project.
- A changed hash means one of: someone re-conformed (find out why), a tool wrote into a hard-linked name
  (`references/safe-writes.md`), or a re-encode by a script that should not have run. The checkpoint made at
  the freeze is the way back.
- Put a short note beside the manifest (`templates/SHA256SUMS-note.md`): what was frozen, when, who approved,
  what may still change.

## Corrections to a frozen picture

Sometimes the frozen picture has a fault that the next pass needs fixed (film 1: a 7-pixel shift baked into
every frame, and four letterboxed takes). The pattern that worked:

- Do not touch the frozen plates or the approved film.
- Write a separate script that imports the pipeline's code read-only, applies the corrections, and writes only
  into a work folder. Film 1's rebuilt the clean picture in about a minute.
- Check the result against the approved film: film 1's corrected conform matched it at 44 dB or better on
  every frame (median 48 dB), which is encoder noise.
- Copy the result into `11-cut/out/` under a new name, record its SHA-256, and state the tool versions under
  which a second run gives the same bytes (film 1: ffmpeg n9.1).
- Data measured on the corrected picture is valid only over that picture. Say so in the data files' notes.

## Checkpoints

A checkpoint is a dated folder of what is about to change, made before the change (**film-director** has
`checkpoint.sh`, which adds the date: `checkpoints/before-<change>-YYYYMMDD/`). For the edit:

- before each change to the selects or shots file (`before-cut-v02`);
- before cutting a round of takes in (`before-regen-04`);
- before a fix to a single shot when the film is otherwise approved (`before-cut-v05-s29`);
- before a later pass is integrated (`before-graphics`).

Film 2 made one before every change to its edit. Film 1 had ten snapshot folders and no git; they were the
only undo.

- A hard-linked snapshot of media costs no space and is protected only against writers that rename. That is
  one more reason every writer renames.
- Searches return look-alikes: checkpoints hold old copies of the data files. Exclude `checkpoints/` when
  searching, and never edit a file inside one.

## Proving two cuts differ only where they should

After a round:

```
ffmpeg -i OLD.mp4 -i NEW.mp4 -filter_complex \
  "[0:v]trim=start_frame=A:end_frame=B,setpts=PTS-STARTPTS[a];[1:v]trim=start_frame=A:end_frame=B,setpts=PTS-STARTPTS[b];[a][b]psnr" -f null -
```

over a range `[A, B)` of unchanged shots: `average:inf` means identical frames. Or compare per-frame hashes
(`-f framemd5`) of the two films and list the frames that differ; they must all fall inside the shots that
changed. Film 2's reviews recorded "unchanged shots are identical between the two (difference 0)" each round.
