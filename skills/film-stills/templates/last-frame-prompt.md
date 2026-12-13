# Last-frame prompt

Use only when the move must land somewhere the take would not reach by itself. Attach **the shot's own first still,
alone**, after it has passed. Save its tries as `08-frames/out/bNN/tries/<ID>-end-rNN.png`; the pick's hard link is
`08-frames/out/current/<ID>-end.png`, and its prompt is `08-frames/prompts/<ID>-end.md`.

```text
Edit this image and keep the same camera, lens and framing. Change only <the things the action changes>: <the end
state of each, as it looks when the action is over: "the gate's two glass flaps are now fully open, swung away from the
camera and folded back against the cabinets, so the lane is clear">; <what has left the frame: "the hand and the badge
are gone from the frame">. Everything else stays exactly as it is: the same <place> and light, the same <person> with
the same face, hair, <identity marks and their sides>, the same clothes, <the same pose and expression, if they do not
change>, and <each screen> still blank. The picture fills the whole frame edge to edge. No text, no letters, no logos. Change nothing else.
```

Optional opening adapted from the Claudia kit. Keep the closing constraints above.
`The same photograph from the same camera, a moment later: <what is different>.`

For a separate close-up card, attach the wide first. This changes the view and is not an end frame.

```text
Edit the first image into a close-up of the same moment: the camera moves in close <and a little lower / higher> on
the same side, so <what fills the frame>; <the identifying detail> still in frame at <where>. Keep <the surface> and
the light; <what becomes a soft blur behind>. [The <prop> is the one in the second image: <PROP TEXT>.] The picture
fills the whole frame edge to edge. Shot on 35mm film, fine grain. No text, no letters, no logos. Change nothing else.
```

## Check the end against its start

- [ ] Same camera, lens and framing as the first still (flip between the two at full size).
- [ ] The end state is exactly what the action leaves; nothing half-way.
- [ ] Everything that does not move is unchanged: face, marks, clothes, set, light.
- [ ] Screens still blank; no new lettering.

## The data entry

In the shot's row of `06-production/shot-inputs.json` (paths relative to the film's root):

```json
{"lastFrame": {"file": "08-frames/out/current/<ID>-end.png", "images": ["08-frames/out/current/<ID>-start.png"], "prompt": "<the paragraph>"}}
```
