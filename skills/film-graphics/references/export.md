# Export: an alpha overlay over a base film

Contents: 1 what a cut is · 2 the command · 3 what the script does · 4 what it does not check · 5 lighter cuts
and caption copies · 6 heavy renders · 7 revising a cut · 8 changing the ending without touching the body ·
9 delivery checks.

## 1. What a cut is

Four files in `11-cut/out/`, under a name nobody has watched before, plus a tracked copy of the record as
`11-cut/NAME.json` (`11-cut/cut-v01.json` for the name `cut-v01`):

| File | What |
|---|---|
| `NAME.mp4` | the base picture with the overlay on it, the base's own audio packets, and (when given) a caption track that is off until selected |
| `NAME-overlay.mov` | the graphics alone, ProRes 4444 with alpha. Laid over the base film at 0,0 in any editor it gives the same picture |
| `NAME-captions.en.vtt` | the caption file that went in (`film-text` makes and validates it) |
| `NAME-cut.json` | base, base SHA-256, entry, composition, props, scale, base filter, fps, frames, the check that ran, when |

Beside them, keep the **source as exported**: a copy of the graphics source in a checkpoint folder, or a tag in
version control (`checkpoints/before-<change>-YYYYMMDD/` in the layout). Film 1 kept one checkpoint folder per
cut and could rebuild any of them.

## 2. The command

```bash
BASE=11-cut/out/my-film-base-v01.mp4 ID=FilmVfx PREFIX=my-film PROPS='{"picture":false}' \
CHECK='npm run check && bash "$GRAPHICS/scripts/graphics.sh" check-tracks src/vfx/data/picks.json --tracks=src/vfx/data/tracks' \
VTT=src/vfx/data/my-film.en.vtt WORK="$SCRATCH/cut-v01" \
  bash "$GRAPHICS/scripts/export-cut.sh" cut-v01
```

It writes `11-cut/out/my-film-cut-v01.mp4` and its siblings (`OUTDIR`, default `11-cut/out`) and the record
`11-cut/cut-v01.json` (`RECORD_DIR`, default `11-cut`).
Run from the film root with `GRAPHICS` exported and `SCRATCH` on disk. Set `CHROMIUM_PATH`
if needed. Replace the sample `CHECK` with the project's checks in SKILL.md §9. Use the lead's
render slot (`film-workflows` §7). `scripts/export-cut.sh --help` lists every variable.

- `BASE`: the finished film, picture and sound, with no graphics (`11-cut/out/<slug>-base-vNN.mp4`; at the end,
  the upscaled base from `film-finish`). Its frame N must be composition frame N.
- `ID`: the graphics-only composition (transparent canvas, no audio, as many frames as the base).
- `SCALE`: the overlay's render scale; by default base width divided by `CANVAS_W` (1920). The overlay is drawn
  at that size, never enlarged afterwards.
