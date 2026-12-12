# Template: a repair (a re-roll after failed takes)

A repair is the same card with a cause fixed. Before writing it, decide where the cause is:

| The takes show | The cause is in | Do |
|---|---|---|
| The face lost early, a small figure | the still (face too small) | re-frame the still; then name the face in the prompt |
| A wrong object or count already in the first frame | the still | a one-change edit of the still (film-stills) |
| An unasked look, turn, object or motion | the prompt | remove the words that invited it; state the physical state |
| Slow singing | the model | film-seedance |
| Three misses, differently wrong | the shot | stop: a code move, the edit, or another idea (film-motion) |

Change **one clause** unless the framing changed. Then, when the next take fails, the cause is known.

## Prompt

The base is the shot's prompt. A repair adds three things and removes the invitation:

```
[What is in frame, by looks, as before, minus the adjectives that were obeyed too literally.]
[THE STATE, for the whole take, said as a fact and once more as a requirement:
 Her head stays as in the first frame, [the identity mark on that side] toward the camera, and her eyes
 stay ahead; she never looks into the lens.
 / The hand has six digits, a thumb and five fingers, and keeps all six throughout. The thumb and first four
   fingers stay pressed flat to the glass without bending; the hand never slides.
 / For all eight seconds nothing in the picture moves: … stay exactly where they are.]
[The one action and its second, written as the person's own movement.]
[WHAT EARLIER TAKES LOST, named: Her face stays the face of the first frame. / One microphone only. /
 No other people. / No mist. / … with no moon.]
[WHERE THE WORLD ENDS and what is not there: Only her hand and sleeve are in frame. / The glass stays clear,
 with no text, icons, glow or reflection of the hand.]
[Camera, as before.] [Lips sentence if a face is in frame.] No text, captions or subtitles.
```

Still 60 to 140 words: a repair that adds sentences must cut others. The state may be said twice (as a fact
and as "never …"); everything else once.

## The re-roll note that goes with it

Write it into the round's review (`09-takes/reviews/TAKES-rNN.md`) and onto the card, so the book shows the reason:

```json
{"id": "NN",
 "why": "What the takes show, in source frames: 'In both takes her head turns past the lens from frame ~24 and stays there; a second clip appears at 64-80.'",
 "veoPromptChange": "Replace '<old clause>' with '<new clause>' (NNN words).",
 "stillChange": null,
 "stopgap": "The clean stretch to use meanwhile: take, source in-out, speed.",
 "needsDirector": "Any creative change the repair makes (dropping a glance), asked before the re-roll."}
```

Move the old prompt under its round's key (`r2`, `r3`) on the card; do not delete it. If the same fault has
now shown in two shots, add a line to the project's rules file (`AGENTS.md` at the film root) as well.
