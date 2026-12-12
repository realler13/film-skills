# Worked example: Claudia

**This is an example, not a default.** Claudia is the character of the ten music videos this skill learned from. She
is shown here because her canon is complete and its history is recorded. Do not copy her identity into another
project's character, and do not assume a project's character is a singer, a woman, or has a microphone.

## Credit and licence

- Claudia is an **open character**: anyone may make images, video, songs and other work with her, commercial or
  not, without asking. The terms, the appreciated credit line and what is not covered (other people's marks and
  footage that appear in her films, the makers' own accounts) are in the installed skill at
  `~/.claude/skills/claudia/LICENSE.md` and at claudia.gallery. Read that file before publishing anything with her.
- Its norms that matter here: keep her herself; make her an adult, always, with nothing explicit; say what is
  generated.
- The Claudia kit (the Python package inside that skill) is MIT-licensed. Text and methods in this skill that derive
  from it are **adapted from the Claudia kit, MIT, claudia.gallery**. When copying or editing the kit, keep its
  licence file.
- For anything with her, use the `claudia` skill, which holds her current sheets, looks and tools. This file only
  shows the shape of a finished canon.

## Her canon, as an instance of the five parts

**Constants.** A glossy black blunt bob to the jaw with heavy straight bangs; one clay-orange streak (#D97757)
through the bangs on her right side, the viewer's left in a front view; a small flat clay-orange eight-pointed star
clip on her left side above the ear; pale skin, light freckles, blue-grey eyes; an angular adult face. Clay is the
one accent: nothing else on her is that colour.

**Identity text, close and medium shots:**

```
a 28-year-old Caucasian American woman with a grown-up angular face, defined cheekbones and a strong jawline, pale skin and light freckles, a glossy black blunt jaw-length bob with heavy straight bangs and one clay-orange streak through the bangs, a small flat clay-orange eight-pointed star hair clip, a thin headset microphone at her cheek
```

**Identity text, full length and wider:**

```
a Caucasian American woman in her late twenties with pale skin and a glossy black blunt bob with heavy straight bangs and one clay-orange streak, a thin headset microphone
```

The microphone clause belongs to the looks that have one; films without it dropped the clause, and her reference
sheet has none.

**Pinned attributes.** Age: she was "young" in the first film and "in her mid-twenties" in the next two, and plates
still read teenage; the text now states 28 and adult bone structure. Ethnicity: pinned after it changed from shot to
shot and twelve plates were re-rolled.

**Never.** A second streak or orange anywhere else on her; logos or text on her clothes; anything that reads
under-age, and explicit or sexualised posing; the word "young"; designer or celebrity names in prompts; lettering,
logos or interface elements nobody asked for.

**Looks.** More than twenty across ten films, each an id with a wardrobe paragraph, for example a racing suit: "a
fitted white racing suit with thin clay-orange piping and a high collar, white racing gloves, no lettering on her
clothes", with "closed to the throat" added in the video prompts after the model opened the collar.

## What her history teaches

| Her film, in order of making | What changed in how she was held |
|---|---|
| 1 | A casting round of three hair directions; the black bob with one streak won because it read at thumbnail size. Identity by text only, ethnicity pinned |
| 2, 3 | Many looks, even other materials (glass, chrome, a colossal mask): recognisable because hair, streak and clip never moved. An image reference used once, for a sculpture of her face |
| 4 | Age wording tightened again; four first frames re-made for reading young |
| 5 | Both text forms pasted word for word; every plate screened for age before any video |
| 6 | A face reference added in the video model, for repairs only, cropped to face and hair |
| 7 | The whole face sheet as a reference in every video take; build written in words after a previz costume pulled it off |
| 8 | Her face in another material on three bodies: every picked frame put back on her sheets with an image-model edit |
| 9 | Her sheet beside the first frame in every take with her face; a take from a small back view drifted until it had the sheet |
| 10 | The sheet redrawn face-on (its tilted main view had tilted every take). Posture rules then written into every take froze her: posture went back to the sheet only |

(These numbers count her own ten films. "Film 2" everywhere else in this skill means the later film "Please
Approve".) The same character in that film added the measurements in this skill: eye corners about 38 px apart
at 1280x720 failed, at least 75 px held; a figure lineup showed that the walking shots were not one woman; look
sheets and a rules file fixed it.

## Where to read more

In the installed `claudia` skill, under its `references/` folder: `canon.md` (the canon and every look),
`consistency.md` (the full history summarised above), `seedance.md` (her in a reference-mode video model). Through its gallery
tools: the canon by section, and the consistency guide by section.
