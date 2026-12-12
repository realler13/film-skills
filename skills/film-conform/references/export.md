# Final export of the picture with sound

What leaves this skill is a film file, its cut record, and the proof that it is what the data says. If a
graphics pass follows, this film is its base and the delivered film is exported by **film-graphics**.

## Encodes that were used

All H.264 in MP4, yuv420p, tagged BT.709 limited range (`-colorspace bt709 -color_trc bt709
-color_primaries bt709 -color_range tv`), `-movflags +faststart`. Model versions and tool versions are as of
November 2026.

| Stage | Film | Encode |
|---|---|---|
| plate | film 2 | `libx264 -preset fast -crf 13`, silent, time scale 24000 |
| plate | film 1 | `libx264 -preset veryfast -crf 15`, silent, time scale 90000 |
| joined take (a source the conform encodes again) | film 2 | `libx264` CRF 4 |
| picture cut | film 2 | per shot `libx264 -preset fast -crf 15 -g 48`; joined by copy; sound AAC 320k; lyrics as a `mov_text` track |
| assembled film | film 1 | per section `libx264 -preset veryfast -crf 16 -bf 0`; joined by copy on an exact packet clock |
| graphics over a base | film 1 | `libx264 -preset medium -crf 14`, sound packets copied from the base (**film-graphics**) |
| film by sync map | the Claudia kit | CRF 16 (23 for a draft), AAC 256k; parts joined with AAC 320k |

- Tag the colour. The claudia.gallery method notes that an untagged master looks washed out in QuickTime.
- Each generation of encoding costs a little. The chain here is take, plate (CRF 13), cut (CRF 15), and
  possibly an overlay composite (CRF 14). Do not add generations: a cut is rendered from plates, not from the
  previous cut.
- A base film for an upscale or a heavy graphics pass can be an intermediate codec instead (film 1 used
  ProRes 422 HQ for its upscaled base, 6.2 GB for 3:15). Intra-only codecs also allow exact cuts at any frame.
- `render_cut.py` defaults: `--crf 15 --preset fast --audio-bitrate 320k`, no B-frames, keyframe at every shot.

## Sound

- **The approved sound goes on unchanged.** It was chosen by ear at a director's checkpoint
  (**film-director**). Film 1's pickups copied the master's sound packets; film 2's cut encoded the master WAV
  to AAC 320k once.
- **Add the sound after the picture is whole**, in its own pass. The claudia.gallery method records that
  muxing the song in the picture's encode pass once lost the last two seconds.
- **Check the lengths.** `render_cut.py` refuses a sound more than one frame longer or shorter than the
  picture unless told otherwise.
- **Loudness, if a platform needs it**: one plain gain toward -14 LUFS, the sample peak kept under -1 dBFS, no
  compressor and no limiter. This is the Claudia kit's rule, measured with ffmpeg's `ebur128=peak=sample`.

  ```
  ffmpeg -nostats -i SOUND.wav -af ebur128=peak=sample -f null - 2>&1 | tail -12     # I: ... LUFS, Peak: ... dBFS
  render_cut.py ... --target-lufs -14                                                 # gain = min(-14 - I, -1 - peak)
  ```

  When the song's peak stops the gain short (the kit's demo sat at -21.7 LUFS for that reason), the choices
  are a louder master made before the cut, or leaving it. Both change or keep what the director approved by
  ear, so the director decides. The measured values go into the cut record.
- A sound file that is silent can come out of a tool with exit code 0 (a stem separation did, in film 2).
  Measure the level of any generated or separated sound before it goes near a cut (**film-takes**).

## Captions

- Attach the caption file as a track, **off until the viewer selects it**: `render_cut.py --captions FILE.vtt
  [--captions-lang eng]`. A `.vtt` or `.srt` becomes a `mov_text` track.
- ffmpeg's MP4 muxer sets the "enabled" bit on the first subtitle track whatever `-disposition:s:0 0` says, and
  players read that bit as "show by default". Film 1 found this when a player drew captions over the film's own
  lyric treatment, and cleared the bit after muxing (one byte in the track header). `render_cut.py` does the
  same on its temporary file before publishing, and its check fails if the track is still on.
- A player may load a sidecar named like the film on its own (mpv loads `film.vtt` and `film.en.vtt`). Give a
  sidecar meant for upload another base name (`film-captions.en.vtt`).
