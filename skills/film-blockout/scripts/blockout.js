// film-blockout: builds a grey-box location from its scene (06-production/blockouts/<L##>/<L##>.json for the
// geometry, cameras.json for the shots; merge() joins them), draws the plan view (SVG), renders a shot camera
// with three.js and states the layout in words. Shared by viewer.html (headless renders), render.mjs and the
// review page (review/app.js). Schema: references/schema.md of the film-blockout skill.
// World axes: x east, y north, z up, metres. Compass angles: 0 north, 90 east, 180 south, 270 west.
// Adapted from the location blockout of film 7, 30 Nov 2026. three.js r187, vendored and hash-checked.
import * as THREE from './vendor/three-0.187.0/three.module.js';

THREE.Object3D.DEFAULT_UP.set(0, 0, 1);

const RAD = Math.PI / 180;
export const SENSOR_W = 36; // mm, the 16:9 frame uses the full 36 mm width of a 36 x 24 sensor
export const FRAME_H = 36 * 9 / 16; // 20.25 mm
export const hfov = (f) => 2 * Math.atan(SENSOR_W / 2 / f) / RAD;
export const vfov = (f) => 2 * Math.atan(FRAME_H / 2 / f) / RAD;
export const dirOf = (deg) => [Math.sin(deg * RAD), Math.cos(deg * RAD)];
export const compassOf = (dx, dy) => ((Math.atan2(dx, dy) / RAD) + 360) % 360;
const f2 = (v) => (Math.round(v * 100) / 100).toFixed(2);

export const MAT = {
  wall: '#d9d6cf', tile: '#d4d2cc', floor: '#8d8f90', ceiling: '#ecebe6', wood: '#c8a46e', honey: '#c98a3c',
  steel: '#9ba1a6', graphite: '#4a4e53', black: '#1d1f22', glass: '#a9cbe0', screen: '#2d3436', white: '#f2f1ec',
  beige: '#d7cdb2', paper: '#f4f1e8', red: '#b8312f', light: '#fffbe8', ivory: '#ece3cc', silver: '#c9ccce',
  person: '#b9a795', personSkin: '#c9a58a', kraft: '#b08d5f', green: '#5d8a5a', orange: '#e08a2c', radiator: '#f4f4f0',
};
const col = (c) => (c && c.startsWith('#') ? c : MAT[c] || MAT.wall);

// ---------- scene preparation ----------
// The split form keeps geometry and shots in two files; the page and the renderer work on one merged scene.
// A one-file scene (shots inside, as film 7 kept them) passes through unchanged.
export function merge(geometry, cameras) {
  if (!cameras) return geometry;
  const s = { ...geometry, shots: cameras.shots || [] };
  if (!s.set) s.set = geometry.location || cameras.location;
  return s;
}
export function prepare(scene, shotId) {
  const s = structuredClone(scene);
  const shot = shotId ? s.shots.find((x) => x.id === shotId) : null;
  if (shotId && !shot) throw new Error('no shot ' + shotId + ' in ' + s.set);
  const over = {};
  const setup = shot && shot.setup && s.setups && s.setups[shot.setup];
  if (setup && setup.props) Object.assign(over, structuredClone(setup.props));
  if (shot && shot.props) for (const [k, v] of Object.entries(shot.props)) over[k] = { ...(over[k] || {}), ...v };
  const apply = (o) => (over[o.id] ? Object.assign(o, over[o.id]) : o);
  for (const r of s.rooms) for (const op of r.openings || []) apply(op);
  s.objects = (s.objects || []).map(apply).filter((o) => {
    if (o.hidden) return false;
    if (o.only && !(shot && o.only.includes(shot.id))) return false;
    return true;
  });
  s.people = shot ? shot.people || [] : [];
  s.shot = shot;
  return s;
}

// ---------- three.js scene ----------
const matCache = new Map();
function material(c, opts = {}) {
  const key = c + JSON.stringify(opts);
  if (matCache.has(key)) return matCache.get(key);
  let m;
  if (opts.glass) m = new THREE.MeshLambertMaterial({ color: col(c), transparent: true, opacity: 0.16, depthWrite: false, side: THREE.DoubleSide });
  else if (opts.emissive) m = new THREE.MeshBasicMaterial({ color: col(c) });
  else m = new THREE.MeshLambertMaterial({ color: col(c) });
  matCache.set(key, m);
  return m;
}
const edgeMat = new THREE.LineBasicMaterial({ color: 0x202426, transparent: true, opacity: 0.35 });

function mesh(geo, c, opts = {}) {
  const m = new THREE.Mesh(geo, material(c, opts));
  m.castShadow = !opts.glass && !opts.emissive && !opts.noShadow;
  m.receiveShadow = !opts.emissive;
  if (!opts.noEdges && !opts.glass) m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo, 30), edgeMat));
  return m;
}
// box with its base centre at the origin
function boxAt(sx, sy, sz, c, opts) {
  const g = new THREE.BoxGeometry(Math.max(sx, 0.002), Math.max(sy, 0.002), Math.max(sz, 0.002));
  g.translate(0, 0, sz / 2);
  return mesh(g, c, opts);
}
function cylAt(d, h, c, opts) {
  const g = new THREE.CylinderGeometry(d / 2, d / 2, h, 20);
  g.rotateX(Math.PI / 2);
  g.translate(0, 0, h / 2);
  return mesh(g, c, opts);
}
function domeAt(d, h, c, opts) {
  const g = new THREE.SphereGeometry(d / 2, 18, 10, 0, Math.PI * 2, 0, Math.PI / 2);
  g.rotateX(Math.PI / 2);
  g.scale(1, 1, h / (d / 2));
  return mesh(g, c, opts);
}
function place(o3, [x, y, z], yaw = 0) {
  o3.position.set(x, y, z || 0);
  o3.rotation.z = -yaw * RAD;
  return o3;
}

function wallBox(side, room, a, b, z0, z1, t, c) {
  if (b - a < 0.001 || z1 - z0 < 0.001) return null;
  const [x0, x1] = room.x, [y0, y1] = room.y;
  let m;
  if (side === 'N' || side === 'S') {
    m = boxAt(b - a, t, z1 - z0, c);
    m.position.set((a + b) / 2, side === 'N' ? y1 + t / 2 : y0 - t / 2, z0);
  } else {
    m = boxAt(t, b - a, z1 - z0, c);
    m.position.set(side === 'E' ? x1 + t / 2 : x0 - t / 2, (a + b) / 2, z0);
  }
  return m;
}
// local frame of a wall side: u along the wall, n into the room
function sideFrame(side, room) {
  const [x0, x1] = room.x, [y0, y1] = room.y;
  if (side === 'N') return { p: (u) => [u, y1], n: [0, -1], yawIn: 180 };
  if (side === 'S') return { p: (u) => [u, y0], n: [0, 1], yawIn: 0 };
  if (side === 'E') return { p: (u) => [x1, u], n: [-1, 0], yawIn: 270 };
  return { p: (u) => [x0, u], n: [1, 0], yawIn: 90 };
}

