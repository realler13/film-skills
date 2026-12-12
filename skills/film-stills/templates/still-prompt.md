# Still prompt: a first frame that shows the character

Fill every `<...>`, delete the lines in square brackets that do not apply, and join the result into one paragraph.
Paste `<IDENTITY TEXT>` and `<WARDROBE TEXT>` word for word from the canon and the looks table (`film-characters`);
never retype them from memory. Adapt "She / her / the woman" to the character.

Attach, in this order: 1. the place plate, 2. the face sheet, 3. the look sheet, [4. a prop still].

```text
A cinematic film still: <pose and action, frozen at one instant>, <framing: "framed from mid-thigh up">, the camera
level at <her chest / her waist / standing eye height>, <where the face is and how large: "her face large and sharp in
the upper third of the frame, square to the lens">; <which side each identity mark shows on, in viewer terms>;
<what else is in frame and where>; [<every screen>: "glows plain <colour> with nothing on it";] <who else is or is not
there: "she is the only person in the room">. The place follows the first image[; nothing else comes from that
picture (no <thing in the plate that must go>)]. She is the <woman / man / person> on the reference sheet in the second
image: the same face, <IDENTITY TEXT>. She wears exactly the outfit in the third image: <WARDROBE TEXT>. [The <prop>
is the one in the fourth image: <PROP TEXT>.] One natural pose, <what she is doing with her face and body, warm unless
the scene needs otherwise>. [Her face is unblocked, nothing in front of her mouth, her lips closed or just parted.]
<Light: each source, its colour and its side>. <Shot size: "A medium shot from the waist up.">  The picture fills the
whole frame edge to edge. Shot on 35mm film, fine grain. No text, no letters, no logos.
```

Without a plate: the face sheet is "the first image" and the look sheet "the second image"; describe the place in the
first clause and drop "The place follows the first image."

If the model returns the wrong shape, append: `Output a single 16:9 landscape photograph, at least 1536 by 864 pixels.`

## Before it goes in the data file

- [ ] Identity text once, unchanged. Short form for full length and wider.
- [ ] Wardrobe text unchanged, and it names every garment the frame can reach.
- [ ] The face is large enough for the take (eye corners at least 75 px apart at 1280x720 was film 2's rule).
- [ ] Sides stated in viewer terms; in profile, which side faces the camera.
- [ ] Camera height written.
- [ ] Screens blank; one microphone at most, and it is in the look's text.
- [ ] No names of real people, designers, brands or directors; no "young".
- [ ] Each thing said once. Linted, and the result noted beside the prompt.

## The data entry

In the shot's row of `06-production/shot-inputs.json` (paths relative to the film's root; the prompt itself also in
`08-frames/prompts/<ID>-start.md`):

```json
{"file": "08-frames/out/current/<ID>-start.png",
 "images": ["07-sheets/out/walls/<SET>-<N|E|S|W>.webp", "07-sheets/out/cast/<id>.png", "07-sheets/out/looks/<look>.png"],
 "prompt": "<the paragraph>",
 "check": "<lint result, and what to look for in the still>"}
```
