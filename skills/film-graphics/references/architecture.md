# Architecture of the graphics pass

Contents: 1 the folder · 2 clocks · 3 PlateSpace · 4 spans and the clock prop · 5 the mount and its switches ·
6 compositions · 7 paint order · 8 two passes (film 2) · 9 the shot map · 10 loading tracks · 11 setting up.

## 1. The folder

```
src/vfx/
  film.ts  theme.ts  fonts.ts  PlateSpace.tsx  spans.tsx     shared; the integrator owns them
  FilmVfx.tsx                                                the mount: paint order and switches
  <layer>/                                                   one folder per layer, one owner
  data/        hand-edited JSON, generated JSON, tracks/ID.json, the shot map
  dev/<layer>.entry.tsx                                      one bench per layer
tools/vfx/     trackers, checkers, preview, export (copies of this skill's scripts, or calls to them)
public/vfx/    hard links to the assets the layers load (images, baked mattes); the files themselves live in
               11-cut/out/ (made for the film) or a stage's media/ folder: public/ never holds the only copy
public/fonts/  the shipped fonts, each beside its licence (tracked)
11-cut/motion/ SPEC.md, reviews/ (check reports), out/ (stills, sheets, track sheets; git-ignored)
11-cut/out/    base frames, base films, cuts, overlays (git-ignored)
```

This follows the numbered layout of `film-project` (`references/layout.md`): code in `src/`, scripts in `tools/`,
media only in `out/` or `media/` folders, never a new top-level folder.

Shared files are read-only for layer authors: ask the integrator for a change, never make it.

## 2. Clocks

Write the convention once and repeat it in every data file's `note`: **zero-based frames at the delivery frame
rate, out points exclusive.**

| Clock | Definition | Used by |
|---|---|---|
| Film frame | 0 to the last frame of the base film | all graphics data, tracks made on the delivered picture, captions |
| Section frame | film frame minus the section's start (a song that starts after an opener) | the edit's shot starts, lyric seconds |
| Shot-local frame | film frame minus the shot's first film frame | plates; tracks made on one plate |

- Seconds convert with `ceil`: a cue starting at `s` first shows on film frame `ceil(fps x s) + offset`
  (`frameAt` in `templates/film.ts`).
- Only a shot's start is authoritative in an edit table; its length is the next start minus its own.
- Prefer film frames for all graphics data. Shot-local tracks die when the shot is re-conformed; film-frame data
  dies when the cut changes. Either way record what the data was measured on.

## 3. PlateSpace

`templates/PlateSpace.tsx`. One absolutely positioned div of plate size plus one pixel each way,
`transform: scale(canvasWidth / PLATE_W)`, origin `0 0`, `overflow: hidden`. The spare pixel is there because at a
2/3 render scale the last output column would otherwise be only partly covered.

The canvas is the delivery size (1920x1080, say) and the plate the size of the picture everything was measured on
(1280x720). Type and lines are then rasterised at delivery size; render at `--scale` = base width / canvas width
for a base at plate size.

## 4. Spans and the clock prop

`templates/spans.tsx`.

- `FilmSpan {name, filmIn, filmOut, clock}`: a named `Sequence` with `from = filmIn - clock`,
  `durationInFrames = filmOut - filmIn`, `layout="none"`. Inside, `useCurrentFrame()` counts from `filmIn`.
- `ShotSpan {name, shot, clock}`: the same over one shot of the shot map. Inside, the frame is the shot-local
  plate frame.
- `clock` is the film frame at which the parent's frame 0 falls. `useCurrentFrame()` is the film frame at the root
  of a film-clock composition, the section frame inside a section's `Sequence`, the shot-local frame inside a
  shot's sequence. Film 1 mounted its song-level layers inside a `Sequence` that started at film frame 57, so they
  got `clock={57}`; its film-level layers got `clock={0}`.

## 5. The mount and its switches

`templates/FilmVfx.tsx`. One file mounts every layer inside one `PlateSpace`; the order of the lines is the paint
order. Every layer is a boolean prop, default true:

```tsx
export type VfxSwitches = {screens?: boolean; marks?: boolean; words?: boolean; titles?: boolean; hud?: boolean;
  ticker?: boolean; counters?: boolean; marksLevel?: 'full' | 'lite'};
```

- `--props='{"words":false}'` drops a layer for one render (a copy to watch with the caption track instead of the
  styled words).
- A **lighter cut** is more props: parts of a layer switched off and a level that keeps only the data rows marked
  for it. Film 1's lighter cut was `"ticker":false,"counters":false,"picksLevel":"lite"` on the same build.
