# Template: a sung or spoken take (Seedance, reference mode)

Use a short description such as “the singer” for `<ROLE>`. Story names can appear as lettering. In
“Only one <ROLE> appears.” drop the article (“Only one singer appears.”).

The filled prompt is saved as `09-takes/seedance/prompts/<ID>.md`, the take plan's `promptFile`.

Inputs, in this order: `@Image1` the first frame, `@Image2` the face-on reference sheet (or the look sheet alone, when the face sheet conflicts), `@Audio1` the voice window
(exactly the take's length, opening on about 0.7 s of silence). Duration, resolution, aspect ratio and sound go in the
request settings, never in the prompt. About 200 to 400 words. Fill every `<...>`; keep the fixed sentences as written.
For another performer change she and her throughout; for a spoken line write `says` for `sings`, `speaks` for the
`sings` in the goal and `re-voice` for `re-sing` (the spoken wording is untested).

```
【Audio Policy】 The soundtrack is @Audio1 itself, copied sample for sample with the same timing, pitch and level; do not re-sing or re-generate it, and add no music, other voices or sound effects.

【Generation Goal】 @Image1 sings @Audio1: <what this shot tells, in one sentence>. Her manner is <one mood, chosen on purpose; warm by default>.

【Reference Asset Roles】
Use @Image1 as the first frame.
This first frame defines <ROLE>'s clothes, the set (<the place as the first frame shows it>), the light and the camera's starting view.
@Image2 is <ROLE>'s character reference sheet: use it for her face, her hair and her skin. It is never shown as a shot; its layout, its plain background and its several views are not used.
@Audio1 is <ROLE>'s own voice and the complete soundtrack of this video. Her mouth follows @Audio1.

【Subject】 <ROLE>: <the identity text, word for word, once>, <the look: every garment that can come into view>. Only one <ROLE> appears.

【World】 <one paragraph: the place, the light, the medium>.

【Performance Timeline】 What @Audio1 contains, and what happens at that moment:
0-1s: @Audio1 is silent; her mouth is closed; <what she does before the first word>.
1-<b>s: in @Audio1 she sings "<the exact words in this segment, commas where the voice does not pause>"; her lips form each of those words when it sounds in @Audio1; <one plain clause of movement>.
<b>-<D>s: @Audio1 is silent; her mouth is closed; <what she does after the last word; a smile in her eyes if a smile is wanted>.

【Camera】 One continuous shot from the first frame's view, <one move, or locked off>; no cuts.

【Core Requirements】
1. Lip sync word by word to @Audio1: mouth shapes match every syllable of @Audio1, its start and its end; her mouth rests closed while @Audio1 is silent.
2. Keep <ROLE>'s face, hair and clothes as in @Image1 and @Image2 throughout; the set, its colours and the light stay as in @Image1.
3. Natural anatomy: hands with five fingers, no extra or fused fingers, no distorted limbs.
4. No on-screen text, captions or subtitles appear.
```

Optional lines by shot, with approval for untested setups (see `../references/untested.md`)

- A last frame: add the image as `@Image3` and, under Reference Asset Roles, `Use @Image3 as the last frame.` and
  `This last frame defines where the shot arrives: <what it shows>.`
- A line sung by other voices inside the window: `<a>-<b>s: in @Audio1 a group of voices, not <ROLE>, sings "<words>";
  <ROLE>'s mouth stays closed while the group sings; <action>.` and a fifth requirement: `The group's voices in @Audio1
  are never hers: while the group sings, her lips stay closed.`
- Actions that would make a sound: `Every action in this video is silent: the only sound is @Audio1.`

Before sending, check: the words are in plain double quotes; no full stop between words performed straight through;
segment boundaries are whole seconds inside the gaps between lines; no smile on the mouth while she sings; no posture
rule; one mood word; no real name and no brand; every `@` name has an input and every input has a role.
