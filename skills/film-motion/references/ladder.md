# The ladder of motion

The ladder orders the ways a shot can move by cost and by honesty: how much of what the viewer sees was in the
source. Climb down only as far as the shot needs. Sources: the two films' own practice, and the cost tiers in the
Claudia storyboard guide ("What moves, and what it costs": still, 2.5D, motion take, sung take).

## Rung 1: code move on a still

- **What:** push, pull or pan computed from one picture. `scripts/photo_move.sh`, or Remotion `scale` and
  `translate` ([code-moves.md](code-moves.md)).
- **Honesty:** complete. Every pixel is the picture; the move is deterministic and repeatable from one command.
- **Cost:** nothing but render time.
- **Use:** archival photographs, documents, maps, letters; a short insert a video model keeps failing; the stand-in
  for a shot with no take yet (film 2's cut script falls back to the still with a slow zoom for any shot without a
  plate, and its animatic did the same).
- **Limit:** a long move on a living person reads as a photograph. Film 2 restricted code pushes to shots with no
  person, or very short inserts (one was 18 frames).

## Rung 2: parallax (2.5D)

- **What:** a depth map splits the still into layers that move at different speeds.
- **Honesty:** nearly complete. The areas uncovered behind the foreground are filled in by a model or by stretching.
- **Cost:** compute, and a treatment designed per shot.
- **Use:** a picture that carries a scene on its own.
- **Limit:** on real photographs keep it to a few percent of the frame; never add or move a person. The Claudia
  notes: never a still with a slow zoom called 2.5D, and never the same treatment twice in a row.

## Rung 3: motion graphics in code

- **What:** captions, lower thirds, maps, timelines, highlighted documents, interfaces, drawn over or beside the
  picture. Owned by `film-graphics` and `film-text`.
- **Honesty:** complete, because it is plainly graphic. The facts it states must be checked against a primary source.
- **Use:** every date, name, quote and explanation, and all text or interface: a video model cannot spell.

## Rung 4: joins and dissolves

- **What:** a cross-dissolve between stills or takes, a match cut, a take continued from one of its own frames and
  joined with a short dissolve ([joins.md](joins.md)).
- **Honesty:** adds nothing; it only orders what exists.
- **Cost:** nothing for the join; a continuation costs one more take.

## Rung 5: image-to-video from a first frame

- **What:** a video model animates an approved still (`film-flow`, `film-seedance`).
- **Honesty:** **everything after frame 0 is invented.** Generated B-roll and reconstructions only, labelled.
  Never on a real photograph presented as record.
- **Cost:** per take, and plan on two takes per shot. The Claudia films' generated seconds ran 1.9 and 2.0 times
  the seconds in the cut; estimate planned seconds x list price x 2 and get an explicit yes first (`film-director`).

## Rung 6: first and last frame

- **What:** the model moves from one still to another.
- **Use:** only when the move must land on a known picture (a gate that must end open, a hand that must end on a
  prop).
- **Limit:** the last frame must be an edit of the first so both share a camera; the take tends to park on the last
  frame, so cut before it or continue from it.

## Rung 7: lip-synced take from real audio

- **What:** a reference-mode take given the first frame, the face sheet and a window of the real voice
  (`film-seedance`).
- **Use:** a fictional or consented character singing or speaking.
- **Never:** a real person made to say something. See [real-people.md](real-people.md).

## Choosing quickly

| The shot is | Start at |
|---|---|
| a real photograph, document or map | rung 1 |
| text, a screen, an interface, a number | rung 3 |
| two pictures that follow each other | rung 4 |
| an invented place, object or weather | rung 5 (still first) |
| an invented scene with a designed character | rung 5, labelled |
| a move that must end on a known picture | rung 6 |
| a character who sings or speaks | rung 7 |
| real footage or an interview | none: find and cut it (`archive-footage`, `shotfinder`) |
