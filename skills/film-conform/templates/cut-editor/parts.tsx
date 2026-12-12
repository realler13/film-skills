// The pieces every generated edit (<piece>/edits/*.tsx, written by film-conform's scripts/edl_to_remotion.py) is made of.
// Copy this folder (parts.tsx, index.ts) to src/pieces/cut-editor/ of a Remotion project; needs remotion and zod.
// Media is read from public/cut-editor/<repo path>: folder symlinks made by edl_to_remotion.py (never copies).
import React, {createContext, useContext} from 'react';
import {AbsoluteFill, Html5Audio, Internals, OffthreadVideo, Sequence, staticFile} from 'remotion';
import {z} from 'zod';

const media = (repoPath: string) => staticFile('cut-editor/' + repoPath);

// The composition's props, edited in Studio's props panel (save button writes them into Root.tsx). Display only:
// no prop here changes timing, and the EDL round trip ignores them.
export const cutSchema = z.object({
  showLabels: z.boolean(),
});
export type CutProps = z.infer<typeof cutSchema>;

export const LabelsContext = createContext(false);

// The enclosing segment <Sequence>'s live timing in film frames (after any Studio drag or trim). Remotion 4.0.545
// SequenceContext: absoluteFrom = from - trimBefore / rate, cumulatedNegativeFrom = -trimBefore,
// durationInFrames = trimBefore + visible frames * rate.
const useSegmentTiming = () => {
  const ctx = useContext(Internals.SequenceContext);
  if (!ctx) return null;
  const rate = ctx.playbackRate;
  const inF = Math.round(ctx.absoluteFrom - ctx.cumulatedNegativeFrom / rate);
  const outF = Math.round(ctx.absoluteFrom + ctx.durationInFrames / rate);
  return {inF, outF, rate};
};

const Label: React.FC<{lines: string[]}> = ({lines}) => (
  <div
    style={{
      position: 'absolute',
      left: 12,
      top: 10,
      padding: '3px 6px',
      font: '17px/1.3 "Liberation Sans", Arial, sans-serif',
      color: '#fff',
      background: 'rgba(0,0,0,0.45)',
      whiteSpace: 'pre',
    }}
  >
    {lines.map((l, i) => (
      <div key={i}>{l}</div>
    ))}
  </div>
);

// The segment label: line 1 is built here from the live timing, the rest
// (take, supplier, line 2) is fixed per segment and written by edl_to_remotion.py.
const SegmentLabel: React.FC<{shot: string; role: string; take?: string; supplier?: string; line2?: string}> = ({
  shot,
  role,
  take,
  supplier,
  line2,
}) => {
  const show = useContext(LabelsContext);
  const t = useSegmentTiming();
  if (!show) return null;
  if (!supplier) return <Label lines={[`${shot} · black`]} />;
  const range = t ? ` · f${t.inF}-${t.outF - 1}` : '';
  const speed = t ? ` · ${String(Number(t.rate.toFixed(6)))}x` : '';
  return <Label lines={[`${shot} · ${role} · ${take} · ${supplier}${speed}${range}`, line2 ?? '']} />;
};

// One EDL segment's picture: the source plays from the enclosing <Sequence>'s trimBefore at its playbackRate.
export const Clip: React.FC<{src: string; shot: string; role: string; take: string; supplier: string; line2: string}> = ({
  src,
  ...label
}) => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <OffthreadVideo src={media(src)} muted style={{width: '100%', height: '100%', objectFit: 'cover'}} />
    <SegmentLabel {...label} />
  </AbsoluteFill>
);

export const Black: React.FC<{shot: string; role: string}> = ({shot, role}) => (
  <AbsoluteFill style={{backgroundColor: 'black'}}>
    <SegmentLabel shot={shot} role={role} />
  </AbsoluteFill>
);

// The master WAV, the film's clock: frame 0 = sample 0, never trimmed or moved. Its timing props are constants,
// not literals, so the Studio timeline cannot drag or trim it.
const MASTER_FROM = 0;
const MASTER_RATE = 1;
export const Master: React.FC<{src: string}> = ({src}) => (
  <Sequence name="master WAV (locked)" from={MASTER_FROM} playbackRate={MASTER_RATE}>
    <Html5Audio src={media(src)} />
  </Sequence>
);
