# Upscaling the generated picture

Everything here is dated November 2026: endpoints, model names, credits and prices are the service's own and
change. Run `status` and `estimate` and read the numbers the service gives you. The worked examples are the runs
of films 1, 2, 3 and 4 through the Topaz Labs video API, with this skill's script or an earlier copy of it.

Contents: 1 when and in what order · 2 the tool · 3 spending rules · 4 the runs so far · 5 the check · 6 undoing
the level shift · 7 audio · 8 a patch instead of a second full job · 9 archive material.

## 1. When, and in what order

Upscale **after the director calls the cut final at C10**, never before, and only the picture that was generated
(takes, stills moved in code, archive). Code-made picture is rendered again at the master size instead
(`references/paths.md`, `film-code`).

1. Correct the picture at its working size (conform, reframe, remove any canvas offset): this is the base film,
   `11-cut/out/<slug>-base-vNN.mp4`.
2. Measure every track and position on that picture (`film-graphics`).
3. Get the free estimate and the director's yes with a number (C10).
4. Upscale the base, picture only, into `13-final/master/out/`.
5. Prove the upscale did not move, re-time or re-level the picture (section 5).
6. Rejoin the approved sound by packet copy (section 7).
7. Render the graphics overlay natively at the master size over the upscale, with the film's own base filter
   (`film-graphics/references/export.md`).

Upscaling a film that already carries graphics softens the type and lets the model re-draw it. Film 4 did it
anyway, as one job; the trade-off is in `references/paths.md`.

## 2. The tool

```bash
B=11-cut/out/<slug>-base-vNN.mp4
scripts/upscale.sh dry $B --size 4k                  # free and offline: probes the file, prints the request
scripts/upscale.sh status                            # free; needs no key
scripts/upscale.sh balance                           # free
scripts/upscale.sh estimate $B --size 4k             # free: creates a request without accepting it
MAX_CREDITS=150 scripts/upscale.sh run $B 13-final/master/out/<slug>-base-vNN-4k.mov --size 4k     # SPENDS CREDITS
```

- **`--size` is required** for `dry`, `estimate` and `run`: `4k` (3840x2160), `1080p` (1920x1080) or any `WxH`.
  There is no default, so nothing is priced or paid at a size nobody chose. The size must keep the source's
  aspect within 0.5% and must not be smaller than the source. From 1280x720, 4K is a factor of 3 and 1080p 1.5.
- Settings by environment: `FILTERS='[{"model":"prob-4","auto":"Auto"}]'` (Proteus: stays faithful to the
  source, sharpens and cleans; every film so far); `ENCODER=ProRes PROFILE='422 HQ' CONTAINER=mov`; `POLL=20`.
  Another model on the same API (Starlight Precise, `slp-2.6`) re-draws detail and cost about five times as much.
- **No frame interpolation is requested**: the result keeps the source frame rate and frame count. The result has
  no audio.
- The key is `TOPAZ_API_KEY` in the environment or in `ENV_FILE`. Default: the film's root `.env` when it holds the
  key, otherwise the machine's shared key file `~/.config/film-secrets/topaz.env` (folder mode 700, file mode 600,
  only the `TOPAZ_API_KEY=` line; made 7 Dec 2026 so no film hunts for another film's `.env`). Never print it,
  never copy that file into a checkpoint or into another project: pass it by path (film 3 read film 1's file
  through `ENV_FILE`).
- `run` writes `OUT.part`, renames it, checks frame count and size (exit 3 on a mismatch), and deletes source and
  result from the service's storage (they would otherwise stay seven days).
- Upload the picture alone: a stream copy without sound (`ffmpeg -i base.mov -map 0:v:0 -c copy picture.mov`,
  written to `13-final/master/out/`).
  Film 3 uploaded a 211 MB picture-only stream copy of its base, every decoded frame with the base's own hash.

## 3. Spending rules

