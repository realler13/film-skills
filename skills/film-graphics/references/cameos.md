# Cameos and small animated details

A cameo is a small character or object, drawn entirely in code, that appears a few times in the film and does
something on the beat: it peeks in, nods along, holds up a sign, hops onto a screen, waves goodbye. It isn't
a label or a HUD element. It's a running joke with a little story, and done well it's the detail people remember.

The worked example is film 2's plush mascot: six moments, 15.9 s in all, one SVG component, about 400 lines.
The director's first reaction was "it's sooooo good". This page is how it was made, and the mistakes the first
round made.

Contents: 1 when to use one · 2 the rules, written first · 3 the drawing · 4 moments on the beat · 5 sitting in
the shot · 6 review loop · 7 mounting · 8 a fan cameo of someone else's character · 9 the first round's mistakes.

## 1. When a cameo earns its place

- The film has a theme the character can **act out**. In film 2, a film about approving things, the mascot is
  a tiny co-worker who approves along. A cameo with nothing to do is decoration.
- It appears **5 or 6 times**, not throughout, with a small arc: it arrives (peeks), takes part (nods, signs),
  reacts at the big gag, and leaves or settles at the end. The last appearance is the payoff, so give it the
  longest hold.
- It never competes with the main character or the words. If a shot has no free corner, the cameo skips it.

## 2. Write the rules before drawing

Put them at the top of the cameo's design note (`CAMEO.md`), agree them with the director, and have the
reviewer check each one on every still:

- **Original drawing, in code.** Use SVG shapes only: no generated image, no traced artwork, no logo, no product
  or company name on the character.
- **Size.** It's always smaller than every person, hand and screen in its frame. Say plainly when it's bigger
  than a prop (a mug).
- **Never on a face, never on text:** lyrics, cards, status lines, tickers, tiles. Prove it with a guides still
  that draws the face box plus margin and the character's bounds (section 6).
- **Tone.** It's never hurt, mocked, sad or selling anything. It only peeks, nods, holds up, hops, sits and
  waves.
- **On the beat.** Every move lands on a beat of the film's beat grid, the same one the other layers use.
- **Readable at a glance.** A cameo nobody notices is wasted. As a guide, the character is at least about 130
  px wide at 1920x1080. Any text it holds has caps at least about 28 px tall. Hold each moment at least 2 s
  where the shot allows. Two eyes in a dark corner don't count.

## 3. The drawing: one component, poses as numbers

- **One component**, depending only on React: `<Character x y w pose light mirror opacity/>`. It draws in its own
  100-unit box and is placed by the feet point, so it stands on surfaces. `w` is the box's width in plate pixels.
- **A pose is a record of numbers**: `{lift, squash, tilt, nod, lookX, lookY, blink, eyes, mouth, arm...}`.
  Keep a table of named poses (`sit`, `peek`, `look`, `nod`, `sign`, `hop`, `land`, `waveA`, `waveB`, `cozy`,
  `calm`) and a `blend(a, b, t)` that interpolates the numbers and switches the discrete parts (eyes, mouth)
  at the half. Motion is then blending between named poses on a clock.
- **A toy look reads as friendly and original.** Soft corners, a stitched seam, a fabric texture (an SVG noise
  filter), a contact shadow, blush cheeks. Avoid anything that reads as a product: a care tag, a brand label,
  packaging.
- **`mirror`** flips the character, but text it holds must still read: flip the body, not the sign.
- **A pose sheet bench** (adapt `templates/layer.entry.tsx`) draws every pose large on a neutral card, plus the lit variants and
  a row at the actual in-film sizes. That sheet is what the director approves first.

Template: [templates/cameo/Character.tsx](../templates/cameo/Character.tsx).

## 4. Moments on the beat

All the moments live in one table, on the film clock (film frames, exclusive out points):

```ts
{id: 'nod', shot: '33a', in: 1448, out: 1544, beats: [128, 129, 130, 131, 132, 133, 134, 135], w: 144,
 what: 'sits on the desk and nods on every beat while three requests are approved'}
```

The motion helpers are small and peak **on** the beat:

```ts
// a hit that peaks ON beat time t: rises over `attack` frames before it, falls over `decay` after
const hit = (f, t, attack = 2.5, decay = 7) => ...
// a hop that LANDS on beat t, having left `air` frames before: a 0..1 arc, then a squash after landing
const hopTo = (f, t, air = 6) => ({up, land})
```

- Use the beat times from the shared grid (`BEATS[i]`, fractional frames), not rounded frames.
- Make the bar starts bigger (a deeper nod, happy eyes) so the motion follows the music's shape, not just its
  pulse.
- **When a moment answers another graphic** (the character raises its sign as a stamp lands), key it to that
  graphic's numbers in **one line at the top of the file** (`export const STAMP = {in: 512, len: 16}`), and read
  the shot's in and out from the shot map. A retime then moves the cameo with it.
- Carry a moment across a cut only if the next shot has a natural place for it. Usually it hasn't, so the
  moment is as long as its shot.

