# Upscaling the generated picture

Use the provider quote for this source and output. Section 4 lists previous bills.
The script handles a single upload. Splitting a reel changes both the estimate and the map.

## 1. When, and in what order

Follow `references/paths.md` to build the source after C10. Upload a silent stream copy only.
Film 3 checked every decoded frame against its original after stripping sound. Check the
returned picture before rejoining the approved audio and rendering the native overlay.

## 2. The tool

Set `F` as in `film-finish`, `slug` to the film id and `version` to the locked version such as `v03`.
For a reel, substitute the mapped reel for `base` and give its outputs distinct names.
Bash needs GNU stat, ffprobe, jq, awk, curl and md5sum. The first two commands are offline.

```bash
M=13-final/master
base="11-cut/out/$slug-base-$version.mp4"
silent="$M/out/$slug-plates-$version.mp4"
up="$M/out/$slug-base-$version-4k.mov"
ffmpeg -n -i "$base" -map 0:v:0 -c copy "$silent"
bash "$F/upscale.sh" dry "$silent" --size 4k
bash "$F/upscale.sh" status
bash "$F/upscale.sh" balance
bash "$F/upscale.sh" estimate "$silent" --size 4k
```

- **`--size` is required** for `dry`, `estimate` and `run`: `4k` (3840x2160), `1080p` (1920x1080) or any `WxH`.
  There is no default, so nothing is priced or paid at a size nobody chose. The size must keep the source's
  aspect within 0.5% and must not be smaller than the source. From 1280x720, 4K is a factor of 3 and 1080p 1.5.
- The script defaults to `FILTERS='[{"model":"prob-4","auto":"Auto"}]'`, `ENCODER=ProRes`,
  `PROFILE='422 HQ'`, `CONTAINER=mov` and `POLL=20`. Topaz lists Proteus with this id and
  automatic settings. Starlight Precise 2.6 (`slp-2.6`) is legacy, succeeded by Starlight 2.7
  (checked 12 Dec 2026). The older model redrew detail and cost about five times as much
  in the November 2026 comparison. Check the chosen model and output settings before use.
- The request omits interpolation and audio. Check the returned rate, count and streams.
- Supply `TOPAZ_API_KEY` through the environment or point `ENV_FILE` at a protected file outside
  the project. Never print or copy credentials into a project, log or checkpoint.
- Download promptly. Polling again does not extend the link. Topaz deletes the files after
  seven days by default, sooner with a shorter lifetime (checked 12 Dec 2026). `run` writes
  `OUT.part`, probes it, renames it and requests remote deletion. Verify that response.
  A count or size mismatch exits 3. Keep the source and investigate before using the result.

## 3. Spending rules

- Follow `film-director` section 4 and any active studio hold in the latest dated spending decision
  (in December 2026: existing allowances or cashback only, no paid credits, fees or top-ups). Stop on unclear funding.
- Topaz pricing and upload rules (checked 12 Dec 2026) apply to the standard video request.
  Proteus costs 2 credits per billed gigapixel plus a data cost: 1 credit per GiB of estimated output, but
  1 per GiB of the source file for ProRes and VP9 outputs (developer.topazlabs.com model pricing). The scale
  step depends on the input and target. Creating an estimate spends no credits. Acceptance
  reserves credits. Topaz specifies billing at the lower bound and recalculates on upload.
  Show **both bounds**, estimated time, frame count, size, jobs and total cap at C10.
  Confirm fees for status and balance queries, which were free in November 2026.
- Check single-upload eligibility before reserving credits. Above both 500 MB and 1,000 frames
  Topaz supplies multiple URLs. The script stops before acceptance. Split at suitable cuts,
  update the map and quotes, and ask again. A multipart job needs a different uploader.
- Include any test on a new source type and any patch. Deduct earlier charges and outstanding
  commitments. Set `remaining` to the unused approved amount. The runner checks the full range
  for the next job, including on resume before acceptance. It cannot total other jobs for you.
  Using only the low estimate could put the reservation over the approved cap.

