# Real footage on generated screens

A generated room has televisions, phones and monitors, and a story may need them to show real things: a news
report, a keynote, a meme, a comment. The stills and takes leave every screen blank (plain light or dark glass),
because image and video models garble what they are asked to show and because real material must never be
generated. The graphics pass sets the real footage into the glass.

Worked examples: film 3 set eleven real news clips and four number cards into the televisions and phones of
generated shots; film 4 lit 484 sets on walls of televisions, with people dancing, sitting and reaching in front of
them, and the director's notes on its screens ran to about forty in one round. Tool names below are those films'
own; the method is what to copy. Film 4's tools are in this skill, generalised: `scripts/screens/`, run as in
section 10, set up as in [screens-tools.md](screens-tools.md). Source rules (the maker's own first post, the log, credits, blurred
commenters) are in `film-director` (`references/documentary.md`). A clip of a real person follows
[real-people.md](real-people.md) (consent, labels, no fabricated archive).

Where the files go (film-project's numbered layout): the real footage stays in `04-archive/<source-id>/media/`
under its downloaded name (a hard link in `public/` when a layer loads it); quad tracks and placement data in
`src/vfx/data/`; mattes, glass medians and clip frames in `11-cut/out/` (git-ignored); checker reports in
`11-cut/motion/reviews/`; the screens board is `film-books`' (`11-cut/motion/screens.json`, page
`11-cut/pages/screens.html`).

Contents: 1 plan · 2 two treatments · 2a mattes · 2b the whole glass · 3 fitting and tracking the glass · 4 the
checker · 5 fitting the source · 5a a room of sets · 5b real news on a set · 5c station marks · 5d TV graphics in the
tape · 5e real interfaces from real code · 6 text and tags · 7 blank lit screens · 8 the order after an edit change · 9 traps ·
10 running the tools.

## 1. Plan each screen before stills are made

One row per screen moment (`film-ideation`; the screens board in `film-books`):

| Field | Example |
|---|---|
| when, which shot or clip | 0:14, clip K003 |
| which screen, where in frame | the office set, left third |
| why it is on | the one hour of mains; or a battery; or a vehicle |
| who is watching | the lead, from the desk |
| kind | archive clip, number card, snow, tint, off |
| source id and credit | from the sources log |
| how it is set in | insert, or covered |
| status | planned, tracked, built, checked |

A screen lit when the story says the power is off undoes the story. A screen nobody watches is decoration: say so
or cut it.

## 2. Two treatments

| | Insert | Covered |
|---|---|---|
| What | the footage laid on the take's own glass | the glass replaced at full alpha |
| Keeps | the take's glow, reflections, anything in front | nothing of the take's glass |
| Needs | a quad track and the glass's gain (how bright the take's glass is) | the glass's outline per frame, and a matte of what stands in front |
| Use when | the take's glass is clean, evenly lit and unobstructed | the take's glass has its own garbage, a strong tint, or the footage must read clearly |
| Risk | the take's own noise shows through; low contrast | a visible edge; covering a thumb |

Rules for a covered screen, each learned from a preview:

- **Full alpha.** A half-transparent cover shows the take's blank glow through the footage and reads as fog.
- **The glass's own outline clips it**: rounded corners, a tube's bow. The picture itself stays flat (2b).
- **One pixel past the outer edge of the glow**, so no bright rim of the old glass remains.
- **Cropped to the glass's proportions.** The footage is cover-cropped to fit; nothing is stretched or squeezed.
- **Whatever stands in front is kept by a matte** (2a), on every frame: a thumb, hair, a leg, a remote.

## 2a. Mattes: what stands in front of the glass

**Never a colour or luma key on the glass.** Film 4's rough pass keyed the sets' blank glass with ffmpeg; a key
cannot tell dark hair, a black remote, leggings or a dark jacket from dark glass, so the tape bled through every one
of them. What held is a foreground matte from a segmentation model (BiRefNet), run on the CPU one frame at a time
with the alpha cached per take frame:

- **Variants per shot.** The light variant (about 6.5 s a frame) by default; a general or matting variant (about
  17 s) where it loses a limb; a portrait variant (about 18 s, sees only the person) where it takes the sets
  themselves for the subject. The shot's row names the variant.
