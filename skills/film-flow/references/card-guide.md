# Flow cards that work: the card guide

Source: the takes kept and the takes thrown away in two films made with Google Flow Omni in December 2026,
Post-Quantum (film 8, a live-action pop video, Omni ingredients plus Seedance lip sync) and film 7 (photographic and drawn
footage, Omni ingredients, Route 2 for the drawn face; film 7). Every rule below came from a verdict: a card that produced a
keeper, or a card that came back wrong and was fixed. Read this before writing any card; the checklist in section 6
is run on every card before the director sees it.

Contents: 1 the routes · 2 anatomy of a card · 3 rules that worked · 4 failures and their fixes ·
5 how to read what came back · 6 pre-flight checklist · 7 an example card · 8 outside tips (Omni Flash 1.2, December 2026)

## 1. The routes

- **Ingredients, no first frame** (the default since these two films): Omni builds the shot from the attached
  pictures and the prompt; attach as few as the shot needs (section 8: no fixed limit, more references drift). Use it whenever the shot needs a recognisable person, a set that must hold or a story
  prop. Flow does not take ingredients together with a first frame.
- **Frames to Video from a still** (start only, or start and end): use it when an exact count, geometry or
  expression must hold. Make the still correct first (Nano Banana at 0 credits, or in code when the image model
  cannot count), then write a prompt that describes only the motion, never the picture. A still with an error
  copies that error into every take made from it: check it against the cast sheets before it becomes a start.
- **Route 2 for a drawn face**: when Omni refuses a drawn character's face or returns it frozen, make a Nano Banana
  still at the card's framing with the expression drawn in, pick the still where it shows most, then run Frames to
  Video with a motion-only prompt. An expression-only beat is still not precise this way; keep a 0-credit
  alternative (a crop, or the expression drawn in code).
- **Start and end frame for a small action that never happens**: when four versions of a card never produce a
  small move (a sleeve pulled down, seen from behind), stop rerolling. Make the end state as a still and give Flow
  both frames, so the take has to arrive there.

## 2. Anatomy of a card

Cards are built from data (the take plan or the shot's row), never edited by hand on the page.

1. **Header**: card ID (`<SHOT>-<TAG>`), status (READY, PREPARED · DO NOT RUN YET, DONE with the kept take and its
   frames), seconds, outputs, credits.
2. **Place and medium** in one line ("City curb, evening. PHOTO"), plus what post adds ("tracked onto the take
   later: the order page").
3. **Why**: the director's note quoted, or what came back last time, plus a Fallback line when a 0-credit route
   exists.
4. **Settings, verbatim**: "Flow · video · Omni Flash 1.2 · Ingredients, no first frame · 720p · 16:9 · 4 s ·
   2 outputs · sound off · 24 credits" (3 credits per second per output). 6 s only when the slot needs it (it may
   still come back 4.03 s), 8 s only for dance cover. Never 360p.
5. **Save as** `<CARD>-omni720-tNN.mp4`, with a copy button.
6. **Attach list**: as few pictures as the shot needs, numbered, each with an @name and a role label, the full-size file path and a copy-path
   button (never the page thumbnail). Order:
   - the empty room from this exact camera when the camera comes back, otherwise the one wall the camera faces;
   - people, one per picture, head and shoulders, cut large from the kept sheet;
   - props, one kind per picture;
   - the window's view (sky sheet, skyline, interior) last.

   For an insert or hero-prop shot the prop goes first. On film 7 and Post-Quantum five pictures came back right and six
   only once: that is a measured history, not a limit Flow sets (section 8).
7. **Prompt** with a copy button and its word count, in this order: roles, identity, roster, set pins, camera,
   frame 0, timed action, energy line, closing block. Kept takes used 120 to 470 words.
8. **QC only, do not attach**: the blockout render or composition mock, and the list of what to check.

## 3. Rules that worked

- **Roles first, in the attach order.** "The second image is the minister: take the face, hair, build and clothes
  from it, not the pose or background." Each picture gets one job.
- **One person per picture, and count everyone.** Turnaround sheets and two-person pictures brought in strangers.
  "Exactly five people in the whole shot, nobody else." For a seat order of three or more, give each person a
  picture; words alone do not hold the order.
- **The same identity line, word for word, on every card that shows the character.** "Adult; the streak on the
  viewer's left, the star clip on the viewer's right; no other orange." It keeps features on the right side.
- **A roster line for groups.** "Each appears once; no fifth person; nobody wears the lead woman's outfit." Without
  it, 3 of 13 takes had the wrong crew. Name people by what they look like, never by their story role.
- **Camera in numbers, left and right as seen from the camera.** "Camera 0.60 m high, 24 mm lens, level, looking
  north. Seen from the camera, the scientist is on the left." Before this, 3 of 4 takes swapped sides.
- **Say what fills a close frame.** "The jamb fills the right half, plain wall the left." A lens alone gave wide
  room views.
- **Pin the set with counts.** "Two rows of six tufts on the headboard; no other bed, no other headboard."
  Unpinned bedrooms came back with invented furniture, a second clock and a different bed.
- **A story prop alone, large, named exactly, with a not-list.** "A flat matte sunflower-yellow cloth band, 22 mm
  wide, stitched overlap; no screen, no clasp, no buckle; it is not a watch." Shown small on a mixed sheet it became
  a fitness tracker. Add "Every object keeps its own shape from start to end."
- **A prop sheet showing one object twice**: "that single clock, shown from two angles; never a second one."
- **Frame 0.** "At the very first frame a blank sheet already lies flat on the table." Without it, paper appeared
  from nowhere.
- **Contact and end state, in timed beats.** "[0-2s] her palms land flat on the pod's front and it jolts to a stop
  a hand's width short of the threshold. [2-4s] holds." The model does only what is written; "hands hidden" or
  "hands empty" stopped the action.
- **Calm line for precise action.** "One clear move, finished early and held to the last frame. Calm and steady:
  no extra gestures and no wind-up; the camera does not move." The tempo line made her wind up her arm.
- **Short tempo line for dance cover**, no camera move named, plus the closed-mouth line.
- **Screens are passive.** "Its display is plain blank glass: no numbers, no letters, nothing lit, all through."
  Code fills every screen later.
- **A window's view goes in during generation.** Attach the view (a sky, a skyline, another room, whatever the set
  calls for) as the last picture and add one sentence: it fills the glass edge to edge, it is never white, people
  stay in front of it. Never ask for blank or white glass to key later. Ask where the window leads first.
