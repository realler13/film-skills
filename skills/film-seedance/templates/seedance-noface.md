# Template: no person in the shot (Seedance 2.5, image-to-video)

The filled prompt is saved as `09-takes/seedance/prompts/<ID>.md`, the take plan's `promptFile`.

Inputs: the first frame as the start image; optionally a last frame as the end image, made as an edit of the first.
No reference sheet and no audio; sound off. Events in whole seconds, contiguous from 0 to the take's length. This form
names no `@Image`: the frames go in the request's first-frame and last-frame fields.

```
【Generation Goal】 <what this shot tells, in one sentence>.

【First Frame】 The video starts exactly on the provided first-frame image. This first frame defines the scene: <what the first frame shows>; its colours, its light and the camera's starting view.

【Last Frame】 The video ends exactly on the provided last-frame image: by the final second everything has arrived at the state shown there.

【Event Script】
0-<a>s: <what happens>.
<a>-<D>s: <what happens next>.

【Camera】 <one move, or locked off>; no cuts.

【Maintain Consistency】 Keep the colours, light and materials of the first frame for the whole video; pieces move like real objects and never melt or morph. No people and no faces appear. No subtitles, captions, watermarks or new lettering appear. <anything else that must stay as it is>
```

Leave the 【Last Frame】 block out when there is no last frame. Everything outside the first frame is invented by the
model, so say what is not there ("nothing enters the frame", "no people").

Do not use this form on a real photograph or a piece of archive that the film shows as a record: image-to-video
invents pixels. Move such material in code instead (see film-motion).
