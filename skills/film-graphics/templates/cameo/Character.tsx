import React from 'react';

// A cameo character drawn entirely in SVG: an original, toy-like figure (see references/cameos.md).
// Replace the body with your own design; keep the pose system, the light and the feet-point placement.
//
// Geometry is in units (u): the character lives in a 100 u wide box and stands on its feet at FEET.
// `x`, `y` (the parent's pixels, usually plate pixels inside PlateSpace) is where the feet stand; `w` is the width
// of the 100 u box in the same pixels. Placing by the feet makes it stand on surfaces (a sill, a desk, a tile).
//
// Rules this file keeps: shapes only (no image, no traced artwork, no logo, no name or brand on it), no care tag or
// label (reads as merchandise), a contact shadow, never glows.

export type Eyes = 'open' | 'happy' | 'closed';
export type Mouth = 'smile' | 'open' | 'none';
export type Pose = {
  lift: number;    // u off the ground (a hop)
  squash: number;  // > 0 squashed (shorter, wider), < 0 stretched; about the feet
  tilt: number;    // degrees, clockwise, about the feet
  nod: number;     // 0..1: the face dips
  lookX: number;   // -1 (our left) .. 1
  lookY: number;   // -1 up .. 1 down
  blink: number;   // 0 open .. 1 shut (eyes: 'open' only)
  eyes: Eyes;
  mouth: Mouth;
  armL: number;    // degrees raised from level: -12 rests, 60 is a wave
  armR: number;
  tuck: number;    // 0..1: legs pulled up in the air
  sign: number;    // 0..1: the sign it holds in its right arm (0: none)
};

export const REST: Pose = {lift: 0, squash: 0, tilt: 0, nod: 0, lookX: 0, lookY: 0, blink: 0, eyes: 'open',
  mouth: 'smile', armL: -12, armR: -12, tuck: 0, sign: 0};

// Named poses; motion is blending between them on the film clock. The bench draws each one.
export const POSES = {
  sit: REST,
  peek: {...REST, lookX: -0.8, lookY: -0.2, tilt: 3},
  look: {...REST, lookX: 0.7, lookY: -0.6},
  nod: {...REST, nod: 1, squash: 0.05, eyes: 'happy'},
  sign: {...REST, armR: 46, armL: 8, sign: 1, eyes: 'happy'},
  hop: {...REST, lift: 16, squash: -0.08, tuck: 1, armL: 28, armR: 28, mouth: 'open'},
  land: {...REST, squash: 0.16, armL: 4, armR: 4, eyes: 'happy'},
  waveA: {...REST, armR: 70, armL: 0, tilt: 4, eyes: 'happy', mouth: 'open'},
  waveB: {...REST, armR: 18, armL: 0, tilt: -3, eyes: 'happy', mouth: 'open'},
  cozy: {...REST, squash: 0.04, eyes: 'closed', armL: -18, armR: -18},
  calm: {...REST, squash: 0.03, eyes: 'happy', armL: -16, armR: -16},
} as const satisfies Record<string, Pose>;

const mix = (a: number, b: number, t: number) => a + (b - a) * t;
// Numbers blend; eyes and mouth switch at the half.
export const blend = (a: Pose, b: Pose, t: number): Pose => ({
  lift: mix(a.lift, b.lift, t), squash: mix(a.squash, b.squash, t), tilt: mix(a.tilt, b.tilt, t), nod: mix(a.nod, b.nod, t),
  lookX: mix(a.lookX, b.lookX, t), lookY: mix(a.lookY, b.lookY, t), blink: mix(a.blink, b.blink, t),
  eyes: t < 0.5 ? a.eyes : b.eyes, mouth: t < 0.5 ? a.mouth : b.mouth,
  armL: mix(a.armL, b.armL, t), armR: mix(a.armR, b.armR, t), tuck: mix(a.tuck, b.tuck, t), sign: mix(a.sign, b.sign, t),
});

// The shot lights it: it is laid over a photograph, so it takes the shot's level and never glows.
export type Light = {
  brightness?: number; // 1 as drawn; 0.8-0.9 at night
  saturate?: number;
  blur?: number;       // parent px (0.45-0.6 plate px matches a soft plate)
  rim?: {color: string; side: 'left' | 'right'; amount: number}; // a real source in the shot: a lamp, a phone
};

