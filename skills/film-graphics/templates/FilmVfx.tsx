// FilmVfx.tsx: the one file that mounts the layers (the integrator's file), and the graphics-only composition
// the export renders. Copy to src/vfx/FilmVfx.tsx; register <VfxCompositions/> from the project's root.
//
// One component, several compositions, switched by props: a lighter cut is a set of props, never a fork.
// Every layer is a boolean prop, on by default, so --props='{"labels":false}' drops one for a single render.
import React from 'react';
import {AbsoluteFill, Composition} from 'remotion';
import {CANVAS_H, CANVAS_W, FILM_FRAMES, FPS} from './film';
import {loadVfxFonts} from './fonts';
import {PlateSpace} from './PlateSpace';
import {ProvenanceLabels} from './labels/ProvenanceLabels';

loadVfxFonts();

// EDIT: one switch per layer (booleans, default true), plus any level switches ("full" | "lite").
export type VfxSwitches = {labels?: boolean};

// Order is paint order, bottom to top. All layers share this one PlateSpace, so they share the picture's
// coordinates. The film clock starts at this component's frame 0, hence clock={0}; a layer mounted inside a
// <Sequence from={K}> gets clock={K}.
export const FilmVfx: React.FC<VfxSwitches> = ({labels = true}) => <AbsoluteFill>
  <PlateSpace>
    {/* screens that replace picture (opaque) go first, then tracked marks, then words, then titles and labels */}
    {labels && <ProvenanceLabels clock={0}/>}
  </PlateSpace>
</AbsoluteFill>;

// The graphics alone on a transparent canvas, without audio: what export-cut.sh renders (ID=FilmVfx).
// The lighter cut is the same component with other default props.
export const VfxCompositions: React.FC = () => <>
  <Composition id="FilmVfx" component={FilmVfx} defaultProps={{labels: true}}
    width={CANVAS_W} height={CANVAS_H} fps={FPS} durationInFrames={FILM_FRAMES}/>
</>;
