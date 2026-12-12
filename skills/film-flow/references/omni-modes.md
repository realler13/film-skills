# Omni 1.2 in Flow: the modes, when each fits, and the trial protocol for elements

Recorded November 2026 (re-check in the picker before planning). Films 3, 4 and 6 ran the model the picker showed
as "Omni 1.2"; film 7's take book names it "Omni Flash 1.2" at 720p. Write the name the picker shows on the day,
in the plan and on every card.

Contents: 1 the settings line · 2 the four modes · 3 outputs per generation · 4 sound · 5 elements: the one-clip
trial · 6 what each mode costs in the edit

## 1. The settings line (every card carries it)

`Frames to Video · <model as shown> · 720p · 16:9 · <4|6|8> s · <mode> · sound off where offered`

| Setting | Value | Source |
|---|---|---|
| Mode | Frames to Video | every film |
| Model | the picker's name, dated | films 3, 4, 6: "Omni 1.2"; film 7: "Omni Flash 1.2" |
| Resolution | 720p | film 7's book; everything is made at 720p first and upscaled only after the cut is final (film-finish) |
| Aspect | 16:9 | every film; a 4:3 tape picture is generated 16:9 and cropped in the edit (films 4 and 6) |
| Length | 4, 6 or 8 s | film 7: 55 clips at 4 s and 14 at 6 s; film 4: about 8 s on all 107 cards; film 6: 8 s for the band clips, 4 or 8 s for the B-roll |
| Outputs | one by default; more only where the card says | film 7: 47 rows of one try, 22 of two, 21 at zero |
| Sound | off where offered | films 4 and 6; film 7's page says "Discard generated audio" |

The generated length is chosen from the edit length plus a handle: the generated seconds are at least the seconds
the cut uses plus the handle, and the prompt finishes the action early (section 2 of SKILL.md). A shot that sits
1.4 s in the edit is generated at 4 s (film 7, H020).

## 2. The four modes

| Mode | When it fits | What goes in | How it fails | Recorded in |
|---|---|---|---|---|
| **Start frame only** (the default) | almost every clip | the shot's own approved still | the model invents everything after frame 0: extra props, a turned head, a redrawn small face | films 3, 4, 6, 7 |
| **Start plus end frame** | a move that must land on a known picture, where the end is a one-change edit of the start | the start still, and an end still made as an edit of it (film-stills) | the take arrives and parks (film 2: still from source frame 107 of 192); anything else that differs between the two frames morphs; two separately made frames dissolve | films 2 and 4 (21 of 107 clips in film 4) |
| **Continue from a frame** | a take that froze, or a shot longer than one take | the earlier take's own frame at the join, extracted exactly | a still that is not pixel-equal to the take jumps at the seam; chains darken | film 2 |
| **Elements or ingredients** | several reference images into one generation (a set view, a character sheet, a prop sheet) with no first frame, or alongside one | the attached references in the fixed order (place, character sheet, look sheet, props) | **not recorded**: no project has used it | untested, November 2026 |

Plates and sheets do not go into Flow in the first three modes: they are inputs for making the stills, not for
takes (film 4: "Plates, props and sheets were inputs for making the frames; they never go into Flow"). The
elements mode is the one deliberate exception, and only after the trial below.

No two clips share a start frame (film 4). If the same picture is needed twice, reuse the downloaded clip or part
of it (an approach of its own in the take plan, at zero paid tries); do not generate a second clip from the same
still.

## 3. Outputs per generation

Film 6 used Flow's x4 option on its six sung close-ups: four outputs from one generation, "four outputs cost four
times one" (the director's call: make more in the first go). Record it on the card as `x4 per generation` and
count four outputs in the budget. The default stays one output.

## 4. Sound

Flow returns its own invented sound, or silence where the model allows the choice. The master is the film's only
soundtrack: choose sound off where offered and drop the take's sound in the cut either way. A sung take is placed
on the master by its lips, never by its own sound (film-takes).

## 5. Elements: the one-clip trial (untested, November 2026)

Run only with the director's yes for the trial's credits, and only on one clip first.

1. Pick a clip where elements could beat a start frame: a set seen from a new side with a known character, where
   a first frame would need another still round. Not a sung clip, not a face that must hold at close range.
2. Write two cards for the same clip: A from its approved start frame (the default), B with elements. Same
   prompt words except the opening (B describes the framing the start frame would have shown), same length, one
   output each.
3. Attach the elements in the fixed order: place (the set's wall view), character sheet, look sheet, props.
   Never the measuring sheet (its ruler comes back as lettering), never a sheet that has been superseded.
4. Record, in `09-takes/README.md` with the date: the model and mode names as the picker shows them; how many
   references it accepted and in what order they appear in the interface; credits per output; whether it also
   took a start frame; the length offered.
5. Review both takes as frames (film-takes): identity against the sheet, props against their sheets (count,
   shape, which hand), set against its wall view (fixed lines do not drift), lettering, new people. Hand and prop
   faults are REDO, as for any take.
6. Write the result into the plan: elements becomes an approach for a named kind of shot, or it is dropped with
   the reason. Until then every card stays on start frame only.

## 6. What each mode costs in the edit

- Start only: the take is usable from about frame 3 (never the first two frames) until the action settles.
- Start plus end: usable from about frame 3 until the frame where the picture stops moving; record that frame on
  intake. The tail is not used.
- Continue: the join is a 6-frame dissolve (film 2) and the joined clip is a new file (film-motion).
- Elements: not recorded.
