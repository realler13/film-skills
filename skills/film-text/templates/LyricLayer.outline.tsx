// LyricLayer.outline.tsx: the outline of a sung-word layer for Remotion. Copy it into src/vfx/ (the layout's
// graphics code folder; its data is in src/vfx/data/), rename it, and fill in the look. It is an outline, not a finished layer: the structure, the data contract
// and the rules are what to keep. The film-graphics skill owns the pieces it imports (the plate-pixel
// wrapper, film spans, theme, fonts held until loaded).
//
// Adapted from the sung-word layer of the music video "Arch, by the Way" (film 1 in the film-text notes),
// with the logging switch of "Please Approve" (film 2) for the lyric gate's render path.
//
// Where a change belongs
//   what is sung and when        cards.json (shared with the caption track; never edited for the look)
//   rows, place, accent word     phrases.json, by hand; its timing is rewritten by scripts/make_phrases.mjs
//   the look and the motion      the constants below
//   to check                     one still per phrase over the delivered picture, and scripts/lyric_gate.mjs
//
// Rules this layer keeps
//   - A pure function of the frame: no state, no Date, no Math.random, no measuring the DOM.
//   - Drawn in plate pixels inside the plate-pixel wrapper, so it is the same at every render scale.
//     Text is rendered at delivery size, never upscaled.
//   - One phrase on screen at a time; spans never overlap (make_phrases.mjs checks it).
//   - A word comes on at its own in, or with its phrase when the phrase waited for a cut. Never earlier.
//   - Nothing is dimmed, lit or highlighted after it appears: no karaoke.
//   - A layer does not fade with the picture unless it is coded to: mount it inside whatever applies the
//     end fade, or apply the same opacity here.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import {FilmSpan} from './PlateSpace';      // a named Sequence over [filmIn, filmOut) on the film clock
import {SAFE} from './film';                // {left, right, top, bottom} in plate pixels
import cardData from './data/cards.json';
import hookCards from './data/hookCards.json';
import phraseData from './data/phrases.json';

type Word = {t: string; in: number; out: number};
type Phrase = {
  id: string; card: number; text: string;
  rows: number[][];          // indexes into the card's words, in sung order
  place: string;             // one of PLACES
  accent: number | null;     // index of the accent word, or null
  in: number; out: number;   // film frames, out exclusive
  end: 'cut' | 'fade';       // gone on `out`, or faded over the FADE frames from `out`
  size?: number; dx?: number; dy?: number;
};
const phrases = phraseData.phrases as Phrase[];
const cardWords = new Map<number, Word[]>(
  (cardData.cards as {id: number; rows: Word[][]}[]).map((c) => [c.id, c.rows.flat()]));

// ---- The look, in plate pixels. Replace with the film's own, from its written spec. ----------------------
const FONT = 'sans-serif';   // the film's line face, loaded by the fonts module and awaited before rendering
const SIZE = 48;             // film 1: 72 px at a 720-high plate (capitals about 7 % of the frame height);
                             // film 2's quiet line: 27 px at 720 (40.5 px delivered at 1080), its floor
const WEIGHT = 700;
const LEADING = 1.0;         // baseline to baseline, em
const TEXT = '#f2f2f2';
const ACCENT = '#ffb05c';
const UNDER = 'rgba(0,0,0,0.6)';   // an under-stroke or soft shadow keeps type readable on any picture
export const FADE = 4;       // keep equal to --fade in make_phrases.mjs and lyric_gate.mjs
const RISE = 3;              // frames a word takes to arrive (0: it cuts in)
export const PLACES = ['bottom-left', 'bottom-right', 'middle-left', 'middle-right', 'top-left', 'top-right'] as const;

