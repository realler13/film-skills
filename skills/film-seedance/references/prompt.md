# The Seedance prompt: skeleton, fixed sentences, rules

Contents: [The order](#the-order) · [The fixed sentences](#the-fixed-sentences) · [The timeline](#the-timeline) ·
[Rules, each with the take it cost](#rules-each-with-the-take-it-cost) · [The three kinds](#the-three-kinds) ·
[First and last frames](#first-and-last-frames) · [Two wordings of the same form](#two-wordings-of-the-same-form) ·
[A model that cannot hear](#a-model-that-cannot-hear) · [Worked example](#worked-example)

Seedance 2.5 does exactly what it reads. Be precise where it matters (the words, their seconds, the key action) and
loose elsewhere, and say each thing once. A sung take's prompt is about 200 to 400 words; the kit's lint notes anything
over about 450. Templates to fill are in `../templates/`.

## The order

1. 【Audio Policy】: the soundtrack is the audio input itself (sung and spoken takes only).
2. 【Generation Goal】: `@Image1 sings @Audio1:` and the shot in one sentence, with one mood.
3. 【Reference Asset Roles】: what each input defines and what it must not be used for.
4. 【Subject】: the name, the identity text once, the look, "Only one `<NAME>` appears."
5. 【World】: one paragraph.
6. 【Performance Timeline】: whole seconds, what the audio holds and what happens then.
7. 【Camera】: one line, one continuous shot, no cuts.
8. 【Core Requirements】: lip sync, identity, anatomy, no on-screen text.

Output settings (duration, resolution, aspect ratio, sound) go in the request, never in the prompt.

## The fixed sentences

These are the sentences the kit writes and film 2 ("Please Approve", November 2026) ran. Keep them word for word; only
the pronoun and the name change.

| Where | Sentence |
|---|---|
| Policy | The soundtrack is @Audio1 itself, copied sample for sample with the same timing, pitch and level; do not re-sing or re-generate it, and add no music, other voices or sound effects. |
| Roles, first frame | Use @Image1 as the first frame. This first frame defines `<NAME>`'s clothes, the set (`<place>`), the light and the camera's starting view. |
| Roles, sheet | @Image2 is `<NAME>`'s character reference sheet: use it for her face, her hair and her skin. It is never shown as a shot; its layout, its plain background and its several views are not used. |
| Roles, voice | @Audio1 is `<NAME>`'s own voice and the complete soundtrack of this video. Her mouth follows @Audio1. |
| A silent second | `0-1s: @Audio1 is silent; her mouth is closed; <action>.` |
| A sung second | `1-3s: in @Audio1 she sings "<words>"; her lips form each of those words when it sounds in @Audio1; <action>.` |
| Other voices | `in @Audio1 a group of voices, not <NAME>, sings "<words>"; <NAME>'s mouth stays closed while the group sings; <action>.` |
| Requirement 1 | Lip sync word by word to @Audio1: mouth shapes match every syllable of @Audio1, its start and its end; her mouth rests closed while @Audio1 is silent. |
| Requirement 2 | Keep `<NAME>`'s face, hair and clothes as in @Image1 and @Image2 throughout; the set, its colours and the light stay as in @Image1. |
| Requirement 3 | Natural anatomy: hands with five fingers, no extra or fused fingers, no distorted limbs. |
| Requirement 4 | No on-screen text, captions or subtitles appear. |

Where the site or provider names inputs differently, keep the order and use its names: for Replicate the kit rewrites
`@Image1` as `[Image1]`.

## The timeline

- Whole seconds, contiguous from 0 to the take's length.
- The first segment is silent (the window opens on about 0.7 s of silence): the mouth is closed.
- Each boundary is a whole second that falls inside the gap between two lines, so every segment holds the words really
  sounding in it. A rest shorter than 0.9 s folds into the line after it ("first `<rest action>`; then `<line action>`").
- Each sung segment carries one plain clause of movement. A segment with no movement written reads frozen.
- Turns, looks away and big gestures go in the silent segments between lines, not across the words.

## Rules, each with the take it cost

| Rule | What happened without it | Source |
|---|---|---|
| Words in plain double quotes, described as what @Audio1 contains | In Seedance's brace syntax the model re-sang the words in its own voice | Claudia films |
| No full stop between words performed straight through; write a comma | A full stop became a pause of 0.5 to 0.9 s where the song dips 0.3 s | Claudia kit, `shotbook.py` |
| A smile in the eyes; lips closed until the voice begins | "Smiling" over sung words drew a toothy grin; film 2 still got one on a quiet word | kit README; film 2 review |
| One mood word, chosen on purpose | Stacked mood words (dry, deadpan, knowing, wry ...) are each obeyed literally; the character read cold | Claudia skill, consistency notes |
| No posture rule in a performance (head upright, no head tilt, stays still) | The performer read frozen. Posture belongs to the reference sheet | the same |
| Every action is silent | Events that make a sound (clunks, gulping) made the model re-sing. Add "Every action in this video is silent: the only sound is @Audio1." | Claudia films |
| Nothing in front of the mouth on the first frame | A microphone at the lips held one window's sync at 26% whatever the prompt | Claudia films |
| Looks stay in front of the performer | A look past the lens or over the shoulder turned the head too far; do not pin the eyes to the lens take after take either (it reads as a stare) | kit lint |
| No real name, no brand, no director's or studio's name for a look | Every name pulls in a likeness, a logo or a style nobody asked for; a country or ethnicity style word changed the face | kit lint; Claudia recipe |
| Colour words plainly, and "no lettering" | "International orange" came back printed as a word across the chest | Claudia films |
| Say what is not there | Everything outside the first frame is invented: a person of whom only hands were in frame came back in another costume | Claudia films |
| Never write "teeth" for a closed mouth | It opened the mouth twice | Claudia films |
| The mic belongs to the look, not to the subject | Film 2 moved the headset clause from the subject into the looks that have it, so a stand-mic shot stopped getting a headset | film 2 `book.json` notes |
| A lens the performer should ignore is not mentioned | Every prompt that mentioned the lens turned her head and changed her face (found on Veo in film 2; the kit's lint warns the same way) | film 2 handoff |

## The three kinds

| Kind | Inputs | Template |
|---|---|---|
| Sung or spoken | first frame, sheet, the voice window | `../templates/seedance-sung.md` |
| Silent (the performer on screen, no voice) | first frame, sheet, optional last frame; sound off | `../templates/seedance-silent.md` |
| No face (objects, sets, places) | first frame, optional last frame; image-to-video | `../templates/seedance-noface.md` |

A sung take can be made with its own sound off (`"sound": false` on the shot): the mouth still follows @Audio1 and the
take comes back silent. It is then placed by the lips, which is less exact (see film-takes).

## First and last frames

- Name them: "Use @Image1 as the first frame." and "Use @Image3 as the last frame." (with a sheet as @Image2), each
  followed by what the frame defines. For a move between two frames with no sheet: "One continuous move from @Image1 to
  @Image2 with true parallax; no cut, no dissolve, no fade between the two frames."
- **Make the last frame as an edit of the first** (see film-stills). Two frames generated separately do not share a
  camera: one take joined its two with a one-second cross-dissolve, another with a ghosted double exposure.
- A take made with a forced last frame can park on it: in film 2 a Flow take froze on its last frame and had to be
  continued by a second take made from that frame and joined with a 6-frame dissolve (see film-motion). A last frame
  on Seedance itself is untested (`untested.md`).
- **The first-frame-only provider trap.** On one aggregator (OpenRouter, recorded September to October 2026) a request
  that carries a first frame in `frame_images` silently ignores the audio reference: the take makes its own soundtrack
  and nothing can sync. There, sung takes go in reference mode with the still as an image reference. On Higgsfield a
  start image keeps the audio. Check this on one take before a batch on any new provider.
- A model that takes a first frame only (no sheet, no audio) cannot take a last frame; the kit's lint makes that an
  error.

## Two wordings of the same form

The Claudia MCP's `write_shot` tool writes a shorter wording of the same skeleton: "copied exactly" for "copied sample
for sample", "use it only for her face, hair and skin. It is never shown; its layout and plain background are not
used", "One `<NAME>` only", and the camera as "One continuous shot from the view of @Image1; the camera may drift
gently; no cuts." Both ran. Pick one for a film and keep it: mixed wordings make takes harder to compare.

## A model that cannot hear

For a model that reads one image and no audio, the prompt is 80 to 150 words of plain prose: the goal and manner; one
whole-second step a line with the words in quotes; "While she sings there is a smile in her eyes, never a grin."; the
camera in one line; "`<NAME>` looks as in the first frame, `<look>`; natural anatomy, five fingers on each hand. Only
one `<NAME>` appears. No on-screen text." Lip sync is then approximate: frame the film so it does not depend on exact
lips. Set the book's `video_model` to that model and the kit writes this form. A model with no audio input at all
froze the mouth into a smile in one test: lip sync comes only from a model that hears the voice.

Re-syncing mouths afterwards with a lip-sync model was tried in the Claudia films and dropped as "forced and glitchy".
A changed song means new takes from the original stills.

## Worked example

Film 2, one hook, 4 s at 720p (the character is Claudia, an open character; shown as an example only). Inputs: the
first frame, her face sheet, the vocal stem from 0.7 s before the hook, silent outside it.

```
【Performance Timeline】 What @Audio1 contains, and what happens at that moment:
0-1s: @Audio1 is silent; her mouth is closed; she breathes in at the stand microphone.
1-3s: in @Audio1 she sings "please approve"; her lips form each of those words when it sounds in @Audio1; she sings into the stand microphone, her eyes on us.
3-4s: @Audio1 is silent; her mouth is closed; she holds the look, a smile in her eyes.

【Camera】 One continuous shot from the first frame's view, a very slow push in; no cuts.
```

The job's gate ran from 90.05 to 91.56 s of the song, but the shot is shown from 90.08 to 92.25 s, and the next line
begins at 91.54 s. So the first word of the next line sounds inside the shot with nothing in the window for it: the
lips are closed there. The sync cost does not show this fault, because it only measures the phrases that are in the
window (this take's was 0.39, in the "look at it" band, for its own line). Only checking the shot's whole film range
against the line table catches it. See `windows.md`, "What goes wrong".
