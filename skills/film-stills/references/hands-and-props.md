# Hands and props: the strict check

"Fine for video" is not a verdict. A fault in the first frame is in every frame of the take made from it, and a
video model does not repair a hand: it animates it.

Worked example, film 4. The stills agent had put ten start frames on a "held" list with notes such as "won't show
in video". The list was cleared by decision so that generation could start. The director then looked at the picks
and rejected ten at sight: hands "made of rubber", a hand with four fingers, three hands for two people, a ring like
a lump, a ring on the wrong finger, the wrong television, a plug that could not go into its socket. A strict review
of every still and take followed and sent about thirty stills back.

Why the stills had passed, in the review's own words (the honest list):

1. The maker's held list was accepted wholesale "for video".
2. Earlier rounds counted fingers and stopped there. Counting is not enough.
3. Props were compared with a combined sheet, or with nothing: there was no single-prop sheet to lay beside them.
4. A sheet made later was not run back over the stills already passed.
5. Reviewers were not given the standard in words, so each used their own.
6. Two end frames were made from starts that had the fault, and inherited it.
7. Everything was judged at fit-to-screen size. And matching a take's first frame says nothing about what the model
   adds during the motion.

## The check, on every try, at full size

Write each answer in the log. Give this list to reviewers word for word.

1. **COUNT.** Every visible hand: a thumb and four fingers, each finger with its own knuckle, none fused, none
   doubled. Count the hands in the frame and the people they belong to: never more than two per person.
2. **NAME THE HAND.** Left or right, worked out from the side the thumb is on and whether you see the palm or the
   back. Check it against the prompt and the continuity entry (which hand holds the remote, which wears the ring).
   In profile: facing picture LEFT shows the person's LEFT side, facing picture RIGHT their RIGHT side (film 7's
   checks had this backwards until 30 Nov 2026). With a blockout, the shot's `layout.json` words give the side and
   which picture side the anatomical right hand is on.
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

Verdicts: ACCEPT, or REDO with the line that failed. There is no "note" for a hand or a prop.

## The props continuity check, before any take

Done once the shot stills exist and before the first video credit is spent.

1. For each prop in the continuity bible, list every still that shows it.
2. Crop the prop from each, enlarge it, and lay the crops side by side with the prop's sheet (one comparison sheet
   per prop, saved in `08-frames/out/props-check/`). Do the same for sets of identical objects (a wall of televisions: count rows and columns, compare
   sizes and proportions).
3. Grade every difference:
   - **FIX**: it would be noticed in the cut, or the start and end frames of one clip disagree, so the take would
     morph one into the other.
   - **NOTE**: wrong against the bible but soft, small, brief, or consistently wrong across the cut.
4. Write each FIX as a one-change edit: the still first, the single-prop sheet second.

   ```text
   Change only the shape of the television's screen: make it a 4:3 convex tube, narrower, with more cabinet on both
   sides, as in the second image; keep the reflections and everything else exactly as it is. No text, no letters,
   no logos.
   ```
5. Report totals (film 4: 19 FIX items on 17 stills, 17 NOTE rows), the comparison sheets' paths, and which props
   still have no sheet of their own, as one report in `08-frames/reviews/` (`FRAMES-props-check.md`).

The check also tells you which sheets are missing: the faults cluster on the props that had none.

## Briefing reviewers

- Give them the eight lines above, the bible entries and the sheets' paths. A reviewer told only "check the hands"
  counts fingers.
- They open every pick at full size and make their own crops; the maker's log is read after their own look, not
  before, and is not evidence.
- Reviewers work by group (by scene or batch); the lead confirms every REDO itself before it goes on the list, and
  does not overrule a strict hold to keep the schedule (`film-workflows`).
