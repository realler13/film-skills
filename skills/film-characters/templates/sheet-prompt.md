# Face sheet prompts

Build the sheet panel by panel and assemble it in code, so the layout is exact and the main view is the one you
checked. These prompts are adapted from the ones that redrew the example character's sheet face-on (adapted from
the Claudia kit and records, MIT, claudia.gallery). Replace everything in `{{...}}`; change the pronouns to suit.

Prepare cards for the director following `film-stills`, “Run the stills stages”. Start with the front panel.
Use the approved front as the likeness reference for the other panels. The example used 3:4 panels.
For the historical panel estimate see `references/sheets.md`, “Look sheets”.

Use these prompts for fictional adults. For a reconstruction read `references/likeness-and-consent.md` first.

## 0. A first portrait from the canon (a new, fictional character)

No image attached. Make several, pick with the director, then treat the pick as the panel to redraw in step 1.
This prompt was written for this skill on the pattern of the redraw prompts and has not been run: try it on one
image first.

```
A head-and-shoulders studio portrait, straight on, like a passport photograph: {{IDENTITY TEXT, close form, word for word}}. {{Side sentence for each mark: "The streak is on her right, the viewer's left; the clip is above her left ear, the viewer's right."}} Her head is perfectly upright: no tilt to either side, no lean, chin level, her neck straight and vertical, her shoulders level. Her eyes look directly into the lens. A calm neutral expression, lips closed. She wears {{a plain neutral top}}. A plain pale studio backdrop, soft even light, true colours. {{MEDIUM, e.g. "Shot on 35mm film, fine grain."}} The picture fills the whole frame edge to edge. No jewellery, no text, no letters, no logos.
```

## 1. Front panel (the main view)

First image: the portrait being redrawn.

```
Edit the first image. Change only her pose: a neutral, straight-on view like a passport photograph. Her head is perfectly upright: no tilt to either side, no lean, chin level, her neck straight and vertical, her shoulders level. Her head and shoulders face the camera squarely, no turn. Her eyes look directly into the lens. A calm neutral expression, lips closed. Framing: head and shoulders, from just above the hair to mid-chest, her face centred. Keep this exact {{woman}} and this exact photograph's look: the same face and bone structure ({{BONE STRUCTURE}}), the same {{SKIN}}, the same {{EYES}} and brows, the same lips, the same {{HAIR}}, the same {{MARK 1}} and the same {{MARK 2}} exactly where they are now, the same clothes, the same plain pale studio backdrop, the same soft light, grain and colour. She is {{ETHNICITY AND AGE}}. {{No accessories that only some looks have}}, no jewellery, no text.
```

## 2. Three-quarter panels (one to each side)

First image: the panel being redrawn. Second image: the finished front panel, for likeness only.

```
Edit the first image. Change only her pose: a three-quarter view. Her head and her shoulders are turned together about 45 degrees toward the viewer's {{left | right}}, with no twist between head and body. Her head is perfectly upright: no tilt to either side, no lean, chin level, her neck straight and vertical, her shoulders level. She looks where her nose points, past the camera, calm neutral expression, lips closed. Framing: head and shoulders, from just above the hair to mid-chest, her face centred. Keep this exact {{woman}} and this exact photograph's look: {{the same keep-list as the front panel}}. She is {{ETHNICITY AND AGE}}. {{Exclusions}}, no text. The second image is the same {{woman}}'s face from the front, for her likeness only.
```

## 3. Profile panels (one to each side)

Same attachments as step 2.

```
Edit the first image. Change only her pose: a true side profile. Her head and her whole upper body both face exactly toward the viewer's {{left | right}}, 90 degrees from the camera, one shoulder toward the camera; she is not looking back over her shoulder and her neck is not twisted. Her head is perfectly upright: no tilt to either side, no lean, chin level, her neck straight and vertical, her shoulders level. She looks straight ahead, calm, lips closed. Framing: head and shoulders, from just above the hair to mid-chest, her face centred. Keep this exact {{woman}} and this exact photograph's look: {{keep-list}}. She is {{ETHNICITY AND AGE}}. {{Exclusions}}, no text. The second image is the same {{woman}}'s face from the front, for her likeness only.
```

Check each profile for which mark shows on that side: the model has no idea unless the keep-list or a side sentence
says so.

## 4. Back panel and expressions (written for this skill on the same pattern; test on one image first)

```
Edit the first image. Change only her pose: seen from directly behind, her head and shoulders facing away from the camera, head upright, neck straight, shoulders level. Framing: head and shoulders. Keep this exact {{woman}} and this exact photograph's look: the same {{HAIR}} as seen from behind, {{which marks show from behind, and where}}, the same clothes, backdrop, light, grain and colour. {{Exclusions}}, no text. The second image is the same {{woman}} from the front, for her likeness only.
```