function buildOpening(group, op, room, side, t) {
  const fr = sideFrame(side, room);
  const along = side === 'N' || side === 'S';
  const w = op.to - op.from, mid = (op.from + op.to) / 2;
  const [lo, hi] = op.z;
  const [cx, cy] = fr.p(mid);
  const g = new THREE.Group();
  // local group: x along wall (from -> to), y into room, z up
  g.position.set(cx, cy, 0);
  if (along) g.rotation.z = side === 'N' ? 0 : 0; else g.rotation.z = Math.PI / 2;
  const inward = side === 'N' || side === 'W' ? -1 : 1; // local y sign pointing into the room (E/W groups are turned 90 degrees)
  const L = (x, y, z) => new THREE.Vector3(x, y * inward, z);
  const add = (m, x, y, z) => { m.position.copy(L(x, y, z)); g.add(m); return m; };
  const frameC = op.frame || (op.kind === 'window' ? 'white' : op.kind === 'glass' ? 'black' : 'steel');
  if (op.kind === 'door' || op.kind === 'doubledoor') {
    const cas = op.casing ?? 0.08;
    const casC = op.casingColor || op.color || 'honey';
    add(boxAt(cas, 0.03, hi + cas, casC), -w / 2 - cas / 2, 0.015, 0);
    add(boxAt(cas, 0.03, hi + cas, casC), w / 2 + cas / 2, 0.015, 0);
    add(boxAt(w + 2 * cas, 0.03, cas, casC), 0, 0.015, hi);
    const leaves = op.kind === 'doubledoor' ? [[-w / 2, w / 2, 'from'], [w / 2, w / 2, 'to']] : [[op.hinge === 'to' ? w / 2 : -w / 2, w, op.hinge || 'from']];
    for (const [hx, lw, hinge] of leaves) {
      const sgn = hinge === 'to' ? -1 : 1;
      const pivot = new THREE.Group();
      pivot.position.copy(L(hx, 0, 0));
      const leaf = boxAt(lw, 0.04, hi - lo, op.color || 'honey');
      leaf.position.set((sgn * lw) / 2, 0, lo);
      pivot.add(leaf);
      if (op.vision) {
        const vp = boxAt(0.12, 0.045, 0.6, 'glass', { glass: false });
        vp.material = material('#7f98a6');
        vp.position.set(sgn * lw * 0.5, 0, 1.25);
        pivot.add(vp);
      }
      if (op.lever !== false && op.kind === 'door') {
        const lv = boxAt(0.12, 0.05, 0.025, 'silver');
        lv.position.set(sgn * (lw - 0.08) - sgn * 0.04, 0.03 * inward, op.leverZ ?? 0.98);
        pivot.add(lv);
      }
      if (op.kind === 'doubledoor') {
        const pb = boxAt(0.04, 0.05, 0.3, 'silver');
        pb.position.set(sgn * (lw - 0.12), 0.03 * inward, 1.0);
        pivot.add(pb);
      }
      pivot.rotation.z = (op.open || 0) * RAD * sgn * inward;
      g.add(pivot);
    }
  } else if (op.kind === 'window') {
    const fw = 0.06;
    add(boxAt(w, 0.07, fw, frameC), 0, 0, lo);
    add(boxAt(w, 0.07, fw, frameC), 0, 0, hi - fw);
    add(boxAt(fw, 0.07, hi - lo, frameC), -w / 2 + fw / 2, 0, lo);
    add(boxAt(fw, 0.07, hi - lo, frameC), w / 2 - fw / 2, 0, lo);
    add(boxAt(w, 0.05, 0.04, frameC), 0, 0, lo + (hi - lo) * 0.55);
    add(boxAt(w + 0.1, 0.18, 0.03, 'white'), 0, 0.09, lo - 0.03);
    add(boxAt(w - 0.1, 0.01, hi - lo - 0.1, 'glass', { glass: true }), 0, 0, lo + 0.05);
    if (op.blinds) for (let z = hi - 0.1; z > hi - (hi - lo) * (op.blinds === true ? 0.35 : op.blinds); z -= 0.05)
      add(boxAt(w - 0.12, 0.05, 0.012, 'white', { noEdges: true }), 0, 0.06, z);
  } else if (op.kind === 'glass') {
    add(boxAt(w, 0.01, hi - lo, 'glass', { glass: true }), 0, 0, lo);
    const mw = op.mullionWidth ?? 0.06;
    const marks = op.mullions || [];
    for (const u of [op.from, op.to, ...marks]) add(boxAt(mw, 0.08, hi - lo, frameC), u - mid, 0, lo);
    add(boxAt(w, 0.08, 0.06, frameC), 0, 0, lo);
    add(boxAt(w, 0.08, 0.06, frameC), 0, 0, hi - 0.06);
    if (op.transom) add(boxAt(w, 0.08, 0.05, frameC), 0, 0, op.transom);
  } else if (op.kind === 'shutter') {
    const bottom = op.shutterBottom ?? hi;
    add(boxAt(w + 0.2, 0.3, op.housing ?? 0.3, 'steel'), 0, 0.17, hi);
    add(boxAt(0.08, 0.1, hi, 'steel'), -w / 2 - 0.04, 0.05, 0);
    add(boxAt(0.08, 0.1, hi, 'steel'), w / 2 + 0.04, 0.05, 0);
    if (bottom < hi - 0.01) {
      add(boxAt(w, 0.05, hi - bottom, '#8e9499'), 0, 0.05, bottom);
      add(boxAt(w, 0.07, 0.06, '#d8b23a'), 0, 0.05, bottom);
    }
  }
  group.add(g);
}

