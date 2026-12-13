# The canon

The canon fixes the identity across costumes, camera angles and films. Write it with
`templates/canon.md.tmpl`. The examples describe a fictional adult.

## 1. Constants

Few, visual, and independent of clothes. The example character's are a black blunt bob, one clay-orange streak (with
its hex value and its side), a star clip (with its side), pale skin and freckles, an adult angular face. "Her clothes
change with every world; her head never does."

How to choose them:

- **They must read at thumbnail size.** The example's hair was picked from a casting round of three hair directions
  because its silhouette read small and its colour stayed a small accent.
- **Choose two or three.** Each mark is a thing to check on every still and take.
- **Prefer shape and colour over small detail.** An eight-point clip is indistinct on a full-length figure; accept
  that, or frame closer.
- **One accent colour, used nowhere else on the character.** Then "no other orange on her" is a check anyone can run.

A table helps the whole team:

| Constant | Can change |
|---|---|
| Hair shape and colour | The wardrobe, completely, per world |
| The marks | The light, the grade and the set |
| Skin, eyes, bone structure | Glasses, hats when the look names them |
| | The mood: it is the film's |

## 2. Identity text, in two lengths

Paste the selected form once, word for word. Paraphrasing made the same face vary by shot.

- **Full form** (close and medium shots): numeric adult age, ethnicity, bone structure, skin, hair, each mark.
- **Short form** (full length and wider): ethnicity, numeric adult age, skin, hair and the mark that reads at distance.

Use the short form at a distance because the full text made the image model crop in to the face whatever the framing asked for.
The director's rule in the example films: far away the face matters less.

Use `film-stills/references/prompt-shape.md` section 1 for prompt order. Give the visible side for this framing:
front, profile, back or reflection. In profile name the side facing the camera and which mark shows.

Say each thing once. A mark described twice in different words can come
back twice.

## 3. Pinned attributes that drift

| Attribute | What drifted | The wording that held |
|---|---|---|
| Age | "young", then "in her mid-twenties": plates still read teenage (big eyes, small chin, soft jaw) and were rejected | A number plus adult bone structure: "a 28-year-old ... with a grown-up angular face, defined cheekbones and a strong jawline". Remakes after a video model's safety check said "in her early thirties" or "a 32-year-old grown woman" |
| Ethnicity and skin | Changed from shot to shot; twelve plates of the first film re-rolled | Stated in the identity sentence |
| Build | A tight costume on a previz performer pulled the build off the canon | Build written in words in every prompt of that film ("very tall ... with a natural, relaxed neck and shoulders") |
| Side of a mark | The image model copied the reference sheet's mistake | Write the anatomical side and the viewer’s side. Fix the sheet before reuse (`SKILL.md` section 4) |

One production rejected stills that read under about 25. Check the look as well as the face.
A costume that consistently made an adult appear too young was dropped.

## 4. The never-list

Start from this list and add the film's own:

- a second copy of any mark, or the accent colour anywhere else on the character
- logos or text on clothes
- anything that reads under-age; explicit or sexualised posing or framing (film 2 re-made a shot whose camera sat at
  floor level looking up a skirt, at hip height)
- the word "young"
- designer, director or celebrity names in prompts: every name pulls in a real likeness or style it was not asked
  for. Describe the garment or the look in its own words
- story names in prompts. They came back as lettering. Keep names in the book and on review pages
- country, ethnicity or genre words used as style. They changed the face. Set the style through clothes, light and place
- lettering, logos or interface elements nobody asked for (`film-graphics` section 1)

## 5. Looks by id

Each look is an id, a name, where it is used, and one wardrobe paragraph to paste word for word.

- **Name every garment that can come into view**, down to the shoes, including what is under a jacket.
  A description ending at the hem produced invented tights and shoes.
- **A recurring accessory belongs in the wardrobe text**, when not every look has it. Film
  2 got a headset and a stand microphone in two shots. The fix was to put
  the microphone in each look ("a thin headset microphone at her cheek", or "singing into a vintage silver stand
  microphone, no headset") and take it out of the subject.
- **Close fastenings and deny decoration in words** when the model keeps adding them: "a high collar closed to the
  throat", "no lettering on her clothes", "no badges".
- **After a colour that is also a word, add "plain, no lettering"**: "international orange" printed INTERNATIONAL
  across a flight suit.
- **Test one mood at a time.** A stack of adjectives made a neutral figure look menacing. Describe the action.
- **Find a look in stills before any take uses it**, and show the director the pictures first.
- **Hold looks to the film's time**: write in the rules file which shots each look belongs to.

## Changing the canon for one film

Never edit the canon to suit a film. Add a sentence after it, in the film's rules file: "In this film she wears no
headset microphone." The canon stays the same text across films, which is what keeps the character one person
across them.

## Keeping it in data

Store both identity strings, looks, marks, side wording and excluded names in the data used to
build prompts. Inspect one assembled prompt before a batch. The adapted Claudia kit (MIT,
claudia.gallery) supports book fields and pronoun settings. See `film-seedance/references/kit.md`,
“book.json” and “Pronouns and delivery”. Set the character and manner explicitly and check the
pronouns in hand-written actions too. Defaults from another character can survive a template change.
