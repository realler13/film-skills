// layer.entry.tsx: a dev bench for ONE layer. Copy to src/vfx/dev/<layer>.entry.tsx, one per layer, so that
// another author's half-written file can never break your bundle.
//
// It registers one composition, `Dev`, at canvas size and film length, drawing only this layer inside
// <PlateSpace> on a transparent canvas with clock={0}. Frame N here is film frame N, so a still from it can be
// laid over the delivered picture:
//
//   BASE_FRAMES="$SCRATCH/base-v01-frames" bash "$GRAPHICS/scripts/preview.sh" 11-cut/motion/out/layer 96-120 --entry=src/vfx/dev/layer.entry.tsx --id=Dev
//
// (For a layer keyed to one shot's own frames, make the bench as long as the shot and underlay the plate with
// <OffthreadVideo muted src={staticFile('plates/shot-07.mp4')}/>; say in this header what frame 0 is.)
import React from 'react';
import {AbsoluteFill, Composition, registerRoot} from 'remotion';
import {CANVAS_H, CANVAS_W, FILM_FRAMES, FPS} from '../film';
import {loadVfxFonts} from '../fonts';
import {PlateSpace} from '../PlateSpace';
import {ProvenanceLabels} from '../labels/ProvenanceLabels';   // EDIT: your layer

loadVfxFonts();

// Props are the bench's switches: --props='{"on":false}' renders the canvas without the layer (a before/after pair).
const Dev: React.FC<{on?: boolean}> = ({on = true}) => <AbsoluteFill>
  <PlateSpace>
    {on && <ProvenanceLabels clock={0}/>}
  </PlateSpace>
</AbsoluteFill>;

registerRoot(() => <Composition id="Dev" component={Dev} defaultProps={{on: true}}
  width={CANVAS_W} height={CANVAS_H} fps={FPS} durationInFrames={FILM_FRAMES}/>);
