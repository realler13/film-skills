# Edits: last frames, close-ups and repairs

Everything here is an image edit whose **first attachment is an existing still or frame of the same shot**. The edit
keeps the camera; that is the whole point. All examples are from film 2 ("Please Approve") and carry that film's
character details; swap in your own.

## Contents

1. The rule
2. A last frame
3. A close-up from a wide
4. A one-change repair
5. Putting a lost face back
6. A frame of a take as a first frame
7. When not to edit

## 1. The rule

- Attach the still itself first. Attach sheets or props after it only when the edit must draw something they define.
- Open with what stays: "Edit this image and keep the same camera, lens and framing."
- Name the change once, concretely, and say what the result looks like.
- List what must not change, by name. Models keep what is named.
- Close as every still closes: "The picture fills the whole frame edge to edge. No text, no letters, no logos."
- Save under a new name. The source still stays.

## 2. A last frame

Made only when a move must land somewhere the video model would not reach by itself. The first still is the only
attachment.

> Edit this image and keep the same camera, lens and framing. Change only the gate and the hand: the gate's two glass
> flaps are now fully open, swung away from the camera and folded back against the inner sides of the two gate
> cabinets, so the lane through the gate is clear; the hand and the white badge are gone from the frame, and the
> reader pad on top of the cabinet is bare. Everything else stays exactly as it is: the same marble lobby and light,
> the same woman with the same face, hair, one clay-orange streak on her right side and star clip on her left, the
> same clothes, holding the frosted-glass door open in the same pose with the same small warm smile, and the display
> panel above the door still blank and dark. The picture fills the whole frame edge to edge. No text, no letters, no
> logos.

The kit's shorter opening for the same job: "The same photograph from the same camera, a moment later: ...".

Check: the same camera and the same pose for everything that does not move; the end state exactly as the action
leaves it; the same framing as the first frame (film 2's log: "Matching camera and door pose, bare reader and clear
lane. Both glass flaps are now folded back").

Why not a separate picture: two frames made separately do not share a camera, and a video model given both joins them
with a dissolve.

Whether to use a last frame at all is a motion decision; see `film-motion` and `film-flow`.

## 3. A close-up from a wide

The wide still is the first attachment; props follow if they are in the close frame.

> Edit the first image into a close-up of the same moment: the camera moves in close and a little lower on the same
> side, so the lower half of the screen fills most of the frame and the rest recedes toward the cracked top-right
> corner, still in frame at the upper right, softly focused. Keep the counter and the light; the warm lamp is now a
> soft amber blur behind. The phone is the one in the second image: ...; its screen glows the same plain, even soft
> mint green with nothing on it. The hand is the one in the third image: ...; its index fingertip hovers a few
> millimetres above the lower-left part of the screen ... The picture fills the whole frame edge to edge. Shot on 35mm
> film, fine grain. No text, no letters, no logos.

Check: visibly the same object, surface, light and hand as the wide; the identifying detail still in frame.

## 4. A one-change repair

For a still (or a kept first frame) that is right except for one thing. The frame is the only attachment.

> Edit this image and keep everything else exactly as it is: her face, hair, the one clay-orange streak through her
> bangs on her right, the star clip on her left, her clothes, the set, the light and the framing. Remove the second,
> extra microphone capsule that hangs under her hair on the left of the picture, so she wears only one thin headset
> microphone, its boom along her cheek on the right of the picture and its capsule beside her mouth, never in front of
> it. Her lips are gently closed, ready to sing. The picture fills the whole frame edge to edge. No text, no letters,
> no logos.

Check: "exactly one microphone; nothing else changed."

What film 2 repaired this way, and how each went:

| Repair | Result |
|---|---|
| A second microphone capsule removed | First try, prompt as written |
| A headset removed so a stand microphone is the only one (two stills) | First try each; fine skin and grille texture varied slightly |
| A moon removed from a window, because the video model had turned a "drifting warm reflection" into a disc sliding across the screen | First try |
| Fingers repositioned for a hand gag, keeping six digits on purpose | Three tries; each try moved something else into the area reserved for a graphic |

Lessons:

- **Describe positions in picture terms** for a repair ("on the left of the picture"), because the thing being removed
  is located in the picture, not on the character.
- **Say why the result must be so** when it is a rule ("so the stand microphone is her only microphone").
- **A repair that moves anatomy is not a one-change edit.** It behaves like a new still: expect retries, and state the
  areas that must stay clear.
- **An edit redraws the whole image.** Texture, grain and small details shift a little even when nothing "changed".
  Compare the edit and its source side by side at full size, especially the face. If the source is a frame of real
  footage or a photograph, see section 7.
- If one clause fails twice, change the source or the plan, not the adjectives.

## 5. Putting a lost face back

When a restyle or a reimagined frame lost the character's face, an edit puts it back: the frame first, the sheets
after.

> Keep this photograph exactly as it is ... Change only the ... head and face, to match the second and third images.

For a generated, fictional or consented character only. Never use this to put a real person's face on a body or into
a scene they were not in.

## 6. A frame of a take as a first frame

When a new take must continue an existing one (a shot that stopped moving, a hold that must be extended), the first
frame is not edited or generated: it is the chosen frame of the existing take, extracted unchanged, so the join has no
jump. Save it in `08-frames/out/joins/` and record the take and the frame number in the shot's row of
`06-production/shot-inputs.json`.

```bash
ffmpeg -i TAKE.mp4 -vf "select=eq(n\,108)" -frames:v 1 08-frames/out/joins/S290-start.png   # frame 108, counted from 0
ffmpeg -sseof -0.2 -i TAKE.mp4 -update 1 08-frames/out/joins/S290-end.png                     # the last frame of the take
```

Such a still has the take's size (1280x720 on film 2), which is correct: it must match the take it continues. Joining
the two takes is `film-motion`.

## 7. When not to edit

- **A real photograph or archive frame shown as record.** An image edit redraws every pixel. Do not "repair",
  "clean", extend or re-light a real photograph with a generative model and present it as the photograph. If a
  restored or extended version is used, it is labelled as altered (`film-motion` covers moving real photographs
  honestly in code).
- **When the framing is wrong.** A face that is too small is a new still with a new scene clause, not an edit.
- **When the reference is wrong.** Fix the sheet or plate first, then make the stills again from it.
- **By hand.** No painting, cloning or patching in an editor or in code: the fix would not survive the next
  regeneration, and nobody would know it was there.
