# Joins: continuing a take and hiding the seam

A join makes one source clip out of two takes. Use it when a take is right until it stops moving, or when a shot
must run longer than one take. The method: generate the second take **from a frame of the first**, so the two
pictures meet, then cross-dissolve over a few frames to hide what the re-render changed.

## Contents

1. When to join, and when not
2. Step by step
3. Worked example: film 2, the staff-door shot
4. Choosing the join frame and the dissolve length
5. Dissolves between stills and between unrelated takes
6. Loops
7. What goes wrong

## 1. When to join, and when not

Try the cheaper fixes first, in this order (it is the order film 2's audit used):

1. Another in or out point, or a speed within 0.9x to 1.1x, inside the same take.
2. Another take of the shot already on disk.
3. Only for a shot with no person: a slow code push on a frame or the still ([code-moves.md](code-moves.md)).
4. A new take from the frozen frame, joined. This costs a take, so it is last.

Do not join to rescue a sung or spoken take across words: the lips will not line up over a dissolve. Put a join
between lines, or reshoot the line (`film-seedance`).

## 2. Step by step

1. **Find the last good frame of take A.** `scripts/motion_scan.py` on the take's frames gives a candidate; confirm
   by eye on a strip of frames. Note the source frame number N.
2. **Extract frame N as it is.**

   ```bash
   scripts/extract_frame.sh 09-takes/flow/out/S029-t02.mp4 N 08-frames/out/joins/S029-hold-fN.png
   ```

   Not an edit, not a resize, and not the last-frame still the take was asked to reach. The extracted frame is the
   only picture guaranteed to match what the viewer has just seen.
3. **Generate take B** with that PNG as its first frame (`film-flow` for the prompt rules). The prompt must say that
   the subject moves from the very first moment, name the small actions and when they happen, and lock the camera
   "as in the first frame". Describe the scene and the character again in full: the model has not seen take A.
4. **Plan the numbers** with [../templates/join-plan.md](../templates/join-plan.md): which frames of A, which
   frames of B, the dissolve, the total, and the film frame where the join falls.
5. **Join.**

   ```bash
   scripts/join_takes.py 09-takes/flow/out/S029-joined-r01.mp4 --a 09-takes/flow/out/S029-t02.mp4 IN_A OUT_A --b 09-takes/flow/out/S029-t05.mp4 IN_B OUT_B --dissolve 6
   ```

   Length = (OUT_A - IN_A) + (OUT_B - IN_B) - N_dissolve. Both takes must have the same size and frame rate. The
   result keeps take A's colour tags, so the conform treats it exactly like a raw take, and it is nearly lossless
   (x264 CRF 4) because the conform will encode it again. The script verifies the frame count and refuses an
   existing output name. It prints the rebuild command.
6. **Place it.** The joined clip sits beside the takes in `09-takes/<supplier>/out/` under a new name
   (`<ID>-joined-rNN.mp4`); record it in `09-takes/takes.json`, point the shot's segment at it in
   `11-cut/edit-decisions.json`, and write both takes, their frame ranges and the rebuild command into the shot's note
   (`film-conform`). Take a checkpoint of the edit first, and keep the previous cut under its own name.
7. **Look at the seam** at speed, and again frame by frame across the dissolve.

## 3. Worked example: film 2, the staff-door shot

This is the one join applied on film 2 ("Please Approve"); all numbers are from its edit note and handoff file.
Takes were 1280x720 at 24 fps, 192 frames each.

- **Seen:** the director noticed the lead standing frozen, holding a glass door, for the last second of the shot
  (film frames [1183, 1298), 115 frames).
- **Measured:** the take had been made with a forced last frame so that a gate would end open. It moved until
  source frame 107, then parked on its last frame.
- **Frame:** source frame 108 of that take was extracted with ffmpeg (`select`), unchanged. The card for the new
  still says: "Not an edit: the frame is source frame 108 of the S29 take, extracted as it is, so the new take
  joins it without a jump."
- **Prompt for take B** (Veo, Frames to Video, 8 s, 140 words). The lines that matter: "From the very first moment
  she moves: she shifts her weight, smiles and gives a small nod, inviting us through the gates; at about one
  second her free hand makes a small beckoning wave. She keeps holding the door. Locked-off camera, as in the first
  frame. Her face stays the face of the first frame."
- **Checks written on the card:** she keeps moving from the first second, never a held pose; the camera is locked
  and the gates, door and panel stay where they are in the first frame; the face and its fixed marks hold; no other
  people; no text.
- **Join:** take A frames [16, 114) (98 frames) dissolving over 6 frames into take B frames [0, 23), with film
  2's own folder names (in the folder standard the takes are in `09-takes/<supplier>/out/`):

  ```
  join-takes.py takes/S29-joined-r5.mp4 --a takes/<take A>.mp4 16 114 --b takes/<take B>.mp4 0 23 --dissolve 6
  ```

  98 + 23 - 6 = 115 frames, the shot's length. The dissolve starts at joined frame 92, which is film frame
  1183 + 92 = 1275.
- **Placed:** the shot's segment became `{"file": "S29-joined-r5.mp4", "inFrame": 0, "outFrame": 115, "frames": 115}`
  and its note carries both takes and the rebuild command. The earlier cut was kept under a round name and a
  checkpoint folder was made first.

Checked for this skill: `scripts/join_takes.py` run with the same takes and numbers gives a clip identical, frame
for frame, to the one in film 2's takes folder.

One oddity to learn from: take A's range runs to source 114, six frames past the frozen frame 108, so the dissolve
covers exactly the frames where A stands still on the picture B starts from. That is the pattern: let the
dissolve sit on A's first frozen frames, so both sides of it show nearly the same picture.

## 4. Choosing the join frame and the dissolve length

- Extract the frame where A has just come to rest, not a frame in the middle of a movement: B starts from zero
  speed, so a join in mid-motion shows as a hitch.
- Set OUT_A = the extracted frame's number + the dissolve length, as in the example, when A is frozen there. If A
  keeps moving past the extracted frame, end A at the extracted frame + 1 and use a shorter dissolve (2 to 4
  frames).
- Six frames at 24 fps is a quarter of a second: long enough to hide a small difference in colour and grain, short
  enough not to read as a dissolve. Lengthen it only if the seam still shows.
- Start B at its frame 0 only if the join is dissolved. Shown bare, a take's first two frames are sharper than what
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
scripts/loop_clip.sh 09-takes/flow/out/S012-t01.mp4 09-takes/flow/out/S012-loop-r01.mp4 --dissolve 0.5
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
| The face changes in B | the face is small in the extracted frame | see `film-flow` on face size; name the face's marks and "the face of the first frame" |
| The conform refuses the joined clip | its length is not the shot's | recompute with the join plan; the script prints the length |
| An old checkpoint changed | the join was written over an existing, hard-linked name | never: the script refuses existing names, keep it that way |
