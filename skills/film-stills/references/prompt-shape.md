# The shape of a still prompt

Two forms. The first is for an image model that takes reference images and edits from them (GPT Image in the worked
example); it makes every still that shows the character. The second is for a text-to-image model used for worlds and
plates (Midjourney in the worked example). Both are generalised from the Claudia MCP's `build_prompt` tool (adapted
from the Claudia kit, MIT, claudia.gallery). The quoted prompts are film examples with that character's identity text;
replace it with your character's own.

## Contents

1. The edit-model form, clause by clause
2. A worked example
3. Variants: no plate, look sheet, no face, place, prop
4. The text-to-image form
5. Rules for the set of first frames
6. Format and size
7. Linting
8. Rules learned from failures
9. The first-frame shape of film 7

## 1. The edit-model form, clause by clause

One paragraph. Each clause has one job; say each thing once.

| # | Clause | Notes |
|---|---|---|
| 1 | `A cinematic film still:` + the scene | Pose, framing, camera height, what is where. Put the face-size and side-of-mark sentences here. |
| 2 | `The place follows the first image.` | Only when a plate is attached. Add what must not carry over from the plate. |
| 3 | `She is the woman on the reference sheet in the second image: the same face,` + identity text | The identity text once, word for word. Use the canon's short form for full-length and wider shots. Pronoun and noun follow the character. |
| 4 | `She wears exactly the outfit in the third image:` + wardrobe text | Word for word from the looks table, every garment that can come into view. Without a look sheet: `She wears` + the text. |
| 5 | `One natural pose,` + mood | Default in the source tool: "warm and at ease". Say what the character does, not a mood label: words such as "dry", "knowing", "smirk" were obeyed literally and, stacked across takes, read as cold. |
| 6 | `Her face is unblocked, nothing in front of her mouth, her lips closed or just parted.` | Only for a take that will sing or speak. |
| 7 | The light | Sources and directions: "one warm lamp from the left, cool blue rain light from the window". |
| 8 | The shot size | "A medium shot from the waist up." |
| 9 | `The picture fills the whole frame edge to edge.` | Without it, "35mm film still" can draw a film frame or a border, which a take then animates. |
| 10 | `Shot on 35mm film, fine grain.` | Or the film's own look, in its own words; no director or brand names. |
| 11 | `No text, no letters, no logos.` | Always last. |

The mood goes in the still because **the take follows the frame**. A video prompt cannot cheer up a frame that starts
sullen.

## 2. A worked example

Attachments: (1) a picture of the place, (2) the face sheet.

> A cinematic film still: standing at the counter of a small apartment kitchen at night, one hand on the counter, rain
> on the window behind her. The place follows the first image. She is the woman on the reference sheet in the second
> image: the same face, a 28-year-old Caucasian American woman with a grown-up angular face, defined cheekbones and a
> strong jawline, pale skin and light freckles, a glossy black blunt jaw-length bob with heavy straight bangs and one
> clay-orange streak through the bangs, a small flat clay-orange eight-pointed star hair clip. She wears a fitted
> ivory silk dress with a square neckline. One natural pose, amused and at ease. Her face is unblocked, nothing in
> front of her mouth, her lips closed or just parted. one warm lamp from the left, cool blue rain light from the
> window. A medium shot from the waist up. The picture fills the whole frame edge to edge. Shot on 35mm film, fine
> grain. No text, no letters, no logos.

The tool's own checklist for this still: the face matches the sheet and is adult; the identity marks; no microphone;
no drawn border, frame line or rounded corners, no lettering; natural anatomy, one of her; lips closed or just parted,
mouth unblocked.

A film-2 scene clause, to show how much framing a first frame carries after two failed rounds:

> standing planted on the round chrome stage of a vast dark industrial hall, facing the lens, framed from mid-thigh
> up, the camera level at her waist, her face large and sharp in the upper third of the frame, lips closed, about to
> sing; the hall's high arched windows and amber lamps soft behind her.

## 3. Variants

**No plate.** The face sheet is the first image and the outfit the second; the ordinals in clauses 3 and 4 change.
The place is then described in the scene clause.

**A look sheet** (the character at full length on plain grey, one per look). Scene: "standing alone on a plain
mid-grey seamless studio backdrop, front view, facing the camera, arms relaxed at her sides so both cuffs show, her
whole figure from head to boots in frame, the camera level with her chest". Identity in the short form. Light: "Soft
even white studio light from the front and above, true colours, a faint shadow at her feet." When several references
are attached, say what each gives and nothing more:

> The second image shows her full figure: take only her height and build from its full-length views, not their clothes
> or hair. ... The third image shows this jacket and these trousers in the film: match the jacket's ivory cotton,
> cropped cut, collar and clay-orange cuffs and the trousers' high waist and wide leg; her top and boots are as
> written here, not the dark top and the shoes in that picture, and nothing else comes from it.

Film 2's look sheets were portrait 2:3 (1024x1536).