- **Composite so strands keep their light**: `out = plate + glass x (1 - matte) x (picture - clean glass)`. A hair
  strand's own light stays in the plate term, and pixels outside the glass stay the plate's bytes.
- **Repairs, each for one failure, in this order**: drawn `drop` and `add` polygons (keyframed); a difference key
  against the clean glass (the median of frames with nothing in front) for hair and motion blur, on a static camera
  only; a per-frame `override` with another variant's matte where the main one loses someone; a **dark key** for
  black hair, leggings and sleeves, which every model drops; `close` to fill notches inside a polygon; `grow` and
  `soft` (+2 to +6 px) on an out-of-focus edge, so the picture fades out under it; `union` of two variants.
- **Dark and black things in front are the danger case**, and soft edges in motion blur: a swung remote, a
  sleeve's leading edge. The director's words: "happens mostly to dark/black layers".

## 2b. The whole glass

The director's rule, after a pass that left rims and leaned pictures: **"screens need to feel whole screen
space"**. The picture fills the whole visible glass of each set, edge to edge, in the set's own perspective, with no
dark rim inside the bezel and nothing outside it.

- **A flat homography.** The picture is carried by the true homography of the glass's four corners and clipped by
  the rounded, bowed outline. It is never bent into the bow (that read as a fish-eye), so its verticals follow the
  set's.
- **Cover-crop to the glass's aspect**, then zoom or move the focus to show a closer piece. A tape with a tube
  border baked in is zoomed until its edge lands on the glass edge.
- **Burned-in lettering** is kept whole by the crop or left out of it, never cut through.

## 3. Fitting and tracking the glass

**Fitting the outline** (film 4, in the order the methods were tried):

- An **edge fit** (lighter just inside than just outside) leans and shears on deep tube walls, where the top
  reflection, the black tube surround and the brass share the step.
- A **region fit** holds better: find the one connected patch of blank glass, fill its holes and reflections, leave
  the cast out, and move the outline for the best overlap (intersection over union) from two starts.
- **A wall is one object**: a joint fit puts its rows and columns on lines through two shared vanishing points, and
  the wall shares one corner radius and bow. Where a generated plate is not true perspective (tubes facing the
  camera more than their frames do), fit each set with its four corners free instead.
- A side the fit missed by more than an edge search can see (tubes seen from below show more glass) is snapped by
  probing along its normal until the glass's light ends.
- A set less than about 40 % visible is placed from its neighbours and named. **Oblique, deep-bulged sets and glass
  as dark as its bezel are set by eye** from luma profiles on a brightened plate under a pixel grid.
- Nothing is trusted until the outline has been looked at over the plate.

**Tracking:**

- **Measure whether the camera is locked; do not take the plan's word.** Four of film 4's "locked-off" shots moved
  (one rose 14 px in 11 frames). Call it static only when no corner moves 0.4 px over the take; then the median
  quad is right, because frame-to-frame differences are noise.
- **A moving camera on a wall**: track rigid features only (frames, cabinets), never the cast and never the glass,
  whose reflections slide (a box-wide alignment stepped by up to 3 px); align every frame directly to one reference
  frame, not frame to frame, so error cannot chain; mask the cast; smooth the corners; refine each frame from the
  sets' own glass edges; check against an independent optical-flow witness. The director's note it answered: "the
  screens jump around, not synced with the clip's movement".
- **Look at a flagged jump before fixing it**: one was the tape's own beat-zoom, another a reflection in the glass.
- **A hand-held phone**: each frame keeps its own quad, **unsmoothed**. Smoothing lags the hand and the picture
  swims inside the bezel.
- State the corner order in the track file. A quad track never spans a cut, and it belongs to one take: a
  punch-in (`zoom`, `zoomCentre` in the edit) maps the take's quad through the shot map's transform, it does not
  need a new track.
- Tracks are measured on the base frames of one edit. The track file records the edit's hash.