// Slips a hand edit of phrases.json can make that this layer would otherwise draw without complaint.
// Empty while the data is sound; a dev bench prints the list over the picture in red.
export const lyricProblems: string[] = (() => {
  const found: string[] = [];
  const hooks = new Set(hookCards as number[]);
  phrases.forEach((p, i) => {
    const words = cardWords.get(p.card);
    if (!words) { found.push(`phrase ${p.id}: card ${p.card} is not in cards.json`); return; }
    if (hooks.has(p.card)) found.push(`phrase ${p.id}: card ${p.card} belongs to the hook layer`);
    if (!(PLACES as readonly string[]).includes(p.place)) found.push(`phrase ${p.id}: unknown place "${p.place}"`);
    if (p.rows.flat().some((w) => !words[w])) found.push(`phrase ${p.id}: names a word its card does not have`);
    const prev = phrases[i - 1];
    if (prev && p.in < prev.out + (prev.end === 'fade' ? FADE : 0)) found.push(`phrase ${p.id}: starts while ${prev.id} is still on screen`);
  });
  return found;
})();

const PhraseView: React.FC<{phrase: Phrase; log?: boolean}> = ({phrase: p, log}) => {
  const film = useCurrentFrame() + p.in;             // inside a FilmSpan the frame counts from the span's in
  const words = cardWords.get(p.card) ?? [];
  const size = p.size ?? SIZE;
  const pitch = Math.round(size * LEADING);
  // A word sung before its phrase may show (the phrase waited for a cut) comes on with the phrase.
  const onset = (w: number) => Math.max(words[w].in, p.in);
  const opacity = p.end === 'fade' && film >= p.out ? 1 - (film - p.out + 1) / (FADE + 1) : 1;
  const right = p.place.endsWith('right');
  const top = p.place.startsWith('top') ? SAFE.top
    : p.place.startsWith('middle') ? (SAFE.top + SAFE.bottom) / 2 - (p.rows.length * pitch) / 2
    : SAFE.bottom - p.rows.length * pitch;
  // The gate's render path: every string drawn is also written to the console, to be collected by the
  // renderer and compared with the data path (a disagreement is a lead, not a verdict).
  if (log) console.log(`lyricLog ${JSON.stringify({f: film, phrase: p.id, text: p.text, opacity})}`);
  return <div style={{position: 'absolute', left: SAFE.left + (p.dx ?? 0), width: SAFE.right - SAFE.left, top: top + (p.dy ?? 0),
    opacity, fontFamily: FONT, fontSize: size, fontWeight: WEIGHT, lineHeight: `${pitch}px`, whiteSpace: 'pre',
    textRendering: 'geometricPrecision'}}>
    {p.rows.map((row, r) => <div key={r} style={{display: 'flex', gap: size * 0.25, justifyContent: right ? 'flex-end' : 'flex-start'}}>
      {row.map((w) => {
        const age = film - onset(w);
        // A word not yet sung keeps its room in the row, so nothing moves when it arrives.
        return <span key={w} style={{visibility: age >= 0 ? 'visible' : 'hidden', color: w === p.accent ? ACCENT : TEXT,
          WebkitTextStroke: `2px ${UNDER}`, paintOrder: 'stroke fill',
          transform: age >= 0 && age < RISE ? `translateY(${(1 - (age + 1) / (RISE + 1)) ** 2 * size * 0.5}px)` : undefined}}>
          {words[w].t}
        </span>;
      })}
    </div>)}
  </div>;
};

// `clock` is the film frame at which the parent's frame 0 falls (0 when mounted at film level).
// One named span per phrase, so the timeline in the studio reads as the lyric sheet.
export const LyricLayer: React.FC<{clock: number; lyricLog?: boolean}> = ({clock, lyricLog}) => <>
  {phrases.map((p) => cardWords.has(p.card) && <FilmSpan key={p.id} clock={clock} name={`Sung ${p.id} · ${p.text}`}
    filmIn={p.in} filmOut={p.out + (p.end === 'fade' ? FADE : 0)}>
    <PhraseView phrase={p} log={lyricLog}/>
  </FilmSpan>)}
</>;
