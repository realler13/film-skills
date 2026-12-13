# Look sheet, wardrobe sheet and prop still prompts

A look sheet shows the character in one look, as a reference for every still in that look. These prompts follow the
ones used in film 2 and in the example character's tenth film (adapted from the Claudia kit and records, MIT,
claudia.gallery). Replace everything in `{{...}}`; change the pronouns to suit. Making and logging the images is
covered by `film-stills`, “Run the stills stages”.

A, B and C follow prompts that were run; D and E are written for this skill from the rules of those films (the
quoted descriptions are film 2's): try each on one image before a batch.

Attach images in the order the prompt names them. Each attached image gets one role and one sentence saying what is
taken from it and what is not.

## A. The character at full length in one look

Attach: first the face sheet; second the face-and-body sheet; third (optional) a frame or picture that shows the
outfit. Size used in film 2: portrait 2:3 (1024x1536), PNG.

```
A cinematic film still: standing alone on a plain mid-grey seamless studio backdrop, front view, facing the camera, arms relaxed at her sides so both cuffs show, her whole figure from head to {{shoes}} in frame, the camera level with her chest, the grey floor curving up into the grey wall. She is the {{woman}} on the reference sheet in the first image: the same face, {{IDENTITY TEXT, far form, word for word}}. {{SIDE SENTENCES: "Her one streak falls through the bangs over her right eye (the viewer's left), and there is no other orange in her hair; the clip sits above her left ear (the viewer's right)."}} The second image shows her full figure: take only her height and build from its full-length views, not their clothes or hair. She wears {{WARDROBE TEXT, word for word}}. {{IF A THIRD IMAGE: "The third image shows this {{garment}} in the film: match its {{fabric, cut, collar, cuffs}}; her {{other garments}} are as written here, not as in that picture, and nothing else comes from it."}} One natural pose, {{ONE MOOD: calm}}. Soft even white studio light from the front and above, true colours, a faint shadow at her feet. A full-length shot, her whole figure in frame with room around her. The picture fills the whole frame edge to edge. {{MEDIUM: "Shot on 35mm film, fine grain."}} No text, no letters, no logos.
```

## B. The outfit from four sides (a wardrobe sheet)

Attach: first the face sheet; second a picture of the outfit (a picked look test).

```
A wardrobe reference sheet: four full-length views of the same {{woman}} side by side in one picture, evenly spaced, head to shoes: from the front, three-quarter, side profile, and from behind. She is the {{woman}} on the reference sheet in the first image: the same face, {{IDENTITY TEXT, word for word}}. She wears exactly the outfit from the second image: {{WARDROBE TEXT, word for word}}. In every view her feet, hips, chest, shoulders and face point the same way with no twist at the waist or neck; her head is perfectly upright with no tilt, chin level, neck straight, shoulders level, arms relaxed a little away from her sides. Plain {{warm-grey}} studio backdrop, soft even light, {{MEDIUM}}. No text, no letters, no logos.
```

Use A for a single full-length reference. Use B when a video model needs the clothes from all
sides.

## C. A costume for someone with no face

For crew, crowds or a reconstruction figure who must never read as a particular person.

```
A costume reference sheet on a plain {{warm-grey}} backdrop: three full-length views side by side (front, side, back) of {{an adult of medium build}} in {{WARDROBE TEXT}}, {{how the face is hidden: "a hood with a veil of the same cloth over the face, so no face shows at all"}}. Plain, no badges, no lettering. Standing straight and neutral. Soft even light, {{MEDIUM}}. No text, no letters, no logos.
```

## D. A prop in use

For an isolated reference use `templates/prop-sheet-prompt.md`. For a shot showing handling, attach the approved prop reference.

```
{{A product photograph | A cinematic film still}} of {{PROP DESCRIPTION, word for word, as quoted in the rules file}}, {{lying on | held in}} {{a plain surface or the LISTENER/HAND description}}, seen from {{angle}}, the whole object in frame. {{IF IT HAS A SCREEN: "Its screen glows plain {{colour}} with nothing on it."}} {{IF IT GROWS LETTERING: "a completely smooth, unmarked surface with no stamp, embossing, numerals or lettering".}} Soft even light, true colours. The picture fills the whole frame edge to edge. No text, no letters, no logos.
```

## E. A part of a person (a hand, a back) used as a recurring character

```
{{A cinematic film still}}: {{the quoted description, word for word, e.g. "a bare right hand with short clean nails and no rings, a thin silver watch on the wrist, the cuff of a charcoal knit sweater"}}, {{resting on | reaching toward}} {{surface}}, seen from {{the owner's point of view}}. No face and no other part of the person in frame. {{Light.}} The picture fills the whole frame edge to edge. No text, no letters, no logos.
```

## Checks for visible features

Use only the checks for the requested view. A hand study has no face to compare.
Record applicable checks beside the prompt.

- Each mark once, on its written side. If the face sheet is wrong, correct it first.
- An adult face that matches the face sheet. Reject a rounder or younger face.
- Every garment in the wardrobe text, and nothing else; the accent colour nowhere else.
- No accessory this look does not have.
- Five fingers on each hand; the whole figure in frame.
- No border, no rounded corners, no lettering.
- If the model returns the wrong orientation, add an explicit output line, as film 2 did for landscape stills:
  "Output a single {{2:3 portrait}} photograph, at least {{1024 by 1536}} pixels."

A lint tool's warnings must be read against the model actually used: film 2's only standing warning on these
prompts was a length limit that belonged to a different image model.