**A view through a window or porthole is not a screen job** (director, 6 Dec 2026). On generated footage it is never
composited: Post-Quantum's keyed skies swam and "danced" behind the glass in every attempt, while the same shots
regenerated with the view attached as an ingredient came out right in camera. The view itself can be anything (a sky,
a skyline, another room); the rule is only that it goes in during generation. The set's view is named in its location
bible (film-characters); a take with the wrong view or a blank white window is regenerated, or the shot is framed
without the window. What follows applies only to round glass that carries a picture made for it: a round display, an
interface on a round mirror.

**Round glass (a round display, an interface on a round mirror) is the same problem as a screen.** Fit the outline
once on a reference frame (an ellipse is a rounded quad with the corner radius at its largest, or a drawn polygon);
track it only on rigid parts of the wall or housing around it, never on the glass or on people; matte what stands in
front with the same model and repairs; and keep the picture fixed to the glass, carried by the track. **Not yet tested on round glass**: the tools were built on film 4's rounded-rectangle
tubes. Try one shot, look at it playing, and write down what had to change.

## 4. The checker is a gate, and it must be able to fail

The director watches by playing, so a bleed of one to three frames is a fault. A look at the middle frame of each
moment passed every screen that later drew a note. The checks that held, all over **every frame of the export
itself** (decoded, not the builder's intermediate files), "so the check is of what the director plays":

| Check | What it finds |
|---|---|
| Bleed | picture pixels on a person or prop, by witnesses that do **not** use the composite's own matte: a second model's matte, the clean-glass median, a darker-than-glass key, black where glass should be. A flag is a connected patch over a set size; each is written as a plate-beside-export crop at 3x |
| Geometry | brightness profiles across each side of each glass: FIT (rim or overrun), JITTER, DRIFT, SLIDE, ZOOM, UNCOVERED, and MISMATCH (the export is not what the plan draws) |
| Marks | every station mark against the one rule (5c): corner, size, inset, clipped |
| Glass | for a covered screen: the cover's corners against the glass's, nothing of the old glass outside it, per track and edit |

- **A report merges the flags with hand-kept answers** and fails, under `--strict`, on any flag no answer covers.
  The data check refuses a cover row with no passing entry for the same track and the same edit.
- **Answers name segment, kind, set and frames**, and each says FIXED or SEEN with what was seen. **A wildcard
  answer is an error**: film 4's answers file closed each run with `"seg": "*"` rules ("nothing of the cast or a
  prop carries tape"), so every new flag was answered unseen and the strict run could not fail. Two independent
  reviewers then found a blocker each under it: a swung remote's blurred tip half transparent for five frames (the
  tool flagged one), and a black sleeve replaced by the picture for three. Answers that no longer match a flag are
  listed as stale.
- **Tools find frames; eyes decide.** The bleed tool under-reports soft edges in motion blur, and many geometry flags
  are reflections. Each real flag gets a look at 2 to 5x.
- Re-run everything after any change to the edit: a changed edit has a new hash, and yesterday's pass does not count.

## 5. Fitting the source

- **Crop the source** to the part that should fill the glass (two people talking, not the whole wide stage), and
  record the crop in the row.
- Convert frame rate honestly: no interpolation of real footage; drop or repeat frames and say so.
- **The room's reflection is a layer above the footage**, at low opacity, so the glass still sits in the room.
- Match the footage's level to the light the take's screen throws: if the take shows a bright glow on a face, a
  dark clip on the glass looks wrong. Choose the seconds, or grade the clip, not the room.
- Baked-in graphics of the source (a channel's own lower third, a reporter's credit) are either kept whole or kept
  out of frame on purpose; never half-cropped, never painted out.
- Sound from a screen goes through an EQ that suits the device and sits in the singer's rests (`film-takes`).

## 5a. A room full of sets

- **One look on every set**: the same levelling, scanlines per glass height, edge darkening, bloom, and the plate's
  own reflections over the picture at one strength.
- **One layout per wall for a scene**: the same tape on the same set wherever the wall is seen again, and two takes
  of one shot share it. A layout that changed between two clips of one shot drew a note.
- **Every visible set is lit, or has a written reason** (a line of the treatment or bible). The director asked
  again and again why a set was dark; film 4's pass lit 484 sets and left none dark.
- **Wall mode** (one picture across the wall, split by the real bezels) reads with a wide tape; an overhead or a
  close-up breaks into abstract pieces.
