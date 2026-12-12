# Ways to hold a face, compared

## The three methods

### 1. Reference images on every job

The face sheet travels with each request, beside the canon text. No training.

- **Stills**: an image model that takes several references, used as an edit with images attached in a fixed order.
  Film 2's order: the place first, the face sheet second, the look sheet third, then any prop (`film-stills`).
  Reference limits are per model and change: in November 2026 the installed Higgsfield skill lists up to 16
  references for its default image model and up to 10 for the one it routes character sheets to. Re-check.
- **Video**: a model with a reference mode. In the example films the first frame is the first image and the face
  sheet the second, with the role sentence from `sheets.md` (`film-seedance`).
- **Fits**: a designed, fictional character. Nothing has to be trained, and the identity is portable between
  services.
- **Fails when**: a service's content filter declines the sheet (one service refused the example sheet even alone,
  and tests there ran on the canon in words); the model has one image slot.

### 2. A trained identity model

A model trained once on photographs of one person and reused by id. On Higgsfield this is a Soul Character.

- **Inputs** (from the installed `higgsfield-soul-id` skill): 5 to 20 face photographs, 8 to 12 the sweet spot, one
  person per photo, varied angles, light, expressions and distances, sharp, about 1024x1024 or larger; no
  sunglasses, heavy filters, costumes, face-covering hats or group photos. A paid plan is required for training
  (November 2026; re-check).
- **It is a still-image route.** To move the character, make the still with the trained model, then use that still
  as the first frame of a video model.
- **Fits**: a real, consenting person, or a character for whom many consistent photographs already exist.
- **Does not fit**: a character with no photographs; anyone whose consent is missing or unclear. Training is a use
  of a likeness: the consent record must name it.
- Commands live in `higgsfield-soul-id`; generating with the result in `higgsfield-generate`. They are not repeated
  here because they change with the tool.

### 3. An approved first frame

The still is made and checked first; the video model only has to keep it.

- **Fits**: any image-to-video model with a single start slot (Veo in Flow is the example in `film-flow`).
- **Holds when** the face is large and square to the lens in the first frame and stays toward the camera.
- **Fails when** the face is small (see the measurements in SKILL.md, "Face size is the main lever"), or the character turns away and
  back, or starts from behind: the model invents the face it was not given.
- The first frame also sets mood: make the character warm or amused in the still if the shot needs it; the take
  follows the frame.

## Choosing

| Situation | Use |
|---|---|
| Fictional character, image model with several references, video model with a reference mode | 1 for every still, 1 + 3 for every take |
| Fictional character, video model with one start slot | 1 for the still, then 3; frame the face large |
| Real consenting person, stills | 2, or 1 with a sheet built from their own photographs |
| Real consenting person, motion | 2 for the still, then 3 (and 1 where the video model takes references) |
| Sung or spoken shot of a designed character | 1 + 3 in a reference mode that also takes the voice (`film-seedance`) |
| Reconstruction without consent | No face: hands, backs, silhouettes, objects, places |
| A face lost in an otherwise good image | The repair edit in `drift-checks.md` |

Try a new method on one shot before the film. In the example films a whole-film reshoot with another model
($132.42 at list, dated) was made and rejected as a whole.

## What was tried, in order, in the example films

A history is useful because each step is a method someone will suggest again.

1. **Identity passes in an image model over each plate** (redrawing a finished plate with the face). They drifted
   from the plate's look and refused some poses. Dropped.
2. **Face sheets as image prompts in the plate model.** A whole sheet imported its many-heads layout; a single face
   over-conditioned and gave a close-up-sized head on a distant figure. Dropped.
3. **Prompt text only**: the canon in every prompt, with ethnicity and age pinned. This held through the first
   films' plates, with no reference feature, trained model or face swap.
4. **A face reference in the video model, for repairs only**: re-drawn shots had lost the face; one picked portrait,
   cropped to face and hair so its costume could not bleed into the outfits, with "only a reference for her face; it
   is never shown as a shot".
5. **The whole face sheet as a reference for every video take**, beside the canon text, after a test with one large
   face crop gave a hitched neck.
6. **An image-model edit that puts a face back on its sheet**: the frame first, the sheets after, "Keep this
   photograph exactly as it is ... Change only the ... head and face, to match the second and third images".
7. **The sheet beside a first frame in every take.** A take made without it, from a still of the character small and
   from behind, drifted when she turned to wave; with the sheet as a second reference the next takes held.
8. **The sheet redrawn face-on**, because its tilted main view tilted every take.
9. **The current method**: an image model makes every first frame from the sheet and the canon text; the sheet is
   also the second image of every take. The plate model makes worlds and places, not the face.

## What film 2 added

- Stills by another agent with an image model, attachments in a fixed order, prompts pasted as written.
- Veo (one start slot, method 3) held large, face-on faces and redrew small ones: about 38 px between the eye
  corners failed in two rounds running; the check became at least 75 px at 1280x720, and a walk re-framed that way
  held for the whole take.
- The shots that kept failing in Veo were re-framed closer and moved to a reference-mode model with the face sheet
  attached (methods 1 + 3).
- A lineup of the walking shots showed they were "not one woman"; the fix was look sheets and a rules file, not
  better adjectives.

## Things that hold across all three

- The canon text is in the prompt even when images carry the identity.
- Never two takes from the same first frame, unless one continues the other.
- A chain of takes, each started from the last frame of the one before, loses palette and likeness: go back to an
  approved still.
- 1080p where the face is shown large.
- A decline by a provider's filter is free and final on that service. The image is never altered to get past it.
