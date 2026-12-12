# Rendering safely

How films 5 and 6 rendered thousands of browser frames without losing a session, a frame or a watched version.
Commands are shapes to adapt; the project's own render script holds the real lines.

## The browser

- **Headless Chromium on SwiftShader**, a software implementation of the GPU:
  `--use-gl=angle --use-angle=swiftshader --enable-unsafe-swiftshader`, plus
  `--disable-accelerated-2d-canvas --disable-dev-shm-usage --disable-background-timer-throttling
  --disable-backgrounding-occluded-windows --disable-renderer-backgrounding` (film 5's launch flags). Remotion's
  equivalent is `--gl=swangle`.
- Why: the desktop GPU had crashed whole sessions under bursty WebGL load, and software rendering gives identical
  bytes every time. The cost is speed; buy it back with pages, not with the GPU.
- **Viewport equals the canvas**, device scale factor 1. Check the PNG's width and height on every frame (bytes 16
  to 23 of the file) and stop on a mismatch.
- **Block what the page should not load.** Film 5's renderer intercepted requests and failed the render on any
  external URL, image, media or font other than its two bundled fonts. A runtime asset you did not expect is a
  frame you cannot reproduce.
- **Fail on page errors.** Collect `pageerror` and console errors and stop the render if any appear.
- **Read the canvas, not a screenshot**: `canvas.toDataURL('image/png')` or `toBlob`, after `renderFrame(f)` has
  resolved. Return frame metadata (`{frame, id}`) with it and check that the frame and shot id are the ones asked
  for.

## Lost WebGL contexts

The browser can take a WebGL context away in the middle of a render (memory pressure, too many contexts, a
SwiftShader fault). After that the canvas reads back black or stale, and nothing throws. No film of ours has
recorded it yet; the guard is cheap, so every WebGL renderer carries it (idea from Lemo-Opuscar, December 2026).

- **Listen before anything is built.** Register a `webglcontextlost` listener on `window` in the capture phase
  (the event fires on the canvas and does not bubble; a capture listener on `window` still sees it), as an init
  script that runs before the page's own code. It sets a flag and records the frame being drawn.
- **Check the flag twice per frame**: before `renderFrame(f)` and again after the canvas is read, together with
  `gl.isContextLost()`. If either says lost, the frame fails: nothing is written, not even under a `.part` name.
- **Fail loudly, then retry the job, not the frame.** Close the page, log the frame number and the cause, and
  start a fresh page for the remaining frames. Never call `preventDefault()` to restore the context and carry on:
  rebuilt textures and render targets are new state, and state must never depend on history
  ([determinism.md](determinism.md) rule 4). Two failed retries in a row stop the render for a person to look.
- **Keep the context count low.** Chromium caps live WebGL contexts per page (16, December 2026) and drops the
  oldest when a new one passes the cap. One renderer per page; texture canvases are 2D, not WebGL; a renderer that
  is replaced is disposed and its context released.
