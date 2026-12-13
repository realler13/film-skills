# The shape of a still prompt

Use `templates/still-prompt.md` for a character frame and `templates/plate-prompt.md` for a place,
prop, look or insert. Adapted from the Claudia kit (MIT, claudia.gallery). These are examples.
Use the film's approved words and the attachment order in `references/task-file.md`. A personal style profile,
if the director has one, is theirs and is not shared.

## 1. A new composition with references

Write one paragraph. The ordinals below assume a place and no guide. Adjust them for the resolved list.

| # | Clause | Notes |
|---|---|---|
| 1 | `A cinematic film still:` + the scene | Pose, framing, camera height, what is where. Put the face-size and side-of-mark sentences here. |
| 2 | `The place follows the first image.` | Only when a plate is attached. Add what must not carry over from the plate. |
| 3 | `She is the woman on the reference sheet in the second image: the same face,` + identity text | The identity text once, word for word. Use the canon's short form for full-length and wider shots. Pronoun and noun follow the character. |
| 4 | `She wears exactly the outfit in the third image:` + wardrobe text | Word for word from the looks table, every garment that can come into view. Without a look sheet: `She wears` + the text. |
| 5 | `One natural pose,` + mood | Say what the character does, not a mood label: words such as "dry", "knowing", "smirk" were obeyed literally and, stacked across takes, read as cold. |
| 6 | `Her face is unblocked, nothing in front of her mouth, her lips closed or just parted.` | For speech or singing. Otherwise keep lips together. “A smile in her eyes” came back with an open mouth (a still, unlike a sung video prompt); use “her eyes amused”. |
| 7 | The light | Sources and directions: "one warm lamp from the left, cool blue rain light from the window". |
| 8 | The shot size | "A medium shot from the waist up." |
| 9 | `The picture fills the whole frame edge to edge.` | Without it, "35mm film still" can draw a film frame or a border, which a take then animates. |
| 10 | `Shot on 35mm film, fine grain.` | Or the film's own look, in its own words; no director or brand names. |
| 11 | `No text, no letters, no logos.` | Always last. |

The mood goes in the still because **the take follows the frame**. A video prompt cannot cheer up a frame that starts
sullen.

## 2. A worked example

Attachments: (1) a picture of the place, (2) the face sheet.

> A cinematic film still: at a kitchen counter at night, facing the lens, camera at chest height, one hand on the counter, rain
> on the window behind her. The place follows the first image. She is the woman on the reference sheet in the second
> image: the same face, a 28-year-old Caucasian American woman with a grown-up angular face, defined cheekbones and a
> strong jawline, pale skin and light freckles, a glossy black blunt jaw-length bob with heavy straight bangs and one
> clay-orange streak on picture left and a clay-orange star clip on picture right. She wears a fitted
> ivory silk dress with a square neckline. One natural pose, amused and at ease. Her face is unblocked, nothing in
> front of her mouth, her lips closed or just parted. One warm lamp from the left, cool blue rain light from the
> window. A medium shot from the waist up. The picture fills the whole frame edge to edge. Shot on 35mm film, fine
> grain. No text, no letters, no logos.

A film-2 scene clause, to show how much framing a first frame carries after two failed rounds:

> standing planted on the round chrome stage of a vast dark industrial hall, facing the lens, framed from mid-thigh
> up, the camera level at her waist, her face large and sharp in the upper third of the frame, lips closed, about to
> sing; the hall's high arched windows and amber lamps soft behind her.

## 3. Variants

**No plate.** The face sheet is the first image and the outfit the second; the ordinals in clauses 3 and 4 change.
The place is then described in the scene clause.

For look, place, prop and hand variants use `templates/plate-prompt.md`. A place with no reference
can start from text alone in Flow. Name the camera as a person would stand, the distance in steps
and what is visible behind glass. Give a plate the camera of the first shot that uses it. When a plate
has an unwanted object, say what may carry over. A phone and a sleeve can follow the room.

## 4. Wide shots

Use the approved short form of the identity text on a wide. The full portrait description pulled the
camera in against the requested framing. For a movement toward the camera, review face readability
at the starting distance. See `film-characters/references/drift-checks.md`, “Face size”.

## 5. Rules for the set of first frames

- Use a distinct start for each independent take that needs one. Continue a take from the actual frame
  (`references/edits.md` section 6). A new close-up made separately once returned a different room.
- **The still sets direction and scale.** People facing the camera on stairs walked down them; a still with their
  backs to the camera gave the climb.
- **Everything outside the first frame is invented.** Keep unseen people out of frame, and say what they wear if they
  will enter.
- **Shots sharing a camera can share a place plate. The people and action belong to each shot.**

## 6. Format and size

- Use the project's planned ratio and dimensions for the chosen PNG. The following 16:9 examples
  use film 2's sizes. Keep the original and record every conversion or crop.
