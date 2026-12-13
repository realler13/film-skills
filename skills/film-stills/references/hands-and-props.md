# Hands and props: the strict check

"Fine for video" is not a verdict. A fault in the first frame is in every frame of the take made from it, and a
video model does not repair a hand: it animates it.

Film 4 released ten held starts on the assumption that motion would hide the faults. The director
rejected all ten. A full review sent about thirty stills back. Reviewers had counted fingers at
fit-to-screen size, missed how arms connected and compared props against combined sheets. Two end
frames inherited bad starts. Apply a later sheet to earlier shots too. A correct first frame still
needs a separate motion review.

## 1. Establish the side

- A profile facing picture left shows the person's left side. Facing picture right shows their right.
  Imagine facing east with the camera to the south. It sees your right side as you face picture right.
- With fingers up and palm toward the camera, thumb on picture right means a right hand. With fingers
  down and palm forward, thumb on picture right means a left hand. A hanging-hand test on a raised palm
  put a cuff on the wrong hand.
- In front view the person's left wrist is on picture right. Check every profile and sided panel against
  the approved layout and the side rule, not against the front panel. Mirroring moves pockets, badges and buttoning too.

## The check, on every try, at full size

Give reviewers these eight tests plus the bible entries and single-prop sheets. Log each answer or why it does not apply.

1. **COUNT.** For a standard hand expect a thumb and four fingers, each finger with its own knuckle, none fused, none
   doubled. Document any deliberate exception in the shot plan first. Count the hands in the frame and the people they belong to: never more than two per person.
2. **NAME THE HAND.** Left or right, worked out from the side the thumb is on and whether you see the palm or the
   back. Check it against the prompt and the continuity entry (which hand holds the remote, which wears the ring).
   Use the side rules above and the shot's `layout.json` when available. Describe any occlusion. Do
   not invent hidden fingers to make a count pass.
3. **FOLLOW THE ARM.** From each hand back along the wrist and forearm to the shoulder or the frame edge: the arm
   must reach a body standing where that person is. No wrist bent further than a real wrist bends, no forearm lying
   along a frame edge, no finger bending backwards, no arm longer than its pair, no limb passing through a solid
   object.
4. **THE GESTURE.** Would a person do it this way? A key is pressed with the tip of the index finger or the thumb;
   two keys with the index and middle fingers side by side; a pointing finger is the index; a fist shows four
   knuckles with the thumb folded across the front; a plug is held between thumb and forefinger and points straight
   into its socket; a magnifier is held by its handle with the eye behind the lens; a remote lies in the palm with
   the thumb able to reach its keys; a phone is held with thumbs that exist.
5. **THE RING, or any worn mark.** Exactly as many as the canon says, on the named digit of the named hand, at the
   named place on it (a band round the base, the tip and nail showing), and the right shape (a band, not a ball).
6. **THE PROP AGAINST ITS SHEET.** Open the single-prop sheet beside the try. Compare the outline first (proportions,
   aspect ratio, size against the hand or the neighbouring objects), then the parts (keys in order, sockets counted,
   trim, colour). A prop that is "close" is wrong.
7. **THE CHARACTER, where they show**: the adult face of the sheet, each mark once on its side for this framing, the
   mouth as the film's rule says.
8. **NOTHING ELSE MOVED.** For an edit, lay the try over the pick it came from: only the one thing changed. For an
   end frame, lay it over its start: only the one change of its prompt.

Mark PASS or REDO with the failed line for the hand and prop test. Report unrelated faults under
`references/review-doc.md`.

## The props continuity check, before any take

1. For each prop in the continuity bible, list every still that shows it.
2. Crop the prop from each, enlarge it, and lay the crops side by side with the prop's sheet (one comparison sheet
   per prop, saved in `08-frames/out/props-check/`). Do the same for sets of identical objects (a wall of televisions: count rows and columns, compare
   sizes and proportions).
3. Treat a mismatch as REDO. A difference between start and end can morph during a take. An unclear
   detail remains held until checked. Record missing sheets and compare related views again when they arrive.
4. For an isolated prop correction use the still first and its single-prop sheet second. For example:

   ```text
   Change only the shape of the television's screen: make it a 4:3 convex tube, narrower, with more cabinet on both
   sides, as in the second image. Keep the reflections and edge-to-edge framing. No text, no letters,
   no logos. Change nothing else.
   ```
5. Save totals, missing sheets and comparison paths in `08-frames/reviews/FRAMES-props-check.md`.
   Film 4 logged 19 repairs on 17 stills plus 17 notes. Faults clustered on props without their own
   sheets. Those old notes do not make a present-day exception.
