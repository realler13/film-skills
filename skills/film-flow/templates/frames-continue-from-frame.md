# Continue from a frame

Use `film-motion/references/joins.md` section 2 to pick, extract and join the frame.
For example, use the zero-based last moving frame after confirming the motion scan by eye.

```bash
bash "$SKILLS/film-motion/scripts/extract_frame.sh" 09-takes/flow/out/S029-t02.mp4 108 \
  08-frames/out/joins/S029-hold-f108.png
```

Use the PNG as `inputs.still`. Record `inputs.fromTake` as “S029-t02, source frame 108, unchanged”.
Use `continue` with no end frame. Record the PNG's `stillSha256`, and `stillVerdict: "GO"` once you have
looked at it: without them the card is held. Make the actions modest. A large one shows at the seam.

## Example prompt

> From the very first moment she shifts her weight and gives a nod. At about one second her free
> hand makes a short beckoning wave. She keeps the door open with her other hand throughout.
> Her face stays the face of the first frame. Her lips stay closed. Locked-off camera as in the
> first frame. No other people enter. No dialogue, no singing. No text, captions or subtitles.

## Check the card

- `useFrom` may begin at frame zero under the dissolve. Say which film frames each take covers.
- Look for early motion, stable camera and face, matching grain and light. Six frames of dissolve
  hid a colour change. Keep the joined clip under a new name and log both sources and the command.
- Allow one join per shot. Chains darkened. For more time propose another cut or one longer take.