```bash
MAX_CREDITS="$remaining" bash "$F/upscale.sh" run "$silent" "$up" --size 4k
```

- `run` refuses an existing output. Keep the original input unchanged.
- **Never submit twice.** The request id, the size and the step are kept in the job record: with `OUT` in an
  `out/` folder it is `<name>.topaz.json` one level up (`13-final/master/`, kept by git), otherwise `OUT.topaz.json`;
  `STATE=FILE` names it explicitly, and a record already beside `OUT` from an older run is used first. After an
  interruption, run the same command again: it carries on with the same job. A different input path or size is refused.
  If interrupted during acceptance or upload, check the request status before resuming. Deleting that file and starting over is a second charge.
- Keep the job record in `13-final/master/` (estimate, settings, the service's reserve and
  commit transactions). Quote spend from that record, never from the estimate.
- **A test clip first** on a new kind of source (film 1: 3 credits) and check it as in section 5.
- **A refused spend is a stop.** When a permission check or the director's silence stops `run`, leave everything
  prepared (the estimate, the silent input, the native overlay, the remaining commands written into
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
python3 "$F/upscale_check.py" "$silent" "$up" --every 1 --report "$M/$slug-base-$version-4k.check.json"
```

Install NumPy and OpenCV for Python 3.11 or newer. The default stride is 3. Use 1 for final checks.
Frame counts and repeats always use every frame. The script reads the luma plane of both films exactly as coded (a conversion to RGB reads 8-bit H.264 and 10-bit ProRes
slightly differently and would invent a difference) and reports:

| Check | Passes when | Film 1 (1.5x) | Film 4 (3x) |
|---|---|---|---|
| frames | equal counts; no neighbour has under 80% of the own-frame error on sampled motion (every fifth stride) | 5,847 and 5,847; 174 of 174 | 4,771 and 4,771; 308 of 308 |
| shift (phase correlation against a plain Lanczos enlargement) | median within 0.227 source px, 95% of frames within 0.533 source px | median -0.15, -0.16 px | median -0.63, -0.61 px; 95% within 0.97 |
| levels | mean luma within 2.5 codes; the fitted line `result = gain x source + offset` printed | 1.44 codes low (gain 1.00333, offset -1.652) | 0.88 codes low (gain 1.00143, offset -0.997) |
| black | the result's mean on frames that are black in the source | not measured then | not measured then |
| repeats | broken repeats at most `max(1, repeat count // 50)`, inspect each exception | 1,265 intact | 148 intact |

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

For a full-length base carrying the approved mix, rejoin it by packet copy. For a reel, wait until
the composite is on the film clock and map the approved mix from the lock.

```bash
ffmpeg -n -i "$up" -i "$base" -map 0:v:0 -map 1:a:0 -c copy "$M/out/$slug-base-$version-4k-sound.mov"
```

Write to a new name. Film 3 checked that the picture packets of the result hashed the same as the upscale's and
that the sound decoded to the same samples as the base's (9,198,000 samples). Sizes: film 1's 1080p base was
6.2 GB of ProRes 422 HQ for 3:15; film 4's 4K was 19.0 GB for 3:19.

## 8. A patch instead of a second full job

When the cut changes after the upscale, upscale only the frames that are new. Film 2's preview-6 re-cut added 93
frames with no match in the old picture. The November 2026 notes record a 177-frame upload,
four segments and six neighbouring frames at each end. Those counts alone leave 36 frames
unexplained. Map each segment, cut and handle explicitly. Encode the patch near-losslessly
with the source's BT.709 tags, drop handles after the return and copy unchanged ProRes packets.
Match frames by content, not by frame number, and check the patched base like any upscale (section 5).

## 9. Archive material

Follow `film-director` section 6 for provenance and `film-motion` section 7 for reconstruction.
A model can invent faces. Keep documentary evidence intact. Ask before any restoration, document
it in credits and never send archive or a generated still to a video service as a shortcut.
