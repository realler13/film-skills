# Ingredient cards for Google Flow

Use this guide for a video made from approved references without a start frame.
The examples come from December 2026 reviews. Use [frame prompts](prompt-rules.md) for Frames to Video.

## 1. Choose the route

Start with `film-motion/references/suppliers.md`, “Flow video”. When a drawn face stayed frozen,
the director made a still with the expression already visible, selected the clearest one and used
Frames to Video with a motion-only prompt. Make the still correct first (the image model at 0 credits, or in code
when the image model cannot get a count right), then describe only the motion. Keep a crop or an expression drawn
in code available when the exact change matters. This is a remedy for a poor performance. A refusal ends the attempt.

A sleeve pull seen from behind failed four ways. The action changed. For a future shot that must
land precisely, propose a start and one-change end frame or a different action to the director.
Do not promise a forced end will solve it.

## 2. Build the card and attach in order

Use [the row template](../templates/flow-card.md.tmpl). Build from data so the page and the price
stay together. Record ID, place, medium, why the shot needs a run, fallback, settings, outputs,
credits, internal take names, post work and checks. Show only ready work on the run page.

List full-size paths with copy controls. Use one lowercase `@asset_name` per picture. Describe each
role in the prompt in the same order. Attach the whole set before the first generation.
Adding a picture mid-conversation can change the scene. Record the files actually attached.

1. Start with the empty room from the returning camera or just the facing wall. Two walls in one
   image split the frame. For a corner give the side wall its own picture and sentence.
2. Give each recognisable person one large head-and-shoulders crop from the approved sheet. A pair,
   a turnaround or words alone invited strangers and wrong seats. Omit rulers that came back as text.
3. Use one kind of prop per picture. For a hero insert put the prop first. A mixed sheet made
   a cloth band into a watch. Specify its width, weave and overlap and exclude the misleading features.
   If a sheet shows two views, say it shows one object twice. Add “Every object keeps its own shape from start to end.”
4. Attach the window's view after the props. Ask where it leads if unclear. Fill the glass edge to edge with
   people in front of it. Blank windows keyed in post made the sky swim. **Screens** stay blank for
   tracked inserts (`film-graphics` section 5). A flashing display invented digits.

Use the fewest references that establish the shot. Above five explain the need on the card.
More pictures produced tiny faces and ignored props. See [observations](flow-facts.md#unverified-observations).
5. **The blockout guide render goes last** for every shot in a built set (director, 13 Dec 2026):
   `06-production/blockouts/out/<L##>/<ID>-guide.png` from `film-blockout`, made from the current scene with the
   camera the director approved. Name it in words, not with an `@` tag, in one sentence: "The last image is the camera and layout guide, for composition only: take from it the framing, the camera height and where each person and object stands, nothing else. Never copy its grey shapes, its colours or its drawing, and draw no object from it." Check the return
   against it: framing, camera height, the scale of people to furniture, perspective lines. Without it the first Omni
   takes of one film came back with wrong perspective and scale. A row without a built set says nothing; only the
   director waives a guide (`"guideWaived"` on the row, his words and the date). Worked example: the film whose Omni cards first carried them (12 Dec 2026) kept one grey guide per card in `06-production/blockouts/out/<batch>/<ID>-guide-rNN.png`, attached last, with one sentence and one check each, and listed in its `DECISIONS.md`.

If a picture contradicts the words, replace or drop it. The picture usually wins.

## 3. Write the action

Start with the roles, in attach order: “Use every image as an ingredient, not as the opening frame. @coat is
the grey-haired man in the navy coat: take the face, hair, build and clothes from it, not the pose or background.”
Then give identity, roster, set, camera, frame zero, beats, energy and ending.
Kept ingredient prompts ran 120 to 470 words. The checker accepts 60 to 470. This is a writing range.

- Copy the approved identity line unchanged. Name visible marks on the viewer's side and an adult's
  age once. Let the picture establish clothing and hair. Conflicting words changed both.
  For drawn adults show the work, pose and hand action clearly, waist-up or wider: a face push on a drawn
  woman tripped the minors filter where a waist-up shot with a hand action passed. Reject any age drift.
- Count everyone. Give each a seat and say each appears once. In 3 of 13 returns the crew was wrong.
  A group may need an explicit rule that nobody else wears the lead's outfit.
- Pin fixed lines and counts. A loose bedroom description added a clock and a second bed.
  State height, lens in millimetres, direction and left or right from the camera. Three of four tests
  swapped sides. For a close shot say what fills each half. A lens alone produced a room view.
- Describe the opening state, including each hand. A page otherwise materialised mid-take.
  Name the contact and its end time. “Hands hidden” prevented a required stop. For precise movement
  ask for one calm action, finished early and held. A tempo cue caused a wind-up.
- For dance cover give the tempo briefly. Whip pans and punch-ins produced internal cuts.
  Ask for at most one motivated camera move. A drawn move that never happened can be made in the edit.
  Leave room for a high angle when a true overhead is uncertain.

Use this ending verbatim on silent ingredient cards. It keeps the action continuous, the surfaces
available for post and the generated soundtrack out of the performance.

> One continuous take, no cuts. Every mouth stays closed. Every screen, paper and sign stays blank; no text, letters or logos. No black edges or vignette. Audio: silence. No music, no voices, no sound effects.

## 4. Pre-flight check

- [ ] The settings, price, run count, intended names and fallback agree with the plan.
- [ ] Each full-size picture is current, has one job and appears in order. The board stays separate.
- [ ] A shot in a built set has its guide render last, fresh and from the approved camera, with the
      composition-only sentence. `make_flow_cards.py` runs `film-blockout/scripts/check_cameras.py --cards` and
      fails the card otherwise.
- [ ] Count, identity, sides, camera, hands, contact, end state, screens and view match the shot.
- [ ] Only attached or in-place props are named; screens and papers blank; the window's view attached, never white.
- [ ] “Young” and “teeth” fail the lint check (they drift a face younger and draw teeth). Review the words
      “slight”, “small”, “little”, “floating”, “hovers”, “lap” and “shut eyes” for ambiguous age, position or
      motion. “Fisheye” produced dark corners. See [failures](failures.md).
- [ ] Run the mode's lint check. Read the complete prompt aloud. Check the ending and the post line.

## 5. Example

A curbside shot swapped seats and turned a sleeve into a bowl. Attach the wall, the two adults
separately, the bowl and the sticks. See [Credits](flow-facts.md#credits) for the two-output calculation.

> Use @north_wall for the background behind the curb. Use @coat and @apron for the two adults,
> their faces, builds and clothing only. Take the shape and colour of the paper bowls from @bowl
> and of the two wooden sticks from @sticks. Exactly two people, each appears once. Camera 0.60 m
> high, 24 mm lens, level looking north, locked off. As seen from the camera the adult in the coat
> sits on the left and the adult in the apron sits on the right. At frame zero each holds one bowl.
> The person on the left already has the two sticks apart in the right hand. [0-2s] The right hand
> lifts both sticks to chest height. [2-4s] Both stay seated and hold the pose. Every object keeps
> its shape. One continuous take, no cuts. Every mouth stays closed. Every screen, paper and sign
> stays blank; no text, letters or logos. No black edges or vignette. Audio: silence. No music,
> no voices, no sound effects.

Check the people, sides, two rigid sticks, intact bowls, unintended cuts and black edges. Compare the
sequence against the sheets every two or three clips. Keep the window that works. See `film-takes` section 2.
