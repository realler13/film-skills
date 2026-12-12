# Cut editors: a frame EDL round trip through Kdenlive or Remotion Studio, and hand-overs to other editors

When the director wants to move and trim clips himself, the edit goes out to an editor and comes back as data,
digit for digit where he changed nothing. The scripts are in this skill's `scripts/`: `edl_to_kdenlive.py`,
`kdenlive_to_edl.py`, `edl_to_remotion.py`, `remotion_to_edl.py`, `open_cut_editor.sh`, and the shared
`edl_roundtrip.py`. The lip-sync timeline (`references/lipsync-timeline.md`) uses the same helpers. Ported from
film 8 ("Post-Quantum Now", Dec 2026), where both round trips were tested at 0 differences on a 184-segment cut.

## The frame EDL

These tools read and write a frame-based edit, not `edit-decisions.json` (which counts master seconds). A project
whose cut builder writes `edit-decisions.json` needs its own small conversion; none is shipped here (untested).

```json
{
  "fps": 30, "masterFrames": 5460, "width": 1280, "height": 720,
  "audio": "01-song/media/<song>.wav",
  "segments": [
    {"shot": "S070", "inFrame": 0, "outFrame": 54, "source": "09-takes/flow/out/S070-t01.mp4",
     "srcIn": 0.25, "speed": 1.0, "role": "own", "note": ""},
    {"shot": "BLACK", "inFrame": 54, "outFrame": 60, "source": null, "srcIn": 0, "speed": 1, "role": "black"}
  ]
}
```

- Film frames, half-open (`outFrame` exclusive); the segments tile `0..masterFrames` with no gap or overlap.
- `source` is relative to the project root; `null` or `""` is black. `srcIn` is seconds into the source; the source
  time at film frame f is `srcIn + (f - inFrame) x speed / fps`, whatever the source's own rate.
- Every other field (`role`, `note`, `raw`, `label`, ...) passes through untouched. `role: "sync"` marks a lip-synced
  segment in the Remotion labels; `label` replaces the label's second line.

Paths resolve against the project root: `--root` on each script, else `$FILM_ROOT`, else the current folder.

## Kdenlive (the editor for placing takes against audio)

```bash
python3 ~/.claude/skills/film-conform/scripts/edl_to_kdenlive.py 11-cut/rough-v18.json   # -> 11-cut/rough-v18.kdenlive
~/.claude/skills/film-conform/scripts/open_cut_editor.sh kdenlive 11-cut/rough-v18.json  # writes once, opens it
python3 ~/.claude/skills/film-conform/scripts/kdenlive_to_edl.py 11-cut/rough-v18.kdenlive   # -> rough-v18-edit-01.json
```

- One video track `picture` with a clip per segment (black segments are black colour clips); one audio track with
  the master WAV from frame 0; a guide per segment start ("S070 own"; guides do not move with clips, so they show
  the base cut). Media is referenced by absolute path, never copied. A speed other than 1 uses MLT's `timewarp`.
- The read-back matches clips to base segments in order, by source and speed, and keeps every base field. It prints
  each changed field, deleted segments, added clips, gaps and overlaps (`TILING`), sources too short for their
  segment (`FIT`, marked when the base had the same problem), and a moved or trimmed master WAV. Nothing is written
  when the segments do not tile, unless `--fill-black` (gaps become black) or `--allow-invalid`. It never writes over
  the base: the output is the first free `-edit-NN.json`.
- Check a written project without the GUI: `melt PROJECT.kdenlive -consumer xml:/dev/null`.

## Remotion Studio (trimming only)

```bash
# once: copy templates/cut-editor/parts.tsx and index.ts into src/pieces/cut-editor/ of a Remotion project
python3 ~/.claude/skills/film-conform/scripts/edl_to_remotion.py 11-cut/rough-v18.json      # edits/rough-v18.tsx, Root.tsx
python3 ~/.claude/skills/film-conform/scripts/remotion_to_edl.py src/pieces/cut-editor/edits/rough-v18.tsx
```

- Each segment becomes one literal `<Sequence key="seg-NNN">` on one `<Track>`, so the Studio timeline can move and
  trim it and save the numbers back. Remotion 4.0.545 timing: `from = inFrame`, `durationInFrames = frames x speed`,
  `trimBefore = srcIn x fps`, `playbackRate = speed`. The master is locked (its timing props are constants).
- Media is reached through folder symlinks under `public/cut-editor/` (Remotion's server answers 404 for a symlinked
  file but serves a real file through a symlinked folder). `--piece` and `--public` move both folders.
- An edit file, once written, is the director's: the writer refuses to replace one that differs.
- **Limits** (film 8): clips whose timing comes from props cannot be dragged, a double-click on a clip opens the
  code, and number props need `step 1` and integer validation (`references/lipsync-timeline.md`, section 6). Use
  Kdenlive whenever takes are placed against the song.

