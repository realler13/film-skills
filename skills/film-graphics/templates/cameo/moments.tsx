import React from 'react';
import {Character, POSES, REST, blend, type Light, type Pose} from './Character';

type BoxTrack = {filmIn: number; filmOut: number; boxes: readonly (readonly number[])[]};
type CameoInputs = {
  BEATS: readonly number[];
  FACE_MARGIN: number;
  rootFade: (frame: number) => number;
  getTrack: (id: string) => BoxTrack | undefined;
};

// The cameo's appearances, on the film clock (film frames, exclusive out points), drawn in plate pixels inside
// PlateSpace. Every move lands on a beat of BEATS. Record the reason for each placement in the film’s cameo note.
//
//   <PlateSpace><Cameo f={filmFrame}/></PlateSpace>   (two-pass film: draw it in the over pass only, architecture.md section 8)

// ── RETIME HERE ── a moment that answers another graphic is keyed to that graphic's numbers, in one line.
export const ANSWER = {in: 512, len: 16} as const; // e.g. the frame a stamp lands and how long it stays

export type Moment = {id: string; shot: string; in: number; out: number; beats: number[]; w: number; what: string};
export const MOMENTS: readonly Moment[] = [
  {id: 'peek', shot: '02', in: 55, out: 111, beats: [5, 6, 7, 8], w: 184,
    what: 'rises over the frame bottom into the lamp light, looks in, bobs, ducks after the bar'},
  {id: 'nod', shot: '33', in: 1448, out: 1544, beats: [128, 129, 130, 131, 132, 133, 134, 135], w: 144,
    what: 'sits on the desk and nods on every beat'},
  {id: 'wave', shot: '70', in: 3517, out: 3624, beats: [311, 312, 316], w: 208,
    what: 'hops in, waves for a bar, settles down to stay as the picture fades'},
];
const moment = (id: string) => MOMENTS.find((m) => m.id === id)!;

// ── motion helpers: everything peaks or lands ON the beat ──
export const clamp01 = (v: number) => Math.max(0, Math.min(1, v));
export const ramp = (f: number, a: number, b: number) => clamp01((f - a) / Math.max(1e-6, b - a));
export const outCubic = (t: number) => 1 - Math.pow(1 - clamp01(t), 3);
export const inOut = (t: number) => { const c = clamp01(t); return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2; };
export const outBack = (t: number) => { const c = clamp01(t), s = 1.9; return 1 + (s + 1) * Math.pow(c - 1, 3) + s * Math.pow(c - 1, 2); };
// A hit that peaks ON beat time t: up over `attack` frames before, back over `decay` after.
export const hit = (f: number, t: number, attack = 2.5, decay = 7) =>
  f < t - attack || f >= t + decay ? 0 : f < t ? inOut((f - (t - attack)) / attack) : 1 - outCubic((f - t) / decay);
// A hop that LANDS on beat t, having left `air` frames before: a 0..1 arc, then the squash after landing.
export const hopTo = (f: number, t: number, air = 6) => {
  const u = (f - (t - air)) / air;
  return {up: u <= 0 || u >= 1 ? 0 : 4 * u * (1 - u), land: f < t ? 0 : 1 - outCubic((f - t) / 5)};
};
export const blinkAt = (f: number, at: number) => (f < at || f >= at + 4 ? 0 : Math.sin(Math.PI * (f - at) / 4));

