# Still prompt: a first frame that shows the character

Fill every `<...>`, delete the lines in square brackets that do not apply, and join the result into one paragraph.
Paste `<IDENTITY TEXT>` and `<WARDROBE TEXT>` word for word from the canon and the looks table (`film-characters`);
never retype them from memory. Adapt "She / her / the woman" to the character.

Example without a guide. For a blocked shot insert the guide after the place, paste the layout
lines and renumber each later reference (`references/task-file.md`, “Resolve the inputs”).

```text
A cinematic film still: <pose and action, frozen at one instant>, <framing: "framed from mid-thigh up">, the camera
level at <her chest / her waist / standing eye height>, <where the face is and how large: "her face large and sharp in
the upper third of the frame, square to the lens">; <which side each identity mark shows on, in viewer terms>;
<what else is in frame and where>; [<every screen>: "glows plain <colour> with nothing on it";] <who else is or is not
there: "she is the only person in the room">. The place follows the first image[; nothing else comes from that
picture (no <thing in the plate that must go>)]. She is the <woman / man / person> on the reference sheet in the second
image: the same face, <IDENTITY TEXT>. She wears exactly the outfit in the third image: <WARDROBE TEXT>. [The <prop>
is the one in the fourth image: <PROP TEXT>.] One natural pose, <what she is doing with her face and body, warm unless
the scene needs otherwise>. [Speech or singing: Her face is unblocked, nothing in front of her mouth, her lips closed or just parted. |
Silent: Her lips are gently closed.]
<Light: each source, its colour and its side>. <Shot size: "A medium shot from the waist up.">  The picture fills the
whole frame edge to edge. Shot on 35mm film, fine grain. No text, no letters, no logos.
```

Without a plate: the face sheet is "the first image" and the look sheet "the second image"; describe the place in the
first clause and drop "The place follows the first image."

If the shape drifts, add the actual target ratio and size to the scene clause.

Run `references/prompt-shape.md` section 7 against the final pasted text.

## The data entry

In the shot's row of `06-production/shot-inputs.json` (paths relative to the film's root; the prompt itself also in
`08-frames/prompts/<ID>-start.md`):

```json
{"first": "<opening instant>", "prompt": "<the paragraph>",
 "still": {"file": "08-frames/out/current/<ID>-start.png", "sha256": null, "batch": null},
 "stillTries": 0, "pictureStatus": "Awaiting first frame",
 "checks": ["<lint result>", "<shot-specific checks>"]}
```

Keep the rest of the project row. Record actual attachments with input hashes in the stage job log.