- For a taller download (e.g. 1536x1024), ask for room above and below and crop, without cutting the head,
  the hands or anything the prompt names. Centre crop, and top-aligned crop:

  ```bash
  ffmpeg -n -i in.png -vf "crop=iw:iw*9/16" out.png
  ffmpeg -n -i in.png -vf "crop=iw:iw*9/16:0:0" out.png
  ```

- Set the aspect in the Flow picker first. An earlier image model (film 2) sometimes returned portrait when
  landscape was asked; a plain output line fixed it: "Output a single 16:9 landscape photograph, at least 1536 by
  864 pixels." Not seen with Nano Banana 3 as of 12 Dec 2026; keep the line only if a download comes back the wrong shape.
- If the take plan needs a smaller input, downscale a copy to that resolution:

  ```bash
  ffmpeg -n -i still.png -vf "scale=1280:720:flags=lanczos" still-720.png
  ```

- A drawn film border became a wooden frame. For an accidental border, crop about 3% and check the
  corners again. Never crop away provenance marks or a required detail.

  ```bash
  ffmpeg -n -i in.png -vf "crop=iw*0.94:ih*0.94,scale=1536:864:flags=lanczos" out.png
  ```

- Send references in colour. Pre-graded monochrome references produced grey takes (32 of 59 in one film); any look
  goes on in the edit.
- Never write the result over the input. New name, then update the data file.

## 7. Linting

Read the prompt as pasted against the actual order. Log the result in the shot checks. Verify
ordinals, the applicable identity text once, visible wardrobe, mood, framing and the no-text line.
One linter applied another model's length rule to a usable prompt. Check the current field before
shortening. Do not invent a character limit.

## 8. Clauses that failed and what fixed them

- Name the side the lens sees, also in viewer terms (`references/hands-and-props.md` section 1).
- **Hands by picture side, the acting hand first.** The model follows picture position and, without it, a
  right-handed habit. "At picture left his left hand writes" gave the left hand in 9 of 9 drawings; a prompt that
  named the hands by anatomy only, the right hand first, gave the pencil to the right hand in 6 of 6. Do not mirror
  a finished image instead: it flips every cuff, placket and spiral.
- **Size by placement in picture terms, not by a fraction.** "About two thirds of the height of the frame" was
  ignored every time (887 to 1056 px of 1080 against a 720 limit); so were "thumbnail" and "small inset". What
  moved the figure: soles on a ground line a finger's width above the bottom edge, the crown at a named height,
  the space above left empty, the sentence placed early. Aim at the middle of a band, never at its limit, and say
  that a reference's framing is not used.
- **A clause the model ignores becomes a positive sentence beside the thing it governs.** Not "no tucked hems" at
  the end, but "the hems fall over the high-tops" in the trousers' sentence. Say what the hidden side looks like
  too ("its back one plain panel with no pocket and no flap"): pockets, strings and props were drawn on the side
  the prompt never described.
- **A reference sheet lends its faults.** Glossy trousers, tucked hems and a hair colour travelled from attached
  sheets into four new ones. Each reference sentence names what the image is used for and what it must not lend;
  better, attach a crop that does not contain the part.
- **Screens are blank.** Every phone, monitor and panel shows plain light ("the phone's screen glows plain mint green
  with nothing on it"). Draw text and interfaces in code later. Image
  and video models write garbled text and then animate it. Composite real material into blank glass
  afterwards (`film-graphics` section 1).
- **A held device shows a real grip.** Design the still for the gesture first and for the tracker second. A prompt
  written for clean tracking ("thumbs resting on the black edge and no finger over the glass") produced hands with
  no thumbs; the director's note was "where are her thumbs?". A tracker can cut a thumb out of the screen; nothing
  can add one.
- **Count objects explicitly.** Three lanes came back instead of four. Ask for five cabinets and
  four walkable gaps, each with its own pair of flaps.
- **Freeze the instant.** To stop a finger already touching a button, specify one finger-width of air
  above it. Hide a far-side clip by naming the visible cheek, distance and fully hidden ear.
- **Put the microphone in the look.** The scene repeated it and produced both a headset and a stand.
- **Write the camera height.** Use an explicit level view to avoid unsafe low angles.
- **Use the approved adult age as a number.** “Young” drifted toward a teenage face. Country or designer
  names as style cues changed the face. Story names came back as lettering. Describe people by look.
- **Name every surface.** Apply the blank-screen rule to paper and keycaps. Even a key grew a stamped mark.
  Avoid real flags, badges, grilles and distinctive product camera layouts.
- **Set weather by story beat.** Specify dry ground until the first rain and match the season and
  time of day for each run of exteriors.
- **Point at the reference view.** “Three times as long” rotated a light bar. The side view showed
  exactly which way it ran.
