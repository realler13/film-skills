# Template: the performer on screen, no voice (Seedance, reference mode)

Use a short description such as “the singer” for `<ROLE>`. Story names can appear as lettering. In
“Only one <ROLE> appears.” drop the article (“Only one singer appears.”).

The filled prompt is saved as `09-takes/seedance/prompts/<ID>.md`, the take plan's `promptFile`.

Inputs, in this order: `@Image1` the first frame, `@Image2` the face-on reference sheet; optionally `@Image3` a last
frame made as an edit of the first. No audio input; sound off in the request. Whole seconds, contiguous from 0 to the
take's length.

```
【Generation Goal】 <what this shot tells, in one sentence>. Her manner is <one mood>.

【Reference Asset Roles】
Use @Image1 as the first frame.
This first frame defines <ROLE>'s clothes, the set (<the place as the first frame shows it>), the light and the camera's starting view.
@Image2 is <ROLE>'s character reference sheet: use it for her face, her hair and her skin. It is never shown as a shot; its layout, its plain background and its several views are not used.

【Subject】 <ROLE>: <the identity text, word for word, once>, <the look>. Only one <ROLE> appears.

【World】 <one paragraph: the place, the light, the medium>.

【Performance Timeline】
0-<a>s: <what she does>; her lips stay closed.
<a>-<D>s: <what she does next>.

【Camera】 One continuous shot from the first frame's view, <one move, or locked off>; no cuts.

【Core Requirements】
1. Nobody sings or speaks: her lips stay closed (a smile is fine).
2. Keep <ROLE>'s face, hair and clothes as in @Image1 and @Image2 throughout; the set, its colours and the light stay as in @Image1.
3. Natural anatomy: hands with five fingers, no extra or fused fingers, no distorted limbs.
4. No on-screen text, captions or subtitles appear.
```

With a last frame, add under Reference Asset Roles:

```
Use @Image3 as the last frame.
This last frame defines where the shot arrives: <what it shows>.
```

Closed lips need a closed-lip first frame: a first frame with parted lips gave open mouths whatever the prompt said.
Never write the word "teeth".