// Bind once in the film’s mount. Use the same measured inputs for the checker and the layer.
export function createCameo({BEATS, FACE_MARGIN, rootFade, getTrack}: CameoInputs) {
  const beat = (i: number) => BEATS[i];

  type Drawn = {x: number; y: number; w: number; pose: Pose; light: Light; shadow: number; opacity?: number; scale?: number; mirror?: boolean};

  // 1. A peek over the frame's bottom edge: no track needed when the shot pushes in.
  const peek = (f: number): Drawn => {
    const m = moment('peek');
    const up = outBack(ramp(f, m.in, m.in + 7)) * (1 - inOut(ramp(f, beat(8) + 2, m.out - 1)));
    const bob = Math.max(hit(f, beat(5), 2, 6), hit(f, beat(7), 2, 6));
    const reveal = 50 * up + 4 * bob; // u above the edge: show the whole face and both arms, not two eyes
    const lookIn = inOut(ramp(f, beat(6) - 2, beat(6) + 2)) * (1 - inOut(ramp(f, beat(7) - 2, beat(7) + 1)));
    const pose: Pose = {...blend(POSES.sit, POSES.peek, lookIn), eyes: hit(f, beat(7), 2, 6) > 0.3 ? 'happy' : 'open', armL: -4, armR: -4};
    return {x: 1076, y: 720 + (66 - reveal) * m.w / 100, w: m.w, pose, shadow: 0,
      light: {brightness: 0.86, blur: 0.5, rim: {color: '#FFB15C', side: 'left', amount: 0.34}}};
  };

  // 2. Nodding along on a surface; the bar starts are deeper, with happy eyes.
  const nod = (f: number): Drawn => {
    const m = moment('nod');
    let n = 0, bar = 0;
    for (const i of m.beats) { const h = hit(f, beat(i)); n = Math.max(n, h); if (i % 4 === 0) bar = Math.max(bar, h); }
    const pose: Pose = {...POSES.look, nod: n, squash: 0.09 * n + 0.05 * bar, lookY: -0.6 + 1.1 * n, eyes: bar > 0.35 ? 'happy' : 'open'};
    return {x: 300, y: 508, w: m.w, pose, shadow: 0.55, light: {brightness: 0.95, blur: 0.45}};
  };

  // 3. The payoff: hops in, waves a bar, settles and stays; fades with the picture through the film's own fade.
  const wave = (f: number): Drawn => {
    const m = moment('wave');
    const b1 = beat(312), stop = beat(316);
    const h = hopTo(f, b1, 10);
    const x = -130 + 430 * ramp(f, m.in, b1);
    const waving = inOut(ramp(f, b1, b1 + 3)) * (1 - inOut(ramp(f, stop - 2, stop + 5)));
    const swing = Math.cos(Math.PI * (f - b1) / ((stop - b1) / 8));
    const settle = inOut(ramp(f, stop, stop + 8));
    let pose = blend(blend(REST, blend(POSES.waveB, POSES.waveA, 0.5 + 0.5 * swing), waving), POSES.cozy, settle);
    pose = {...pose, lift: 60 * h.up / m.w * 100, tuck: h.up, squash: pose.squash + 0.14 * h.land * (1 - waving)};
    return {x, y: 614, w: m.w, pose, shadow: 0.6, opacity: rootFade(f), light: {brightness: 0.84, blur: 0.5}};
  };

  const DRAW: Record<string, (f: number) => Drawn> = {peek, nod, wave};
  const cameoAt = (f: number) => {
    const m = MOMENTS.find((r) => f >= r.in && f < r.out);
    return m ? {...DRAW[m.id](f), moment: m} : null;
  };

  // The layer. `guides` draws what it must keep clear of: the shot's face box grown by FACE_MARGIN (magenta) and the
  // character's bounds (cyan), for the review stills.
  const Cameo: React.FC<{f: number; guides?: boolean}> = ({f, guides = false}) => {
    const d = cameoAt(f);
    if (!d) return null;
    const face = guides ? getTrack(`s${d.moment.shot}-face`) : undefined;
    const fb = face && f >= face.filmIn && f < face.filmOut ? face.boxes[f - face.filmIn] : undefined;
    return <>
      <Character x={d.x} y={d.y} w={d.w} pose={d.pose} light={d.light} shadow={d.shadow} opacity={d.opacity} scale={d.scale} mirror={d.mirror}/>
      {guides && fb && <div style={{position: 'absolute', left: fb[0] - FACE_MARGIN, top: fb[1] - FACE_MARGIN,
        width: fb[2] + 2 * FACE_MARGIN, height: fb[3] + 2 * FACE_MARGIN, border: '1px solid #ff00ff'}}/>}
      {guides && <div style={{position: 'absolute', left: d.x - 0.52 * d.w, top: d.y - (0.66 + d.pose.lift / 100) * d.w,
        width: 1.04 * d.w, height: 0.66 * d.w, border: '1px solid #00e5ff'}}/>}
    </>;
  };
  return {Cameo, cameoAt};
}