- **Estimate first, then ask.** `estimate` is free and reserves nothing. Show the director the lower figure (the
  one billed), the time, the frame count and the size, at C10 (`film-director`). The yes names the number.
- **`MAX_CREDITS` is the number in the yes**, set just above the estimate. `run` refuses without it, when the
  estimate's lower figure is over it, and when `OUT` exists.
- **Never submit twice.** The request id, the size and the step are kept in the job record: with `OUT` in an
  `out/` folder it is `<name>.topaz.json` one level up (`13-final/master/`, kept by git), otherwise `OUT.topaz.json`;
  `STATE=FILE` names it explicitly, and a record already beside `OUT` from an older run is used first. After an
  interruption, run the same command again: it carries on with the same job. A rerun at another `--size` than
  the record is refused. Deleting that file and starting over is a second charge.
- Keep the job record in `13-final/master/` (estimate, settings, the service's reserve and
  commit transactions). Quote spend from that record, never from the estimate.
- **A test clip first** on a new kind of source (film 1: 3 credits) and check it as in section 5.
- **A refused spend is a stop.** When a permission check or the director's silence stops `run`, leave everything
  prepared (the estimate, the upload file, the overlay rendered at full size, the remaining commands written into
  `FINAL.md`) and wait. On film 3 the master waited that way and was made later the same day.

## 4. The runs so far

| Film | Frames, fps | Size | Estimate | Billed (from the job record) |
|---|---|---|---|---|
| film 1 "Arch, by the Way" | 5,847 at 30 | 1280x720 to 1920x1080 | 41 to 46 | 41 (plus a 3-credit test) |
| film 2 "Please Approve" | 3,624 at 24 | 1280x720 to 1920x1080 | 25 to 28 | 25, then 2 for a 177-frame patch (section 8): 27 |
| film 3 "Five Percent (Still Mine)" | 4,599 at 24 | 1280x720 to 1920x1080 | 32 to 36 | 32, with `MAX_CREDITS=60` |
| film 4 | 4,771 at 24 | 1280x720 to 3840x2160 | 132 to 146 | 132 |

The 4K job cost about three times the 1080p jobs per frame. Use the estimate of your own film, never this table.

## 5. The check

```bash
uv run --script scripts/upscale_check.py 11-cut/out/<slug>-base-vNN.mp4 13-final/master/out/<slug>-base-vNN-4k.mov \
  [--every 3] --report 13-final/master/<slug>-base-vNN-4k.check.json
```

It reads the luma plane of both films exactly as coded (a conversion to RGB reads 8-bit H.264 and 10-bit ProRes
slightly differently and would invent a difference) and reports:

| Check | Passes when | Film 1 (1.5x) | Film 4 (3x) |
|---|---|---|---|
| frames | equal counts; each tested frame matches its own source frame better than its neighbours | 5,847 and 5,847; 174 of 174 | 4,771 and 4,771; 308 of 308 |
| shift (phase correlation against a plain Lanczos enlargement) | median within 0.227 source px, 95% of frames within 0.533 source px | median -0.15, -0.16 px | median -0.63, -0.61 px; 95% within 0.97 |
| levels | mean luma within 2.5 codes; the fitted line `result = gain x source + offset` printed | 1.44 codes low (gain 1.00333, offset -1.652) | 0.88 codes low (gain 1.00143, offset -0.997) |
| black | the result's mean on frames that are black in the source | not measured then | not measured then |
| repeats | every repeated source frame still a near-copy | 1,265 intact | 148 intact |

- **The shift limits are written in source pixels** so they hold at any factor (0.34 and 0.8 result px at 1.5x,
  0.68 and 1.6 at 3x). Film 4's own check carried fixed 1080p limits.
- **Flat frames are left out of the shift test** (source luma standard deviation under 2 codes): phase correlation
  means nothing on a black frame. Film 4's check reported its black last frame (4770, the fade) as a 1,970 px
  "shift" and so `pass: false`; film 2's reported 970 px on frame 3621, near its end.
