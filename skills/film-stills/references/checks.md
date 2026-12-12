# Checks, and the stills that taught them

The check list first, then the lessons. Lessons 1 to 12 are from the stills log and reviews of film 2 ("Please
Approve"); 13 to 19 are from the earlier Claudia films, by way of the Claudia MCP's guides. Shot numbers are that
film's; the character details are examples.

## Contents

1. How to look
2. The check list
3. Lessons from film 2
4. Lessons from the earlier films
5. Retry rule and what to do after three tries

## 1. How to look

- **Full size.** Open each still at its own resolution, or at least 800 px across. A pass over 230 px thumbnails
  missed a third arm.
- **All four corners.** A faint made-up caption hid in the corner of four picked stills.
- **Side by side** for anything that recurs: the same hand, the same prop, the same face. The contact sheet is for
  this.
- **Measure what can be measured**: pixel size and ratio (`scripts/stills_status.py`), face size (count pixels between
  the outer eye corners, or use a face-landmark tool; film 2's agent reported 102.3 px on a 1664-wide master and
  78.7 px on the 1280x720 downsample against a minimum of 75).
- **The agent's description is a claim.** Read it, then look.

## 2. The check list

Identity
- The face matches the sheet and reads as an adult. Reject a rounder or younger face.
- Each identity mark is on its correct side (in viewer terms), and there is only one of each.
- The face is large enough for the take: eye corners at least 75 px apart at 1280x720 (film 2's rule), square to the
  lens when the take needs the face.
- The camera height is the one written; no framing the never-list forbids.

Wardrobe
- The look's clothes exactly, garment by garment, down to what is on the feet.
- No stray accent colour, no invented jewellery or pendant.
- A microphone only where the look has one, and exactly one.

Anatomy and objects
- Five fingers on every hand (unless the shot asks otherwise on purpose); no extra, merged or missing limbs.
- One of each person. No figure where "nobody" was asked, including behind glass.
- Every prop held or resting; nothing floating.
- Counted things counted: lanes, cabinets, keys.

Lettering and marks
- No text, numerals, icons or logos anywhere: clothes, vehicles, signs, keys and fobs, keycaps, badges, dials.
- Every screen blank and evenly lit, with room where code will draw.

Frame
- The requested orientation and ratio; at least the requested size.
- No drawn border, film frame or rounded corners; the picture reaches all four edges.

Continuity
- The recurring hand and prop are identical in every still that shows them.
- The place is the plate's place: set, light, time of day.
- A last frame shares its first frame's camera.

The shot
- The shot's own checks from the data file.
- The mood the take needs is already in the frame.
- For a sung or spoken take: mouth unblocked, lips closed or just parted.

## 3. Lessons from film 2

1. **The image model copies the reference sheet's mistakes** (all five look sheets, two tries each). The face sheet's
   large portrait had the hair streak falling toward the clip; the first sheets copied it. The fix that worked was a
   sentence that overrules the sheet and an order in picture terms: "In this front view, from picture left to right:
   orange lock, black central bangs, black hair over the other eye, star clip far right. ... Ignore the first
   reference's orange lock completely; use that reference only for facial identity." Better still: fix the sheet.

2. **Counts must be stated as counts** (the lobby plate, two tries). Three lanes came back where four were needed.
   "Count five separate stainless-steel cabinets across the image, with four walkable lanes between them, each lane
   blocked by its own pair of closed transparent flaps."

3. **A pose that must not have happened yet needs the instant named** (S32, three tries). The finger kept touching the
   key. "Freeze the instant before pressing: the right index fingertip hovers a full finger-width vertically above the
   ... completely blank ... key."

4. **Keys, fobs and keyboards grow lettering** (S67a and S70, two tries each; S32's first try drew a Return arrow).
   "The brass key has a completely smooth, unmarked head with no manufacturer's stamp, embossing, numerals, grooves
   forming glyphs, or lettering." The retry "reduced the lettering to indistinct surface scuffs": reduced, not removed.
   Ask for "blank, unmarked keycaps" in the first prompt.

5. **Small details do not resolve at distance** (S05, S31, S64: "at this camera distance the fine points of her small
   orange clip are indistinct"). Accept it, or frame closer. A detail that matters to the story needs a shot that is
   close enough to hold it.

6. **Portrait or 3:2 came back when landscape was asked** (S05 round 3; S47 round 4, where the 16:9 crop of a 3:2 frame
   would have clipped the hands). Add an explicit output line: "Output a single 16:9 landscape photograph, at least
   1536 by 864 pixels."

7. **Face size decides whether the take keeps the face** (S05, S31, S47 over three rounds). Framed hair to boots, a
   face about 65 px tall at 720p was lost half a second into the take; at full length with eye corners about 38 px
   apart the video model redrew the face. The still was re-made from mid-thigh up, and the check became a number:
   eye corners at least 75 px apart at 1280x720.

8. **A face turned away in the still is lost when it turns to the lens** (S47, round 2: the seed showed the face
   turned away and about 40 px tall; one take became another person). Start face-on when the take needs the face.

9. **One microphone** (S48 and S50 had a headset and a stand microphone; S03 had a doubled capsule). The fix went into
   the look's text and the rules file, not only into three prompts. When something goes wrong twice, change the data.

10. **Camera height is part of the never-list** (S22, S64: a floor-level camera looking up a short skirt). Re-made
    with "the camera at her chest height, level, framing her from the knees up so the bottom edge of the frame is above
    the hem of her skirt".

11. **A thing the video model can misread should not be in the still** (S70). A "drifting warm reflection" plus a moon
    in the window became a cratered disc sliding across the screen. The moon was removed from the still, and the take's
    prompt changed so that nothing moves.

12. **A hidden mark must be hidden by geometry, not by hoping** (S28, three tries). The far-side clip kept showing at
    the edge of the head. What worked was stating the turn ("turns only far enough for her right cheek ... to show;
    the far left ear and clip are completely hidden") and the camera distance.

Also from that log: an agent's tries improve when each retry names one geometric thing (a gap, a distance, a count, an
order left to right). Retries that only repeat the wish more loudly do not.

## 4. Lessons from the earlier films

13. **The main view of a sheet must be upright and neutral.** A tilted main portrait gave every take a permanent neck
    tilt. Posture belongs on the sheet, never in a take.
14. **Attach a whole sheet, never one face crop.** A single face over-conditioned: at a distance the character got a
    large head and a stiff neck.
15. **Without a role sentence the model treats the sheet as a shot** and cuts to it. Say that the sheet is used only
    for face, hair and skin and is never shown.
16. **"35mm film still" can draw a film frame**, which one take turned into a wooden picture frame. Ask for the picture
    to fill the frame edge to edge; crop about 3% and scale back if a border survives.
17. **Wardrobe that stops at the hem gets invented legs.** A look that listed cape, dress and bonnet got invented
    tights and shoes the moment the frame reached below the hem.
18. **Country, ethnicity and designer words used as style override the canon** and change the face; every proper name
    pulls in a likeness or style that was not asked for.
19. **"Young" drifts toward a teenage face.** State the age as a number with adult bone structure.

## 5. Retry rule and after

- Up to three tries per image. Each retry changes one clause, and the clause goes in the log.
- After three: keep the best, write exactly what is wrong, and let the director decide between accepting it, a
  one-change edit (`references/edits.md`), a different framing, or dropping the detail.
- Fix the source, not the frame: re-make or edit the still, then re-make every still and take that was made from it.
- A clause that fixed a still is copied back into the data file (`06-production/shot-inputs.json` and the still's
  prompt file in `08-frames/prompts/`), and into the bible in `06-production/` if it will recur.