Template: [templates/cameo/moments.tsx](../templates/cameo/moments.tsx).

## 5. Making it sit in the shot

A drawing laid over a photograph looks pasted on unless it takes the shot's light:

- **A per-shot light.** Set a brightness (0.8 to 0.95 at night), a slight blur (0.45 to 0.6 plate px) so its
  edges match the plate's softness, and a coloured **rim from one side** matching a real source in the shot: a
  lamp's warm light, a phone's green.
- **A soft contact shadow** under the feet. Nothing in an additive light pass: the character never glows.
- **Placement.** Put it on a real surface: a sill, a desk in front of the mug, the top edge of a tracked
  screen, the frame's bottom edge for a peek. Moving shots need a track. A push-in can hide it behind the
  frame's edge, so it needs none.
- **On a tracked screen**, place and scale it through that screen's track (`canvasToQuad`, `localScale`). It
  isn't warped in perspective; at under about 100 px nobody sees the difference.
- **The end fade.** If the picture fades at the end, the cameo fades with it, through the film's own fade
  function, never a copy of the numbers.

## 6. The review loop

What made the cameo good was rounds of review with the director, each one looking at real frames:

1. **The pose sheet** (section 3): is it cute, is it original, does anything read as merch?
2. **One still per moment over the delivered picture.** A transparent `CameoOver` composition on the film clock
   is laid over the same frames of the current preview (`scripts/preview.sh`, `references/preview.md` §4). Add a sheet of all of
   them, 3 by 2.
3. **A guides still for every shot with a face:** the face track plus margin in one colour and the character's
   bounds in another, on several frames. The closest gap is written in the note.
4. **Short clips with the film's sound** (`FRAMES=1448-1543` with `scripts/export-cut.sh`): the only way to judge the beat
   lock by ear. The data check is not enough.
5. **An independent reviewer** checks every rule against every still and against contact sheets of every clip (every
   4th frame), fixes small things inside the cameo's folder, and lists what needs the director.

Work **on the bench** (the cameo's own folder) while other runs edit the film, and **mount it only after the
preview it was placed against is final.** Text that gains entrances or exits can cross a cameo's feet.

## 7. Mounting

Copy both files from `templates/cameo/` together. Import `createCameo` from the copied
`moments.tsx`. Bind the film’s measured beat frames, face margin, fade and box lookup once.

```ts
const {Cameo, cameoAt} = createCameo({BEATS, FACE_MARGIN, rootFade, getTrack});
```

`getTrack(id)` returns `{filmIn, filmOut, boxes}` or `undefined`. Use `cameoAt(f)` in the
checker. Replace the sample moment and beat indices together. Pass the absolute film
frame as `f` from the clock wrapper. Use `guides` only for review.

- One line inside `PlateSpace`: `<Cameo f={f}/>`. In a two-pass film it draws only in the over pass, read from
  context as in [architecture.md section 8](architecture.md).
- Add a prop switch (`cameo: false`) so a cut can be exported with and without it.
- The cameo reads the shot map, the beats, the tracks and the fade from the film's own modules. Only numbers
  it keys to another graphic are its own, and the checker should compare those against the ledger.
- After mounting, re-render every moment's stills over the new preview and look again.

## 8. A fan cameo of someone else's character

Use an original design or material supplied with written permission for the film. Ask the director about
rights and attribution. A disclaimer alone cannot grant permission. Film 2 kept these safeguards:

- the drawing is **original** (no copied artwork, no logo, no product name), and reads as a **toy or fan
  drawing**, not official merchandise or an endorsement;
- it is **never used to make the owner look bad**. A sensitive headline or a doom meter beside it must not read
  as the character celebrating it. In film 2, a two-arms-up cheer next to a "P(DOOM) ▲" tile and an IPO
  headline became a calm sit with happy eyes;
- the credits carry a **not-affiliated line and a fan-art line**, e.g. "Not affiliated with or endorsed by
  <owner>. <Character> cameo: fan art, with love." Put them in the credits file and the video's description.
  If the project has no not-affiliated line yet, add one: the cameo's absence of one is easy to miss.
- It never appears in promos or thumbnails, where it reads as an endorsement.

Real people are never cameos: see `film-director` §6.

## 9. What the first round got wrong (film 2)

| First round | Director's note | Second round |
| --- | --- | --- |
| 29 to 85 plate px wide; the kitchen peek was two eyes in a dark corner; "LGTM" on the sign about 14 px tall at 1080p | it would be missed ("my eyes can't read that fast") | about twice the size; the peek lifts into the lamp's light; sign letters 30 to 35 px |
| about 1 s holds | too fast | each moment runs its whole shot, at least 2 s where the shot allows |
| a cheer on the P(DOOM) tile after an IPO headline | could read as mocking the owner | a calm sit, looking at the street |
| a sewn-in care tag | reads as merchandise | removed from every pose |
| five moments | the phone's LGTM stamp was the obvious place | a sixth moment answering the stamp with its own sign, keyed to the stamp's numbers |
