# Safe writes: how not to lose a film

Both worked-example films ran without git, with large media hard-linked between folders, and with scripts that
write fixed output names. Every rule here was learned by nearly losing something.

## 1. A new name for every export

- Never export over a name someone has already watched: the earlier cut is the only way back, and "the version you
  saw yesterday" must still exist.
- Before a script with a fixed output name runs, keep the current file under another name (film 2 kept each round's
  cut as `<cut>-r3.mp4`, `<cut>-r4.mp4`).
- Know your tools' defaults: a render command without an explicit output path may replace the "current" film.
  List those commands under Traps in the project's `CLAUDE.md`.

## 2. A checkpoint before every risky change

- A checkpoint is a dated folder in `checkpoints/` holding copies of what is about to change:
  `scripts/checkpoint.sh -C <project> before-<what> 06-production 11-cut src` (paths at their place in the
  film-project folder standard; the snapshot is `checkpoints/before-<what>-YYYYMMDD/`).
- Make one before re-conforming, before cutting a round of takes in, before a tool fix that rewrites data, before
  any multi-agent build that writes into the project.
- Say in the handoff file which checkpoint was made before which change.
- Without git, `checkpoints/` is the only undo. With git, checkpoints are still how media is protected, because
  media is usually ignored.
- Never copy keys (`.env`) into a checkpoint. `checkpoint.sh` leaves them out.

## 3. Write beside the target, then rename

- Write the new file to a temporary name in the same folder (`out.mp4.part`), check it, then rename it over the
  target (`os.replace` in Python, `mv` in a shell). A reader never sees a half-written file, and a crash leaves the
  old file whole.
- A script that cannot produce a correct result (lengths disagree, a frame count is wrong) refuses and writes
  nothing.

## 4. Hard links change the meaning of "overwrite"

Media is often hard-linked between a stage's `out/` or `media/` folder, `public/` (the folder a renderer plays
from), a later stage's `out/` and `checkpoints/`: one file, several names. (Film 1, 22 November 2026: 826 names over 211 files; one plate had ten names,
seven inside checkpoints.)

- Writing **into** an existing path (`cp new old`, `ffmpeg -y old`, opening `old` for writing) rewrites every name
  at once, the "frozen" copies in checkpoints included.
- **Renaming** a new file over the path changes only that one name; the others keep the old bytes. That is what
  protects a hard-linked snapshot, and it is also a trap: after a rename, the other names still show the old picture
  until the owning script links them again.
- Copy a tree only with tools that keep hard links (`cp -a`, `rsync -aH`).
- Find every name of a file with `find <project> -samefile <file>`.
- `checkpoint.sh --link` makes a hard-linked snapshot (no extra space). Use it only for media that every writer
  replaces by rename; copy data and source in full.

## 5. Freeze what is approved

- When a picture is approved, record a hash manifest (`checkpoint.sh --hash` writes `SHA256SUMS`) and check it
  before and after later work: `sha256sum -c --quiet SHA256SUMS`.
- While a picture is frozen, later passes (graphics, captions, promos) write only into their own folders, and
  every `out/` folder only receives new files (a new cut is `11-cut/out/<slug>-cut-vNN.mp4` with the next
  number).

## 6. Scratch on disk, results in the project

- A RAM-backed temp folder counts against memory and is lost on reboot. Film 2 lost a session when one job held
  25 GB of frames in memory while 8 GB of scratch sat in a RAM-backed temp folder. Keep scratch on disk
  (for example `~/.cache/<project>-scratch/`) and name it in `CLAUDE.md`.
- Nothing a cut depends on may live only in scratch. Copy small results that matter into the project as they arrive.
- Heavy jobs run under a memory cap and read frames one at a time (see the `film-workflows` skill).

## 7. Paid jobs are writes too

- Record each paid job's id beside its inputs when it is submitted. After a crash, adopt the queued job; never
  resubmit blind. A second submission is a second charge.
- Keep the provider's job record file; do not delete it to "start clean".