- **A drawn character in adult, workplace words, waist-up or wider, with a hand action.** "A grown woman of 26 at
  work, in her work clothes." This passed the minors filter where a face push did not.
- **The closing block, word for word, on every card**: "One continuous take, no cuts. Every mouth stays closed.
  Every screen, paper and sign stays blank; no text, letters or logos. No black edges or vignette. Audio: silence.
  No music, no voices, no sound effects."

## 4. Failures and their fixes

| What was written or attached | What came back | Fix |
|---|---|---|
| Two walls joined in one picture | a split frame; cards unusable | one wall per picture; a corner gets the side wall as its own picture and a sentence |
| A person described only in words | a generic stranger | a picture for every recognisable person, plus a short identity line |
| Six pictures, turnaround sheets, a very wide lens | tiny faces, invented people | fewer pictures, each person once and large |
| Two people in one picture, a seat order in words | wrong people, swapped seats | one picture per person; fewer people in frame if needed |
| "fisheye" | dark corners | the lens in mm, and "No black edges or vignette." |
| A display told to flash or react | digits and words on it | "plain blank glass ... nothing lit, all through" |
| Blank white window glass, to key later | keyed skies that swam behind the glass | the view attached in camera |
| A picture that contradicts the words | the picture wins | drop that picture, or make a correct start frame |
| Whip pans or punch-ins in the energy line | cuts inside the take | the short tempo line, at most one simple move |
| A camera move in a drawn shot | no move | make the move in the edit |
| An exact top-down view | a high angle | plan for a high angle |
| A small action seen from behind | never happens in four versions | start and end frame (section 1) |
| 6 s asked | 4.03 s back; black bars burned in | measure every file; check the first and last second |

## 5. How to read what came back

- Run 2 outputs per card. A keeper is a window of frames, not a whole take: record the frames.
- Check every take frame by frame for cuts inside it and for black edges, and measure its length before cutting.
- Compare each fixed prop at full size against its sheet for shape, colour and display, not only its count.
- Check people against the cast sheets one by one, the seat order, and the end state of the action.
- File downloads by content and SHA-256 hash; never rename what is in `out/`.

## 6. Pre-flight checklist (every card)

- As few pictures as the shot needs (above 5, say why), each tagged @name with its role in the prompt, all attached before the first generation; Extend: at most 3; one wall per picture; every file exists at full size; no picture contradicts the words.
- One person and one kind of prop per picture; the people count and "nobody else" stated; the roster for groups.
- Roles match the attach order; identity lines copied word for word from the bible; no hair or outfit words that
  the person's picture already shows (section 8).
- Camera in numbers, left and right from the camera, what fills the frame; no "fisheye".
- Frame 0 written; timed beats with the contact and the end state, finished early, then held.
- Only attached or in-place props named; screens and papers blank; the window's view attached, never white.
- None of: slight, small, little, young, floating, hovers, lap, shut eyes (the minors filter and drift words).
- The closing block word for word; the settings line, the credits and the save name present.

## 7. Example card (assembled from film 7 H670)

**H670 · READY · 4 s · 2 outputs · 24 cr**
City curb, evening. PHOTO.
Why: test 1 swapped sides in 3 of 4 takes, and a sleeve that had no prop sheet turned into a bowl.
Flow · video · Omni Flash 1.2 · Ingredients, no first frame · 720p · 16:9 · 4 s · 2 outputs · sound off · 24 credits
Attach: 1. the curb wall, north 2. Sagi 3. the scientist 4. paper bowls 5. chopsticks