function buildRoom(group, room, s) {
  const t = room.wallThickness ?? 0.12;
  const h = room.h;
  const [x0, x1] = room.x, [y0, y1] = room.y;
  const fl = boxAt(x1 - x0, y1 - y0, 0.02, room.floor || 'floor', { noEdges: true });
  fl.position.set((x0 + x1) / 2, (y0 + y1) / 2, -0.02);
  group.add(fl);
  if (room.ceiling !== false) {
    const ce = boxAt(x1 - x0 + 2 * t, y1 - y0 + 2 * t, 0.03, room.ceilingColor || 'ceiling', { noEdges: true });
    ce.position.set((x0 + x1) / 2, (y0 + y1) / 2, h);
    ce.castShadow = false;
    group.add(ce);
  }
  for (const side of ['N', 'E', 'S', 'W']) {
    if ((room.omit || []).includes(side)) continue;
    const along = side === 'N' || side === 'S';
    const [a0, a1] = along ? [x0 - t, x1 + t] : [y0, y1];
    const ops = (room.openings || []).filter((o) => o.side === side).sort((p, q) => p.from - q.from);
    let cur = a0;
    const wc = room.walls?.[side] || room.wall || 'wall';
    for (const op of ops) {
      const add = (m) => m && group.add(m);
      add(wallBox(side, room, cur, op.from - (op.kind.includes('door') ? op.casing ?? 0.08 : 0), 0, h, t, wc));
      const ca = op.kind.includes('door') ? op.casing ?? 0.08 : 0;
      const [lo, hi] = op.z;
      add(wallBox(side, room, op.from - ca, op.to + ca, 0, lo, t, wc));
      add(wallBox(side, room, op.from - ca, op.to + ca, hi + (op.kind.includes('door') ? ca : 0), h, t, wc));
      buildOpening(group, op, room, side, t);
      cur = op.to + ca;
    }
    const m = wallBox(side, room, cur, a1, 0, h, t, wc);
    if (m) group.add(m);
    // skirting
    if (room.skirting) {
      const sk = wallBox(side, room, a0, a1, 0, 0.08, 0.01, room.skirting);
      if (sk) {
        const fr = sideFrame(side, room);
        sk.position.x += fr.n[0] * (t / 2 + 0.006);
        sk.position.y += fr.n[1] * (t / 2 + 0.006);
        if (along) sk.position.y -= fr.n[1] * t; else sk.position.x -= fr.n[0] * t;
        group.add(sk);
      }
    }
  }
}

const KIND_PARTS = {
  desk: (o) => {
    const [sx, sy, sz] = o.size;
    const legs = o.legColor || 'steel';
    const p = [{ shape: 'box', at: [0, 0, sz - 0.03], size: [sx, sy, 0.03], color: o.color || 'wood' }];
    if (o.panel) p.push({ shape: 'box', at: [0, 0, 0], size: [sx - 0.02, sy - 0.02, sz - 0.03], color: o.color || 'graphite' });
    else for (const [ix, iy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) p.push({ shape: 'box', at: [ix * (sx / 2 - 0.05), iy * (sy / 2 - 0.05), 0], size: [0.04, 0.04, sz - 0.03], color: legs });
    return p;
  },
  chair: (o) => {
    const c = o.color || 'graphite';
    const seat = o.seat ?? 0.45, back = o.back ?? 0.9;
    return [
      { shape: 'cyl', at: [0, 0, 0], size: [0.5, 0.5, 0.04], color: c },
      { shape: 'cyl', at: [0, 0, 0.04], size: [0.05, 0.05, seat - 0.1], color: 'steel' },
      { shape: 'box', at: [0, 0, seat - 0.07], size: [0.48, 0.46, 0.07], color: c },
      { shape: 'box', at: [0, -0.22, seat], size: [0.44, 0.05, back - seat], color: c },
    ];
  },
  crt: (o) => {
    const [sx, sy, sz] = o.size;
    return [
      { shape: 'box', at: [0, 0, 0], size: [sx * 0.6, sy * 0.6, 0.03], color: o.color || 'beige' },
      { shape: 'box', at: [0, 0, 0.03], size: [sx, sy, sz], color: o.color || 'beige' },
      { shape: 'box', at: [0, sy / 2 + 0.004, (o.screenCentre ?? sz / 2 + 0.1) - 0.135], size: [sx * 0.76, 0.01, 0.27], color: 'screen' },
    ];
  },
  cradle: (o) => {
    const [sx, sy] = o.size;
    const p = [
      { shape: 'box', at: [0, 0, 0.3], size: [sx, sy, 0.62], color: o.color || 'ivory' },
      { shape: 'box', at: [0, 0, 0.92], size: [sx * 0.9, sy * 0.94, 0.16], color: o.color || 'ivory' },
      { shape: 'box', at: [0, 0, 0.14], size: [sx * 0.7, sy * 0.85, 0.16], color: 'steel' },
      { shape: 'box', at: [0, -sy / 2 - 0.12, 0.95], size: [sx * 0.9, 0.04, 0.04], color: 'silver' },
      { shape: 'box', at: [sx * 0.4, -sy / 2 - 0.06, 0.95], size: [0.04, 0.12, 0.04], color: 'silver' },
      { shape: 'box', at: [-sx * 0.4, -sy / 2 - 0.06, 0.95], size: [0.04, 0.12, 0.04], color: 'silver' },
      { shape: 'cyl', at: [0, sy / 2 - 0.12, 1.08], size: [0.03, 0.03, 0.12], color: 'silver' },
      { shape: 'box', at: [0, sy / 2 - 0.12, 1.17], size: [0.2, 0.025, 0.16], color: 'screen', yaw: o.displayYaw ?? 0 },
    ];
    for (const [ix, iy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) p.push({ shape: 'cyl', at: [ix * (sx / 2 - 0.1), iy * (sy / 2 - 0.15), 0], size: [0.15, 0.15, 0.14], color: 'graphite' });
    return p;
  },
  locker: (o) => [{ shape: 'box', at: [0, 0, 0], size: o.size, color: o.color || 'steel' }, { shape: 'box', at: [0.12, o.size[1] / 2 + 0.005, o.size[2] * 0.5], size: [0.02, 0.01, 0.12], color: 'graphite' }],
  radiator: (o) => {
    const [sx, sy, sz] = o.size;
    const p = [];
    for (let x = -sx / 2 + 0.03; x <= sx / 2; x += 0.06) p.push({ shape: 'box', at: [x, 0, 0], size: [0.04, sy, sz], color: 'radiator', noEdges: true });
    p.push({ shape: 'box', at: [0, 0, sz - 0.03], size: [sx, sy, 0.03], color: 'radiator' });
    return p;
  },
};

function buildObject(o) {
  const g = new THREE.Group();
  const parts = o.parts || (KIND_PARTS[o.kind] ? KIND_PARTS[o.kind](o) : [{ shape: o.kind === 'cyl' ? 'cyl' : o.kind === 'dome' ? 'dome' : 'box', at: [0, 0, 0], size: o.size, color: o.color }]);
  const opts = { emissive: o.kind === 'light' || o.emissive, glass: o.glass };
  for (const p of parts) {
    const c = p.color || o.color || 'steel';
    const po = { ...opts, noEdges: p.noEdges };
    const m = p.shape === 'cyl' ? cylAt(p.size[0], p.size[2], c, po) : p.shape === 'dome' ? domeAt(p.size[0], p.size[2], c, po) : boxAt(...p.size, c, po);
    m.position.set(...p.at);
    if (p.yaw) m.rotation.z = -p.yaw * RAD;
    g.add(m);
  }
  return place(g, o.pos, o.yaw || 0);
}

// ---------- mannequin ----------
const ARM = { down: [0, 0], forward: [85, 0], reach: [55, 15], up: [165, 0], bent: [10, 90], runF: [35, 85], runB: [-35, 70], desk: [30, 70], hold: [20, 95], wave: [150, 40], hip: [0, 30], pin: [100, 40] };
export function personParts(p) {
  const h = p.h || 1.7;
  const sw = p.shoulders || h * 0.24;
  const pose = p.pose || 'stand';
  const parts = [];
  const sit = pose === 'sit', crouch = pose === 'crouch';
  const hipZ = sit ? (p.seat ?? 0.46) : crouch ? h * 0.3 : h * 0.5;
  const legLen = h * 0.5;
  // legs
  const legPitch = pose === 'run' || pose === 'walk' ? (pose === 'run' ? 32 : 18) : 0;
  const strideR = (p.stride || 'R') === 'R';
  for (const side of [1, -1]) { // 1 = right
    const x = side * sw * 0.22;
    if (sit || crouch) {
      parts.push({ seg: [[x, 0, hipZ], [x, legLen * 0.48, crouch ? h * 0.32 : hipZ]], r: 0.065 * h / 1.75 });
      parts.push({ seg: [[x, legLen * 0.48, crouch ? h * 0.32 : hipZ], [x, legLen * 0.5, 0.04]], r: 0.055 * h / 1.75 });
    } else {
      const fwd = (side === 1) === strideR ? 1 : -1;
      const a = legPitch * fwd * RAD;
      parts.push({ seg: [[x, 0, hipZ], [x, Math.sin(a) * legLen, hipZ - Math.cos(a) * legLen + 0.04]], r: 0.065 * h / 1.75 });
    }
    parts.push({ foot: true, side });
  }
  // torso
  const lean = (p.lean ?? (pose === 'lean' ? 28 : pose === 'run' ? 12 : 0)) * RAD;
  const torsoLen = h * 0.32;
  const top = [0, Math.sin(lean) * torsoLen, hipZ + Math.cos(lean) * torsoLen];
  parts.push({ torso: [[0, 0, hipZ], top], w: sw, d: sw * 0.5 });
  const headR = h * 0.058;
  const headC = [0, top[1] + Math.sin(lean) * h * 0.1, top[2] + h * 0.1];
  parts.push({ head: headC, r: headR, turn: p.headTurn || 0, tilt: p.headTilt || 0 });
  // arms: shoulder pitch (forward +), elbow bend (+ forward)
  const arms = p.arms || {};
  for (const side of [1, -1]) {
    const key = side === 1 ? 'R' : 'L';
    let preset = arms[key] || (pose === 'run' ? ((side === 1) === strideR ? 'runB' : 'runF') : pose === 'sit' ? 'desk' : 'down');
    const [sp, eb] = Array.isArray(preset) ? preset : ARM[preset] || ARM.down;
    const sh = [side * sw / 2, top[1], top[2] - 0.03];
    const ua = h * 0.18, fa = h * 0.2;
    const a1 = (sp * RAD) + lean;
    const el = [sh[0], sh[1] + Math.sin(a1) * ua, sh[2] - Math.cos(a1) * ua];
    const a2 = a1 + eb * RAD;
    const wr = [el[0], el[1] + Math.sin(a2) * fa, el[2] - Math.cos(a2) * fa];
    parts.push({ seg: [sh, el], r: 0.045 * h / 1.75 });
    parts.push({ seg: [el, wr], r: 0.038 * h / 1.75, hand: side });
  }
  return parts;
}

function segMesh(a, b, r, c) {
  const va = new THREE.Vector3(...a), vb = new THREE.Vector3(...b);
  const len = va.distanceTo(vb);
  const g = new THREE.CapsuleGeometry(r, Math.max(len - 2 * r, 0.001), 4, 10);
  const m = mesh(g, c, { noEdges: true });
  m.position.copy(va.clone().add(vb).multiplyScalar(0.5));
  m.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), vb.clone().sub(va).normalize());
  return m;
}

