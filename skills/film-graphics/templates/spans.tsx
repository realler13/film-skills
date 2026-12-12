// spans.tsx: how a layer places itself in time. Copy to src/vfx/spans.tsx and point the import at the shot data.
// (Adapted from film 1's FilmSpan and ShotSpan.)
import React from 'react';
import {Sequence} from 'remotion';
// EDIT: the shot data, one row per shot with an id and a film range. Here it is the shot file of the
// film-director skill, 06-production/shots.json in film-project's layout (startFrame and endFrame, zero-based,
// endFrame exclusive, on the film clock). If your edit lives in another file, GENERATE a shot map from it into
// src/vfx/data/shot-map.json and import that: never keep a hand-typed copy (film 1 did, and moving a shot in the
// edit then moved the picture but not the graphics).
import shotData from '../../06-production/shots.json';

type ShotRow = {id: string; startFrame: number; endFrame: number};
const rows = shotData.shots as unknown as ShotRow[];

export const shotRange = (shot: string): {filmIn: number; filmOut: number} => {
  const found = rows.find((s) => s.id === shot);
  if (!found) throw new Error('Unknown shot ' + shot);
  return {filmIn: found.startFrame, filmOut: found.endFrame};
};
// The shot on screen at a film frame, or undefined outside every shot.
export const shotAt = (filmFrame: number) => rows.find((s) => filmFrame >= s.startFrame && filmFrame < s.endFrame)?.id;

// A named timeline track over [filmIn, filmOut). `clock` is the film frame at which the parent's frame 0
// falls: 0 when the layer is mounted at the root of a film-clock composition, the sequence's start when it is
// mounted inside a Sequence. Inside the span, useCurrentFrame() counts from filmIn.
export const FilmSpan: React.FC<{name: string; filmIn: number; filmOut: number; clock: number; children: React.ReactNode}> =
  ({name, filmIn, filmOut, clock, children}) =>
    <Sequence name={name} from={filmIn - clock} durationInFrames={filmOut - filmIn} layout="none">{children}</Sequence>;

// The same over one shot: inside, useCurrentFrame() is the shot-local frame.
export const ShotSpan: React.FC<{name: string; shot: string; clock: number; children: React.ReactNode}> =
  ({name, shot, clock, children}) => {
    const {filmIn, filmOut} = shotRange(shot);
    return <FilmSpan name={name} filmIn={filmIn} filmOut={filmOut} clock={clock}>{children}</FilmSpan>;
  };