**No face** (a hand, an object, a point-of-view insert). Start from the plate, then name each prop by its attachment
and repeat its fixed text:

> A cinematic film still. The place and its light follow the first image: the same cafe at night ... Seen through the
> eyes of a person sitting at the counter: their right hand rises from the bottom right of the frame and holds a phone
> upright ... The hand is the one in the third image: a bare right hand with short clean nails and no rings, a thin
> silver watch on the wrist, the cuff of a charcoal knit sweater ... The phone is the one in the second image: a black
> smartphone in a matte black case, its glass cracked from the top-right corner in a spider web of fine lines. Nothing
> of the phone, keyboard or orange-sleeved hand in the first image stays ... Its screen glows plain soft white with
> nothing on it: no clock, no text, no keyboard, no icons. ... Only this one hand is in frame: no shoulder, no face, no
> other person. The picture fills the whole frame edge to edge. Shot on 35mm film, fine grain. No text, no letters, no
> logos.

Note the sentence that removes what the plate would otherwise bring along. A plate is copied whole unless told not to.

**A place plate.** `A cinematic film still of an empty place:` + the place's one-line description from the rules file;
what follows the reference and what does not; **the camera position as a person would stand** ("at standing eye height
from a few steps inside the street door, looking straight across the lobby"); where each fixed thing is, with
distances in steps and positions in the frame; the light; "No people anywhere, no shape behind the frosted glass, no
signs."; the film look; the frame and no-text lines. Give the plate the camera of the first shot that uses it. A place
with no existing frame is a text-only generation; say so in the data file.

**A prop.** `A photograph for a prop reference:` + the prop's fixed text; what follows the reference image and what
does not ("nothing else comes from that picture (no keys, no bowl, no message)"); the prop alone on a plain surface,
seen from the angle the shots will use, whole in frame with room around it; screens off and plain; soft light that
shows the identifying detail; the closing lines.

Templates: `templates/still-prompt.md`, `templates/plate-prompt.md`.

## 4. The text-to-image form

For worlds, plates and style frames. In the films this form did not hold the character's face, so an edit-model put
the character in afterwards from the face sheet. Order: framing first, identity text, wardrobe, scene, time and light,
style words, the no-text line, then parameters.

> medium close-up of a 28-year-old Caucasian American woman with a grown-up angular face, ..., a thin headset
> microphone at her cheek, wearing her fitted white racing suit with thin clay-orange piping and a high collar closed
> to the throat, white racing gloves, no lettering on her clothes, standing alone on a rooftop helipad at night,
> looking down at the city, at night, warm amber light on her face, red light strips, 35mm film photograph, motorsport
> fashion editorial, no text, no letters, no logos --ar 16:9 --v 8.2 --raw --hd

For a wide plate the identity text is the **short form** ("a ... woman in her late twenties with pale skin and a
glossy black blunt bob ..."): the full text made the model crop in to the face whatever the framing said. Parameters
and version numbers are as of November 2026; re-check. A personal style profile, if the director has one, is theirs
and is not shareable.

## 5. Rules for the set of first frames

- **One first frame per shot.** Two takes never start on the same frame; use a sibling still or the previous take's
  last frame.
- **A close-up is an edit of its wide frame.** Built separately, two close frames came back as another room.
- **The still sets direction and scale.** People facing the camera on stairs walked down them; a still with their
  backs to the camera gave the climb.
- **Everything outside the first frame is invented.** Keep unseen people out of frame, and say what they wear if they
  will enter.
- **A first frame's faults are in every frame.** A clean first frame is cheaper than any later fix.
- **A take that starts face-on keeps the face; a take in which the character turns to the lens mid-take drifts.** Start
  on the face when the face matters.
- **Shots that share a place share its plate.**

## 6. Format and size

- Shot stills: the film's aspect ratio (16:9 in both films), PNG. Film 2 asked for at least 1536x864 and received
  1536x864 and 1664x936.
- If the model only offers a taller frame (1536x1024), ask for room above and below and crop, without cutting the head,
  the hands or anything the prompt names. Centre crop, and top-aligned crop:

  ```bash
  ffmpeg -i in.png -vf "crop=iw:iw*9/16" out.png
  ffmpeg -i in.png -vf "crop=iw:iw*9/16:0:0" out.png
  ```

- The model sometimes returns portrait when landscape was asked. Add a plain output line: "Output a single 16:9
  landscape photograph, at least 1536 by 864 pixels."
- Before a still goes to a video model, downscale it to the take's resolution and send PNG:

  ```bash
  ffmpeg -i still.png -vf "scale=1280:720:flags=lanczos" still-720.png
  ```

- A faint drawn border that survived: crop about 3% and scale back, then check the corners again.

  ```bash
  ffmpeg -i in.png -vf "crop=iw*0.94:ih*0.94,scale=1536:864:flags=lanczos" out.png
  ```

- Send references in colour. Pre-graded monochrome references produced grey takes (32 of 59 in one film); any look
  goes on in the edit.
- Never write the result over the input. New name, then update the data file.

## 7. Linting

Run a prompt check before spending. With the Claudia MCP: `check_prompt` on the text with `kind: "image"`.
What it flagged in testing: mood words the model obeys literally, and a missing no-text line. Read every finding
against the model you will use: the long-prompt warning on film 2's character still prompts (about 1,400 to 2,000 characters) is
another model's limit and did not apply to the edit model. Record the lint result beside the prompt in the data file
(`"check": "..."`), so the next reader knows it was run.

## 8. Rules learned from failures

Each rule below came from a still that failed. SKILL.md keeps the short list; this is the long one.

- **Identity text once, never paraphrased.** Age as a number with adult bone structure, never the word "young".
- **Sides in viewer terms too.** "On her right, the viewer's left when she faces the camera." In profile, write which
  side faces the camera and which mark shows on it.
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
- **Face size is the main identity lever.** A face about 65 px tall in a 1280x720 frame was lost half a second into
  the take; with eye corners about 38 px apart the video model redrew the face. Film 2's rule from round 4: eye
  corners at least 75 px apart at 1280x720 (about 100 px in a 1664-wide still), face square to the lens. In a walk
  the character is medium-full or closer from the first frame, never a small figure that grows.
- **Screens are blank.** Every phone, monitor and panel shows plain light ("the phone's screen glows plain mint green
  with nothing on it"). All text and interface is drawn in code later (`film-graphics`, `film-text`), because image
  and video models write garbled text and then animate it. The same goes for real material: a still never contains a
  news picture, a comment, a tape label, a station mark or a credit. Real footage is set into the blank glass
  afterwards (`film-graphics`, `references/screens.md`).
- **A held device shows a real grip.** Design the still for the gesture first and for the tracker second. A prompt
  written for clean tracking ("thumbs resting on the black edge and no finger over the glass") produced hands with
  no thumbs; the director's note was "where are her thumbs?". A tracker can cut a thumb out of the screen; nothing
  can add one.
- **Some phrases part the lips.** "A smile in her eyes" came back with an open mouth; the one-clause repair is "her
  eyes amused". (Advice to write "a smile in the eyes" is for sung takes, where the mouth will open anyway.)
- **One microphone per shot.** The microphone belongs to the look's text, not the scene's. Two shots came back with a
  headset and a stand microphone together before this was a rule.
- **Camera height is written.** "The camera level at her waist"; a floor-level camera looking up a skirt was re-made
  at hip height, and the never-list now forbids it.
- **Wardrobe names every garment that can come into view**, down to the shoes, or the model invents them.
- **No designer, director or celebrity names**, and no country or ethnicity words used as style. Describe the garment,
  the set and the light.
- **No character names at all** (film 7). A story name in an image prompt comes back as lettering; describe each
  person by look. Film 7's attachment script refused any prompt that contained the lead's story name.
- **Point at a reference view, not a ratio.** "As in the side view of the escort sheet", not "three times as long"
  (film 7: the ratio forced the wrong shape).

## 9. The first-frame shape of film 7

Film 7 used a shorter form for its first frames, with the place first and every object pointed at by the
ordinal of its attachment:

> A cinematic film still: <framing, camera height in metres, what the lens looks toward>. <who and what, by look,
> with the canon text pasted word for word>. The place follows the first image. <each attached object> is the one in
> the <n>th image ... The picture fills the whole frame edge to edge. Shot on 35mm film, fine grain. No text, no
> letters, no logos.

Rules carried in every prompt and checked in every review: hands named by picture side and the sided mark in picture
terms; positive sentences; one change per edit; every screen, panel and paper blank; nothing wet before the frame
the story makes it wet; one season and one time of day for every exterior; no names; no real flags, badges, grilles
or product camera shapes; lips together where the shot has no lip sync, and nobody mouths the song.

A first-frame job in film 7's jobs file (an edit of the previous pick, so the earlier try sits second), with its
paths as they are under the folder standard (the jobs file is `08-frames/tasks/jobs-b01.json`):

```json
{"id": "H010",
 "refs": ["07-sheets/out/walls/WORK-N.webp", "08-frames/out/pre/H010-pre-step3.png", "07-sheets/out/props/DESK.png", "07-sheets/out/props/PHONE-S.png"],
 "prompt": "Localized edit of the SECOND image (the actual overhead shot). ... The fourth reference is the phone front. Black inactive evenly dark glass, dry. No keyboard. No text, no letters, no symbols, no controls or icons on glass. Make a single 16:9 movie frame.",
 "dest": "08-frames/out/b01/tries/H010-start-r01.png",
 "inputSha256": {"07-sheets/out/walls/WORK-N.webp": "407fd8c2...", "...": "..."},
 "sha256": "f759467b..."}
```

`inputSha256` is what lets `scripts/check_round.py` say that an attachment changed after the job ran.