## Tested

`--help` on every script; on film 8's 184-segment rough cut, EDL to Kdenlive to EDL and EDL to Remotion to EDL both
gave the base segments back unchanged; `melt` loaded the Kdenlive project.

## OpenTimelineIO: out to DaVinci Resolve and other editors (untested)

OpenTimelineIO (OTIO) is an open timeline format and Python library from the Academy Software Foundation
(Apache-2.0). It is the path to DaVinci Resolve, and a second file beside the main one for Premiere. The idea of
using it as a hand-off came from the official Remotion skills; nothing here is copied from them. No exporter
is shipped in this skill and no OTIO file has been opened in Resolve from these films (December 2026). Arch Linux's
`opentimelineio` package (0.18.1) is on this machine.

How the frame EDL maps to it, when an exporter is written:

- One timeline at the film's rate, as a rational number (24000/1001 for 23.976, never 23.976 typed).
- A segment becomes a clip. Its media reference points at the **original file**, with the file's whole length as
  the available range; the clip's source range starts at `srcIn` in the source's own frames and runs the
  segment's length. A black segment becomes a gap.
- A speed other than 1 becomes a constant time warp on the clip over the original, never a file with the speed
  baked in. Whether Resolve reads OTIO time warps was not checked.
- Source links (URL, archive id, retrieval date, the sources-log row) go into each clip's metadata and into a
  marker on the clip, so they survive an app that drops metadata.
- Read it back with the same library and compare with the EDL, segment by segment, before anything is sent. A
  round trip that changes a number is a bug in the exporter.
- What OTIO does not carry, or what a given app ignores (scale and position, crops, disabled clips, alpha,
  clip metadata) is listed in the README that goes with it. The adapters for other formats (FCP 7 XML, CMX
  EDL, AAF) are separate plugins in recent OTIO releases; check which ones are present before relying on one.
- Which Premiere version imports OTIO outside a beta is unverified (December 2026). Kdenlive's own OTIO import was
  not checked either; the Kdenlive round trip above stays the tested path for our own edits.

## Handing the edit to an outside editor: a working edit, never a sliced render

The principle the director set on 8 Dec 2026, on a documentary whose cut went to an editor working in Premiere:
**an editor hand-over is a working edit on real source files, with handles and source links. It is never a render
sliced into pieces.** A sliced render leaves the editor unable to slip a clip, open a longer fragment of an archive
file or find where a frame came from, and it ties her to our 720p review size. A flat render of the cut is still
made and is welcome, as a review copy beside the working edit, never instead of it.

What the working edit holds:

- **Originals, as downloaded, never re-encoded.** The whole file is the media, so originals need no added handles.
  When her app cannot read a container, add a stream copy beside it (no re-encode) and say so. Her own media is
  referenced at her paths and not shipped.
- **Only what she cannot rebuild is rendered**: code-made pieces, composites, tags and labels. Each is rendered at
  the master size from real source time, with handles on both sides (24 frames each side in the 8 Dec plan), never
  frozen to fill the handle. Full-frame pieces in an editing codec (ProRes 422 HQ); layers with alpha in ProRes 4444.
- **The clean source under every composite**, on its own track, switched off. Each frame then has exactly one
  enabled picture path, and she can switch the composite off and work on the clean picture.
- **Source links on every archive clip**: in the clip's metadata and as a marker, plus a sources sheet (CSV and a
  readable HTML copy) with one row per use.
- **Markers for what is not finished**: placeholders under their final file names, held facts, held clips, and any
  editorial rule a frame must keep (for example a face that must not show before a given moment).
- **Her settings, not ours.** Frame size, rate, sound rate and colour space are hers. Our master size is a separate
  question settled in the project.
- **A README of one page**: what to import, where to put the folder, what the file does not carry and how she can
  restore it from her own sequence. **Checksums** for every file and a small script that checks the download.
- **Nothing goes to her without the director's yes.**

Formats, in the order we reach for them (December 2026; re-check, apps change):

| Format | Use | Why |
|---|---|---|
| FCP 7 XML (xmeml version 4) | main file for Premiere | carries clip metadata that lands in Premiere's own fields, scale and position, crop, speed and enabled flags |
| OpenTimelineIO (.otio) | DaVinci Resolve; a second file for Premiere | open format; see the section above for what it may drop |
| CMX 3600 EDL | last resort, cuts only | one picture track and little else |
| AAF | not used for Premiere | Adobe documents AAF import only from Avid Media Composer |
| a hand-written project file (.prproj, .drp) | never | undocumented format; writing one can corrupt her project |

Her edit comes back to us as data: read the returned XML or OTIO into the edit, check it like any edit
(`check_edit.py`), and render the film here. When the project's rules say the film is finished in code, her app
is her editing room, not our finishing tool.
