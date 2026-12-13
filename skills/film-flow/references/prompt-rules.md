# Prompts for Frames to Video

Write from the approved frame at full size. Describe the motion and what must remain fixed.
Redescribing the whole image introduced differences. Use [the ingredient guide](card-guide.md)
when there is no first frame.

## Write for the edit

1. Name each person by looks and clothes, never by a name or story role: the model does not know the
   character, and a name can pull in someone else. Say what starts moving, when it makes contact, what
   remains in place and when it stops. Two timed beats are the practical ceiling for 8 s.
   A palm already out was a pose. A lift of the chin gave the performer something to do.
2. Finish within the edit length and hold through the handle. For example a 1.40 s slot in a
   4 s take needs the action by 1.40 s. If it spreads over four seconds, the cut misses it.
3. Lock the relevant set lines, such as mullions or ceiling strips. Give the camera one motivated move
   or lock it off. Keep the bezel, four trackable corners, spill and reflection for a screen insert.
   Name what post adds in `take.post`. Ask for dry surfaces if rain will come from code.
4. For a visible face pin the gaze, sided marks and expression. Rate it large, small or absent.
   A face rated small will be redrawn: never cut on it. Use `film-characters` section 9 for measurement.
   Avoid turns across words. Keep silent lips closed.
   Leave out face and mouth directions on a hands-only insert. They drew a face into the shot.
5. End silent cards with “No dialogue, no singing. No text, captions or subtitles.” For a sung
   test omit the silence clause. Reserve quotation marks for the actual line. See
   [silent variants](../templates/frames-silent.md) and [the short hook](../templates/frames-sung-hook.md).
6. Keep 60 to 140 words. Repeating every fixed rule pushed 43 of 91 drafts above 140, one to 230.
   Cut clauses that do not apply. Recheck after a repair. See `film-flow` section 2 for commands.

## Worked prompts

**A profile walk.** Four attempts to glance at the lens turned the head and redrew the face.

> From the first moment she walks steadily towards frame left. The camera tracks alongside at the same
> height and distance. Her hair clip stays on the viewer's right. Her eyes stay ahead and she never
> looks into the lens. Her face stays the face of the first frame. At about two seconds her chin lifts
> once and settles. Her lips stay closed. No other people enter. No dialogue, no singing. No text,
> captions or subtitles.

**A short beat with an insert.** Keep the action short enough for the actual cut.

> Start on the supplied frame. Locked-off camera. Keep the ceiling strips and the vertical lines of
> the racks still. She lifts both lids once and holds the gaze. Let her fringe settle just after
> her eyes open. Complete the action within the first 1.40 seconds and hold the final pose.
> Her lips stay closed. Every monitor stays blank to all four corners. Preserve the bezels and the
> light spill. No dialogue, no singing. No text, captions or subtitles.

**A thumb on a remote.** The matched end frame fixes the key's final position.

> At about three seconds the thumb comes down, presses the triangular key firmly and stays down.
> The hand keeps its grip. The remote never shifts. Only the hand, cuff and remote remain in frame.
> Light from the upper left stays constant. Locked-off camera. The move ends on the last frame
> and holds. No dialogue, no singing. No text, captions or subtitles.

## Write `useFrom`

Give a source window, speed, event and reason. Use frame zero as the origin and exclusive ends.
For example, at 24 fps, “Use frames [24,85) at 1x. The first second eases out of the still.”
Keep the first two frames of a generated start out of sight. The input can be sharper than the take.
Only the extracted frame at a covered continuation seam can start at zero.

For moving silent shots start at 1x. Slowing the take repeats frames. A tested speed-up around 1.3x can
land a silent action on a sound. For a sung test state the lip event, allowed speed and the
condition for rejection, such as an entry too early to leave room for the silent lift.
Use `film-takes` sections 3 and 6 for measured windows and placement.
