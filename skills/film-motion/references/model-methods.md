# Model methods: every way the films made a shot move

One row per way, generalised from the Claudia films' notes (the Seedance guide's "Kinds of clip" and the motion
guide at claudia.gallery) and from films 1 and 2. This file says what each way is for and what it taught. How to
write the prompt and run the model is in `film-flow` and `film-seedance`; how to make the stills is in `film-stills`.
Which supplier and approach a given shot gets, and its budget, is decided in [suppliers.md](suppliers.md)
and [take-plan.md](take-plan.md).

Model names, limits and prices move monthly (the notes here are dated November 2026). Check what exists today
before planning a film round a method.

## The ways

| Way | Inputs | What the films learned |
|---|---|---|
| First frame + prompt | a still, a timeline of the action | The default. The first frame sets look, set, light and mood; its faults are in every frame, so approve it first |
| First frame + face sheet (reference mode) | the still as the first image, the sheet as the second | For every take that shows a face, where the model supports references |
| Sung or spoken from the real voice | the above + a gated window of the vocal as audio | The only reliable way to sync lips to a real recording (`film-seedance`) |
| First and last frame | two stills | The last frame **must be an edit of the first**. Made separately they do not share a camera and the model joined them with a one-second dissolve or a double exposure. Ask for "one continuous move ... with true parallax; no cut, no dissolve, no fade between the two frames". On film 2 a forced last frame parked the take for its last second |
| Continuation | the earlier take's own frame at the moment the new take begins | Never the still the earlier take was asked to reach (an edit was 1.7 % larger and the seam jumped). Chained continuations darken: one long take replaced a chain. See [joins.md](joins.md) |
| Move on a real frame | a frame of real footage as the first frame; real frames of hidden sides as references | "Keep the frame and move only the camera"; stay on the side the frame shows. **This invents pixels: generated, labelled material only, never record** |
| Video extension | a real clip as the video reference | Returns only new frames, continuous within a pixel or two; an end image alone is redrawn, not copied. In Flow, Veo Extend was retired on 5 November 2026 (re-check); continuation replaces it |
| Video edit | the take as master + a still "used only for the outfit", or a material | Re-dress, re-light, replace a background. It re-renders every pixel: keep the original pixels in rectangles where small type matters. It re-textures; it does not recompose |
| Motion reference | a rough guide clip (320x180) or a 3D clay render | "A rough guide, not a precise reference ... only the lip sync is exact." A guide that lost a limb loses it in the master: then drop the guide and write the dance beat by beat with the tempo |
| Dance or game in words | a first frame on flat colour; the music as audio "for rhythm and timing only"; a section that forbids singing | Every move named on its beat; measured 0.09 to 0.2 s from the beats |
| Cut-out on green | a first frame on one flat green edge to edge, room above the head | Key it, then place it in a coded world; shoot wider than the shot needs |
| Living wallpaper | one still as first and last frame, camera locked | Loop with a half-second dissolve at the seam (`scripts/loop_clip.sh`) |
| Moving still | a still as first frame; slow ambient motion in words | Short (about 5 s); for places and screens |
| Code | canvas, WebGL, SVG, Remotion, Blender | What a model cannot do: an interface, text, a desktop, the cut itself. **Never ask a video model for interface or text** |

## Lessons about motion that hold for every model

- **Write movement, not posture.** One plain clause per stretch of time ("she turns to the window and back").
  Posture rules repeated in every take ("head upright, no tilt") froze the character and viewers read her as stiff.
  Keep a posture rule only for the one take where a turn broke the face.
- **Mood words are obeyed and they stack.** "Dry", "deadpan", "smirk", take after take, read as cold. Describe what
  the character does.
- **Mentioning the lens turns the head** (film 2, Veo: four takes, four misses, and the face changed with the turn).
  Say where the head and eyes stay instead.
- **Turns go between lines**, not across sung or spoken words.
- **Nothing appears from nowhere.** Every change is a visible action; script a transformation as mechanics.
- **A repair states the physical state for the whole take** and repeats it as a requirement; name what earlier
  takes lost; say what is not there.
- **Colour names can turn into lettering.** Add "plain, no lettering".
- **Something in the still that could move will move** (a drifting reflection became a moon sliding across a
  screen). Remove it from the still, or write a prompt in which nothing moves.
- **One dominant camera move per take**, with a reason, starting on a downbeat and resting before the cut. "One
  continuous take. No cuts, no scene change, no second camera angle."
- **A face shown large needs a 1080p take**, not a 720p one scaled up; and a face that is small in the first frame
  is redrawn by the model within half a second (`film-characters`, `film-flow`).
- **Models cut to their references or reset to the first pose unasked.** Find each take's usable window before the
  edit (`film-takes`).

## Speed, starts and ends

- Never below 1x: the motion steps. Film 2's conform repeats frames between 0.84x and 1x and interpolates below
  0.84x, which may smear; it labelled its one 0.505x segment "a stop-gap outside the rule".
- A motion take may run to about 1.3x so an action lands on its sound; above about 1.25x fast-forward begins to
  show and above 1.5x it is obvious on a singing face (film 2's review notes).
- A sung take stays at 1x while singing; film 2 allowed 0.9x to 1.15x.
- Never show a take's first two frames; leave before the take holds at its end.

## Upscaling

The Claudia films found learned upscalers "waxy" and shimmering on generated takes and kept Lanczos scaling. Film 1
did upscale its whole finished picture to 1080p with a learned model, after a credit estimate and with a
frame-for-frame check against the source (frame count, alignment, levels, repeated frames intact). Both are true:
test on one shot of this film, look at faces and at fine texture in motion, then decide. The procedure is in
`film-finish`. On real archive, an upscaler that re-draws detail changes the record: do not use one without
saying so on screen.
