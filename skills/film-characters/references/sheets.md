# Sheets: the face sheet, look sheets and prop stills

Sheets are references. None of them appears in the film. They are made before any shot still, and every other image
inherits them, so they are the cheapest place to be strict.

## What to make, in order

1. **The face sheet**: a large main portrait, face-on and neutral; the head from the front, both three-quarters,
   both profiles and the back; a row of expressions. Plain backdrop, soft even light, plain clothes, no accessory
   that only some looks have (the example character's sheet has no microphone, so it can serve every look).
2. **The face-and-body sheet**: the same person at full length, for height and build, used for full-length shots and
   for the first frame of a new look.
3. **One look sheet per look**: the character at full length on plain grey in that look, or the outfit from four
   sides (front, three-quarter, profile, back).
4. **A prop still** for every object seen in more than one shot.
5. Optional and useful: a **distance set**, the same look in a plain studio at close-up, medium, full and wide. It
   shows how much face survives at each size and which canon form to use.

Show the director the face sheet first, then the look sheets, before any shot still is made.

## The main view must be face-on

In the example films the sheet's largest picture had a slight head tilt. Video models copied it into every take as a
permanent neck tilt. The director's diagnosis: it is the first and biggest image that does the damage; smaller views
may keep a few tilts, the main one must be neutral.

The repair, which is also the way to build a sheet from scratch:

- Redraw **each panel as an edit of that panel** ("Change only her pose"), with the front view as a second image for
  likeness only.
- **Rebuild the sheet from the panels in code**, so the layout is exact and nothing is re-imagined between panels.
- The posture sentence that worked: "Her head is perfectly upright: no tilt to either side, no lean, chin level, her
  neck straight and vertical, her shoulders level."

`templates/sheet-prompt.md` has the panel prompts with placeholders.

## Rules for every sheet

- **A whole sheet, never one face crop.** A single large face over-conditions: a close-up-sized head on a distant
  figure, or a hitched neck.
- **The sheet must agree with the canon** on the side of every asymmetric mark. The image model follows the sheet
  over the words. In film 2 the face sheet's large portrait had the streak falling the wrong way, and the first look
  sheets copied it. Two fixes, in order of preference: correct the sheet; or add a sentence that overrides it ("Her
  one streak falls through the bangs over her right eye, not toward the clip as on the sheet's large portrait, and
  there is no other orange in her hair"). For sheets, positions spelled out in picture terms also worked: "from
  picture left to right: ...".
- **Re-roll a wrong side; do not mirror the picture** when other things in it have a handedness. (One example film
  did mirror a picked wardrobe reference whose streak was on the wrong side, and removed a doubled clip, before
  using it as a reference only. That is acceptable for a reference that is never shown; state it in the log.)
- **Neutral clothes and no props on the face sheet**, or they bleed into outfits. A face reference cropped from a
  costume shot was cropped to face and hair for exactly this reason.
- **Posture belongs here and only here.** The sheet fixes who the character is, not how they move or feel.

## The sheet's role sentence

Every prompt that attaches the sheet says what it is for, or a model treats it as a shot (one example film's edits
cut to the reference as if it were a scene, grey studio wall included):

> the reference sheet in the second image: use it only for her face, her hair and her skin. It is never shown as a
> shot; its layout, its plain background and its several views are not used. She is ONE person.

Adapt the pronoun and the marks. The sheet goes in **whenever the face may show**, even small, even from behind.

## Look sheets

What film 2's look-sheet prompt contained, in order (the template has the placeholders):

1. The pose and framing: standing alone on a plain mid-grey seamless backdrop, front view, arms relaxed so cuffs
   show, the whole figure in frame, camera level with the chest.
2. "She is the woman on the reference sheet in the first image: the same face," then the short canon form.
3. The sides of the marks in both terms, and any override of the sheet.
4. The second image's role: "take only her height and build from its full-length views, not their clothes or hair."
5. The wardrobe text, word for word.
6. If a third image shows the outfit in an existing frame: exactly what to take from it and what not to. Film 2's
   reference frame had the right jacket and trousers but the wrong top and shoes, so the prompt took only the jacket
   and trousers from it.
7. One natural pose and one mood; soft even studio light, true colours.
8. "The picture fills the whole frame edge to edge." "No text, no letters, no logos."

Size used there: portrait 2:3 (1024x1536), PNG. Cost at list in November 2026: about $0.13 for a high-quality image
from the image model used; re-check before quoting.

A wardrobe sheet from four sides adds the posture sentence for every view ("In every view her feet, hips, chest,
shoulders and face point the same way with no twist at the waist or neck; her head is perfectly upright ...").

## Checks for a look sheet

From film 2's look data, generalised:

- Each mark once, on its written side. If the mark follows the face sheet's mistake, re-roll.
- An adult face that matches the face sheet; reject a rounder or younger face.
- The look's garments exactly, each one named in the wardrobe text; the accent colour nowhere else.
- No accessory the look does not have.
- Hands with five fingers; the whole figure in frame; no border, no lettering.

## Prop stills and second people

- A recurring prop is one quoted description and one still. Film 2's phone: "a black smartphone in a matte black
  case, its glass cracked from the top-right corner in a spider web of fine lines", made as a prop still first and
  attached to every still that shows it.
- A second person who is never fully seen is defined the same way, by the part that shows. Film 2's listener is a
  hand, described once and reused word for word.
- Keys, fobs and keyboards grow lettering: ask for "a completely smooth, unmarked head with no stamp, embossing,
  numerals or lettering", "empty keycaps".
- Screens are blank in every still; text is drawn in code later (`film-graphics`, `film-text`).

## Where the files live

Keep sheets in `07-sheets/out/<group>/` (the picks; every try in `07-sheets/out/tries/`) with stable names, their
prompts in `07-sheets/prompts/<id>.md`, and record each in the data file with its path, its role
and its checks. New rounds get new file names (`-r2`, `-r3`); earlier sheets stay, because other stills were made
from them. Making, logging and briefing an agent to draw them: `film-stills`.