```
Edit the first image. Change only her expression: {{ONE expression: a small closed-lip smile | an open laugh | surprise | concentration | mouth open mid-word}}. Her head stays upright and face-on exactly as it is. Keep this exact {{woman}} and this exact photograph's look: {{keep-list}}. {{Exclusions}}, no text.
```

Four to six expressions are enough. Include the ones the film needs (a singer needs an open mouth; an interviewee
stand-in needs listening and speaking).

## 5. Assemble

Lay the panels out in code on a plain background: the front panel large, the other head views beside it, the
expressions in a row beneath. No captions, no labels, no border lines on the sheet itself: a model can copy
lettering and frame lines into a shot. One way, with ImageMagick 7 (`magick`), from the film root with the
panels in `07-sheets/out/tries/<id>/` and working files in scratch:

```bash
P=07-sheets/out/tries/<id>; T="$SCRATCH/<id>-sheet"; mkdir -p "$T"
magick \( "$P/front.png" -resize 1024x1365 \) \
  \( \( "$P/q-left.png" "$P/q-right.png" +append \) \( "$P/side-left.png" "$P/side-right.png" +append \) -append -resize 1024x1365 \) \
  +append "$T/top.png"
magick "$P"/expr-*.png -resize x512 +append -resize 2048x "$T/row.png"
magick "$T/top.png" "$T/row.png" -background white -append "$P/face-sheet.png"
```

This layout leaves out the back panel; add `back.png` to the second `+append` group or to the row if the film shows
the character from behind. The commands were tried on placeholder panels only: adjust the sizes to your panels and
look at the result at full size.

## 6. Check the sheet before anything uses it

- The main view is face-on, upright, neutral.
- Every view is the same person: bone structure, eye colour, skin, age.
- Each mark once per view, on the side the canon says, in every view where it should show.
- No accessory that only some looks have.
- No lettering, no border, plain backdrop.
- The director has said yes.

## 7. A cast turnaround that carries its look (film 7's shape)

The panel method above builds a face sheet and then one look sheet per look. Film 7 used a second way: one
turnaround per cast member that shows the face, the full-length figure and the one costume together, so it needed no
separate look sheets. Choose:

| Way | Fits | Weak when |
|---|---|---|
| Face sheet plus a look sheet per look (sections 0 to 6 and `look-sheet-prompt.md`) | A lead who changes costume; a lead in close-ups, where the upright face-on main view matters most | More sheets to make and keep in step |
| One turnaround per person, carrying the look | A large cast where most people wear one costume all film (film 7: 41 active cast sheets, extras included) | The person changes costume: then add a look sheet per extra look, or a second turnaround with its own id |

Attach the approved earlier sheet or picture if one exists. Most film 7 turnarounds were 1536 × 1024.

```text
Production turnaround sheet of ONE specified adult ONLY. {{Role}}. {{Short look line: colours and garments, the marks with sides in anatomical terms, e.g. "yellow cuff on anatomical left wrist"}}. {{Medium; any inset the film needs, e.g. "also show a matching drawn portrait inset"}}. {{Mouth rule, e.g. "Closed-lip expressions."}} Select this exact character from source; same face, build and outfit in every view. {{SIZE LINE from SCALE.md, word for word}}. Upper row: four separate FULL LENGTH views at equal scale feet to head, front, anatomical left profile, back, anatomical right profile. Lower row: three separately visible close facial expressions (neutral, subtle happiness, worried) and one close-up of wardrobe or hand detail. Practical photographic casting sheet with neutral matte grey background. No writing or graphics. No composite crowd, no looking over shoulder in rear view.
```

Checks film 7's review found on turnarounds, beyond section 6:

- Both profiles must be true opposite profiles. Three of its principal sheets had two right-facing profiles and no
  left one. Do not mirror a panel to make the missing side when the costume has a handed detail (a badge, buttoning,
  a tie): request the missing view, naming the side facing the camera and the direction of the nose. Mirroring is
  safe only where the other panel already shows that side's content.
- The detail panel agrees with the full-length views (a badge drawn on the right hip in the detail and on the left
  chest in the front view is a FIX).
- Hands empty if the book says empty.
- A drawn or cel inset follows the same canon as the photograph (film 7's lead had a spiky fringe in the drawn insets
  against a square fringe in the photograph).
- Leave the story name and the catalog id out (they stay in the card's data): the role is enough, and a name or id
  can come back as lettering.

## The role of a face sheet in a later prompt

Use this only when the face sheet is attached. For a turnaround that supplies the outfit, include
its wardrobe role too. See `references/methods-compared.md`, “Choose by shot”.

```
{{She}} is the {{woman}} on the reference sheet in image {{number in this card}}: use it only for {{her}} face, {{her}} hair and {{her}} skin. It is never shown as a shot; its layout, its plain background and its several views are not used. {{She}} is ONE person.
```