- Exit status 0 when all pass. Keep the report in `13-final/master/` beside the job record and name it in
  `FINAL.md`.
- **A failing check goes to the director**, with the frames and the reason. Film 4: one outlier, the black last
  frame; the director approved the 4K as it was, and the acceptance is recorded with its date in `FINAL.md`
  ("What the director accepted as it is"). Never call a failing check a pass.
- Tested on synthetic pairs (Nov 2026): a plain Lanczos enlargement at 3x passed; a copy darkened by 4 codes and
  moved 12 px sideways failed on shift and levels.

## 6. Undoing the level shift

**Measured per film, never reused.** Film 1 came back 1.44 codes low, film 3 1.278, film 4 0.88, film 2 about
1.46. The report's `undoFilter` holds the line `y' = (y - offset) / gain` with the offset in the result's own
code values (times four for a 10-bit result):

| Form | When | Film 1's value |
|---|---|---|
| `tenBit` | a 10-bit result (ProRes 422 HQ is 10-bit) | `lutyuv=y='(val+6.608)/1.00333+0.5'` |
| `eightBit` | an 8-bit result | `lutyuv=y='(val+1.652)/1.00333+0.5'` |
| `tenBitKeepBlack` | when the linear form lifts black | leaves 10-bit 64 alone, full correction from 72, a ramp between |

- Pass the chosen form as `BASE_FILTER` to the overlay export (`film-graphics/references/export.md`), which
  applies it to the base before the overlay and records it in the cut's json. Nothing checks that a filter
  belongs to a base: keep the two together, and write the filter into `FINAL.md`.
- **Then confirm black is still black.** Film 2's first 1080p export put black at 18 after the linear undo; the
  second used the keep-black form (`lutyuv=y='val+clip((val-64)/8,0,1)*((val+6.948)/1.00408+0.5-val)'`).
  `scripts/check_master.py --black-frame F` measures it on a frame that is black in the approved cut.
- **Leaving it is a choice the director makes.** Film 4 left its 0.88 codes as they were, approved as it was. A
  mean shift under about one code is hard to see; record the decision either way.
- After the filter, compare the master's mean luma with the approved cut's: film 3's was 69.57 against 69.76.

## 7. Audio

Rejoin the approved sound by packet copy, so the sound is the approved sound bit for bit:

```bash
M=13-final/master/out
ffmpeg -i $M/<slug>-base-vNN-4k.mov -i 11-cut/out/<slug>-base-vNN.mp4 -map 0:v:0 -map 1:a:0 -c copy $M/<slug>-base-vNN-4k-sound.mov
```

Write to a new name. Film 3 checked that the picture packets of the result hashed the same as the upscale's and
that the sound decoded to the same samples as the base's (9,198,000 samples). Sizes: film 1's 1080p base was
6.2 GB of ProRes 422 HQ for 3:15; film 4's 4K was 19.0 GB for 3:19.

## 8. A patch instead of a second full job

When the cut changes after the upscale, upscale only the frames that are new. Film 2's preview-6 re-cut added 93
frames with no match in the old picture. They went out as one 177-frame clip (four film segments, each with 6
frames of the film's own neighbours on both sides, cuts included, dropped after; encoded near-losslessly with the
source's BT.709 tags) for 2 credits; every other frame of the new base is the old upscale's ProRes packet, copied.
Match frames by content, not by frame number, and check the patched base like any upscale (section 5).

The same shape is the plan for a mixed film's generated segments (`references/paths.md`).

## 9. Archive material

The same tool restores low-resolution archive, and the rules for real material apply: a model that re-draws
detail invents detail. Use the faithful model on anything the film presents as record, never one that re-draws
faces, and say in the credits that footage was upscaled (`film-director` owns the rules; `film-motion` lists which
methods invent pixels).