- **Resume covers the gap.** The failed frame has no PNG and no digest, so the resume check
  ([Frames on disk](#frames-on-disk)) renders it again in the new page.

## One frame before the render

Before any full render (review or master), render one frame and look at it.

- Pick the hardest frame: the busiest shot, the brightest highlight, the thinnest lines, a frame with text.
- Render it with the real render path: same flags, same size, same page setup, written under the scratch name.
- Open it at full size and compare it with the piece's approved style frame, if it has one, or with the last
  approved version's frame at the same number. Check size, colour, fonts, every layer present, nothing clipped.
- Only then start the full render. Why: a wrong flag, a missing font or a dropped layer costs one frame here, and
  thousands of frames and a burned version name later.

## Motion blur (optional)

Code frames are sharp at every instant, so fast motion strobes. A camera smears it because its shutter stays open
for part of the frame. The same can be done deterministically. Not used in any of our films yet (December 2026);
try it on one shot before a whole piece. Idea from onetake, MengTo/Skills and the official Remotion skills,
written here in our own terms.

- **Fixed sub-frame times.** For frame `f`, take N captures at `t_k = (f + 0.5 x k / N) / 30`, `k = 0 .. N-1`.
  That is a 180-degree shutter: open from the frame's own time for half a frame. N and the shutter angle are
  written in the piece's manifest and fingerprint; they are part of the determinism contract
  ([determinism.md](determinism.md) rule 9).
- **No capture crosses a cut.** All sub-times of frame `f` sit inside `[f, f + 0.5)` in frames, so a cut on frame
  `f + 1` is never blurred into frame `f`. The scene must accept fractional `t`; a `timeToFrame` that floors gives
  N identical captures. Check that the captures of one moving frame differ.
- **Average in linear light**, outside the browser: decode the N PNGs, convert sRGB to linear, sum in float in the
  order `k = 0 .. N-1`, divide, convert back and round with one fixed rule, write one PNG. That PNG is the frame;
  it is hashed, ledgered and resumed like any other. The sub-captures live in a work folder and are not frames.
- **Cost**: N times the render time and the slot time for the blurred range, plus the averaging pass. At N = 8 a
  blurred 3-minute piece costs as much as eight renders of it. Count it against the render slots
  (`film-workflows/scripts/render_slot.sh`) and blur only the shots that need it (a per-shot flag in the timeline
  data, not a global switch).
- **Prove it like any frame**: render a blurred sample twice and compare bytes
  ([determinism.md](determinism.md#proving-it)).

## Pages and locks

- **At most 3 or 4 pages on one machine.** Film 5 allowed 1 to 4 workers and shared four SwiftShader page slots
  between the master, the Shorts and QA: each slot is a file locked with `flock -n`, a job takes as many as it
  needs and waits for the rest. Film 6 allowed 1 to 3 film pages and kept one for the screen-plate exporter.
- **One render of a piece at a time.** Film 5's 4K master took an exclusive `flock` on a lock file in its frame
  folder ("Another process owns the master render lock"); film 6's renderer re-ran itself under `flock` on a
  picture lock. The kernel releases a `flock` when the process dies, so a crash never leaves a stale lock.
- **The machine-wide render slot and memory cap** are `film-workflows` (`film-workflows/scripts/render_slot.sh`,
  `film-workflows/scripts/capped.sh`; two heavy renders at most). Wrap the project's render command in both.
- Keep the machine awake for long renders and restore the setting afterwards (`film-workflows`).

## Frames on disk

- **Folder per render**, `10-code/out/<piece>-vNN/frames/`, frames named `fNNNNN.png` by film frame. `out/` is
  git-ignored at any depth; keep frame folders off RAM-backed scratch too.
- **Write, then rename.** Each PNG goes to a temporary name (`.part`, or a work folder) and is renamed into place,
  so a killed render never leaves a half-written frame under a real name.
- **Hash every frame.** Film 5 kept a ledger beside every encode (`<movie>.sha256.json`: algorithm, from, to, one
  hash per frame, the source signature per frame, the frame folder); its 4K render kept one `.sha256` file per
  frame and wrote it **after** the PNG, so a PNG without a digest is an orphan that is adopted only when a fresh
  render of that frame gives the same bytes.
- **Resume from validated frames only.** On restart, every saved frame is checked (valid PNG, right size, ends
  with IEND, hash matches the ledger); missing or damaged frames are rendered again.
  `python3 scripts/frame_hashes.py missing DIR --from IN --to OUT --size WxH` prints the list.
- **Cache keys follow the inputs.** Film 6 keyed each shot's frame folder by a hash of the code, the camera and
  layout data, the game input and the footage used inside that shot's interval: dropping in a new take re-renders
  only the shots it plays in.
- **Reuse an old version's frames** only after checking both its hash and its source fingerprint (film 5's
  `--base` option hard-linked verified frames from the previous version and rendered only the frames whose
  sources had changed).

## Fingerprints and versions

- **Fingerprint the inputs before and after.** Film 5's 4K render recorded width, height, fps, frame count,
  antialias setting, GL backend, the Chromium version and a hash of every frame's sources; film 6 hashed source
  folders, data, the shot table, slot media and the master WAV into an "edition" id. Both re-checked at the end
  and refused to encode if anything had changed during the render.
- **Never overwrite an encode.** The renderer refuses an existing output name. Film 5's review cuts were
  `-v1` to `-v8`; film 6's renderer picked the next free version unless the inputs matched the last one exactly,
  in which case it reported "Already verified". Publish the movie by hard-linking a finished temporary file to the
  final name, which fails if the name exists.
- **Scratch name first.** Build to a scratch name, look at it, then render under the version name: a first build
  with a mistake otherwise burns the name (film 6's trap). [One frame before the render](#one-frame-before-the-render)
  is the smallest form of this.

## The encode

Film 5's review encode (frames piped or read from the folder, master WAV muxed, padded only at mux time):

```bash
ffmpeg -n -framerate 30 -start_number 0 -i 10-code/out/PIECE-v01/frames/f%05d.png -i 01-song/media/MASTER.wav \
  -map 0:v:0 -map 1:a:0 \
  -af "atrim=start_sample=0:end_sample=END,asetpts=PTS-STARTPTS,apad=whole_len=LEN,atrim=end_sample=LEN" \
  -c:v libx264 -pix_fmt yuv420p -crf 18 -preset medium -c:a aac -b:a 256k -movflags +faststart \
  10-code/out/PIECE-v01/PIECE-review-v01.mp4
```

Film 6's added the BT.709 conversion and tags (`-vf scale=out_color_matrix=bt709:in_range=full:out_range=tv`,
`-colorspace bt709 -color_trc bt709 -color_primaries bt709`, the `h264_metadata` bitstream filter, `+write_colr`);
the 4K line is in [native-4k.md](native-4k.md).

## Checks after the encode

- `ffprobe -count_frames`: codec, size, pixel format, `30/1`, exact frame count, both streams start at 0, duration.
- **Audio untouched.** Film 5 muxed a PCM copy and compared the hash of its first N samples with the WAV's, then
  checked that the pad was exactly the expected number of silent samples. Film 6 measured the lag against the WAV
  by correlation (0 samples at every checkpoint) and checked every video PTS.
- **Every frame written is a real frame.** Scan for black frames, wrong sizes and missing layers before encoding
  (a Blender run wrote 17 black frames with exit code 0; a Remotion render dropped a whole layer on 2 of about
  1,650 frames, `film-graphics` section 11).
- **Measure on the renderer's frames**, not on the 4:2:0 encode: thin coloured lines measured 3 to 4.6% uneven in
  an H.264 file and 0.3 to 0.6% in the source frames.
- **Look at it.** Contact sheets per shot (first, middle, last frame), then single frames at full size.
