# Clocks

## The convention

Write the clock, fps and origin in `_about` or `note`. Frames start at zero. The end of `[208,5757)`
is exclusive. Length is `out - in` and the next interval starts at the previous out. A film of 5847
frames ends on frame 5846. Two tools once meant different things by “frame 208”.

| Clock | Zero | Conversion |
|---|---|---|
| Film | First frame delivered | Reference for plates' starts, captions, tracks on the cut and base frames |
| Sound | First frame of the recording | Film frame minus `soundStartFrame` |
| Shot | First frame of the shot | Film frame minus the shot's film start |
| Take | First source frame at its own rate | Use each segment's source in and speed |

Film 1 started its song on film frame 57 at 30 fps, under an opener ending at frame 208. The first
151 song frames were hidden. The song picture ended at 5757 and a closing clip ran to 5847.
For that old song-relative shot table, subtract both 57 and the shot's song start for a local frame.
The supplied plate scripts expect **film** starts and a full-length soundtrack. Convert once.
Film 2 had no offset. Keep offsets in one file. An ending once needed seven matching edits.
For nested compositions use film-graphics section 4.

## Seconds to frames

- Rough edit boundaries use `floor(seconds × fps + 0.5)` in both the checker and the labeller.
  Convert shared boundaries once, then subtract. Individually rounded lengths can drift.
- For words and caption stamps use film-text, “The word clock” and its clocks reference.
  For take placement use [the takes file](lipsync-timeline.md#3-the-takes-file).
- Source frame numbers in selects are exact. When FFmpeg needs seconds, divide by the source rate
  with sufficient precision (for example nine decimals). Prefer `trim=start_frame=...` for exact trims.
- At 1×, 24 fps to 30 fps gives five output frames for every four inputs. Expect one repeat in five,
  with phase set by the resampler. Match tracking to actual repeats before flagging a freeze.
- Keep a fractional rate as a ratio such as `30000/1001` where supported by the plate scripts.
  Use whole film rates for the supplied editor and lip timeline examples. Never truncate a rate to fit.

## Packet timestamps

Concat can round boundaries to microseconds. `render_cut.py` uses parts without B-frames so decode and
display order agree. For fps `p/q` it stamps packet N at `N × q × 1000` in time base `1/(p × 1000)`.
At 30 fps that is a step of 1000 at 1/30000. Film 1 used the equivalent step of 3000 at 1/90000.

```bash
ffprobe -v error -select_streams v:0 -show_entries packet=pts -of csv=p=0 "$new"
ffprobe -v error -select_streams v:0 -count_frames -show_entries stream=time_base,nb_read_frames "$new"
```

Compare every presentation time to N/fps in presentation order. Count decoded frames because header
counts can disagree. Use `-fps_mode passthrough` when extracting numbered frames. The old `-vsync 0`
command failed on the November 2026 FFmpeg n9.1 setup.