// Palette: change it. Keep a light top, a mid and a darker base for a soft, plush read.
const C = {top: '#F28C5E', mid: '#E2784C', low: '#C8643E', seam: '#A9502F', edge: '#B85C3C',
  eye: '#2B1912', cheek: '#F6A39A', card: '#F6F2E8', stick: '#C9A77C', ink: '#1E7356'};

const VB = {x: -44, y: -58, w: 188, h: 140} as const; // room for a raised sign and a hop
const FEET = {x: 50, y: 76} as const;

const Eye: React.FC<{cx: number; cy: number; kind: Eyes; blink: number}> = ({cx, cy, kind, blink}) => {
  if (kind === 'happy') return <path d={`M ${cx - 4.6} ${cy + 1.6} Q ${cx} ${cy - 5.4} ${cx + 4.6} ${cy + 1.6}`} fill="none"
    stroke={C.eye} strokeWidth={2.3} strokeLinecap="round"/>;
  if (kind === 'closed') return <path d={`M ${cx - 4.4} ${cy - 0.4} Q ${cx} ${cy + 3.6} ${cx + 4.4} ${cy - 0.4}`} fill="none"
    stroke={C.eye} strokeWidth={2.1} strokeLinecap="round"/>;
  const open = Math.max(0.12, 1 - blink);
  return <g transform={`translate(${cx} ${cy}) scale(1 ${open})`}>
    <ellipse rx={4.3} ry={5.7} fill={C.eye}/>
    {open > 0.6 && <circle cx={-1.4} cy={-2.1} r={1.5} fill="#fff" opacity={0.92}/>}
  </g>;
};

