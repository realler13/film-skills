# The canon

The canon is the character in words. It has five parts, and every one of them exists because a film went wrong
without it. The examples are from the Claudia films (ten music videos with one open character) and from film 2,
"Please Approve"; replace them with your own character.

## 1. Constants

Few, visual, and independent of clothes. The example character's are a black blunt bob, one clay-orange streak (with
its hex value and its side), a star clip (with its side), pale skin and freckles, an adult angular face. "Her clothes
change with every world; her head never does."

How to choose them:

- **They must read at thumbnail size.** The example's hair was picked from a casting round of three hair directions
  because its silhouette read small and its colour stayed a small accent.
- **Two or three, not ten.** Each mark is a thing to check on every still and take.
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

Pasted word for word, once per prompt, never paraphrased.

- **Full form** (close and medium shots): age, ethnicity, bone structure, skin, hair, each mark.
- **Short form** (full length and wider): ethnicity, age band, skin, hair, the mark that reads at distance.

The short form exists because the full text made the image model crop in to the face whatever the framing asked for.
The director's rule in the example films: far away the face matters less.

Order in a still prompt: the identity text, then the wardrobe of the look, then what the character is doing and
where. The exact still prompt shape belongs to `film-stills`.

Say each thing once. The video model does exactly what it reads; a mark described twice in different words can come
back twice.

## 3. Pinned attributes that drift

| Attribute | What drifted | The wording that held |
|---|---|---|
| Age | "young", then "in her mid-twenties": plates still read teenage (big eyes, small chin, soft jaw) and were rejected | A number plus adult bone structure: "a 28-year-old ... with a grown-up angular face, defined cheekbones and a strong jawline". Remakes after a video model's safety check said "in her early thirties" or "a 32-year-old grown woman" |
| Ethnicity and skin | Changed from shot to shot; twelve plates of the first film re-rolled | Stated in the identity sentence |
| Build | A tight costume on a previz performer pulled the build off the canon | Build written in words in every prompt of that film ("very tall ... with a natural, relaxed neck and shoulders") |
| Side of a mark | The image model copied the reference sheet's mistake | The side written in character terms and in viewer terms, plus a sentence that overrides the sheet where the sheet is wrong |

Stills where the character reads under about 25 were thrown away before anything was built on them. Looks can pull
age too: a pinafore with knee socks read young in every image and the look was dropped.

## 4. The never-list

Start from this list and add the film's own:

- a second copy of any mark, or the accent colour anywhere else on the character
- logos or text on clothes
- anything that reads under-age; explicit or sexualised posing or framing (film 2 re-made a shot whose camera sat at
  floor level looking up a skirt, at hip height)
- the word "young"
- designer, director or celebrity names in prompts: every name pulls in a real likeness or style it was not asked
  for. Describe the garment or the look in its own words
- country, ethnicity or genre words used as style
- lettering, logos or interface elements nobody asked for (draw all type in code later; see `film-text`)

## 5. Looks by id

Each look is an id, a name, where it is used, and one wardrobe paragraph to paste word for word.

- **Name every garment that can come into view**, down to the shoes, including what is under a jacket.
- **A recurring accessory belongs to the look's text, not to the identity text**, when not every look has it. Film
  2 learned this with microphones: two shots came back with a headset and a stand microphone. The fix was to put
  the microphone in each look ("a thin headset microphone at her cheek", or "singing into a vintage silver stand
  microphone, no headset") and take it out of the subject.
- **Close fastenings and deny decoration in words** when the model keeps adding them: "a high collar closed to the
  throat", "no lettering on her clothes", "no badges".
- **After a colour that is also a word, add "plain, no lettering"**: "international orange" printed INTERNATIONAL
  across a flight suit.
- **Find a look in stills before any take uses it**, and show the director the pictures first.
- **Hold looks to the film's time**: write in the rules file which shots each look belongs to.

## Changing the canon for one film

Never edit the canon to suit a film. Add a sentence after it, in the film's rules file: "In this film she wears no
headset microphone." The canon stays the same text across films, which is what keeps the character one person
across them.

## Keeping it in data

Keep the identity text, the looks and the names to keep out of prompts in the film's data file, not only in a
document, so prompts are built from them and cannot drift. In the adapted Claudia kit (MIT, claudia.gallery) the
shot book carries `character`, `subject`, `sheet`, `looks`, `world`, `manner`, and `lint.names` (real names and
brands that must not reach a prompt). Two things to know before using that kit for another character:

- its default name and default manner are the example character's: set `character` and `manner`;
- **pronouns are fixed as she and her** in its prompt templates and lint patterns. For a character of another
  gender, a group or a narrator, edit those strings in a copy (keep the licence file and the credit) and read one
  built prompt before building the rest.

`film-seedance` covers running the kit.
