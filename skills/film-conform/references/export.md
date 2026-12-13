# Export the approved picture and sound

## Encoding

For the plate cut use [cut and pickups](cut-and-pickups.md). For graphics use film-graphics section 8.
For the master and upload files use film-finish section 5. Always start from the approved inputs.
Each extra encode costs detail.

The November 2026 review exports used H.264 MP4, yuv420p and `-movflags +faststart`. Untagged picture
looked washed out in QuickTime. Convert the pixels correctly and tag BT.709 limited with
`-colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv`.
Film 1 used CRF 16 veryfast with no B-frames for assembled sections and CRF 14 medium with copied
sound for the composite. An intra-only ProRes 422 HQ working base allowed cuts on any frame but
used 6.2 GB for 3:15.

## Sound

Keep the approved recording intact. Copy approved sound packets for pickups. For a plate cut, the
second pass encodes the WAV once. Listen to both ends and measure generated or separated sound
because a silent stem once passed. See film-takes section 5.

If the director requests loudness adjustment, measure integrated loudness I and sample peak.

```bash
ffmpeg -nostats -i "$master" -af ebur128=peak=sample -f null - 2>&1 | tail -12
```

With `render_cut.py --target-lufs -14` and default `--peak-limit -1` the gain is
`min(-14 - I, -1 - peak)` dB with no compression. This is an optional house target.
A high peak left the kit demo at -21.7 LUFS. Ask whether to keep the recording or approve a different
master. Record measurements and gain. An effects mix needs its own approval.

## Captions

Use film-text section 7 for validation, naming, muxing and player tests. With the plate renderer add
`--captions FILE.vtt --captions-lang eng` to the build. It also accepts SRT, converts to `mov_text`,
clears the enabled flag in the temporary MP4 and checks that a requested track exists and is off.
Do not patch a published file in place.

## The cut record

Use `--record 11-cut/cut-vNN.json` so [the record](../templates/cut.json.tmpl) stays outside ignored
media. Otherwise `render_cut.py` writes `NAME-cut.json` beside the video. Trace a graphic export through
its own record to the base hash, props, scale and filters. Keep machine records intact. A film with
hand-created aliases and no build record could not be reproduced from its name.

## Delivery checks

| Inspect | Method |
|---|---|
| Packet clock, length, frozen inputs and unchanged shots | [Clocks](clocks.md#packet-timestamps), [revisions](revisions.md) and film-conform section 5 |
| Gaps, overlaps, repeats, dark regions and flashes | [Kit checks](kit-cut.md) for a kit book, the flash scan for any film, and the full black-region scan |
| Seams, faces at 100% and motion stops | Film-books section 7, film-takes section 2 and film-motion sections 5 and 6 |
| Stale frames, sequence boundaries, dropped graphics | Film-graphics section 9. Inspect frames unlike both neighbours and both edges of each element. |
| Text and captions | Film-text sections 4 to 7. Check bright and dark pictures at phone size. |
| Labels and cue sheet | Film-director section 6 against the final cut |

Report whether the cut plays cleanly first, then the path, duration, changes, remaining issues and
sheets of changed shots. Update `HANDOFF.md` with the cut, record, preceding checkpoint and invalidated
measurements. Leave playback on the director's machine to the director unless asked.

## Optional end screen

YouTube allows an end screen in the last 5 to 20 seconds of eligible videos at least 25 seconds long
(checked 12 Dec 2026). Check eligibility and preview placement at upload. A viewer can hide these elements.
Do not rely on them for essential credits.

Film 3 used about 15 s after the song. Darken the last shot over about a second. A faint glow at 7%
read as a dropout and 15% worked. Leave the song tail, then silence. Allow that interval explicitly
in the black scan. Leave platform controls to the upload. For a centred crawl and clearance use
`film-text/references/credits-and-labels.md`, “The end crawl”. Put placement in the upload notes under film-launch section 3.
