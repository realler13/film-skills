// PlateSpace.tsx: children draw in plate pixels, whatever the composition size. Copy to src/vfx/PlateSpace.tsx.
// (Adapted from film 1's file of the same name.)
import React from 'react';
import {AbsoluteFill, useVideoConfig} from 'remotion';
import {PLATE_H, PLATE_W} from './film';

export const PlateSpace: React.FC<{children: React.ReactNode}> = ({children}) => {
  const {width} = useVideoConfig();
  return <AbsoluteFill style={{pointerEvents: 'none'}}>
    {/* One spare pixel each way: at a fractional render scale (2/3, say) the last output column would
        otherwise be only partly covered. */}
    <div style={{position: 'absolute', left: 0, top: 0, width: PLATE_W + 1, height: PLATE_H + 1,
      transform: `scale(${width / PLATE_W})`, transformOrigin: '0 0', overflow: 'hidden'}}>{children}</div>
  </AbsoluteFill>;
};
