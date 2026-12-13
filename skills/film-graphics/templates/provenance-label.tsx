// provenance-label.tsx: the on-screen label of every generated or reconstructed shot, drawn from the shot data's
// provenance column, so that such a shot cannot reach an export without its label.
// Copy to src/vfx/labels/ProvenanceLabels.tsx (the import paths below are written for that place, with the shot
// file at <project>/06-production/shots.json, film-project's layout). The wording, face and position are the
// film's design (film-text owns the rules for words on screen); what must not change is where the text comes
// from: the data, never a hand-typed list of shots.
import React from 'react';
import {useCurrentFrame} from 'remotion';
import shotData from '../../../06-production/shots.json';   // EDIT: the shot file (film-project templates/shots.json.tmpl) (or the path to yours)
import {SAFE, ramp} from '../film';
import {mono} from '../fonts';
import {FilmSpan} from '../spans';

type Row = {id: string; startFrame: number; endFrame: number; provenance?: string; label?: string; labelWhere?: string};
const rows = shotData.shots as unknown as Row[];
// Material the film made rather than recorded. Keep in step with the provenance check of the film-director skill.
const MADE = ['generated-broll', 'reconstruction'];

// Bad data stops the render, with the shot named: a missing label is never a silent omission.
for (const row of rows) {
  if (!row.provenance) throw new Error(`shot ${row.id} has no provenance`);
  if (MADE.includes(row.provenance) && !row.label?.trim()) throw new Error(`shot ${row.id} is ${row.provenance} and has no label`);
}

// One span per run of neighbouring shots that carry the same on-screen label, so the label holds across the
// cuts inside a reconstructed scene instead of blinking on every one. A label kept for the credits
// (labelWhere: "credits") is not drawn here.
type Run = {text: string; filmIn: number; filmOut: number};
const runs: Run[] = [];
for (const row of [...rows].sort((a, b) => a.startFrame - b.startFrame)) {
  if (!MADE.includes(row.provenance ?? '') || (row.labelWhere ?? 'screen') !== 'screen') continue;
  const last = runs[runs.length - 1];
  if (last && last.text === row.label && last.filmOut === row.startFrame) last.filmOut = row.endFrame;
  else runs.push({text: row.label as string, filmIn: row.startFrame, filmOut: row.endFrame});
}

const FADE = 4; // frames
const Label: React.FC<{text: string}> = ({text}) => {
  const f = useCurrentFrame();
  // On with the shot, off with the cut: it fades in over the first frames and is there on the last one.
  const opacity = ramp(f, -1, FADE - 1);
  return <div style={{position: 'absolute', left: SAFE.left, top: SAFE.bottom - 40, opacity,   // 40 = the chip's height, so it ends on the safe line
    padding: '4px 9px 5px', background: 'rgba(12, 13, 18, 0.82)', color: '#f4f1ea',
    fontFamily: mono + ', monospace', fontWeight: 700, fontSize: 24, letterSpacing: '0.08em', lineHeight: '30px', // tier A: cap height 16 px or more on 720
    textTransform: 'uppercase', whiteSpace: 'nowrap'}}>{text}</div>;
};

// A layer like any other: React.FC<{clock: number}>, placed with spans, a pure function of the frame.
export const ProvenanceLabels: React.FC<{clock: number}> = ({clock}) => <>
  {runs.map((run) => <FilmSpan key={run.filmIn} name={'label ' + run.text} filmIn={run.filmIn} filmOut={run.filmOut} clock={clock}>
    <Label text={run.text}/>
  </FilmSpan>)}
</>;

// For a checker or a test: the film ranges that carry an on-screen label.
export const labelRuns = runs;
