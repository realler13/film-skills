# The conform chain

How one segment of a take becomes part of a plate. This is film 2's chain (its conform script, standard
library plus ffmpeg), generalised in `scripts/conform_take.py`. On one real shot of that film the script's
decoded frames were identical to the film's own plate.

## The filter chain

Let S be the take rate and p the numerator of the reduced film rate. For a segment `{file, inFrame: a, outFrame: b, frames: n, crop: [x, y, w, h]}` in a film of `W`x`H` at `F` fps:

```
trim=start_frame=a:end_frame=b, setpts=PTS-STARTPTS,
crop=w:h:x:y,                                                    (only with a crop)
scale=W:H:flags=lanczos:out_color_matrix=bt709:out_range=limited, setsar=1,
tpad=stop_mode=clone:stop_duration=0.25,                         (only when retiming or resampling)
minterpolate=fps=2F:mi_mode=mci:me=epzs:mb_size=16,              (only below the interpolation threshold)
settb=1/(p*1000), setpts=PTS*(n/F)/((b-a)/S),                            (only when the speed is not 1)
fps=F:round=near,                                                (only when retiming or resampling)
trim=end_frame=n, settb=1/F, setpts=N, format=yuv420p
```

The shot's segments are then joined with `concat=n=K:v=1:a=0` and encoded:

```
-an -sn -c:v libx264 -preset fast -crf 13 -r F -pix_fmt yuv420p -video_track_timescale p*1000
-colorspace bt709 -color_trc bt709 -color_primaries bt709 -color_range tv -movflags +faststart
```

Why each step is there:

- **`trim` by frame number**, not by seconds: frame numbers are what a review sheet prints, and they do not
  round. `setpts=PTS-STARTPTS` restarts the clock at the cut.
- **`crop` before `scale`**, in source pixels, validated: inside the take, and the plate's shape
  (`w * H == h * W`). A crop of another shape would stretch the picture.
- **`scale` with `out_color_matrix=bt709:out_range=limited`**: film 2's downloads were limited-range
  SMPTE 170M; the master is BT.709. Converting the matrix and tagging the output keeps colours where they were.
  If a take carries no tags or wrong ones, give its matrix with `--in-matrix` (for example `bt601`).
- **`tpad` with cloned end frames**: the frame-rate filter needs samples past the last source frame to emit
  the whole exclusive range; without them a retimed segment can come out a frame short.
- **`setpts=PTS*(n/F)/((b-a)/S)`** stretches or squeezes time; **`fps=F:round=near`** then picks the nearest source
  frame for each output frame. Without interpolation a slowdown at equal rates repeats frames.
- **`minterpolate`** at twice the film rate before the stretch, only when the speed is below the threshold
  (0.84 in film 2) and the segment has at least 4 source frames. It invents frames by motion compensation.
- **`trim=end_frame=n`, `setpts=N`**: exactly `n` frames, numbered from 0, whatever happened above.
- **CRF 13**: plates are an intermediate that the cut encodes again; one generation of loss is spent here on
  purpose, lightly. A joined take, which the conform will encode again too, was kept at CRF 4 (film-motion section 4).
- **`-video_track_timescale`** fixed, so every plate has the same clock.

After encoding, the script counts decoded frames (`ffprobe -count_frames`) and rejects a count other than `n`. The plate is written into a temporary folder inside the destination folder and renamed into place.

## What a speed costs

Speed = source seconds used / film seconds filled.

| Speed | Chain | Result | Lesson |
|---|---|---|---|
| exactly 1, same rate | no rate filter | the take's frames, one for one | the default; film 2 had 51 of 74 segments here |
| exactly 1, other rate | `fps` only | 24 into 30: one repeat per five output frames | film 1's whole film; tracks must hold on repeats |
| 0.84 up to 1 | stretch + `fps` | repeats: 57 into 61 frames is 4 repeated frames | fine on a gesture, visible on a slow pan |
| below 0.84 with interpolation enabled and at least four input frames | `minterpolate` + stretch + `fps` | invented in-between frames, may smear | film 2's last edit had 2 such segments (0.65x and 0.67x); an earlier round kept one at 0.505x, labelled a stop-gap |
| 1 up to about 1.25 | squeeze + `fps` | dropped frames | usually invisible |
| above 1.25 | same | fast-forward shows | |
| above 1.5 | same | obvious on a singing or speaking face | |

- Reviewers were given this table so that "stutter" and "smear" were reported with their cause.
- **Never slow below 1x without saying what it costs**: the note in the selects file says the speed and
  "4 repeats" or "interpolated", and the director hears it. `conform_take.py` prints it for every segment.
- Read “The rungs” in film-motion `references/edit-ladder.md` before requesting another take. Film 2 tried a different
  in-point first, then 0.9 to 1.1×, then other footage.
- Use [the placement checkpoint](lipsync-timeline.md) for a voice. Stretching to fit a slot drifts off consonants.
- Preserve real footage timing and framing. Document any authorised exception.
  Interpolation invents pixels. Inspect hands, hair and mouths at speed.
- `--no-interp` turns interpolation off (slow shots repeat frames instead); `--interp-below` moves the
  threshold. Change it per film, and write the film's rule into its `DECISIONS.md`.

## The other form: seconds and a speed (film 1)

Film 1's plate builder took `inSec`, an optional `speed` and `frames` per part, for 24 fps takes in a 30 fps
film:

```
crop=w:h:x:y, scale=1280:720:out_color_matrix=bt709:out_range=tv, setsar=1,
setpts=(PTS-STARTPTS)/speed, fps=30, tpad=stop_mode=clone:stop_duration=0.12,
trim=start_frame=S:end_frame=S+frames, setpts=PTS-STARTPTS
```

encoded `libx264 -preset veryfast -crf 15`, BT.709 tags, time scale 90000; it refused to publish a plate that
was not exactly the shot's length, and published with `os.replace`. Same ideas, seconds instead of source frames.

## Things that are not this chain

- **Re-framing over time** (a letterboxed take scaled up, a zoom that eases out): film 1 did this in a separate
  base-film conform with a zoom expression per part, leaving the frozen plates alone. Keep such corrections
  out of the plate chain unless every later tool will see the same picture.
- **A canvas offset baked into the picture**: film 1's pipeline shifted every frame 7 px right and 1 px down
  because it read a constant out of a source file's text. Overlays then had to agree with it. Put numbers like
  that in a data file, or better, do not have them.
- **Changing frame properties mid-stream**: a source whose colour tags or size change part-way makes a filter
  graph re-initialise and lose its frame count. Film 1 normalised such a source in a first pass and read it
  with `-reinit_filter 0`.
- **Sound**: plates are silent. The model's own sound on a take is dropped here; the approved sound goes on in
  the cut.