- `BASE_FILTER`: an ffmpeg filter chain applied to the base picture before the overlay goes on (the levels line
  that undoes an upscaler's shift).
- `FRAMES=first-last`: a preview clip in `WORK` and nothing else.
- `REUSE=1`: composite the PNGs already in `WORK/png`.
- `CHECK`: set this command for a full export. The script skips it when unset or making a range preview.

Film 1 needed about ten minutes and 4 GB of scratch for 5,847 frames. Use its method for
a new delivery only with the correction measured on the current base. Copying another
film's levels changes the picture.

## 3. What the script does, in order

1. Refuses if any of the four output names exists. **Never export over a name someone has watched: the earlier
   cut is the only way back.**
2. Runs the supplied `CHECK` before a full render and stops on failure.
3. `remotion render ENTRY ID WORK/png --props=PROPS --sequence --image-format=png --scale=SCALE --gl=swangle`
   (`GL` changes the backend; keep the software renderer unless the composition needs the GPU). Remotion pads
   frame numbers to the width of the largest one; the script renames every file to `fNNNNN.png`.
4. Refuses if the overlay's size differs from the base's, or (full export) if the frame counts differ.
5. Composites in 4:4:4 with the picture's own matrix, then returns to the delivery format:
   ```
   [1:v]scale=out_color_matrix=bt709:out_range=tv,format=yuva444p[fx];
   [0:v]<BASE_FILTER,>format=yuv444p[bg];
   [bg][fx]overlay=format=yuv444:eof_action=pass,format=yuv420p[v]
   ```
   encoded `libx264 -preset medium -crf 14 -pix_fmt yuv420p` with the base's colour tags (BT.709 when it has none)
   at the base's frame rate, `-map 0:a:0 -c:a copy`, `-movflags +faststart`.
6. `-reinit_filter 0` on both inputs. Learned on film 1: the base changed colour tags mid-stream, and Remotion
   writes fully opaque overlay frames as RGB and the rest as RGBA; a filter graph that re-initialises at such a
   switch drops the overlay for two frames.
7. The overlay alone: `prores_ks -profile:v 4444 -pix_fmt yuva444p10le`.
8. With `VTT`: the file is muxed as a `mov_text` track, and the track's "enabled" flag is cleared. ffmpeg's MP4
   muxer sets that flag on the first subtitle track whatever `-disposition` says, and players read it as "show by
   default", so the captions would draw over the film's own styled words. The sidecar copy gets its own basename
   (`NAME-captions.en.vtt`; `CAPTION_CODE` sets the code): a player that auto-loads `<film>.vtt` would otherwise show it unasked.
9. Writes `NAME-cut.json`.
10. Every output is written beside its final name and renamed into place. The base is only read.

Checked when this skill was written, on a 90-frame test film: the cut has the base's frame count; its audio
packets hash the same as the base's; the caption track reads as off by default; frame N of the cut matches the
preview still of frame N; a second run under the same name is refused.

## 4. What it does not check, so you must

- **That the overlay and the base agree about any canvas offset or reframing.** The composite is at 0,0. Film 1's
  root composition carried `translate: '11px 2px'`; the approved picture had it baked in, the corrected base did
  not, and a prop (`canvasOffset: false`) had to match the base on every export. Over the wrong base every mark
  lands 7 px right and 1 px low, and an opaque replacement screen leaves the old picture showing along two edges.
  Record the base and the props in the cut's json and read them back before the next export.
- **That `BASE_FILTER` belongs to this base.** A levels line measured on one upscale is wrong on another.
- **That the data was measured on this picture.** `check_tracks.mjs --frames` covers tracks; hand-placed positions
  need previews over this base's frames.
- Only BT.709 bases were exported with this graph.

## 5. Lighter cuts and caption copies

- The lighter cut is the same command with more props and the next name
  (film 1: `"ticker":false,"counters":false,"picksLevel":"lite"` in the lighter cut).
- A copy to watch with the caption track instead of the styled words: add the word layers' switches as `false`.
- A layer whose pixel step depends on the delivery size (a ticker) must be set for the size being exported
  (`references/traps.md`).

## 6. Heavy renders

- Use an unused disk folder for `WORK`. The script clears its PNG folder before a fresh render.
  Film 2 needed 2 GB at 720p and 4.5 GB at 1080p for two passes. Clean scratch after verification.
- Follow `film-workflows` §7 for the lock, memory cap and long jobs. Film 2 took 2 h 5 min at
  two tabs and 1 h 35 min at one. Keep `CONCURRENCY=1`. For a split render run disjoint
  inclusive `FRAMES` ranges **in sequence** with separate scratch folders. Keep their PNGs,
  check each seam, combine in `WORK/png` and run the full export with `REUSE=1` and identical
  props. The preview clips are disposable.
- Bound every filter to its element's box. Film 2's defocus ran over the whole plate until it was bounded to each
  insert's box: a full render went from about 6 h 15 min to 1 h 35 min.

## 7. Revising a cut

1. Snapshot the source (a checkpoint folder or a commit).
2. Change the data or a component.
3. Look at stills over the delivered picture (`references/preview.md`).
4. Run the data checks and the type check.
5. Export under the next unused name (`cut-v05`, `cut-v05-lite`).
6. Update `11-cut/README.md` (which cuts are current, what each was made from) and `HANDOFF.md`.

## 8. Changing the ending without touching the body (film 1)

Film 1 swapped its closing clip after the body was approved. A JSON record says which seconds of which source
video, black lead and tail frames, gain and fade; a script writes a new base film whose frames before the closing
clip are copied packet for packet (the base was intra-only ProRes, so the cut is exact), then the new clip, with a
soundtrack rebuilt by the approved film's own recipe so the audio packets are identical up to the change. The new
clip is written through the inverse of the export's base filter, so the filter can stay on for the whole film. The
record keeps its evidence: word times for the spoken line, loudness of the old and the new line, which audio track
is the original language. Then the source tag, the closing caption and the caption file are updated to match.
The lesson: a base film is itself data; change one part of it with a recorded, repeatable step.

## 9. Delivery checks

- `ffprobe` the cut: codec, size, frame rate, frame count, the audio stream, the caption track.
- Split the cut into frames and read contact sheets of the whole film; read every frame around each cut and each
  graphic's first and last frame.
- Master tagged BT.709: an untagged file looks washed out in some players (from the Claudia films' notes).
- The flash check and the single-frame outlier scan belong to the final picture (`film-takes`, `film-conform`); a
  graphics pass that strobes fails them too.
- Run the provenance check (`film-director`): every generated or reconstructed shot carries its label in this cut.

## Rendering the overlay in ranges (film 3)

Export `BASE`, `ID`, `PROPS`, `WORK`, `CHECK` and the other cut settings from §2.
Set `ENTRY` and `SCALE` explicitly. Give each range its own empty folder so the renderer
cannot clear an earlier range. The example uses an inclusive end.

```bash
set -euo pipefail
part="$WORK/range-0-1199"
mkdir -p "$WORK/png" && mkdir "$part"
npx --no-install remotion render "$ENTRY" "$ID" "$part" --props="$PROPS" \
    --sequence --image-format=png --frames=0-1199 --scale="$SCALE" \
    --offthreadvideo-cache-size-in-bytes=1000000000 --concurrency=1 --gl=swangle \
    --chromium-flags='{"disable-partial-raster":true}'
# Check numbering, then collect each range as in export-cut.sh.
for png in "$part"/element-*.png; do
  n=${png##*element-}; n=${n%.png}
  mv -n "$png" "$WORK/png/$(printf 'f%05d.png' "$((10#$n))")"
done
# Run once all ranges are present.
REUSE=1 bash "$GRAPHICS/scripts/export-cut.sh" cut-v01
```

- Why: a whole-film render was killed at an 8 GB memory cap. Ranges under a cap finish, and a failed range is
  re-run alone.
- Overlap two ranges by a few frames once and compare the shared frames: they must be identical, or the
  composition depends on something outside the frame number.
- Check that the frame numbering of each run starts at the film frame, not at zero, before compositing.
- After a fix, copy the last export's PNG folder, re-render only the changed range into the copy, and export under
  the next name. Then prove that only that range differs (`film-conform`, `scripts/diff_exports.py`).
- Run each range inside the shared render lock and a memory cap (`film-workflows`).