export function buildPerson(p, opts = {}) {
  const g = new THREE.Group();
  const c = p.color || 'person';
  const handR = opts.markHands ? '#8a4b3a' : 'personSkin';
  const handL = opts.markHands ? '#3e5f86' : 'personSkin';
  for (const part of personParts(p)) {
    if (part.seg) {
      g.add(segMesh(part.seg[0], part.seg[1], part.r, c));
      if (part.hand) {
        const hm = new THREE.Mesh(new THREE.SphereGeometry(part.r * 1.35, 12, 8), material(part.hand === 1 ? handR : handL));
        hm.castShadow = true;
        hm.position.set(...part.seg[1]);
        g.add(hm);
      }
    } else if (part.torso) {
      const [a, b] = part.torso;
      const len = Math.hypot(b[1] - a[1], b[2] - a[2]);
      const geo = new THREE.BoxGeometry(part.w, part.d, len);
      const m = mesh(geo, c, { noEdges: false });
      m.position.set(0, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2);
      m.rotation.x = -Math.atan2(b[1] - a[1], b[2] - a[2]);
      g.add(m);
    } else if (part.head) {
      const hg = new THREE.Group();
      hg.position.set(...part.head);
      hg.rotation.z = -part.turn * RAD;
      const hm = new THREE.Mesh(new THREE.SphereGeometry(part.r, 18, 12), material('personSkin'));
      hm.scale.set(0.85, 0.95, 1.1);
      hm.castShadow = true;
      hg.add(hm);
      const nose = boxAt(part.r * 0.35, part.r * 0.5, part.r * 0.4, c);
      nose.position.set(0, part.r * 0.85, -part.r * 0.2);
      hg.add(nose);
      if (p.headwear === 'helmet' || p.headwear === 'cap') {
        const hw = domeAt(part.r * 2.1, part.r * 1.05, p.headwear === 'helmet' ? 'graphite' : '#bfae8c');
        hw.position.set(0, 0, part.r * 0.25);
        hg.add(hw);
        if (p.headwear === 'cap') { const v = boxAt(part.r * 1.2, part.r * 0.8, 0.01, 'black'); v.position.set(0, part.r * 1.1, part.r * 0.25); hg.add(v); }
      }
      hg.rotation.x = (part.tilt || 0) * RAD;
      g.add(hg);
    } else if (part.foot) {
      // feet drawn as small boxes at the floor end of each leg
    }
  }
  return place(g, [p.feet[0], p.feet[1], p.z || 0], p.facing || 0);
}

