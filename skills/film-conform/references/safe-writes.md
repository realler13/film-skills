# Safe writes: how an approved film stays approved

Shared with **film-director** (which has the project-wide version and `checkpoint.sh`). This copy adds what the
conform and the cut need. Both worked-example films ran without git, with media hard-linked between folders,
and with scripts that wrote fixed output names. Every rule here was learned by nearly losing something.

## 1. Hard links change the meaning of "overwrite"

A hard link is a second name for the same file. Film projects grow them because a plate is wanted in the plates
folder, in the folder a renderer plays from, in a review folder, in the cut's `out/` folder and in checkpoints, and linking
costs no disk space. Film 1 on one day: 826 names over 211 files, all video, image or audio; one plate had ten
names, seven of them inside checkpoints; the approved film had five.

- Writing **into** an existing path rewrites every name at once, the "frozen" copies included:
  `cp new old`, `ffmpeg -y old`, `open(old, 'wb')`, a shell `> old`.
- **Renaming** a new file over the path changes that one name only. The others keep the old bytes. That is
  what protects a snapshot.
- The reverse bites too: after a rename the other names still show the old picture until the script that owns
  them links them again. A renderer playing from its own linked folder will show the old plate. Know which
  script owns which names.
- Copy a tree only with tools that keep hard links: `cp -a`, `rsync -aH`. A plain copy turns one file with ten
  names into ten files.

```
scripts/names_of.sh 11-cut/out/plates/shot-07.mp4 <project>      # every name under the project; exit 3 if there are several
scripts/names_of.sh --count FILE <project>             # "<names found> <link count>"
find <project> -path '*/node_modules' -prune -o -samefile FILE -print     # the same, by hand
```

If the link count is higher than the names found, there are names outside the folder you searched.

## 2. Write beside the target, then rename

- Write to a temporary name in the **same folder** (a rename across filesystems is a copy), check the result,
  then rename: `os.replace` in Python, `mv` in a shell. A reader never sees half a file, and a crash leaves the
  old file whole.
- Check before publishing. A conform whose frame count is wrong, a cut whose timestamps are off: refuse, and
  write nothing. Every script in this skill does this.
- With ffmpeg, the output goes to the temporary name; never `-y` onto the final name.
- Temporary names start with a dot or end in `.part`, so listings, manifests and checkpoints can skip them.

## 3. Fixed output names

A command that always writes the same file replaces the last thing it wrote, and that may be a film someone
approved.

- Film 1: two `npm` render targets wrote names that belonged to approved films; a README still recommended
  one of them. The tool replaced its output by rename, so one approved film survived under its other names
  while that one name silently became a different film; the other target's film had no second name in
  `exports/`, and its only other copy was in a checkpoint.
- Film 1 again: the assembly script without `--out` replaced the "current assembly"; the verifier without
  `--report` replaced the current check report.
- Film 2: outputs had fixed names, so the rule was "before rendering again, copy the cut someone has watched
  to another name".

Do this instead:

- Every render takes an explicit output path, and refuses one that exists (`render_cut.py` does).
- List every command with a default output under Traps in the project's `CLAUDE.md`.
- Documentation that contradicts the pipeline is itself a trap (film 2: a stale README told people to save
  downloads into the plates folder). Fix or delete it when you find it.

## 4. A new name per export

Never export over a name someone has watched. The earlier cut is the only way back, and "the one you saw
yesterday" must still exist when the director says the new one is worse. Names: `references/revisions.md`.

## 5. Checkpoints

Before every change to the edit, a dated folder with copies of what is about to change (**film-director**:
`checkpoint.sh -C <project> before-<what> <paths>`).

- Data and source are copied in full. Media may be hard-linked, which is safe only because every writer renames.
- Never put keys (`.env`) in a checkpoint.
- Record in the handoff file which checkpoint precedes which change.
- With git, source and data are covered, but media usually is not (film 1's ignore file would have excluded
  the song files and the approved films). Checkpoints and hash manifests still protect media.

## 6. Hash manifests of frozen media

`scripts/freeze.sh make` and `verify` (`references/revisions.md`). The manifest proves that later work did not
touch the picture; without it "nothing changed" is a belief.

## 7. Scratch on disk

- A RAM-backed temp folder counts against memory and is emptied by a reboot. Film 2 lost a session when one
  job held 25 GB of frames in memory while about 8 GB of scratch sat in a RAM-backed temp folder. Scratch then
  moved to `~/.cache/<project>-scratch/`.
- Work folders for renders (plates in progress, per-shot encodes, base frames) go on disk. `conform_take.py`
  and `render_cut.py` keep their temporary files in the destination folder for exactly this reason, and so the
  final rename stays on one filesystem.
- Nothing a cut depends on may live only in scratch. Film 1 found a job record that still pointed at a scratch
  path.
- Heavy jobs read frames one at a time and run under a memory cap (**film-workflows**).

## 8. Before you write anything in a film project

1. Is the target an existing media file? `names_of.sh` it.
2. Is the picture frozen? Then the target must be a new file in the later pass's own folder or in `11-cut/out/`.
3. Does the command have a default output name? Give it an explicit new one.
4. Is there a checkpoint from before this change?
5. Will anything else (a renderer's linked folder, a base-frames folder, tracks) still show the old picture
   afterwards? Say so in the handoff file.
