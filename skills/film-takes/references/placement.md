# Placing a take: from a measurement to a segment

The review ends in a segment the edit can apply: `{take, inFrame, outFrame, frames, speed}`
(source frames, out exclusive; `frames` is the shot's film length). This file says how to
get there. Applying it (the conform, the edit files, checkpoints) is film-conform. For sung shots the director
normally places the takes on the lip-sync timeline (`film-conform/references/lipsync-timeline.md` section 2);
a measured placement is a proposal, marked pending, unless the director asks for one.

## 1. Speed rules

| Kind of shot | Rule | Source |
|---|---|---|
| Sung or spoken, while the mouth forms words | start at 1.0x | Claudia films: "a sung take stays at 1x while singing" |
| Sung, house tolerance when 1.0x cannot land it | 0.9x to 1.15x at most | film 2, by round 3 |
| A gesture that must land on a beat | 1.0x; move the in-point | film 2: "the fix is a new in-point, never a retime: a retimed hand smears" |
| Other motion | aim for 1.0x, check the edit limit before speeding up | Claudia films |
| Anything below 1.0x | avoid: frames repeat or are interpolated, motion steps or smears | both |

Speed = ((outFrame - inFrame) / take fps) / (frames / film fps). What film 2's conform did at each speed (yours may
differ, so check `film-conform` before placing): between 0.84x and 1.0x it repeated frames (57 stretched to 61
is 4 repeats); below 0.84x it interpolated; above about 1.25x fast-forward showed, above
1.5x it was obvious on a singing face. One 0.505x segment stayed in as "a stop-gap outside
the rule", labelled as such.

The reviewer can flag a candidate up to 1.3x. The rough cut checker can be stricter.
Use the narrower range for delivery and review any exception in motion.

When a take cannot fill its shot inside these rules, the answers are, in order: another
in-point, another take, a cutaway or insert over the bad stretch, a new take. Not a slower
take.

## 2. Plain copy or map segments

A sync map (`[song seconds, take seconds]` knots) can be applied as a warp, or
approximated by one plain segment at one speed. Sample the map at each film frame's centre,
(n + 0.5) / fps seconds, and compare.

1. **A plain 1.0x copy, if it stays within about one frame of the map on every film
   frame.** Film 2: "take frame = film frame - 2137 ... stays within 0.93 frame of the map
   on every frame". Say so in the edit note.
2. **One speed close to the map's average** is next best. Film 2: 1.048x; the conform
   dropped two source frames and "repeats or interpolates nothing".
3. **Map segments** (several pieces at different speeds) only when 1 and 2 fail, and with
   every piece at 1.0x or faster where the mouth moves.
4. **Never follow a map below 1.0x.** One map ran 0.884x on average and 0.60x over seven
   frames, which repeats frames; the instruction was "use src 22-67 at 1.0x and not the
   kit's map".

**Verify with the conform's own filter chain**: run it on the take (or on a clip with
burnt-in frame numbers) and list which source frames come out. Film 2's notes read "gives
src 24-84: 61 frames" and "shows t24-t40 without t32, then t42-t76 with t59 shown twice".
A dropped frame in a pause is invisible; a repeated frame on a consonant is not.

## 3. Knots for long holds and pauses

- The model shortens or lengthens pauses, so between phrases the map is a straight line
  and the easing happens in the pause, over near-still, closed-mouth frames, never inside
  a word (Claudia films).
- **Hand knots** finish a map through a pause the song does not have, or pin a take the
  measurement misread. In the kit, `knots` in the book replace the measured map between
  their first and last song times; a monotone cubic through the knots keeps speed
  continuous.
- Placing by lips can misread a phrase: a long held note, or a stretch well below 1x (a
  dance at 0.57x). The kit's `cut audit` flags a map bent past 0.3 from 1x; **pin those
  takes to their window at 1x with knots** instead of letting the cut slow the performer.
- Where a bent take sits under a camera move, the move bends with it; re-frame per frame
  or choose the plain copy.

## 4. In-points

- Use the clean window in `data-files.md` section 3. For a continuation, distinguish the
  frame extracted from the earlier take from the new take's in-point. The dissolve can
  mask a sharp opening (`film-motion/references/joins.md` section 4).
- Give the frame mapping in the note: "film = src + 711, so film 735 is src 24 and film
  795 is src 84".
- Check the first and last chosen frame at full size, and the cut against both neighbours.
- Where the song's first word starts just before the cut (film 2: "Please" 3.7 frames
  before the cut), say which frame samples it; the mouth should already be open on the
  shot's first frame.

## 5. Record alternates

For each placed shot keep the runner-up with its trade-off in the review file ("the same
take 4 frames earlier, eyes on the lens before the glance"; "fallback if the crop is
rejected: take B src 24-71 at 1.119x: closures within a frame, but a smile through the
held vowel"). The director can then swap without another review.

## 6. After placing

- Lay the song back over and watch the shot; then the consonant check on the cut
  (`lip-sync.md`).
- Compare unchanged shots with the previous cut: they must be identical.
- The whole-film checks (holds at a shot's head or tail, one take in two shots, gaps and
  overlaps) are film-conform's and the motion audit is film-motion's.
