# Template: first and last frame (a move that must land)

Use only when the take must end on a known picture: a gate that must be open, a door that must be reached,
an object that must be in place. Know the cost: the take arrives and then parks on the last frame. In film 2
a take of 192 frames moved until source frame 107 and stood still for the final second.

Do not use it when the action must happen in under a second (the model spreads it over the whole take), or
only to "be safe".

## The two frames

- First frame: the approved still.
- Last frame: **an edit of that same still**, same camera, with only the end state changed (film-stills has
  the edit prompt). Never a separately made picture: two frames that do not share a camera are joined with a
  dissolve or a double exposure.
- Save it beside the first, in film-stills' folder: the start frame is `08-frames/out/current/<ID>-start.png`,
  the end frame `08-frames/out/current/<ID>-end.png` (its still prompt `08-frames/prompts/<ID>-end.md`), named
  in the take plan as `inputs.endStill`.

Settings: Frames to Video · the model the picker shows · 720p · 16:9 · 4, 6 or 8 s · first frame and last frame set · sound off where offered · one output (two where the stakes are high). End the prompt with "The move ends on the last frame and holds. No dialogue, no singing. No text, captions or subtitles." (film 4).

## Prompt

```
[View and place in a few words.] [What is in frame, front to back, people by looks.] At about [N] seconds
[the first beat of the action]. At about [M] seconds [the change that the last frame shows: both flaps swing
open, away from the camera, and stay open]. [What a person does meanwhile, as movement: She nods toward the
room.] The camera is locked off. [She does not speak or sing; her lips stay closed.] [What stays plain or
absent: No mist or icons; the panel above the door stays blank.] No text, captions or subtitles.
```

For a camera move between the two frames (from the earlier films, on another model): "One continuous move
from the first frame to the last with true parallax; no cut, no dissolve, no fade between the two frames."

## The card

- `useFrom`: end the window before the parked tail, for example "About 0.8-3.7 s (70 frames at 1x)".
- Checks: the end state is reached and stays; nothing dissolves or doubles; **from which source frame the
  picture stops moving** (the reviewer writes the number).
- If the cut needs the shot to run to the end of the take, plan a continuation from the parked frame now
  (templates/veo-continue-from-frame.md).
