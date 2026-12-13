# Google Flow readings

Check the actual account before quoting a run. Copy the date, mode, picker name, supported inputs,
lengths, aspect, resolution, sound control, outputs per click, quoted cost and remaining allowance
to `09-takes/README.md`. A November plan borrowed another model's rate without checking it.

## Modes

Google's [model table](https://support.google.com/flow/answer/16352836) and
[video instructions](https://support.google.com/flow/answer/16353334?hl=en), checked 12 Dec 2026,
list Omni Flash 1.2 for landscape and portrait. On the web select Video, then Ingredients
(add files, drag them or use `@` mentions) or Frames (start and optional end).
The table lists 3 to 10 seconds without a subscription and 3 to 15 for Plus, Pro and Ultra.
For the studio choices see [Modes](omni-modes.md). Write the method, not the model, into the plan; if the named
model leaves the picker, run one clip on the nearest model and compare before running the list.

[Extend](https://support.google.com/flow/answer/16935718), checked 12 Dec 2026, appends 3 to 10 seconds
at the end on the web for Plus, Pro and Ultra. It accepts up to three images. Do not apply that count
to a regular ingredient card. The studio's continuation uses an extracted frame.

## Credits

[Google's Flow rate table](https://support.google.com/flow/answer/16526234?hl=en), checked 12 Dec 2026.
These are credits per generated output. Check the picker again on the day. Do not hard-code the rates.

| Omni Flash 1.2 | Through 10 s | Each additional second through 15 s |
|---|---|---|
| Generate or edit at 720p | 3 per second | 6 |
| Generate or edit at 360p, outside the studio plan | 1 per second | 2 |
| Subscriber upscale to 720p or 1080p | 0 | 1 |
| Ultra upscale to 4K | 50 per output | 5 |

Extend charges for the added seconds at the corresponding base generation rate.
Two 4 s outputs at 720p cost 2 × 4 × 3 = 24 credits. One 15 s output costs 30 + 30 = 60.
Prefer at most 10 s. If a longer output is approved, enter the whole quoted output price as
`rate.per: "output"`. A flat per-second price would miss the higher band.
For finish decisions use `film-finish` section 2.

The same table gives 50 daily credits on any plan plus monthly allowances of 200 for Plus,
1,000 for Pro and 10,000 or 25,000 for the two Ultra tiers. Unused allowances do not roll over.
Check [account activity](https://support.google.com/googleone/answer/16287445?hl=en) against the run.
[Image generation and upscaling](https://support.google.com/flow/answer/16729550) use zero credits
but have daily limits that reset 24 hours after the first generation (checked 12 Dec 2026).
Reaching a limit stops the round. See `film-director` section 4 for who makes images.

**Example from 30 Nov 2026.** The original frame plan had 69 outputs, 304 s and 912 credits.
With retries it had 91 outputs, 402 s and 1,206 credits. That needs at least 25 daily allowances of
50 if there are no other credits. The plan preceded the move to ingredients. Recompute each new plan
with `film-motion/references/take-plan.md`, “Budget”.

## Check the return

Probe a download before setting the source clock. One 6 s request returned 4.03 s with black bars.
An earlier 8 s file measured H.264, 1280×720, 24 fps and 192 frames. Never assume those values.

```bash
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames -of csv=p=0 TAKE.mp4
```

## Unverified observations

- A 5 Nov 2026 guide said up to six standard images. Notes on 11 Dec 2026 said five or more.
  Record the actual count accepted. Five worked more often than six in our shots.
- Notes collected 5 Dec 2026 suggested Agent may merge references into a keyframe first. If an input
  disappears, check that setting before changing words. The notes also suggested roughly 3 s reference
  videos with sound ignored, no separate negative prompt field, a one-edit portrait conversion and
  a 30 s cumulative extension limit. Confirm these before relying on them.
- Notes of 23 Nov 2026 reported invisible SynthID and conflicting reports of visible marks and C2PA.
  Keep all provenance intact. Check the actual downloads and the account's commercial terms before release.
