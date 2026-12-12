# The 4K master and the upload file

Two files leave the finish, and both are the approved cut at a new size, never a different film:

| File | What it is | Example |
|---|---|---|
| **Master** (mezzanine) | the highest-quality copy kept: ProRes 422 HQ, 10-bit 4:2:2, the approved sound | film 4: `stop-slop-v8-4k.mov`, 3840x2160, 24 fps, 19.0 GB |
| **Upload file** | the file the video platform and X get: H.264 High, 4:2:0, BT.709 tags written in, AAC 48 kHz, faststart | film 4: `stop-slop-4k-upload.mp4`, 536 MB for 3:18.8 |

Both go in `13-final/master/out/` (git-ignored) as `<slug>-4k-master-vNN.mov` and `<slug>-4k-upload-vNN.mp4`,
with the caption files beside them; their checks and `SHA256SUMS` go one level up in `13-final/master/`, which git
keeps. Name both in `13-final/FINAL.md` with their SHA-256 and the line that made them. Never write over a name someone has
watched: a new export gets a new name.

## 1. The master

- From an upscale with no overlay (film 4): the Topaz result with the approved sound rejoined by packet copy
  (`references/upscale.md` section 7).
- From an upscale plus an overlay (films 1, 3): the composite of the overlay over the base, through the base
  filter. Keep the overlay alone too (ProRes 4444 with alpha), so the picture can be rebuilt in any editor.
- From code (film 5): the frame folder with its hash manifest, encoded once (`film-code/references/native-4k.md`).

**Colour tags on the master are not to be trusted.** Film 4's Topaz ProRes came back tagged with matrix bt470bg
and primaries and transfer unknown. Do not let an encode convert colour because of such a tag: the picture was
BT.709 at 720p and stays so. Write the tags in the upload encode (below) and check them there.

## 2. The upload encode

Film 5's line, shortened (its audio filter, thread counts and `-t` left out; code-made frames, BT.709 written into
the stream and the container):

```bash
ffmpeg -nostdin -n -framerate 30 -start_number 0 -i frames-4k/f%05d.png -i master.wav -map 0:v:0 -map 1:a:0 \
  -vf "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p" \
  -c:v libx264 -profile:v high -crf 16 -preset medium -pix_fmt yuv420p \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -c:a aac -b:a 256k -movflags +faststart+write_colr upload.mp4
```

From a BT.709 video master (no colour conversion, tags only):

```bash
ffmpeg -nostdin -n -i master-4k.mov -map 0:v:0 -map 0:a:0 \
  -vf "setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv,format=yuv420p" \
  -c:v libx264 -profile:v high -crf 16 -preset medium \
  -c:a aac -b:a 256k -movflags +faststart+write_colr upload-4k.mp4
```

- **Check the tags after the encode, every time.** In a test on synthetic files (ffmpeg n9.1, 30 Nov 2026) the
  output options `-color_primaries bt709 -color_trc bt709` alone left primaries and transfer "unknown" when the
  source carried no tags; `setparams` before the encoder, or the `h264_metadata` bitstream filter, wrote all three.
- Recorded settings: film 5 CRF 16, AAC 256k; film 3 (1080p) CRF 14, about 8.5 Mb/s, AAC LC 320k from the base's
  PCM; film 4's encode settings were not recorded (H.264 High, 536 MB for 3:18.8).
- Audio is encoded once, from the master's PCM or packet-copied when the master already carries the approved AAC.
- Captions do not go inside the upload file unless the director asks; they travel beside it (section 5). Film 3
  carried a caption track inside, off until selected, as well.

## 3. Loudness

The master keeps the approved mix. It is not normalised again without the director's yes.
`scripts/check_master.py --loudness --ref APPROVED` measures integrated loudness and true peak (ffmpeg ebur128)
on both and fails beyond 0.5 LU. Film 3: -15.0 LUFS integrated, peak -1.5 dBFS, the same as its 720p final
preview.

## 4. The checks

```bash
M=13-final/master
python3 scripts/check_master.py $M/out/<slug>-4k-master-vNN.mov --kind master --size 4k --ref 11-cut/out/<slug>-cut-vNN.mp4
python3 scripts/check_master.py $M/out/<slug>-4k-upload-vNN.mp4 --size 4k --ref 11-cut/out/<slug>-cut-vNN.mp4 \
  --loudness --black-scan --black-frame 0 --captions $M/out/<slug>.en.vtt --json $M/<slug>-4k-upload-vNN.check.json
```

| Check | Fails when |
|---|---|
| size, fps | not the master size or not the approved cut's frame rate |
| frames | not exactly the approved cut's frame count (counted from packets) |
| duration, length | video and audio differ by more than a frame, or the file's length differs from the cut's |
| audio | not exactly one audio stream |
| colour (upload) | primaries, transfer and matrix not all bt709, or range not tv |
| faststart (upload .mp4) | the index (`moov`) comes after the media data |
| loudness | more than 0.5 LU from the approved cut |
| black | a frame that is black in the cut is above 16.5 (8-bit codes) |
| black scan | a black stretch of 0.25 s or more that the cut does not have, or a black stretch of the cut that is gone |
| captions | the VTT or the SRT is missing, their cue counts differ, or a cue ends after the film |

Then look, from the file itself: one frame per bar on contact sheets, and full-size frames of every card, title,
covered screen and the last frame (film 3 looked at four sheets of 96 bars and nineteen full-size frames). For a
code-made or mixed master, compare fixed sample frames with the approved cut on a small grid
(`film-code/references/native-4k.md`: mean absolute error at most 5 and PSNR at least 27 on 160x90 thumbnails).

`film-launch/scripts/check_upload.py` checks the upload file again before any launch text describes it; the two do
not replace each other.

## 5. Beside the upload file

- The caption file as VTT and SRT in `13-final/master/out/`, from the caption track of the approved cut (`film-text`). Film 4's launch
  captions were the sung lyric only, 6.9 s to 2:38.4 of a 3:18.8 film.
- `FINAL.md` with every hash, the upscale record and the checks' results.
- The thumbnails and texts are `film-launch`'s.

## 6. X

The size and length X accepts on the day are not recorded in any project. Film 4's plan attaches the 4K upload
file (536 MB, 3:18.8) to a post from an X Premium account; whether X took it is not recorded. If X refuses the 4K
file, make a separate X encode from the same master (a smaller size or bitrate, the same frames and sound), check
it with `check_master.py` against the approved cut, and record it in `FINAL.md` as the X file. Never trim the film
to fit.

## 7. Disk

A 4K ProRes master is about 19 GB for three minutes; the overlay frames of a 1080p cut were 1.1 GB of PNG. Put
scratch on a disk with room (not a tmpfs), outside the project, in the scratch folder `CLAUDE.md` names; list the
master and upload file in `MEDIA.md`; keep the master and its record, and delete scratch only after the
master's checks pass and the director has watched the upload file.
