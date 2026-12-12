# Template: a silent take (a person or an object, no words)

Settings: Frames to Video · the model the picker shows · 720p · 16:9 · 4, 6 or 8 s (at least the edit length plus the handle) · first frame = the approved still · no last frame · sound off where offered · one output (two where the stakes are high).
Length: 60 to 140 words. Fill the brackets, delete lines that do not apply, read it aloud once, then run
`scripts/veo_prompt_check.py --text "…"`.

## With a person

```
[Who, by looks: age band, skin, eye colour, jaw, hair, identity marks and the side that faces the camera], in
[wardrobe, the look's text shortened], [the action in progress: walks toward frame left / stands at / holds]
[where: the place in a few plain words]. [Camera: The camera tracks alongside on her left, framing her from
head to knees / Locked-off camera.] At about [N] seconds [the one action, as movement]. [Optional second
beat: At about [M] seconds ….] [Where the head and eyes stay: Her head stays as in the first frame and her
eyes stay ahead; she never looks into the lens.] Her face stays the face of the first frame. She does not
speak or sing; her lips stay closed. [The screen / the panels] stay plain, with no text or icons. [No other
people.] No text, captions or subtitles.
```

## Hands or objects only

```
[Framing: An extreme close-up / A close view] of [the object and where it is], [camera: locked-off camera].
[The hand, by its fixed description: a bare right hand with …, the cuff of …]. At about [N] seconds [the one
action: the thumb presses the lower right of the glass once and lifts]. [What stays still: The phone never
moves.] The screen stays plain, with no text or icons. Only [the hand and sleeve] are in frame. [Light in a
few words.] No text, captions or subtitles.
```

Leave the lips sentence out when no face is in frame: naming lips invites the face in.

## A static insert

```
[A close view of …, locked-off camera.] [What is in the picture, front to back.] For all eight seconds
nothing in the picture moves: [the named things] stay exactly where they are. No light, reflection or object
crosses [the screen]. The screen stays plain, with no text or icons. [Light, and what is absent: with no
moon.] No text, captions or subtitles.
```

Ask first whether a still with a code move would do (film-motion): it is free and exact.

## The card around it

The prompt goes into the shot's `take` object in `06-production/shot-inputs.json` (as `prompt`, or a `promptFile`
in `09-takes/flow/prompts/<ID>.md`), with the
start frame's SHA-256, the generated seconds, the outputs and the checks. `scripts/make_flow_cards.py` builds the
card; `templates/flow-card.md.tmpl` shows the result and an example `take` object. Checks to copy:

```json
"checks": ["The face matches the sheet in every used frame: adult, the marks on their sides (viewer's left/right).",
           "The action happens inside A-B s; lips stay closed.",
           "Screens and panels stay plain; nobody else in frame."]
```
