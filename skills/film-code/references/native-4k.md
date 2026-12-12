# Native 4K for code-made pictures

A code-made frame is rendered again at the master size, never upscaled. Film 5 was rendered natively at
3840x2160 after its eighth review cut was approved, and verified frame by frame against that cut. This file is
the render and its checks; the whole film's master, the upscale of generated picture and the upload package are
`film-finish`.

## Sizes

| Stage | Size | Why |
|---|---|---|
| Review, mixed film | the cut's working size (1280x720 in the director's process; film 6 cut at 1920x1080) | the piece cuts against takes at that size |
| Review, all-code film | the design size (film 5: 1920x1080) | nothing to match; the design size is the cheapest faithful view |
| Master | 3840x2160 | delivery for YouTube and X in 4K |

## Design at one size, scale the rest

- **Design at a base canvas and pass a pixel scale.** Film 5's film took `pixelScale` 1 or 2 over a 1920x1080
  design (1 for review, 2 for the master) and refused anything else. The canvas is `1920 x scale` by
  `1080 x scale`; the browser viewport matches it with device scale factor 1.
- **Every effect sized in pixels is multiplied by the scale.** Film 5's scan lines were computed on
  `floor(y / pixelScale)` and its bloom mask at the base size, so the 4K frame is the same picture with more
  detail, not thinner lines. List these in the build brief: line widths, scan lines, chroma offsets, blur radii,
  dither patterns, text sizes, texture canvases painted in code.
- **A 720p design scales by 3 to reach 3840x2160** (1280 x 3). Check that every pixel-sized effect still reads the
  same at the review scale and the master scale before the master render (two stills side by side).
- **Same edit data.** The master render reads the same timeline, slots and layer data as the approved cut; no
  hand edits between review and master. For a mixed film, code segments render natively at 4K from the edit data
  of the approved 720p cut while the generated picture is upscaled (`film-finish`; untested for a mixed film,
  Nov 2026).

## The master render (film 5's shape)

1. Refuse to start unless the approved cut is the current one, and unless the output name is free.
2. Take an exclusive lock on the frame folder.
3. Write or compare a **source fingerprint**: width, height, fps, frame count, antialias setting, GL backend,
   browser version, and a hash of every frame's sources. A fingerprint that differs from the saved one stops the
   render ("Source changed since checkpoints were rendered").
4. Verify every saved frame against its digest; list the rest as pending. Render pending frames with 3 software
   pages (film 5's default), checking each PNG is 3840x2160 and its shot is built.
5. Per frame: write the PNG to a temporary name, rename it, then write its digest. A PNG without a digest is
   adopted only if a fresh render gives the same bytes.
6. Re-check the fingerprint after the last frame, then encode.

The encode (film 5, H.264 for upload, BT.709 written into both the stream and the container):

```bash
ffmpeg -nostdin -n -framerate 30 -start_number 0 -i 10-code/out/PIECE-4k-v01/frames/f%05d.png \
  -i 01-song/media/MASTER.wav \
  -map 0:v:0 -map 1:a:0 \
  -vf "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p" \
  -af "<the same audio trim and pad as the review cut>" \
  -c:v libx264 -profile:v high -crf 16 -preset medium -pix_fmt yuv420p \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -c:a aac -b:a 256k -movflags +faststart+write_colr 13-final/master/out/SLUG-4k-master-v01.mp4
```

Encode to a temporary file and hard-link it to the final name, which fails if the name exists. Whether the upload
file is H.264 or a mezzanine (ProRes) is decided in `film-finish`.

## Checks before hand-off

- **Media**: ffprobe counts exactly the film's frames at 30/1 and 3840x2160, profile High, `bt709` primaries,
  transfer and matrix; duration equal to the review cut's; the encoder settings readable in the stream; the index
  (`moov`) before the media data (faststart).
- **Audio unchanged from the approved cut**: film 5 hashed the AAC packets (payload, timestamps, priming and tail)
  of the master and of the approved review cut and required them equal.
- **The picture is the approved picture**: at a fixed list of sample frames (film 5 used seven, from the first
  frame to the closing tableau), decode the frame from the approved cut and from the master, and compare each with
  its source PNG on a 160x90 thumbnail: mean absolute error at most 5 and PSNR at least 27 for the encode against
  its own PNG, and the approved review frame against the 4K composition. A frame restaged on purpose is exempt and
  named. Publish the decoded pairs as a comparison page (`film-books`) only after every check passes.
- **The frame manifest**: `python3 scripts/frame_hashes.py manifest 10-code/out/PIECE-4k-v01/frames --size 3840x2160`,
  which writes `10-code/PIECE/frames-4k-v01.sha256.json`; keep it with the encode.

Hand `film-finish` the master (in `13-final/master/out/`), its SHA-256, the frame manifest, the verification record
(`13-final/master/`) and the comparison page.
