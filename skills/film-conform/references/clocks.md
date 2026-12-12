# Clocks: one convention, written everywhere

Every timing fault in the two worked-example films came from two tools meaning different things by "frame 208".
The cure is boring: one convention, stated in every data file, and a named clock for every number.

## The convention

> Frames are zero-based at N fps. Out points are exclusive. Seconds become frames with `ceil`.

- **Zero-based**: the first frame is 0. A film of 5,847 frames runs 0 to 5846.
- **Exclusive outs**: a range `[208, 5757)` contains 208 and not 5757. Its length is `out - in`, and the next
  range starts at the previous out. Lengths add up with no off-by-one.
- **The frame rate is part of the convention.** A frame number without a rate is not a time. Put `fps` at the
  top of each data file (film 2's edit file opens with `"fps": 24, "outFramesExclusive": true`).
- Write the sentence into the `_about` or `note` field of every data file, and into the project's `CLAUDE.md`.

## The clocks

| Clock | Zero is | Convert |
|---|---|---|
| Film frame | the first frame of the delivered film | the reference clock |
| Sound frame (song frame) | the first frame of the song or programme sound | film frame minus `soundStartFrame` |
| Shot-local frame | the shot's first frame | film frame minus the shot's film start |
| Source frame | the take's first frame, at the take's own rate | set per segment by `inFrame` |

Worked example, film 1 (30 fps): the film is 5,847 frames. An opener plays over film `[0, 208)`; the song
picture is film `[57, 5757)` of which `[208, 5757)` is visible; a closing clip is `[5757, 5847)`. Shot starts
are on the song clock, so song frame = film frame - 57, and that 57 lives in one small data file. Shot 01's
plate therefore begins with 151 frames nobody sees. A shot-local frame = film frame - 57 - the shot's
`startFrame`.

Worked example, film 2 (24 fps): the picture starts with the song, so film frame = song frame and the data
says so by having no offset at all.

Rules:

- Say which clock every field is on. `startFrame` in a shots file is on the sound clock or the film clock:
  write which in `_about`. Graphics data, captions and base frames are on the film clock.
- Keep the offset between clocks in exactly one place. In film 1 the numbers 5700, 90, 186.5 s, 104 frames and
  a fade colour were repeated across seven files, and a change meant seven edits.
- In a renderer with nested timelines (Remotion sequences), "the current frame" changes meaning with where a
  component is mounted: film frame at the root, sound frame inside the song's sequence, shot-local inside a
  shot's. Give each layer the film frame of its parent's frame 0 as a parameter (**film-graphics**).

## Seconds to frames

- A thing that starts at `s` seconds first shows on frame `ceil(fps * s)`, plus the clock's offset. With
  `ceil`, nothing appears before its sound. Film 1: a caption starting at `s` first shows on film frame
  `ceil(30 * s) + 57`.
- Film 2's picture-cut script used round-to-nearest (`int(s * fps + 0.5)`) for its fade and its lyric track.
  It was consistent inside that script. The fault to avoid is two tools with two rules.
- Frames to seconds for ffmpeg options: divide exactly and print enough digits (`a / fps` with nine decimals),
  or better, address frames by number (`trim=start_frame=`, `select=eq(n\,F)`), which is what the scripts here do.
- Word and line times come from the vocal, in seconds (**film-takes**, **film-text**). Convert once, in the
  generator, and store frames.

## Source frames and frame rates

- In and out points in the selects file are **source frames at the take's own rate**. Film 2's conform refused
  any take that was not 24 fps, because its edit was written in 24 fps source frames. `conform_take.py`
  accepts another rate and works out the speed from seconds.
- Film 1 wrote in-points in seconds (`inSec`) with a `speed`, because its takes were 24 fps and its film
  30 fps. Both forms work. Frames are exact and easier to check against a review sheet that prints frame numbers.
- **24 fps in a 30 fps film at speed 1**: five output frames for every four source frames, so every fifth plate
  frame repeats the one before, counted from each internal cut. A tracker must hold still there, and a freeze
  detector will count them.
- A fractional film rate is written as a ratio (`30000/1001`). The scripts take ratios; the film clock is still
  whole frames.

## Timestamps in the file

Frame N of a delivered film should sit at exactly N/fps.

- The concat demuxer rounds each part's boundary to microseconds. Film 1's join re-stamped every packet after
  joining (`-bsf:v setts=pts=N*3000:dts=N*3000:duration=3000:time_base=1/90000` at 30 fps); that needs
  parts encoded with no B-frames, so decode order is display order. `render_cut.py` does the same with the
  time base `1/(fps * 1000)`.
- Check it: list packet timestamps with `ffprobe -select_streams v:0 -show_entries packet=pts -of csv=p=0 FILM`
  and compare with `0, step, 2*step, ...`. Both films' checks do exactly this.
- Decode with `-fps_mode passthrough` wherever frames are counted. The older `-vsync 0` was removed from
  recent ffmpeg builds (the Claudia kit's sheet command failed on it under ffmpeg n9.1 until changed).
- Count decoded frames, not the container's header: `ffprobe -count_frames -show_entries stream=nb_read_frames`.

## Traps seen

- A shot table whose titles and prompts were the plan while the picture had moved on: frames were right, the
  words describing them were not (`references/data-files.md`).
- A shot map snapshot with no generator: moving a start moved the plates and not the graphics.
- An opener painted above the song for film `[57, 208)`: anything placed on the song clock before 151 was
  hidden. Know which ranges of a clock are visible.
- A fade that wraps only the plates: layers mounted outside it did not fade.
