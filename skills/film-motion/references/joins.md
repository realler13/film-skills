# Joins: continuing a take and hiding the seam

A join makes one source clip out of two takes. Use it when a take is right until it stops moving, or when a shot
must run longer than one take. The method: generate the second take **from a frame of the first**, so the two
pictures meet, then cross-dissolve over a few frames to hide what the re-render changed.

## 1. When to join, and when not

Use [motion-audit.md](motion-audit.md) section 4 first. A continuation costs another take.

Do not join to rescue a sung or spoken take across words: the lips will not line up over a dissolve. Put a join
between lines, or reshoot the line (`film-seedance`).

## 2. Step by step

1. **Find the last good frame of take A.** `scripts/motion_scan.py` on the take's frames gives a candidate; confirm
   by eye on a strip of frames. Note the source frame number N.
2. **Extract frame N as it is.**

   ```bash
   bash scripts/extract_frame.sh 09-takes/flow/out/S029-t02.mp4 N 08-frames/out/joins/S029-hold-fN.png
   ```

   Keep the actual pixels and dimensions. An edit, resize or planned end still can jump
   at the seam. Use the frame the viewer just saw.
3. **Generate take B** with that PNG as its first frame (`film-flow` for the prompt rules). The prompt must say that
   the subject moves from the very first moment, name the small actions and when they happen, and lock the camera
   "as in the first frame". Describe the movement from the supplied frame. See `film-flow` section 7 and `film-flow/references/prompt-rules.md`.
4. **Plan the numbers** with [../templates/join-plan.md](../templates/join-plan.md): which frames of A, which
   frames of B, the dissolve, the total, and the film frame where the join falls.
5. **Join.**

   ```bash
   python3 scripts/join_takes.py 09-takes/flow/out/S029-joined-r01.mp4 --a 09-takes/flow/out/S029-t02.mp4 IN_A OUT_A --b 09-takes/flow/out/S029-t05.mp4 IN_B OUT_B --dissolve 6
   ```

   Length = (OUT_A - IN_A) + (OUT_B - IN_B) - N_dissolve. Both takes must have the same size and frame rate. The
   result keeps take A's colour tags, so the conform treats it exactly like a raw take, and it is nearly lossless
   (x264 CRF 4) because the conform will encode it again. The script verifies the frame count and refuses an
   existing output name. It prints the rebuild command.
6. **Place it.** The joined clip sits beside the takes in `09-takes/<supplier>/out/` under a new name
   (`<ID>-joined-rNN.mp4`); point the shot's segment at it in
   `11-cut/edit-decisions.json`, and write both takes, their frame ranges and the rebuild command into the shot's note
   (`film-conform`). Take a checkpoint of the edit first, and keep the previous cut under its own name.
7. **Look at the seam** at speed, and again frame by frame across the dissolve.

## 3. Worked example: film 2, the staff-door shot

The shot occupied film frames [1183, 1298) at 24 fps. A forced end frame kept the gate
open but left the person frozen for the last second. Take A moved through source
frame 107. Extract frame 108 unchanged. Ask for movement immediately, e.g. a weight
shift, smile and nod, then a beckoning wave at one second with the free hand.
Check that the other hand holds the door, the camera stays locked, the face and
fixed marks hold, the gate and panel stay put and no bystanders or text appear.

Both takes had 192 frames at 1280×720 and 24 fps. With standard project names the join is

```bash
python3 scripts/join_takes.py 09-takes/flow/out/S029-joined-r01.mp4 --a 09-takes/flow/out/S029-t02.mp4 16 114 --b 09-takes/flow/out/S029-t05.mp4 0 23 --dissolve 6
```

Use A [16, 114), B [0, 23) and overlap six frames. The 98 + 23 - 6 = 115 frames fill
the slot exactly. The dissolve starts at joined frame 92, film frame 1275. It covers
A's frozen frames [108, 114) and hides the sharp start of B. Judge the joined source
as a whole before using [0, 115). Keep the command in the edit note.

## 4. Choosing the join frame and the dissolve length

- Extract the frame where A has just come to rest, not a frame in the middle of a movement: B starts from zero
  speed, so a join in mid-motion shows as a hitch.
- Set OUT_A = the extracted frame's number + the dissolve length, as in the example, when A is frozen there. If A
  keeps moving past the extracted frame, end A at the extracted frame + 1 and use a shorter dissolve (2 to 4
  frames).
- Six frames at 24 fps is a quarter of a second: long enough to hide a small difference in colour and grain, short
  enough not to read as a dissolve. Lengthen it only if the seam still shows.
- Start B at frame 0 only if the dissolve hides both opening frames. Shown bare, a take's first two frames are sharper than what
  follows (they are the input still) and pop; the dissolve covers them here.

## 5. Dissolves between stills and between unrelated takes

For two clips that are not continuations, a plain cross-dissolve is the tested line in
[code-moves.md](code-moves.md) (`xfade=transition=fade`), or `join_takes.py` with a longer `--dissolve` when
frame-exact ranges are wanted. In a Remotion cut, cross-fade two sequences with opacity instead. A dissolve between
two photographs says "time passes" or "these belong together"; do not use it only to soften a cut.

## 6. Loops

A loop is a clip joined to itself. For a locked-off ambient take (water, clouds, lights; the Claudia films call it a
living wallpaper, generated with the same still as first and last frame and the camera locked):

```bash
bash scripts/loop_clip.sh 09-takes/flow/out/S012-t01.mp4 09-takes/flow/out/S012-loop-r01.mp4 --dissolve 0.5
```

The last half second dissolves into the first half second and the result starts just after it, so the last frame
leads into the first. Frames out = frames in - dissolve frames (tested: 192 frames in at 24 fps gave 180 out). The
camera must not move and nothing should cross the frame during the dissolve, or it appears twice as a ghost.

## 7. What goes wrong

| Seen | Cause | Do |
|---|---|---|
| The picture jumps in size at the seam | B was made from an edited or re-exported still, not A's own frame (an edit was 1.7 % larger on a Claudia film) | extract the frame from A itself |
| B is darker, or the join shifts in colour | each re-render drifts; chains of continuations darken | one join per shot; replace a chain with one longer take |
| B starts with a held pose | the prompt described a pose | write that the subject moves from the very first moment, and name the movements |
| The camera drifts in B | no camera instruction | "Locked-off camera, as in the first frame" |
| The face changes in B | the face is small in the extracted frame | see `film-characters` section 9, name the face's marks and "the face of the first frame" |
| The conform refuses the joined clip | its length is not the shot's | recompute with the join plan; the script prints the length |
| An old checkpoint changed | the join was written over an existing, hard-linked name | never: the script refuses existing names, keep it that way |
