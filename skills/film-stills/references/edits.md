# Edits: last frames, close-ups and repairs

Prepare Flow cards for edits. Extract a join directly from a take (section 6). The examples come
from film 2. Replace the details with the approved ones for this film.

## 1. The rule

- Attach the shot itself first. For an end use only its approved start. For a repair add a specific
  reference only if it defines the correction, e.g. the approved single-prop sheet. A close-up uses
  the wide first. Name each reference by its new position.
- For a repair or end lock the camera, lens and framing. A close-up changes only the view.
- Name the change once, concretely, and say what the result looks like.
- Name the details that must stay. Inspect each one after the edit.
- Keep the edge-to-edge and no-lettering lines. End the edit instruction with “Change nothing else.”
- Save under a new name. The source still stays.

## 2. A last frame

Use `film-motion` section 2 and `film-flow` section 5 to decide if an end is needed.
Fill `templates/last-frame-prompt.md` and run its comparison. Independent frames once produced a
dissolve in place of a single action. In the gate shot, check that the flaps folded against the cabinets,
the lane cleared, the badge left the frame and the person at the door held the same pose.

## 3. A close-up from a wide

Use the close-up in `templates/last-frame-prompt.md`. In one shot a cracked corner had to stay in
the upper right even as the lens moved closer. Check the same object, surface, light and hand as the
wide. Keep identifying details in frame and the intended gesture at the same instant.

## 4. A one-change repair

Use `templates/edit-prompt.md` for a still that is right except for one thing. Two changes are two edits, or a new still.

Check the microphone example for a single capsule beside the mouth, with nothing else changed.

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
- For repeated failures apply `references/task-file.md`, “Return a decision”.

## 5. Putting a lost face back

When a restyle or a reimagined frame lost the character's face, an edit puts it back: the frame first, the sheets
after.

> Keep this frame as it is. Restore only the face from the second and third images:
> <canon text, word for word>. <side sentences>. Keep the same pose, lighting, framing and edge-to-edge
> picture. No text, no letters, no logos. Change nothing else.

For a generated fictional character only. Apply `film-director` section 6 to real material.

## 6. A frame of a take as a first frame

When a new take must continue an existing one (a shot that stopped moving, a hold that must be extended), the first
frame is not edited or generated: it is the chosen frame of the existing take, extracted unchanged, so the join has no
jump. Save it in `08-frames/out/joins/` and record the take and the frame number in the shot's row of
`06-production/shot-inputs.json`.

```bash
ffmpeg -n -i TAKE.mp4 -vf "select=eq(n\,108)" -frames:v 1 08-frames/out/joins/S290-start.png   # frame 108, counted from 0
ffmpeg -n -sseof -0.2 -i TAKE.mp4 -vf reverse -frames:v 1 08-frames/out/joins/S290-end.png   # last frame
```

Such a still has the take's size (1280x720 on film 2), which is correct: it must match the take it continues. For joining
the two takes use `film-motion` section 4.

## 7. When not to edit

- For real photographs and archive shown as record, follow `film-director/references/documentary.md`,
  “The provenance column”. A generative edit can redraw every pixel.
- **When the framing is wrong.** A face that is too small is a new still with a new scene clause, not an edit.
- **When the reference is wrong.** Fix the sheet or plate first, then make the stills again from it.
- **By hand.** No painting, cloning or patching in an editor or in code: the fix would not survive the next
  regeneration, and nobody would know it was there.