- A browser may not show an MP4's embedded caption track at all (the director's did not, on film 2). Say so
  when captions matter.
- The caption file itself (built from the same word data as on-screen lyrics, validated on its own) is
  **film-text**.

## The cut record

`11-cut/cut-vNN.json`, tracked by git (`templates/cut.json.tmpl`). `render_cut.py --record` writes it there (without
`--record`, as `NAME-cut.json` beside the film, inside the git-ignored `out/`); an overlay export
writes its own with the base film, the base's SHA-256, the props, the scale and any base filter
(**film-graphics**). With the two records, any delivered file can be traced to its inputs.

Never edit a record by hand, and never export a film without one. Film 1's picture revisions were named and
linked by hand, with helpers kept in a temp folder; no file says exactly how.

## The graphics export, for orientation (film-graphics owns it)

Film 1 (run many times): the graphics render as PNGs with alpha and are laid over a base film whose sound
packets are copied; the caption file is rebuilt and validated first and attached off by default; outputs are
the film, the overlay alone (ProRes 4444), the caption sidecar and the cut record; every output is written
beside its final name and renamed.

Film 2, **as its tools README states it, not from a run** (the upscale and the final export had not been run
on that film when these skills were written): the export renders two passes, composites them in 4:4:4 (a light
pass screen-blended, an over pass on top), copies the base's sound, adds the lyrics as a caption track that is
off by default, checks the frame count, writes the passes alone as ProRes 4444 and records everything in
`-NAME-cut.json`. It refuses an existing name and runs the data checks first (a switch skips them and the
record says so). A full cut needs about 2 GB of work space at 1280x720.

## Delivery checks

From the two films and the claudia.gallery method. None of these is automatic in this skill; route to the
skill named.

| Check | How | Owner |
|---|---|---|
| frame count and clock | `render_cut.py` does it; by hand, packet timestamps (`references/clocks.md`) | here |
| unchanged shots identical to the last cut | psnr or frame hashes over the unchanged ranges (`references/revisions.md`) | here |
| frozen media unchanged | `freeze.sh verify` | here |
| black at the start or end, gaps, a take used twice | the kit's `cut audit` (`references/kit-cut.md`); `check_plate.py` for plates | here |
| the whole film on contact sheets, seams, faces at 100% | sheets from base frames | **film-books**, **film-takes** |
| freezes and stops | a motion scan, then eyes on each candidate | **film-motion** |
| flashes | the kit's `cut flash FILM.mp4`, after WCAG 2.3.1: more than three flashes in any second fails; report the time, the director decides | `references/kit-cut.md` |
| single-frame outliers and pops (a stale frame from a render worker, an off-by-one at a sequence edge or a range seam); dead time in a graphics layer | a scan of the final for frames unlike both neighbours; sheets around every element's first and last frame | **film-graphics** (section 9) |
| text that does not read (too small, low contrast, under a hand) | stills over the delivered picture, bright and dark, at phone size | **film-text** (its reading floor) |
| every sung or spoken word on screen at its time; caption file valid | the lyric gate and the caption validator | **film-text** |
| every generated or reconstructed shot labelled; cue sheet | the provenance check | **film-director** |

## Handing the film over

- Give the director the file's path, its length, what changed since the last cut, and sheets of the changed
  shots. Open or play a video only when asked.
- Do not delete the previous cut.
- Update the handoff file: the new cut's name, its record, the checkpoint that preceded it, what is now stale
  (base frames, tracks on re-conformed shots).

## The end screen (film 3, November 2026; platform figures to be re-checked)

- Length: about 15 s after the song's end, inside the platform's 5 to 20 s end-screen window.
- Picture: the last shot darkens over about 1 s into a calm near-black plate (the film's own dark, not pure black)
  with a faint dim glow or grain. At 7% the glow read as a dropout; 15% did not.
- Nothing drawn for the platform: no buttons, no "subscribe", no logos. The director places the platform's own
  elements at upload.
- Layout: first version, the centre and the left two thirds kept free. Final version: end credits crawl up the
  middle third for the whole span and the platform's elements go left and right (**film-text**).
- Sound: the song's own tail, then silence. No new music.
- Checks: the black-region scan allows this span by name; captions end with the song; the upload notes say where
  the elements go (**film-launch**).
