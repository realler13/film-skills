# Template: continue from a frame of the earlier take

For a take that stops moving before the cut does, or a shot that must run past one take. The new take starts
on the earlier take's **own frame**, so the two pictures meet; a short dissolve hides the small colour and
grain difference of the re-render.

## Steps

1. Find the join: the last frame before the freeze (film-takes or film-motion's motion scan gives the
   number; confirm by eye). Frames are zero-based.
2. Extract that frame exactly, with no scaling and no edit (`film-motion/scripts/extract_frame.sh`, or):
   ```bash
   ffmpeg -i 09-takes/flow/out/<ID>-tNN.mp4 -vf "select=eq(n\,FRAME)" -frames:v 1 -fps_mode passthrough \
     09-takes/flow/media/<ID>-join-tNN-fFRAME.png
   ```
   The PNG is an input sent to Flow, so it lives in `09-takes/flow/media/` (git-ignored).
   Record on the card that it is not an edit: "the frame is source frame FRAME of TAKE_A, extracted as it
   is, so the new take joins it without a jump."
3. Settings: Frames to Video · the model the picker shows · 720p · 16:9 · 4, 6 or 8 s · first frame = that PNG · no last frame · sound off where offered · one output (two where the stakes are high).
4. Prompt (below). Run it; match and review the take.
5. Join: take A up to the join, take B from its first frame, a 6-frame dissolve
   (`film-motion/scripts/join_takes.py`; length = frames of A + frames of B − the dissolve). The result is
   a new file under a new name in `09-takes/flow/out/` (`<ID>-join-vNN.mp4`, never over an existing name); the
   edit row in `11-cut/edit-decisions.json` points at it and its note names both takes and the command.

## Prompt

```
[The place and what is in frame, as the join frame shows it.] [Who, by looks and wardrobe], [what she is
doing in the join frame: holds the glass door open]. From the very first moment she moves: [two or three
small continuous actions: she shifts her weight, smiles and gives a small nod]; at about one second [one
clearer action: her free hand makes a small beckoning wave]. [What continues: She keeps holding the door.]
Locked-off camera, as in the first frame. Her face stays the face of the first frame. She does not speak or
sing; her lips stay closed. No other people. No text, captions or subtitles.
```

Why each part: "from the very first moment" because the join frame is a held pose and the model would
otherwise hold it; small actions because a large one would not match the frames before the join; the same
camera because any move shows at the seam.

## The card

- `useFrom`: "From its first frame at 1.0x: the old take fills film A-J, this one fills J-B (N frames). The
  review picks the exact join." (Frame 0 is usable here: it is the earlier take's own frame.)
- Checks: movement from the first second, never a held pose; the camera and the set stay where they are in
  the first frame; the face and its marks hold; nobody else; no text.

One join per shot. Chains of continuations darkened in the earlier films; a longer shot is better served by
one longer take or a cut.