// ---------- camera ----------
export function cameraFor(cam, aspect = 16 / 9) {
  const c = new THREE.PerspectiveCamera(vfov(cam.focal), aspect, 0.03, 300);
  c.position.set(...cam.pos);
  if (cam.up) c.up.set(...cam.up);
  c.lookAt(new THREE.Vector3(...cam.target));
  if (cam.roll) c.rotateZ(cam.roll * RAD);
  c.updateMatrixWorld(true);
  return c;
}
export function cameraWords(cam) {
  const [x, y, z] = cam.pos, [tx, ty, tz] = cam.target;
  const yaw = compassOf(tx - x, ty - y);
  const pitch = Math.atan2(tz - z, Math.hypot(tx - x, ty - y)) / RAD;
  return { yaw, pitch, hfov: hfov(cam.focal), vfov: vfov(cam.focal) };
}

export function buildThree(s, opts = {}) {
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(opts.background || '#30353a');
  const root = new THREE.Group();
  scene.add(root);
  for (const r of s.rooms) buildRoom(root, r, s);
  for (const o of s.objects) if (o.kind !== 'mark') root.add(buildObject(o));
  for (const p of s.people) root.add(buildPerson(p, opts));
  if (s.exterior) {
    const g = boxAt(200, 200, 0.01, s.exterior.ground || '#6b6f66', { noEdges: true });
    g.position.set(0, 0, -0.05);
    root.add(g);
  }
  // light: soft fill plus one shadow-casting key from the set's main light
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 1.9));
  const key = new THREE.DirectionalLight(0xffffff, 1.1);
  const k = s.light?.key || [0.3, 0.2, 1];
  const r0 = (s.rooms || [])[0];   // an exterior may have no rooms (schema.md)
  const c = s.light?.centre || (r0 ? [(r0.x[0] + r0.x[1]) / 2, (r0.y[0] + r0.y[1]) / 2, 0] : [0, 0, 0]);
  key.position.set(c[0] + k[0] * 10, c[1] + k[1] * 10, k[2] * 10);
  key.target.position.set(c[0], c[1], 0);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  const ext = 14;
  Object.assign(key.shadow.camera, { left: -ext, right: ext, top: ext, bottom: -ext, near: 0.1, far: 40 });
  key.shadow.bias = -0.0005;
  scene.add(key, key.target);
  return scene;
}

export function renderShot(canvas, s, w, h, opts = {}) {
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(w, h, false);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  const scene = buildThree(s, opts);
  const cam = cameraFor(s.shot.camera, w / h);
  renderer.render(scene, cam);
  return { renderer, scene, cam };
}

// ---------- layout in words ----------
function sidePhrase(u) {
  if (u < 0.2) return 'picture left edge';
  if (u < 0.4) return 'picture left';
  if (u <= 0.6) return 'picture centre';
  if (u <= 0.8) return 'picture right';
  return 'picture right edge';
}
function heightPhrase(v) {
  if (v < 0.33) return 'upper third';
  if (v <= 0.66) return 'middle third';
  return 'lower third';
}
function projectBox(cam, pts) {
  let minU = 1e9, maxU = -1e9, minV = 1e9, maxV = -1e9, front = 0;
  const camDir = new THREE.Vector3();
  cam.getWorldDirection(camDir);
  for (const p of pts) {
    const v = new THREE.Vector3(...p);
    const d = v.clone().sub(cam.position).dot(camDir);
    if (d <= 0.05) continue;
    front++;
    v.project(cam);
    const u = (v.x + 1) / 2, vv = (1 - v.y) / 2;
    minU = Math.min(minU, u); maxU = Math.max(maxU, u); minV = Math.min(minV, vv); maxV = Math.max(maxV, vv);
  }
  if (!front) return null;
  if (maxU < 0 || minU > 1 || maxV < 0 || minV > 1) return null;
  return { u0: minU, u1: maxU, v0: minV, v1: maxV };
}
function objCorners(o) {
  const [sx, sy, sz] = o.size || [0.1, 0.1, 0.1];
  const yaw = (o.yaw || 0) * RAD;
  const pts = [];
  for (const ix of [-1, 1]) for (const iy of [-1, 1]) for (const iz of [0, 1]) {
    const lx = ix * sx / 2, ly = iy * sy / 2;
    pts.push([o.pos[0] + lx * Math.cos(yaw) + ly * Math.sin(yaw), o.pos[1] - lx * Math.sin(yaw) + ly * Math.cos(yaw), (o.pos[2] || 0) + iz * sz]);
  }
  return pts;
}
function openingCorners(op, room) {
  const fr = sideFrame(op.side, room);
  const a = fr.p(op.from), b = fr.p(op.to);
  return [[...a, op.z[0]], [...a, op.z[1]], [...b, op.z[0]], [...b, op.z[1]]];
}