- **One character on a wall**, with the face whole inside one set: "not two characters -- just one".
- A small monitor beside a deck shows the deck's own output, not the wall's channel.

## 5b. Real news on a set

Real news footage plays **on a set in the room, never full frame**, like every other picture in that world. It is
shown whole (contain, letterboxed if needed), because the broadcaster's lower thirds and marks run to the picture's
edges and are kept. **No station mark of ours on it**, also on the neighbouring sets in the same framing. The
director: "put them on screen (on a set, in a CRT) as we do for all other content; no channel logo of ours (keep the
original broadcaster's if any)". Sung words run on across those shots as everywhere else.

## 5c. Station marks

A fictional station's mark ("bug") follows **one rule, scaled to each picture**, and the data holds only the rule:

- Top right of the picture it sits on; a fixed fraction of that picture's height (film 4: 9 %); a fixed inset, one
  for a full frame (3.5 % of the width, 4.5 % of the height) and one for a tube's glass (7.5 % and 8.5 %, the one
  inset that cleared every rounded corner).
- **A check measures the ink in the renders** (corner, size, inset, clipped). A tiny mark may obey the rule and still
  not read: say so to the director.
- **One mark per kind of programme**, used consistently; retire a mark that appears once ("why do we have another
  one ... which is never used on any screens ever at all"). Old memes and home tapes carry none.

## 5d. TV graphics drawn into the tape

Lower thirds, bugs and anything else that belongs to the broadcast are rendered **into the tape's own pixels**, so
the screens pass gives them the set's perspective, track, scanlines, reflection and matte. The director: "it must be
ON the CRT, a lower third inside the picture, reading as on screen". Lower thirds on different sets are not synced
with each other or with the cuts; they appear when one or two screens are in focus, "organically as TV graphics
would". A credit too large for the sets goes in the titles. Credits on a set in the last wide (`film-text`) go
through the same pass: hold a take frame, play the credits on the middle set and programmes on the neighbours.

## 5e. Real interfaces from real code

When a screen in the film shows software that really exists (an operating system, an editor, a product in a
sponsored piece), show the real thing, not a drawing of what it might look like:

- **Where the product exists, take the picture from it.** Run it and record the screen at the glass's size, or
  render its own components or its own output (a real command's real log, a real config file) as the screen's
  footage. A drawing invents details a viewer who uses the product will notice are wrong.
- **Where it must be re-created in code** (to time it to the music, to recolour it to the film), re-create it from
  the product's real assets and behaviour, and say so in the layer's header. Film 1 re-created Omarchy's screensaver
  from its real half-block wordmark and four of the effects the real screensaver runs, as a pure function of the
  frame retimed to the sung line, recoloured in the film's pinks; its desktop scene staged Hyprland tiling (a second
  terminal tiled in with SUPER+RETURN) in drawn terminals, with commands such as `git blame` and `make ship` typed
  into them.
- **Label it as real** where the film's provenance rules need it (SKILL.md section 14, `film-director`), and log
  the product and version like any other source.
- **What a recording carries**: the director's own accounts, file names, notifications and keys. Record in a clean
  account or blur in code before the footage goes on any glass, as with commenters (section 9).
- It is the same rule as the rest of this file: real material stays real, and nothing real is generated.

Idea credit: Claire Vo, How I AI, episode of 30 Nov 2026 (product visuals made from the product's real code rather
than imagined interfaces). None of her text is used.

## 5f. Code-drawn interfaces on generated glass (film 8)

Film 8 ("Post-Quantum Now", Dec 2026) drew its one interface, a dialog, in code and laid it on every screen the takes
left blank: a bedside clock's LCD, four CRTs, a fax. Earlier versions drew each screen inside its own code piece with
its own scan lines, vignette and sheen; the director's verdict on the version that went through this pipeline
instead ("new look is amazing") came from five decisions, each a step to repeat:

1. **The take carries the glass, the code carries only the content.** The take is generated with the screen off,
   blank and unlit (a "BLANK, OFF" screen in the prompt); the content is a flat tape, rendered with alpha at the
   glass's own aspect, with no bezel, no scan lines and no glare of its own. The pipeline's one look does the glass.
2. **The ground fills the glass; the UI sits 4 % inside it.** A dialog edge to edge in the glass made the title and
   the lock badge touch the glass's sides (r2 note). `inset-tape.py` lays the piece on a gradient in the screen's
   own colours (for the LCD `#e9fbff` to `#c6eef4`), scaled to 92 % and centred: the glass reads as lit to its
   rounded corners, and the UI keeps a margin while the camera moves.
3. **The approved look is nearly invisible:** 100 lines with no depth, no vignette, no halo, a reflection of 0.08 and
   a bloom of 0.04, levels off (screens-tools.md, section 4). A heavier look read as an effect laid over the shot.
4. **The outline is measured by eye on a 4x crop.** On a glass under about 100 px tall, `fit-glass.py --fit` landed
   14 to 18 px off three times out of three (an LCD with a bright bezel and a dark ground; score 0.20 on one).
   Crop the reference frame at 4x with a 10 px grid (`drawgrid=w=40:h=40` after a 4x neighbour scale), read the
   four sides, type them into the plan with a `from` note, and keep the fitter's quad only when it agrees.
5. **Events in the tape are take frames.** The tape plays frame for frame on the take's own 24 fps clock, so a
   press, a fold or a pop is written in take frames, read off the take where the hand lands (S020: the hand on the
   top button at take 10, the clock rocking 11 to 13, the press drawn at 10 and the fold at 13).

**The rollout, per screen** (S110, S010/S030, S020, the field CRTs; about 15 minutes each once the look was fixed):
an edit file with the take whole on its own clock (`"in"` is only the moment's key), a plan copied from the approved
moment with the new take, ref frame, quad and tape; mattes where someone crosses the glass; the track
(`track-wall.py` with a box on rigid parts round the screen); `comp-screens.py`; `qc-geom.py` and `qc-bleed.py`
into separate folders; then a contact sheet of every 4th to 8th frame and full-size crops of every flagged frame.
Deliver the clip on the take clock ("clip frame n = take frame n") with its hash: the editor places it at the same
take seconds as the raw take, so no shot is re-timed.

**Where the track breaks** (a clock rushed at the lens: glare, motion blur, the bezel leaving frame), no single
method rescued it. What worked, in order: merge `fit-glass.py --track` with `track-wall.py` where each is right;
shift a good neighbour by a template match of the bezel (`cv2.matchTemplate` on the bezel area) for the broken
frames; take the mean of the neighbours where the match fails (a score near 0.5); interpolate corner by corner what
the composite still shows off. Then look at every frame of the clip on one sheet. ECC refinement (under 0.85 on glare
frames) and a detector for the LCD's dark hole (it found the bezel ring, 26 to 65 px off on good frames) were tried
and failed.

**Code on a take without a screen** (the same film): a button on the lens glass follows a fingertip track picked
by hand every 3 frames on a gridded sheet and corrected on full-size crops (5 to 10 px each), smoothstep between the
picks; a lights-out keeps the window's sky lit and darkens the room, with a person matte so the people in front of
the window go dark as silhouettes (without it, she was lit like a spotlight).

## 6. Text and tags

- **Tags never sit inside the glass.** The source tag (publisher and date) goes beside or under the device, in a
  zone that is clear of props on every frame it shows; a check can hold a "clear of props" flag per row.
- A source tag never runs on over a fictional shot: it ends with the footage.
- Number cards on a screen follow the reading classes of `film-text` (at most two big strings; the source line
  smaller). A card on a glass under about 230 px tall uses a compact form.
- Words spoken from a screen that the story depends on are subtitled beside the screen, not on it (`film-text`).
- A fictional news look copies no real channel.

## 7. Blank lit screens

Where the take shows a glowing set and no footage belongs there, draw snow (grey noise) or a tint inside the
tracked glass, at the take's own glow level, seeded by the film frame (`film-motion`, `references/code-moves.md`).
A director's note: "empty screens at 10, 14, 20, 22 s".

## 8. After any change to the edit

In this order: the shot map, the base film, the base frames, the glass tracks for every take that changed, the
mattes for frames that moved, the checkers (4), the data checks. Generated placement data is re-keyed to the new edit
by one command; it draws nothing on an edit it was not measured on. Then stills over the base for every screen moment (`references/preview.md`).

## 9. Traps

- A prompt that hides fingers "for clean tracking" makes hands with no thumbs. Stills are designed for the gesture;
  the cut-out handles the thumb (`film-stills`).
- A wall of sets needs one sheet of one set, or the screens differ in proportion from shot to shot and no single
  crop of the source fits (`film-characters`).
- A real person's clip set into a screen keeps its source tag for as long as it shows, and stays out of promos
  where, alone, it would read as an endorsement.
- Commenters' handles and avatars are blurred in code on the screenshot before it goes on any glass.

## 10. Running the tools (`scripts/screens/`)

Setup, the project options and every file format: [screens-tools.md](screens-tools.md). The examples set the
project once, as film 4 ran them over its own folders:

```bash
export SCREENS_PROJECT=<film> SCREENS_CACHE=<film>/11-cut/out/screens-cache   # edit and plan at their defaults
T=~/.claude/skills/film-graphics/scripts/screens
```

Work one screens moment (one segment, named by its first second, `AT`) at a time, in this order. After each step,
look before going on: every step has fooled a check at least once.

| Step | Command | Look at |
|---|---|---|
| 1. Mattes | `uv run --script $T/make-mattes.py --only AT` (`--take FILE --frames 0 1` to try a variant on two frames first; `--model general` or `portrait` where `lite` loses a limb or takes a set for the subject) | the alpha PNGs in `mattes/<model>/<take>/` over the plate at full size, on the frames where hair, hands and dark clothing cross the glass |
| 2. Seed the moment | `uv run --script $T/fit-glass.py --seed AT` (from the rough pass), or write the sets' first quads into the plan by hand | the plan row: the sets the plays name are all there |
| 3. Fit the glass | `uv run --script $T/fit-region.py --fit AT` (a wall as one grid: `--joint`; `--report AT` scores without writing); `fit-free.py AT --debug DIR` then `--write` where the plate is not true perspective; `fit-glass.py --fit AT` for the edge fit | `fit-glass.py --overlay AT`: every outline on the plate, whole and at 3x per set, in `CACHE/geom/`. Set by eye what no fitter gets |
| 4. Snap a missed side | `uv run --script $T/snap-glass.py --at AT --sets s2 s4 --sides top --look OUT.jpg`, then `--write` | `OUT.jpg`: old outline red, new green |
| 5. Track a moving camera | `uv run --script $T/fit-glass.py --track AT`; on a wall whose glass reflections slide, `track-wall.py --at AT --box x0,y0,x1,y1 --features all --write` (or `--refine`) | the printed corner travel (under 0.4 px over the take: set `"camera": "static"` and use no track) and the acceleration before and after |
| 6. Witness the track | `uv run --script $T/qc-lk.py AT F0 F1 --x0 760` (add `--track identity` to compare with a locked-off camera) | errors under a pixel that grow slowly; a step means a broken track |
| 7. Composite | `uv run --script $T/comp-screens.py --pilot DIR --only AT` | `DIR/<n>-<take>/clip.mp4` played at full size, and the `edge-*.png` crops where the cast meets lit glass; then the repairs of section 2a in the plan, and again |
| 8. Check the export | extract the export's frames (`fNNNNN.jpg` by film frame), then `uv run --script $T/qc-geom.py OUT --frames DIR` and `uv run --script $T/qc-bleed.py OUT --frames DIR` (`--only AT ...` for some moments) | every flagged crop in `OUT/` at 2 to 5x, and the flagged frames played as a short clip |
| 9. The record | `python3 $T/qc-report.py --title "Cut vNN" --run vNN=OUT --review 11-cut/motion/reviews/qc-review.json --out 11-cut/motion/reviews/QC-vNN.md --strict` | the unreviewed and stale lists; answer each flag by segment, kind, set and frames after looking, never by a wildcard |

Each tool prints its own `--help` with every option. A cut renderer pipes a segment's raw frames through
`comp-screens.py --at AT --indices ...` (screens-tools.md, section 8).

Review by motion, not by stills: a matte or a track that is right on one frame can flicker, step or bleed for
three frames, and the director watches by playing. A flag count is never the headline of a review; what was seen
playing is.