export const Character: React.FC<{
  x: number; y: number; w: number;
  pose?: Pose; light?: Light;
  shadow?: number;   // 0..1 contact shadow
  opacity?: number;  // e.g. the film's own end fade
  scale?: number;    // a pop-in, about the feet
  signText?: string; // what the sign says: echo the film's own stamp or word
  signFont?: string; // the film's own type voice
  mirror?: boolean;  // flip the body; the sign's letters still read
}> = ({x, y, w, pose = REST, light, shadow = 0.5, opacity = 1, scale = 1, signText = 'OK', signFont = 'monospace', mirror = false}) => {
  const id = React.useId().replace(/[^a-zA-Z0-9]/g, '');
  const p = pose;
  const sx = 1 + p.squash * 0.6, sy = 1 - p.squash;
  const fx = p.lookX * 1.6, fy = p.lookY * 1.2 + p.nod * 4.2;
  const legH = 20 - 7 * p.tuck;
  const air = Math.min(1, p.lift / 30);
  const filter = [light?.brightness !== undefined ? `brightness(${light.brightness})` : '',
    light?.saturate !== undefined ? `saturate(${light.saturate})` : '', light?.blur ? `blur(${light.blur}px)` : ''].join(' ').trim();
  const arm = (side: -1 | 1, raise: number) => {
    const px = side < 0 ? 10 : 90, py = 38, len = 20;
    return <g transform={`rotate(${side < 0 ? raise : -raise} ${px} ${py})`}>
      <rect x={side < 0 ? px - len + 3 : px - 3} y={py - 7} width={len} height={14} rx={7} fill={C.mid} stroke={C.edge} strokeWidth={0.8}/>
    </g>;
  };
  // The sign: a card on a stick in the right arm, letters about 13.5 u cap height (size w so they are >= ~28 px at 1080p).
  const a = p.armR * Math.PI / 180;
  const sign = p.sign > 0.02 && <g transform={`translate(${90 + 15 * Math.cos(a)} ${38 - 15 * Math.sin(a)}) rotate(${10 + (p.armR - 46) * 0.5}) scale(${Math.min(1, p.sign * 1.15)})`}
    opacity={Math.min(1, p.sign * 2)}>
    <rect x={-1.2} y={-30} width={2.4} height={30} rx={1} fill={C.stick}/>
    <g transform={`translate(0 -38) rotate(-8)${mirror ? ' scale(-1 1)' : ''}`}>
      <rect x={-26} y={-12} width={52} height={24} rx={3} fill={C.card} stroke={C.ink} strokeWidth={1.4}/>
      <text x={0} y={6.5} textAnchor="middle" fontFamily={signFont} fontWeight={700} fontSize={19} fill={C.ink}>{signText}</text>
    </g>
  </g>;
  const k = w / 100;
  return <div style={{position: 'absolute', left: x - (FEET.x - VB.x) * k, top: y - (FEET.y - VB.y) * k, width: VB.w * k, height: VB.h * k,
    opacity, filter: filter || undefined, pointerEvents: 'none'}}>
    <svg viewBox={`${VB.x} ${VB.y} ${VB.w} ${VB.h}`} width="100%" height="100%" overflow="visible">
      <defs>
        <linearGradient id={`${id}body`} x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={C.top}/><stop offset="0.55" stopColor={C.mid}/><stop offset="1" stopColor={C.low}/>
        </linearGradient>
        <linearGradient id={`${id}rim`} x1={light?.rim?.side === 'left' ? '0' : '1'} y1="0.3" x2={light?.rim?.side === 'left' ? '1' : '0'} y2="0.6">
          <stop offset="0" stopColor={light?.rim?.color ?? '#fff'} stopOpacity={light?.rim?.amount ?? 0}/>
          <stop offset="0.38" stopColor={light?.rim?.color ?? '#fff'} stopOpacity="0"/>
        </linearGradient>
        <filter id={`${id}nap`}><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={3}/>
          <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.09 0"/><feComposite in2="SourceGraphic" operator="in"/></filter>
      </defs>
      {shadow > 0 && <ellipse cx={FEET.x} cy={FEET.y + 1} rx={34 * (1 - 0.35 * air)} ry={4 * (1 - 0.35 * air)} fill="#000" opacity={shadow * 0.35 * (1 - 0.5 * air)}/>}
      <g transform={`translate(${FEET.x} ${FEET.y}) translate(0 ${-p.lift}) scale(${scale}) rotate(${p.tilt}) scale(${sx} ${sy})${mirror ? ' scale(-1 1)' : ''} translate(${-FEET.x} ${-FEET.y})`}>
        {[22, 37, 57, 72].map((lx) => <rect key={lx} x={lx - 5} y={76 - legH} width={10} height={legH} rx={4.5} fill={C.low} stroke={C.edge} strokeWidth={0.7}/>)}
        {arm(-1, p.armL)}
        <g transform={`translate(0 ${p.nod * 1.5})`}>
          <rect x={12} y={10} width={76} height={52} rx={15} fill={`url(#${id}body)`} stroke={C.edge} strokeWidth={0.9}/>
          <rect x={12} y={10} width={76} height={52} rx={15} fill="#fff" filter={`url(#${id}nap)`}/>
          <rect x={16} y={14} width={68} height={44} rx={12} fill="none" stroke={C.seam} strokeWidth={0.7} strokeDasharray="1.8 1.8" opacity={0.6}/>
          {light?.rim && <rect x={12} y={10} width={76} height={52} rx={15} fill={`url(#${id}rim)`} style={{mixBlendMode: 'screen'}}/>}
          <g transform={`translate(${fx} ${fy})`}>
            <ellipse cx={27} cy={41} rx={5} ry={3} fill={C.cheek} opacity={0.75}/><ellipse cx={73} cy={41} rx={5} ry={3} fill={C.cheek} opacity={0.75}/>
            <Eye cx={35} cy={31} kind={p.eyes} blink={p.blink}/><Eye cx={65} cy={31} kind={p.eyes} blink={p.blink}/>
            {p.mouth === 'smile' && <path d="M 46 40 Q 50 43.5 54 40" fill="none" stroke={C.eye} strokeWidth={1.6} strokeLinecap="round"/>}
            {p.mouth === 'open' && <path d="M 46 39.5 Q 50 46 54 39.5 Z" fill={C.eye}/>}
          </g>
        </g>
        {arm(1, p.armR)}
        {sign}
      </g>
    </svg>
  </div>;
};
