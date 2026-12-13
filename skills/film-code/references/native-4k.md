# Native 4K for code-made pictures

A code-made frame is rendered again at the master size, never upscaled. Film 5 was rendered natively at
3840x2160 after its eighth review cut was approved, and verified frame by frame against that cut. This file is
the render and its checks; the whole film's master, the upscale of generated picture and the upload package are
`film-finish`.

## Sizes

Review at the cut's working size, normally 1280x720. A documented design size can differ. Films 5 and 6
used 1920x1080 for review. Deliver code at native 3840x2160 after the director locks the edit at C10.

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
  hand edits between review and master. For a mixed film follow `film-finish`, “Which path for each element”.
  Keep clean generated plates separate from code. Upscale only the generated picture (untested for a mixed film,
  Nov 2026).

## The master render (film 5's shape)

1. Confirm the current cut is the approved version and reserve a fresh master name. Use
   [the render locks](rendering.md#pages-and-locks) and the same source fingerprint and resume checks
   as a review run. A source change invalidates the run.
2. Verify 3840x2160 and the expected built shot for every frame. A placeholder has the right dimensions too.
   Use `10-code/out/<piece>-4k-vNN/frames/` for the native render.
3. Run `python3 "$SKILLS/film-code/scripts/frame_hashes.py" manifest 10-code/out/PIECE-4k-v01/frames --size 3840x2160`
   with the actual piece and version. It writes `10-code/PIECE/frames-4k-v01.sha256.json`.
   Recheck the fingerprint and verify the manifest before encoding.

For a whole film, the finishing stage can use this H.264 upload example from film 5.
Substitute the real paths, frame rate and approved audio filter. Write BT.709 into the stream and container.

```bash
ffmpeg -nostdin -n -framerate 30 -start_number 0 -i 10-code/out/PIECE-4k-v01/frames/f%05d.png \
  -i 01-song/media/MASTER.wav \
  -map 0:v:0 -map 1:a:0 \
  -vf "scale=in_range=full:out_range=limited:out_color_matrix=bt709,format=yuv420p" \
  -af "<the same audio trim and pad as the review cut>" \
  -c:v libx264 -profile:v high -crf 16 -preset medium -pix_fmt yuv420p \
  -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
  -c:a aac -b:a 256k -ar 48000 -movflags +faststart+write_colr 13-final/master/out/SLUG-4k-upload-v01.part.mp4
```

Encode to a temporary file, hard-link it to the final name (which fails if the name exists), then remove the
temporary `.part.mp4` link. This is the H.264 upload file; the ProRes mezzanine master is made in `film-finish`.

## Checks before hand-off

- **Media**: ffprobe counts exactly the film's frames at the project rate (here 30/1) and 3840x2160, H.264 profile High, `bt709` primaries,
  transfer and matrix; duration equal to the review cut's; the encoder settings readable in the stream; the index
  (`moov`) before the media data (faststart).
- **Check sound against the approved cut.** For matching AAC settings film 5 hashed the AAC packets (payload, timestamps, priming and tail)
  of the master and of the approved review cut and required them equal.
- **The picture is the approved picture**: compare every frame of the master with the approved cut on 160x90
  thumbnails (`film-finish/references/master.md`); for the side-by-side look, at a fixed list of sample frames (film 5
  used seven, from the first frame to the closing tableau), decode the frame from the approved cut and from the master, and compare each with
  its source PNG on a 160x90 thumbnail: mean absolute error at most 5 and PSNR at least 27 for the encode against
  its own PNG, and the approved review frame against the 4K composition. A frame restaged on purpose is exempt and
  named. Publish the decoded pairs as a comparison page (`film-books`) only after every check passes.

Hand `film-finish` the native frames, manifest, verification record and comparison page. For a full-film
encode include its SHA-256 and checks under `13-final/master/`. Use the approved upload and master names.