export function layout(s, cam) {
  const out = { shot: s.shot.id, camera: { ...s.shot.camera, ...cameraWords(s.shot.camera) }, items: [], people: [] };
  const cp = cam.position;
  const say = (id, label, pts, centre) => {
    const bb = projectBox(cam, pts);
    if (!bb) return;
    const u = Math.min(Math.max((bb.u0 + bb.u1) / 2, 0), 1), v = Math.min(Math.max((bb.v0 + bb.v1) / 2, 0), 1);
    const dist = Math.hypot(centre[0] - cp.x, centre[1] - cp.y, centre[2] - cp.z);
    const cut = bb.u0 < 0 || bb.u1 > 1 || bb.v0 < 0 || bb.v1 > 1;
    out.items.push({ id, label, u: +u.toFixed(3), v: +v.toFixed(3), heightFrac: +(Math.min(bb.v1, 1) - Math.max(bb.v0, 0)).toFixed(3), dist: +dist.toFixed(2), cut, where: `${sidePhrase(u)}, ${heightPhrase(v)}` });
  };
  for (const r of s.rooms) for (const op of r.openings || []) {
    const pts = openingCorners(op, r);
    const c = pts.reduce((a, p) => [a[0] + p[0] / 4, a[1] + p[1] / 4, a[2] + p[2] / 4], [0, 0, 0]);
    say(op.id, op.label || op.kind, pts, c);
  }
  for (const o of s.objects) {
    if (o.say === false) continue;
    const pts = objCorners(o);
    const c = [o.pos[0], o.pos[1], (o.pos[2] || 0) + (o.size?.[2] || 0) / 2];
    say(o.id, o.label || o.id, pts, c);
  }
  for (const p of s.people) {
    const h = p.h || 1.7;
    const top = p.pose === 'sit' ? (p.seat ?? 0.46) + h * 0.52 : p.pose === 'crouch' ? h * 0.75 : h;
    const z0 = p.z || 0;   // people stand on a raised floor as buildPerson places them
    const pts = [[p.feet[0] - 0.25, p.feet[1] - 0.25, z0], [p.feet[0] + 0.25, p.feet[1] + 0.25, z0 + top], [p.feet[0] - 0.25, p.feet[1] + 0.25, z0 + top], [p.feet[0] + 0.25, p.feet[1] - 0.25, z0]];
    const bb = projectBox(cam, pts);
    const [fx, fy] = dirOf(p.facing || 0);
    const tx = cp.x - p.feet[0], ty = cp.y - p.feet[1];
    const tl = Math.hypot(tx, ty) || 1;
    const dot = (fx * tx + fy * ty) / tl;
    const cross = fx * ty - fy * tx; // >0: camera is to the person's left
    let show;
    if (dot > 0.82) show = 'faces the camera';
    else if (dot < -0.82) show = 'back to the camera';
    else show = (dot > 0.3 ? 'three-quarter front, ' : dot >= -0.3 ? 'profile, ' : 'three-quarter back, ') + (cross > 0 ? 'shows the LEFT side' : 'shows the RIGHT side');
    // which picture side the anatomical right hand is on: project shoulder points
    const rx = fy, ry = -fx; // anatomical right vector
    const sz = (p.pose === 'sit' ? (p.seat ?? 0.46) + h * 0.3 : h * 0.8);
    const pr = new THREE.Vector3(p.feet[0] + rx * 0.25, p.feet[1] + ry * 0.25, z0 + sz).project(cam);
    const pl = new THREE.Vector3(p.feet[0] - rx * 0.25, p.feet[1] - ry * 0.25, z0 + sz).project(cam);
    // In profile the hands are one behind the other: the few percent perspective puts between them is not a
    // picture side, so say which is nearer the camera instead.
    const rightSide = Math.abs(dot) <= 0.3 || Math.abs(pr.x - pl.x) < 0.01
      ? `hands overlap in depth, anatomical ${cross > 0 ? 'LEFT' : 'RIGHT'} nearer the camera`
      : pr.x > pl.x ? 'anatomical RIGHT on picture RIGHT' : 'anatomical RIGHT on picture LEFT';
    const dist = Math.hypot(p.feet[0] - cp.x, p.feet[1] - cp.y);
    const entry = { id: p.id, label: p.label || p.id, feet: p.feet, facing: p.facing, pose: p.pose || 'stand', show, hands: rightSide, dist: +dist.toFixed(2), inFrame: !!bb };
    if (bb) Object.assign(entry, { u: +((bb.u0 + bb.u1) / 2).toFixed(3), heightFrac: +(Math.min(bb.v1, 1) - Math.max(bb.v0, 0)).toFixed(3), where: sidePhrase(Math.min(Math.max((bb.u0 + bb.u1) / 2, 0), 1)), cut: bb.v1 > 1 || bb.v0 < 0 || bb.u0 < 0 || bb.u1 > 1 });
    out.people.push(entry);
  }
  out.items.sort((a, b) => a.u - b.u);
  return out;
}

export function wordsFor(s, L) {
  const c = L.camera;
  const lines = [];
  lines.push(`Camera at x ${f2(c.pos[0])}, y ${f2(c.pos[1])}, height ${f2(c.pos[2])} m, looking ${Math.round(c.yaw)} degrees (compass) and ${Math.abs(c.pitch).toFixed(0)} degrees ${c.pitch < 0 ? 'down' : 'up'}${c.roll ? `, rolled ${c.roll} degrees` : ''}; ${c.focal} mm on a 36 mm wide frame (${c.hfov.toFixed(0)} degrees across, 16:9).`);
  for (const p of L.people) {
    if (!p.inFrame) { lines.push(`${p.label} stands outside the frame (feet x ${f2(p.feet[0])}, y ${f2(p.feet[1])}).`); continue; }
    lines.push(`${p.label}: ${p.pose}, feet at x ${f2(p.feet[0])}, y ${f2(p.feet[1])}, facing ${p.facing} degrees, ${p.dist.toFixed(1)} m from camera, ${p.where}, about ${Math.round(p.heightFrac * 100)} percent of frame height${p.cut ? ' (cut by the frame)' : ''}; ${p.show}; ${p.hands}.`);
  }
  for (const it of L.items) lines.push(`${it.label} (${it.id}): ${it.where}, ${it.dist.toFixed(1)} m away${it.cut ? ', cut by the frame edge' : ''}.`);
  return lines;
}

