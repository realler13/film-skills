# Editable timelines

The editor round trips use `scripts/edl_roundtrip.py`. Before handing over the edit, export and import
it unchanged. Compare all segments to the base. In December 2026 both routes preserved all 184 segments
on film 8 and `melt` loaded the project. Repeat with the actual media and versions.

## The frame EDL

Use a frame edit decision list. Convert from the mixed master-seconds schema in the project if needed.
This skill supplies no converter between the two. Set `conform` as in film-conform. Media paths resolve
against `--root`, then `FILM_ROOT`, then the current directory.

```json
{
  "fps": 30, "masterFrames": 60, "width": 1280, "height": 720,
  "audio": "01-song/media/master.wav",
  "segments": [
    {"shot": "S070", "inFrame": 0, "outFrame": 54, "source": "09-takes/flow/out/S070-t01.mp4",
     "srcIn": 0.25, "speed": 1.0, "role": "own", "note": ""},
    {"shot": "BLACK", "inFrame": 54, "outFrame": 60, "source": null, "srcIn": 0, "speed": 1, "role": "black"}
  ]
}
```

Tile `[0,masterFrames)` exactly. Source time at film frame f is `srcIn + (f - inFrame) × speed / fps`
seconds. A null or empty source gives black. Preserve extra fields on matched segments.
`role: "sync"` marks a synced segment in Remotion. `label` overrides its second label line.

## Kdenlive

```bash
python3 "$conform/edl_to_kdenlive.py" 11-cut/rough-v18.json
python3 "$conform/kdenlive_to_edl.py" 11-cut/rough-v18.kdenlive
```

When available, check loading with `QT_QPA_PLATFORM=offscreen melt 11-cut/rough-v18.kdenlive -consumer xml:/dev/null` (without the variable, a qtblend transition makes Qt abort where there is no display).
The director can open the existing project with
`bash "$conform/open_cut_editor.sh" kdenlive 11-cut/rough-v18.json`. Save, close and repeat the readback.

- One picture track holds originals by absolute path, colour clips for black and constant-speed
  `timewarp` producers for retimes. Check the master WAV starts at zero. Guides mark base starts
  and remain there when clips move. Use [the lip timeline](lipsync-timeline.md) for separate take tracks.
- The reader matches by source and speed in order. Check repeated clips, additions, deletions,
  moved sound and each source offset. An unchanged fractional `srcIn` should retain its original digits.
- The readers report tiling and source fit. `--fill-black` fills gaps. Use `--allow-invalid` for diagnosis
  only. A written file can still have FIT or master warnings. Review them before using the next free
  `-edit-NN.json`. `--base` and `--out` select explicit paths. Keep the base and watched versions intact.

## Remotion Studio (trimming only)

Copy [parts.tsx](../templates/cut-editor/parts.tsx) and [index.ts](../templates/cut-editor/index.ts)
to `src/pieces/cut-editor/` in a Remotion project.

```bash
python3 "$conform/edl_to_remotion.py" 11-cut/rough-v18.json
python3 "$conform/remotion_to_edl.py" src/pieces/cut-editor/edits/rough-v18.tsx
```

The lead can run `bash "$conform/open_cut_editor.sh" remotion 11-cut/rough-v18.json` with the installed
project CLI. This uses `src/pieces/cut-editor/index.ts` and `--no-open`. Repeat readback after saving.

- Each segment becomes a literal `Sequence` on a `Track`. In the December 2026 Remotion 4.0.545
  project, `from = inFrame`, `durationInFrames = frames × speed`, `trimBefore = srcIn × fps` and
  `playbackRate = speed`. Master timing stays constant. Props-based timings resisted dragging and a
  double-click opened code. Use Kdenlive for placement against sound.
- Folder links under `public/cut-editor/` worked when file links returned 404. Link only intended
  media folders. `--piece` and `--public` change locations. The writer regenerates `Root.tsx` from
  edit headers and refuses to replace differing edits. Use `--as` for a new variant.

## OpenTimelineIO handoff

No OTIO exporter ships here. December 2026 notes recorded `opentimelineio` 0.18.1 on one workstation.
Resolve time warps, Kdenlive import, Premiere support outside beta and adapter availability were
unverified. Test the recipient's version before depending on them.

- Use an exact rate (for example 24000/1001). Reference the original file with its full available range.
  Convert `srcIn` to its time base. Check consumed duration against `(outFrame - inFrame) × speed / fps`
  and displayed duration against the edit. Use a constant time warp for speed and a gap for black.
- Keep URL, archive id, retrieval date and source row in metadata and markers. Some editors drop metadata.
  Read the result back with the same library and compare segment by segment. Document lost transforms,
  disabled clips, alpha and metadata. Test any required FCP 7 XML, CMX or AAF adapter.

## Outside editor

A sliced review render leaves no handles for slipping a shot and no way to trace an original.
The 8 Dec 2026 handoff plan paired an editable timeline with a flat review copy.

1. Match the editor's size, rate, audio rate and colour space. Include the original downloads in full.
   Add a stream copy if a container is unreadable. Reference the editor's own media at the agreed paths.
2. Render only code pieces, composites, tags and labels the editor cannot rebuild. Use the master size
   and real source handles (24 frames each side in this plan), never frozen frames. Use ProRes 422 HQ for full frames and
   ProRes 4444 for alpha. Keep the clean source disabled beneath each composite, with one picture enabled.
3. Include the source metadata and markers above plus a CSV and readable source sheet per use.
   Mark placeholders under their final filenames, held facts, pending footage and editorial constraints.
4. Include a one-page README with import and recovery steps, checksums and a download check.
   Obtain the director's approval before sending.

For Premiere, test FCP 7 XML (xmeml v4) first. Check scale, position, crop, speed, metadata and enabled
flags after import. Test OTIO for Resolve or as an alternate. CMX 3600 is a cuts-only fallback.
Avoid writing native project formats by hand because a malformed file can corrupt the edit.

Adobe documents importing AAF exported by Avid Media Composer and converting Final Cut Pro X
`.fcpxml` before XML import in Premiere (checked 12 Dec 2026). Test other AAF sources separately.
On return, convert XML or OTIO to project data, check the master-seconds form with `check_edit.py`
and render in the agreed finishing pipeline.
