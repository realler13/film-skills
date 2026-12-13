# The Seedance prompt: skeleton, fixed sentences, rules

Use the matching template under “The three kinds” for the fixed sentences and block order.
The November 2026 Seedance 2.5 prompts typically ran 200 to 400 words. Kit lint notes long
sung prompts over about 450. Keep the words, seconds and key movement precise. Let the images
supply the remaining detail. Use a short role, correct pronouns and one identity description.
A shorter “copied exactly” variant also worked. Keep wording consistent within one film so
results are comparable. Match provider tags without changing order. The Replicate adapter
rewrites `@Image1` as `[Image1]`.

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
| A smile in the eyes; lips closed until the voice begins | "Smiling" over sung words drew a toothy grin; film 2 still got one on a quiet word | kit notes; film 2 review |
| One mood word, chosen on purpose | Stacked mood words (dry, deadpan, knowing, wry ...) are each obeyed literally; the character read cold | earlier performance notes |
| No posture rule in a performance (head upright, no head tilt, stays still) | The performer read frozen. Posture belongs to the reference sheet | the same |
| Every action is silent | Events that make a sound (clunks, gulping) made the model re-sing. Add "Every action in this video is silent: the only sound is @Audio1." | Claudia films |
| Nothing in front of the mouth on the first frame | A microphone at the lips held one window's sync at 26% whatever the prompt | Claudia films |
| Looks stay in front of the performer | A look past the lens or over the shoulder turned the head too far; do not pin the eyes to the lens take after take either (it reads as a stare) | kit lint |
| No real name, no brand, no director's or studio's name for a look | Every name pulls in a likeness, a logo or a style nobody asked for; a country or ethnicity style word changed the face | kit lint; Claudia recipe |
| Colour words plainly, and "no lettering" | "International orange" came back printed as a word across the chest | Claudia films |
| Say what is not there | Everything outside the first frame is invented: a person of whom only hands were in frame came back in another costume | Claudia films |
| Never write "teeth" for a closed mouth | It opened the mouth twice | Claudia films |
| The mic belongs to the look, not to the subject | Film 2 moved the headset clause from the subject into the looks that have it, so a stand-mic shot stopped getting a headset | film 2 `book.json` notes |
| A lens the performer should ignore is not mentioned | Every prompt that mentioned the lens turned her head and changed her face (observed on film 2 in November 2026; the kit's lint warns the same way) | film 2 handoff |

## The three kinds

| Kind | Inputs | Template |
|---|---|---|
| Sung or spoken | first frame, sheet, the voice window | `../templates/seedance-sung.md` |
| Silent (the performer on screen, no voice) | first frame, sheet, optional last frame; sound off | `../templates/seedance-silent.md` |
| No face (objects, sets, places) | first frame, optional last frame; image-to-video | `../templates/seedance-noface.md` |

Keep sound on for sung jobs so you can measure the returned copy. Treat `"sound": false`
as a separate test, run through the kit (`kit.md`): the web pack builder refuses a sung job with sound off. A silent return requires less exact placement by the lips.

## First and last frames

- Follow `film-stills` for a last frame edited from the first. Separate cameras produced a
  dissolve or ghosted double exposure. Name each role when the mode uses tags. In image mode
  the slots establish order. Ask for one continuous move with parallax: “no cut, no dissolve, no fade between
  the two frames”.
- A forced end parked in film 2. Extending the final frame into another take and joining with
  a six-frame dissolve recovered the move (`film-motion` section 4). See `untested.md`.

- **The first-frame-only provider trap.** On one aggregator (OpenRouter, recorded September to October 2026) a request
  that carries a first frame in `frame_images` silently ignores the audio reference: the take makes its own soundtrack
  and nothing could sync. A start image worked on one historical Higgsfield route. The kit's
  Higgsfield image mode omits audio. Inspect the request and prove reference mode on one job.

## A model that cannot hear

For a model that reads one image and no audio, the prompt is 80 to 150 words of plain prose: the goal and manner; one
whole-second step a line with the words in quotes; "While she sings there is a smile in her eyes, never a grin."; the
camera in one line; "`<ROLE>` looks as in the first frame, `<look>`; natural anatomy, five fingers on each hand. Only
one `<ROLE>` appears. No on-screen text." Lip sync is then approximate: frame the film so it does not depend on exact
lips. Set the book's `video_model` to that model and the kit writes this form. A model with no audio input at all
froze the mouth into a smile in one test: lip sync comes only from a model that hears the voice.

## Worked example

Film 2, one hook, 4 s at 720p. Inputs: the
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