// ---------- plan view (SVG) ----------
const SETUP_COLORS = ['#c0392b', '#2471a3', '#1e8449', '#b9770e', '#7d3c98', '#117a65', '#a04000', '#2e4053', '#c71585', '#5d6d7e'];
export function planSVG(s, opts = {}) {
  const shots = opts.shots || s.shots;
  const pad = 46;
  let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
  for (const r of s.rooms) { minX = Math.min(minX, r.x[0]); maxX = Math.max(maxX, r.x[1]); minY = Math.min(minY, r.y[0]); maxY = Math.max(maxY, r.y[1]); }
  if (s.planBounds) [minX, minY, maxX, maxY] = s.planBounds;
  for (const sh of shots) { const [x, y] = sh.camera.pos; minX = Math.min(minX, x - 0.3); maxX = Math.max(maxX, x + 0.3); minY = Math.min(minY, y - 0.3); maxY = Math.max(maxY, y + 0.3); }
  minX -= 0.3; minY -= 0.3; maxX += 0.3; maxY += 0.3;
  const W = opts.width || 900;
  const sc = (W - 2 * pad) / (maxX - minX);
  const H = Math.round((maxY - minY) * sc + 2 * pad + 30);
  const X = (x) => pad + (x - minX) * sc, Y = (y) => pad + 30 + (maxY - y) * sc;
  const o = [];
  o.push(`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}" font-family="DejaVu Sans, Arial, sans-serif">`);
  o.push(`<rect width="${W}" height="${H}" fill="#faf8f2"/>`);
  o.push(`<text x="${pad}" y="26" font-size="17" fill="#1d2326">${s.set} · ${s.name}${opts.title ? ' · ' + opts.title : ''}</text>`);
  o.push(`<text x="${W - pad}" y="${H - 10}" font-size="11" text-anchor="end" fill="#555">north up · grid 1 m · origin ${s.originShort || '(0,0)'} · x east, y north</text>`);
  const clipId = 'clip' + Math.random().toString(36).slice(2, 8);
  o.push(`<defs><clipPath id="${clipId}"><rect x="${X(minX)}" y="${Y(maxY)}" width="${(maxX - minX) * sc}" height="${(maxY - minY) * sc}"/></clipPath></defs><g clip-path="url(#${clipId})">`);
  for (const r of s.rooms) o.push(`<rect x="${X(r.x[0])}" y="${Y(r.y[1])}" width="${(r.x[1] - r.x[0]) * sc}" height="${(r.y[1] - r.y[0]) * sc}" fill="${r.planFill || '#efe9dc'}"/>`);
  // grid
  const axisLabels = [];
  for (let x = Math.ceil(minX); x <= maxX; x++) { o.push(`<line x1="${X(x)}" y1="${Y(minY)}" x2="${X(x)}" y2="${Y(maxY)}" stroke="#d9d3c4" stroke-width="${x === 0 ? 1.4 : 0.6}"/>`); axisLabels.push(`<text x="${X(x)}" y="${Y(minY) + 13}" font-size="10" fill="#8a8578" text-anchor="middle">${x}</text>`); }
  for (let y = Math.ceil(minY); y <= maxY; y++) { o.push(`<line x1="${X(minX)}" y1="${Y(y)}" x2="${X(maxX)}" y2="${Y(y)}" stroke="#d9d3c4" stroke-width="${y === 0 ? 1.4 : 0.6}"/>`); axisLabels.push(`<text x="${X(minX) - 4}" y="${Y(y) + 3}" font-size="10" fill="#8a8578" text-anchor="end">${y}</text>`); }
  // objects (footprints)
  for (const ob of s.objects) {
    if (ob.plan === false || !ob.size) continue;
    const [sx, sy] = ob.size;
    const cx = X(ob.pos[0]), cy = Y(ob.pos[1]);
    const light = ob.kind === 'light';
    const wallMounted = (ob.pos[2] || 0) > 1.0 && !light;
    o.push(`<g transform="translate(${cx} ${cy}) rotate(${ob.yaw || 0})"><rect x="${-sx * sc / 2}" y="${-sy * sc / 2}" width="${Math.max(sx * sc, 2)}" height="${Math.max(sy * sc, 2)}" fill="${light ? 'none' : wallMounted ? '#ffffff' : col(ob.color || (ob.kind === 'desk' ? 'wood' : 'steel'))}" fill-opacity="${light ? 0 : 0.85}" stroke="${light ? '#b59d2d' : '#3b4246'}" stroke-width="1" ${light ? 'stroke-dasharray="4 3"' : ''}/></g>`);
    if (ob.tag) {
      const [lx, ly] = ob.tagAt || [0, 0];
      o.push(`<text x="${cx + lx * sc}" y="${cy - ly * sc + 4}" font-size="11" text-anchor="middle" fill="#14191b" stroke="#faf8f2" stroke-width="3" paint-order="stroke">${ob.tag}</text>`);
    }
  }
  // walls and openings
  for (const r of s.rooms) {
    const t = r.wallThickness ?? 0.12;
    for (const side of ['N', 'E', 'S', 'W']) {
      if ((r.omit || []).includes(side)) continue;
      const fr = sideFrame(side, r);
      const along = side === 'N' || side === 'S';
      const [a0, a1] = along ? [r.x[0] - t, r.x[1] + t] : [r.y[0], r.y[1]];
      const off = [-fr.n[0] * t / 2, -fr.n[1] * t / 2];
      const ops = (r.openings || []).filter((q) => q.side === side).sort((p, q) => p.from - q.from);
      let cur = a0;
      const seg = (a, b) => { if (b - a <= 0) return; const p = fr.p(a), q = fr.p(b); o.push(`<line x1="${X(p[0] + off[0])}" y1="${Y(p[1] + off[1])}" x2="${X(q[0] + off[0])}" y2="${Y(q[1] + off[1])}" stroke="#263033" stroke-width="${t * sc}" stroke-linecap="butt"/>`); };
      for (const op of ops) {
        seg(cur, op.from);
        cur = op.to;
        const p = fr.p(op.from), q = fr.p(op.to);
        if (op.kind === 'window') o.push(`<line x1="${X(p[0] + off[0])}" y1="${Y(p[1] + off[1])}" x2="${X(q[0] + off[0])}" y2="${Y(q[1] + off[1])}" stroke="#5aa6c8" stroke-width="${t * sc * 0.45}"/>`);
        else if (op.kind === 'glass') {
          o.push(`<line x1="${X(p[0])}" y1="${Y(p[1])}" x2="${X(q[0])}" y2="${Y(q[1])}" stroke="#2f86b0" stroke-width="3"/>`);
          for (const u of [op.from, op.to, ...(op.mullions || [])]) { const m = fr.p(u); o.push(`<rect x="${X(m[0]) - 3}" y="${Y(m[1]) - 3}" width="6" height="6" fill="#111"/>`); }
        } else if (op.kind === 'opening' || op.kind === 'shutter') o.push(`<line x1="${X(p[0] + off[0])}" y1="${Y(p[1] + off[1])}" x2="${X(q[0] + off[0])}" y2="${Y(q[1] + off[1])}" stroke="${op.kind === 'shutter' ? '#c77d18' : '#999'}" stroke-width="2.5" stroke-dasharray="6 4"/>`);
        else if (op.kind === 'door' || op.kind === 'doubledoor') {
          const leaves = op.kind === 'doubledoor' ? [[op.from, (op.to - op.from) / 2, 1], [op.to, (op.to - op.from) / 2, -1]] : [[op.hinge === 'to' ? op.to : op.from, op.to - op.from, op.hinge === 'to' ? -1 : 1]];
          for (const [hu, lw, sg] of leaves) {
            const hp = fr.p(hu);
            const tip = fr.p(hu + sg * lw);
            const sw = [hp[0] + fr.n[0] * lw, hp[1] + fr.n[1] * lw];
            o.push(`<line x1="${X(hp[0])}" y1="${Y(hp[1])}" x2="${X(sw[0])}" y2="${Y(sw[1])}" stroke="#7a5523" stroke-width="2"/>`);
            const ax = X(sw[0]) - X(hp[0]), ay = Y(sw[1]) - Y(hp[1]), bx = X(tip[0]) - X(hp[0]), by = Y(tip[1]) - Y(hp[1]);
            const sweep = ax * by - ay * bx > 0 ? 1 : 0; // quarter arc about the hinge, clockwise on screen when positive
            o.push(`<path d="M ${X(sw[0])} ${Y(sw[1])} A ${lw * sc} ${lw * sc} 0 0 ${sweep} ${X(tip[0])} ${Y(tip[1])}" fill="none" stroke="#7a5523" stroke-width="1" stroke-dasharray="3 3"/>`);
          }
        }
        if (op.tag) {
          const m = fr.p((op.from + op.to) / 2);
          o.push(`<text x="${X(m[0] - fr.n[0] * (t + 0.22))}" y="${Y(m[1] - fr.n[1] * (t + 0.22)) + 4}" font-size="11" text-anchor="middle" fill="#14191b" stroke="#faf8f2" stroke-width="3" paint-order="stroke">${op.tag}</text>`);
        }
      }
      seg(cur, a1);
    }
    if (r.label) o.push(`<text x="${X((r.x[0] + r.x[1]) / 2)}" y="${Y(r.y[0]) - 8}" font-size="12" fill="#6b6455" text-anchor="middle">${r.label}</text>`);
  }
  // people (per-shot plans only)
  for (const p of opts.people || []) {
    const [fx, fy] = dirOf(p.facing || 0);
    const r = (p.shoulders || 0.44) / 2 * sc;
    o.push(`<circle cx="${X(p.feet[0])}" cy="${Y(p.feet[1])}" r="${r}" fill="#d9b48f" stroke="#5b3d22" stroke-width="1.5"/>`);
    o.push(`<line x1="${X(p.feet[0])}" y1="${Y(p.feet[1])}" x2="${X(p.feet[0] + fx * 0.42)}" y2="${Y(p.feet[1] + fy * 0.42)}" stroke="#5b3d22" stroke-width="2.5"/>`);
    // anatomical right shoulder marker
    o.push(`<circle cx="${X(p.feet[0] + fy * 0.2)}" cy="${Y(p.feet[1] - fx * 0.2)}" r="3.2" fill="#8a4b3a"/>`);
    o.push(`<text x="${X(p.feet[0]) + r + 3}" y="${Y(p.feet[1]) - r - 2}" font-size="11" fill="#5b3d22" stroke="#faf8f2" stroke-width="3" paint-order="stroke">${p.tag || p.id}</text>`);
  }
  // cameras
  const group = (x) => x.camGroup || x.setup || x.id;
  const setups = [...new Set(s.shots.map(group))];
  shots.forEach((sh) => {
    const cw = cameraWords(sh.camera);
    const [x, y] = sh.camera.pos;
    const len = sh.coneLength || Math.min(Math.max(Math.hypot(sh.camera.target[0] - x, sh.camera.target[1] - y), 1.2), 7);
    const half = cw.hfov / 2;
    const color = opts.color || SETUP_COLORS[setups.indexOf(group(sh)) % SETUP_COLORS.length];
    const topDown = Math.abs(cw.pitch) > 70;
    if (topDown) {
      const d = Math.abs(sh.camera.pos[2] - sh.camera.target[2]);
      const hw = d * SENSOR_W / 2 / sh.camera.focal, hh = d * FRAME_H / 2 / sh.camera.focal;
      o.push(`<rect x="${X(sh.camera.target[0] - hw)}" y="${Y(sh.camera.target[1] + hh)}" width="${2 * hw * sc}" height="${2 * hh * sc}" fill="${color}" fill-opacity="${opts.single ? 0.18 : 0.08}" stroke="${color}" stroke-width="1.5" stroke-dasharray="5 3"/>`);
    } else {
      const [ax, ay] = dirOf(cw.yaw - half), [bx, by] = dirOf(cw.yaw + half), [cx, cy] = dirOf(cw.yaw);
      o.push(`<path d="M ${X(x)} ${Y(y)} L ${X(x + ax * len)} ${Y(y + ay * len)} L ${X(x + bx * len)} ${Y(y + by * len)} Z" fill="${color}" fill-opacity="${opts.single ? 0.2 : 0.07}" stroke="${color}" stroke-width="${opts.single ? 2 : 1.1}"/>`);
      o.push(`<line x1="${X(x)}" y1="${Y(y)}" x2="${X(x + cx * len)}" y2="${Y(y + cy * len)}" stroke="${color}" stroke-width="1" stroke-dasharray="2 3"/>`);
    }
    o.push(`<circle cx="${X(x)}" cy="${Y(y)}" r="4.5" fill="${color}" stroke="#fff" stroke-width="1.2"/>`);
    const lo = sh.labelOffset || [0.12, 0.12];
    o.push(`<text x="${X(x + lo[0])}" y="${Y(y + lo[1])}" font-size="${opts.single ? 13 : 11}" font-weight="600" fill="${color}" stroke="#faf8f2" stroke-width="3" paint-order="stroke">${opts.single ? sh.id + ` · ${sh.camera.focal} mm · h ${sh.camera.pos[2]} m` : sh.planLabel || sh.id}</text>`);
  });
  o.push('</g>', ...axisLabels);
  // north arrow and scale bar
  const nx = W - pad - 10, ny = 52;
  o.push(`<path d="M ${nx} ${ny} l -7 18 l 7 -5 l 7 5 Z" fill="#1d2326"/><text x="${nx}" y="${ny + 32}" font-size="11" text-anchor="middle">N</text>`);
  o.push(`<line x1="${pad}" y1="${H - 14}" x2="${pad + sc}" y2="${H - 14}" stroke="#1d2326" stroke-width="3"/><text x="${pad + sc + 6}" y="${H - 10}" font-size="11">1 m</text>`);
  o.push('</svg>');
  return o.join('');
}

export function legendRows(s) {
  const rows = [];
  for (const r of s.rooms) for (const op of r.openings || []) if (op.tag) rows.push([op.tag, op.label || op.kind, `${r.id} ${op.side} wall, ${f2(op.from)} to ${f2(op.to)}, z ${f2(op.z[0])} to ${f2(op.z[1])}`]);
  for (const o of s.objects) if (o.tag) rows.push([o.tag, o.label || o.id, `x ${f2(o.pos[0])}, y ${f2(o.pos[1])}, z ${f2(o.pos[2] || 0)}; ${o.size ? o.size.map((v) => Math.round(v * 100)).join(' x ') + ' cm' : ''}`]);
  return rows;
}