> Use every image as an ingredient, not as the opening frame. The first image is the wall behind the action, the
> north side of the city curb: build the background from it. The second image is Sagi and the third the scientist:
> take the face, hair, build and clothes from each, not the pose or background. The fourth image is paper bowls
> only, the fifth wooden chopsticks only: take their shape, size and colour. Sagi is a grown woman of 26 at work, in
> her work clothes. Exactly two people, nobody else. Camera 0.60 m high, 24 mm lens, level, looking north. Seen from
> the camera, the scientist is on the left and Sagi on the right, seated on the curb, each holding a paper bowl; his
> two chopsticks already apart. [0-2s] he lifts the two chopsticks. Then hold, both still seated on the curb. The
> chopsticks stay two thin wooden sticks and the bowls stay bowls. Every object keeps its own shape from start to
> end. One clear move, finished early and held to the last frame. One continuous take, no cuts. Every mouth stays
> closed. Every screen, paper and sign stays blank; no text, letters or logos. No black edges or vignette. Audio:
> silence. No music, no voices, no sound effects.

QC only: two people, which side each is on, two sticks, cuts inside the take, black edges.

## 8. Outside tips (Omni Flash 1.2, December 2026)

Collected 5 December 2026 from four public guides (Morphic, 5 November; Dreamdrive, 15 October; Nereo, 7 November;
Google DeepMind's Omni prompt guide), the day Omni Flash 1.2 became Flow's main model. They are other people's
findings, not our verdicts: where one differs from sections 1 to 7, our films win until a test says otherwise.

- **Picture count (observations of December 2026, to recheck in the picker before each batch).** There is no fixed
  limit of 5. Notes the director pasted on 11 Dec 2026 (source not recorded) say standard generation takes 5 or more
  image references (drag and drop, @ mentions or the Add menu); the Morphic guide (5 November) said up to 6. Where
  "at most 5" came from: our own films, where five came back right and six only once (section 4), recorded as a
  house rule on 8 Dec 2026. The trade-off holds either way: every extra reference raises the risk of drift and of
  props that are ignored, so attach as few as the shot needs and say on the card why when it is more than 5. Write
  the count the picker allowed, with the date, into `09-takes/README.md`.
- **Omni Extend takes at most 3 images** (same notes, 11 Dec 2026; recheck). An Extend card lists 3 or fewer.
- **Tag every picture as @asset_name and state its role in the prompt** ("@kitchen_wall is the background wall;
  @mara is the woman at the sink"). The same notes say this helps Omni 1.2 keep each asset apart. Name assets in
  lowercase with underscores, the same name on the attach list and in the prompt. This replaces the old angle-bracket
  placeholders, which stay deprecated; the role is still said in plain words.
- **The Agent toggle may composite first.** With Agent on, Flow may first combine the ingredients into one keyframe
  with an image model (such as Nano Banana) and then animate it. That keyframe can lose or merge a reference. When a
  take ignores a picture, check whether Agent was on, and try again with it off before rewriting the card.
- **Attach everything in the first turn.** Adding a reference mid-conversation can unsettle the scene. If a card
  needs another picture, start a new generation with the full set.
- **Describe roles in plain words** beside each @name, never placeholder tags in angle brackets (deprecated): "@kitchen_wall is
  the background wall".
- **Reference videos about 3 s**; their sound is ignored.
- **Don't restate what a picture shows.** Hair and outfit words that disagree with the person's picture cause drift.
  Say only expression, pose and action; the identity line keeps to side marks and what the picture cannot say.
- **One unchanged character line in every prompt**, and the same style reference across a sequence (section 3
  already asks for the identity line word for word).
- **2 outputs for any shot with a face**; build on the closer match.
- **Check the sequence every 2 or 3 clips** against the cast sheets, not only at the end of a batch.
- **Timed beats** ([0-2s], [2-4s]) or a beat tied to an event ("when she sets the cup down, the camera pulls
  back").
- **Always state the sound**: without it the model adds its own music. The closing block does this.
- **No negative-prompt field**: exclusions go in the prompt, as the not-lists already do.
- **Camera words the model knows**: "one continuous shot" or "oner"; "static", "locked off", "fixed"; "push in",
  "punch in", "dolly zoom". Describe camera changes in order ("close-up, tilt up to medium, then widen").
- **Vertical from landscape**: one edit can make a vertical version of an approved landscape take. Untested by us;
  for Shorts, film-shorts' full-height rule still applies.
- **Extensions** add 3 to 10 s per turn, up to 30 s, at the end only. Untested by us; the join in SKILL.md section 7
  remains the method.
- **Credit math.** Seconds 11 to 15 cost double (6 credits a second at 720p): keep takes at 10 s or less; a 15 s
  720p take is 60 credits. 1080p upscale is free up to 10 s; 4K is Ultra only, 50 credits. The guides draft at
  360p (1 credit a second); we don't: never 360p (section 2), because a 360p take can't be judged for faces or
  props.