- A switch can feed a layout value to another layer (film 1: with the ticker off, the marks' floor moves from the
  ticker's top to the bottom of the frame).

## 6. Compositions

One component, several registrations:

| Composition | Props | For |
|---|---|---|
| picture + every layer | defaults | Studio, a quick look (it shows the plates, not the delivered picture) |
| the lighter cut | its switches | the same |
| picture only | every layer off | comparing |
| **graphics only** | `picture: false` | transparent canvas, no audio: what the export and the previews render |

The graphics-only composition has the film's length and its frame N is film frame N.

## 7. Paint order

Bottom to top, as film 1 had it: the soundtrack; the picture; opaque screens that replace picture; tracked marks;
words; huge hook words; anything opaque that covers the picture for a span (an opener); titles; the HUD last.

- Anything mounted inside a section's `Sequence` is hidden wherever an opaque element is painted above that
  sequence.
- A film-level HUD paints over everything, replaced screens included. Keep a list of film ranges where the picture
  has a bar of its own and leave the HUD's part out there (film 1: `barInPicture`).
- A fade that wraps only the picture leaves the graphics un-faded. Fade the overlay exactly as the picture: film 2
  used one root fade that multiplies colour and keeps alpha (`filter: brightness(k)`), so an opaque cover stays
  opaque. Anything measured from the picture inside the fade must be divided by the fade or held from before it,
  or it fades twice.

## 8. Two passes (film 2)

A normal alpha overlay cannot add light. Film 2 rendered the graphics-only composition twice, with a `pass` prop:

- **over**: normal alpha (interface, ink, cards);
- **light**: additive light on black (glows, blooms).

The export screen-blends `light` onto the picture, then lays `over` on top:

```
[base]format=gbrp[b];[light]format=gbrp[l];[b][l]blend=all_mode=screen[lit];[over]format=gbrap[o];[lit][o]overlay=format=auto
```

Light drawn under an opaque over element is hidden: a ring that must read on a card goes in the over pass, its
glow in the light pass. Each layer reads the pass from context and draws only that pass's part.
`scripts/stills.mjs --passes=over,light` and `LIGHT=1 scripts/preview.sh` render and composite both;
`scripts/export-cut.sh` is single-pass (film 1's shape), so a two-pass film extends it with the graph above and
ships both passes as ProRes 4444.

## 9. The shot map

The graphics need each shot's film range. Take it from the edit itself (`templates/spans.tsx` reads the
`film-director` shot file: `id`, `startFrame`, `endFrame`), or generate a shot map from the edit decisions with a
script that has a `--check` mode which exits 1 when the file is stale (film 2's `shotmap.py`: it also refuses a
timeline with a gap or an overlap, and gives each shot a short signature of how it is cut, so a waiver or a track
can lapse when the shot is cut again). Film 1's shot map was a hand snapshot with no generator, and every card,
cue and track held absolute film frames too: moving a shot moved the picture and not the graphics.

## 10. Loading tracks

A layer should not need a track to be registered by hand. Film 2's loader took every JSON in `data/tracks/` at
bundle time:

```ts
const context = import.meta.webpackContext('./data/tracks', {recursive: false, regExp: /\.json$/});
const TRACKS = new Map(context.keys().map((key) => { const t = context(key); return [t.id, t]; }));
```

(wrap it in `try` for tools that import the file outside the bundler; declare `import.meta.webpackContext` in an
`env.d.ts`). A missing track is then simply undefined, so a layer can be built and benched before its track exists.

## 11. Setting up

```bash
npm init -y && npm i -E remotion@4.0.545 @remotion/cli@4.0.545 react@19.3.1 react-dom@19.3.1
npm i -D -E typescript@5.9.3 @types/react @types/react-dom @types/node
```

(Versions as the films used them in November 2026; take the current ones, but always exact and always the same
for every `@remotion/*` package.) `tsconfig.json` needs `"jsx": "react-jsx"`, `"resolveJsonModule": true`,
`"moduleResolution": "Bundler"`, `"strict": true`, `"noEmit": true`; `npm run check` is `tsc --noEmit`, and it
type-checks imported JSON too. Copy the templates into `src/vfx/`, set the values marked EDIT in `film.ts`, list
the fonts in `fonts.ts`, register `VfxCompositions` from the root file, and render one still through
`scripts/preview.sh` before writing a layer. When the skill was written the templates were copied into a
scratch project this way, type-checked, previewed and exported (against the films' installed packages; the two
`npm` lines above were not run).
