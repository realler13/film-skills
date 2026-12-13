// film-blockout review page: the interactive app that build_page.py embeds into 06-production/pages/locations.html.
// Live plan (orthographic three.js under a crisp SVG overlay), live camera view, first frame,
// the director's question and answers, saved cameras, export (schema film-blockout-review/1).
// Scene files are only read; apply_review.py writes the director's export back. Adapted from film 7.
// World axes as in blockout.js: x east, y north, z up, metres; compass 0 north, 90 east.
import * as THREE from '../vendor/three-0.187.0/three.module.js';
import { prepare, buildThree, cameraFor, layout, wordsFor, legendRows, personParts, dirOf, compassOf, hfov, vfov, SENSOR_W, FRAME_H } from '../blockout.js';

// ---------------------------------------------------------------- data and helpers
const DATA = JSON.parse(document.getElementById('review-data').textContent);
const SCENES = DATA.scenes, SETS = DATA.sets, SHOTS = DATA.shots, CHOICES = DATA.choices || {};
const CONFIG = { title: 'Location review', storageKey: 'film-blockout-review-v1', exportPrefix: 'blockout-review', priorLabel: 'first frames', ...(DATA.config || {}) };
const SCHEMA = 'film-blockout-review/1';
const ORDER = SETS.flatMap((s) => s.shots);
const SET_OF = Object.fromEntries(SETS.map((s) => [s.key, s]));
const RAD = Math.PI / 180;
const CUT = 1.5; // plan section height, metres
const $ = (sel, root = document) => root.querySelector(sel);
const esc = (t) => String(t ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const md = (t) => esc(t).replace(/`([^`]+)`/g, '<code>$1</code>');
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const fx = (v, n = 2) => { const p = 10 ** n; const r = Math.round(v * p) / p; return (Object.is(r, -0) || Math.abs(r) < 0.5 / p ? 0 : r).toFixed(n); };
const half = (v) => Math.round(v * 2) / 2;
const sceneShot = (id) => SCENES[SHOTS[id].set].shots.find((x) => x.id === id);
const sceneCam = (id) => structuredClone(sceneShot(id).camera);
const nowISO = () => new Date().toISOString().replace(/\.\d+Z$/, 'Z');
const COMPASS = ['north', 'north-east', 'east', 'south-east', 'south', 'south-west', 'west', 'north-west'];
const compassWord = (b) => COMPASS[Math.round((((b % 360) + 360) % 360) / 45) % 8];
const coarse = matchMedia('(pointer: coarse)');
const DPR = () => Math.min(window.devicePixelRatio || 1, 2);

// ---------------------------------------------------------------- stored review state
const KEY = CONFIG.storageKey, OLD_KEY = CONFIG.oldStorageKey || null;
let storageOK = true;
const store = { shots: {}, ui: {} };
function readStore() {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) {
      const v = JSON.parse(raw);
      if (v && typeof v === 'object') { store.shots = v.shots || {}; store.ui = v.ui || {}; }
    } else {
      const old = OLD_KEY ? localStorage.getItem(OLD_KEY) : null;
      if (old) {
        const o = JSON.parse(old) || {};
        for (const [id, r] of Object.entries(o)) {
          if (!SHOTS[id] || !r) continue;
          store.shots[id] = { verdict: r.verdict === 'right' || r.verdict === 'wrong' ? r.verdict : null, note: r.note || '', at: r.at || nowISO() };
        }
        store.ui.migratedFromV1 = nowISO();
        writeStore(true);
      }
    }
  } catch (e) { storageOK = false; }
}
let writeTimer = 0;
function writeStore(now) {
  clearTimeout(writeTimer);
  const go = () => {
    for (const [id, s] of Object.entries(store.shots)) if (!s.verdict && !s.note && !s.answer && !s.camera && !s.draft) delete store.shots[id];
    try { localStorage.setItem(KEY, JSON.stringify(store)); } catch (e) { storageOK = false; }
  };
  if (now) go(); else writeTimer = setTimeout(go, 120);
}
const S = (id) => (store.shots[id] ||= {});
const peek = (id) => store.shots[id] || {};
const groupOf = (id) => SHOTS[id].group;
// An unanswered question means its marked default (the lead's recommendation), shown pre-ticked.
const defaultOf = (id) => { const d = (CHOICES[id] || []).find((c) => c.default); return d ? { id: d.id, label: d.label, byDefault: true } : null; };
const answerOf = (id) => peek(groupOf(id)).answer || defaultOf(id);

// ---------------------------------------------------------------- camera model
// The working camera is { pos, target, focal, roll, up? } like the scene file. Angles derive from it.
function angles(c) {
  const [x, y, z] = c.pos, [tx, ty, tz] = c.target;
  const hd = Math.hypot(tx - x, ty - y), dist = Math.hypot(tx - x, ty - y, tz - z);
  const tilt = Math.atan2(tz - z, hd) / RAD;
  const top = tilt <= -89.5;
  let bearing = hd > 0 ? compassOf(tx - x, ty - y) : 0;
  if (top && c.up) bearing = compassOf(c.up[0], c.up[1]);
  return { x, y, z, hd, dist, tilt, top, bearing, roll: c.roll || 0, focal: c.focal };
}
function fromAngles(pos, bearing, tilt, dist, focal, roll) {
  tilt = clamp(tilt, -90, 60);
  const [dx, dy] = dirOf(bearing);
  const top = tilt <= -89.5;
  const hd = top ? 1e-4 : dist * Math.cos(tilt * RAD);
  const dz = top ? -dist : dist * Math.sin(tilt * RAD);
  const c = { pos: [...pos], target: [pos[0] + dx * hd, pos[1] + dy * hd, pos[2] + dz], focal, roll };
  if (top) c.up = [+dx.toFixed(6), +dy.toFixed(6), 0];
  return c;
}
function normCam(c) {
  const r4 = (v) => Math.round(v * 1e4) / 1e4;
  const out = { pos: c.pos.map(r4), target: c.target.map(r4), focal: clamp(Math.round(c.focal), 10, 135), roll: Math.round((c.roll || 0) * 10) / 10 };
  const A = angles({ ...out, up: c.up });
  if (A.top) out.up = c.up ? c.up.map((v) => +(+v).toFixed(6)) : (() => { const [dx, dy] = dirOf(A.bearing); return [+dx.toFixed(6), +dy.toFixed(6), 0]; })();
  return out;
}
// what three.js renders: straight-down cameras keep an up vector, others use the world up
function effective(c) {
  const A = angles(c);
  const e = { pos: c.pos, target: c.target, focal: c.focal, roll: c.roll || 0 };
  if (A.top) { const [dx, dy] = dirOf(A.bearing); e.up = c.up || [dx, dy, 0]; }
  return e;
}
function sameCam(a, b) {
  if (!a || !b) return false;
  const near = (p, q, eps) => p.every((v, i) => Math.abs(v - q[i]) <= eps);
  if (!near(a.pos, b.pos, 2e-3) || !near(a.target, b.target, 2e-3)) return false;
  if (Math.abs(a.focal - b.focal) > 0.5 || Math.abs((a.roll || 0) - (b.roll || 0)) > 0.05) return false;
  const A = angles(a), B = angles(b);
  if (A.top !== B.top) return false;
  if (A.top && Math.abs(((A.bearing - B.bearing + 540) % 360) - 180) > 0.2) return false;
  return true;
}
const working = (id) => structuredClone(peek(id).draft || peek(id).camera || sceneCam(id));
const camStatus = (id) => { const s = peek(id); return s.draft ? 'draft' : s.camera ? 'saved' : ''; };
const changedFromScene = (id) => !sameCam(working(id), sceneCam(id));

// ---------------------------------------------------------------- scene cache (one build per shot, reused)
const cache = new Map();
const MAX_CACHE = 8;
function built(id) {
  if (cache.has(id)) { const v = cache.get(id); cache.delete(id); cache.set(id, v); return v; }
  const s = prepare(SCENES[SHOTS[id].set], id);
  const scene = buildThree(s);
  const root = scene.children[0];
  root.updateMatrixWorld(true);
  const kids = root.children;
  const end = s.exterior ? kids.length - 1 : kids.length;
  const people = new Set(kids.slice(end - s.people.length, end));
  const above = [];
  const box = new THREE.Box3();
  for (const k of kids) {
    if (people.has(k)) continue;
    k.traverse((o) => {
      if (!o.isMesh) return;
      if (!o.geometry.boundingBox) o.geometry.computeBoundingBox();
      box.copy(o.geometry.boundingBox).applyMatrix4(o.matrixWorld);
      if (box.min.z > CUT) above.push(o);
    });
  }
  const v = { id, s, scene, above, bg: scene.background.clone() };
  cache.set(id, v);
  if (cache.size > MAX_CACHE) {
    const [oldId, old] = cache.entries().next().value;
    cache.delete(oldId);
    old.scene.traverse((o) => { if (o.geometry) o.geometry.dispose(); if (o.isLight && o.shadow && o.shadow.map) o.shadow.dispose(); });
  }
  return v;
}

// ---------------------------------------------------------------- ui state
let cur = null;
const ui = {
  orbit: false, adjust: false, holdB: false, blinkPhase: false, blinkTimer: 0,
  get others() { return !!store.ui.others; }, get labels() { return !!store.ui.labels; }, get thirds() { return !!store.ui.thirds; },
  get compare() { return store.ui.compare || 'side'; }, get onion() { return store.ui.onion ?? 0.5; }, get wipe() { return store.ui.wipe ?? 0.5; },
  get filter() { return store.ui.filter || 'all'; },
};
const view = { cx: 0, cy: 0, ppm: 40, fit: 'shot' };
let draws = 0;

// ---------------------------------------------------------------- renderers (one per pane, for the session)
const planCanvas = $('#planCanvas'), camCanvas = $('#camCanvas');
const planStage = $('#planStage'), camStage = $('#camStage'), planSvg = $('#planSvg');
const planR = new THREE.WebGLRenderer({ canvas: planCanvas, antialias: true });
const camR = new THREE.WebGLRenderer({ canvas: camCanvas, antialias: true, preserveDrawingBuffer: true });
camR.shadowMap.enabled = true;
camR.shadowMap.type = THREE.PCFShadowMap;
const ortho = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 500);
ortho.up.set(0, 1, 0);
const sizes = { plan: { w: 0, h: 0, pr: 0 }, cam: { w: 0, h: 0, pr: 0 } };
let planBg = new THREE.Color('#ebe7dd');
function readTheme() {
  const v = getComputedStyle(document.documentElement).getPropertyValue('--plan-bg').trim();
  if (v) planBg = new THREE.Color(v);
}
let need = { plan: false, cam: false }, raf = 0;
function requestDraw(what = 'both') {
  if (what !== 'cam') need.plan = true;
  if (what !== 'plan') need.cam = true;
  if (!raf) raf = requestAnimationFrame(drawNow);
}
function drawNow() {
  raf = 0;
  if (!cur) return;
  const b = built(cur);
  const n = need;
  need = { plan: false, cam: false };
  if (n.cam) drawCam(b);
  if (n.plan) drawPlan(b);
  draws++;
  if (!window.__ready) { window.__ready = true; document.body.dataset.ready = '1'; }
}
function setSize(r, sz, w, h) {
  const pr = DPR();
  if (sz.w === w && sz.h === h && sz.pr === pr) return;
  r.setPixelRatio(pr);
  r.setSize(w, h, false);
  Object.assign(sz, { w, h, pr });
}
let lastPC = null;
function drawCam(b) {
  const w = camStage.clientWidth, h = camStage.clientHeight;
  if (!w || !h) return;
  setSize(camR, sizes.cam, w, h);
  b.scene.background = b.bg;
  const pc = cameraFor(effective(working(cur)), w / h);
  camR.render(b.scene, pc);
  lastPC = pc;
  camOverlay(b, pc, w, h);
}
function drawPlan(b) {
  const w = planStage.clientWidth, h = planStage.clientHeight;
  if (!w || !h) return;
  setSize(planR, sizes.plan, w, h);
  if (view.pending) { fitView(view.pending, w, h); view.pending = null; }
  const k = view.ppm;
  Object.assign(ortho, { left: -w / 2 / k, right: w / 2 / k, top: h / 2 / k, bottom: -h / 2 / k });
  ortho.position.set(view.cx, view.cy, 200);
  ortho.lookAt(view.cx, view.cy, 0);
  ortho.updateProjectionMatrix();
  b.scene.background = planBg;
  for (const o of b.above) o.visible = false;
  planR.render(b.scene, ortho);
  for (const o of b.above) o.visible = true;
  b.scene.background = b.bg;
  planOverlay(b, w, h);
}

// ---------------------------------------------------------------- plan view: fit, transforms
const W2S = (x, y) => [sizes.plan.w / 2 + (x - view.cx) * view.ppm, sizes.plan.h / 2 - (y - view.cy) * view.ppm];
const S2W = (sx, sy) => [view.cx + (sx - sizes.plan.w / 2) / view.ppm, view.cy - (sy - sizes.plan.h / 2) / view.ppm];
function roomBox(r) { const t = r.wallThickness ?? 0.12; return [r.x[0] - t, r.y[0] - t, r.x[1] + t, r.y[1] + t]; }
function coneEnds(c) {
  const A = angles(c);
  if (A.top) return footprint(c);
  const hf = hfov(c.focal) / 2, len = Math.max(A.hd, 1.2) / Math.max(Math.cos(hf * RAD), 0.4); // far edge passes the aim distance
  const [ax, ay] = dirOf(A.bearing - hf), [bx, by] = dirOf(A.bearing + hf);
  return [[A.x, A.y], [A.x + ax * len, A.y + ay * len], [A.x + bx * len, A.y + by * len], [c.target[0], c.target[1]]];
}
// a short wedge of fixed length (metres): how the other cameras are drawn, so 28 cones do not tangle
function stubEnds(c, len) {
  const A = angles(c);
  const hf = Math.min(hfov(c.focal) / 2, 50);
  const [ax, ay] = dirOf(A.bearing - hf), [bx, by] = dirOf(A.bearing + hf);
  return [[A.x, A.y], [A.x + ax * len, A.y + ay * len], [A.x + bx * len, A.y + by * len]];
}
function footprint(c) {
  const A = angles(c);
  const d = Math.max(Math.abs(c.pos[2] - c.target[2]), 0.05);
  const hw = d * SENSOR_W / 2 / c.focal, hh = d * FRAME_H / 2 / c.focal;
  const [ux, uy] = dirOf(A.bearing), [rx, ry] = [uy, -ux];
  const [cx, cy] = [c.target[0], c.target[1]];
  return [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([i, j]) => [cx + rx * hw * i + ux * hh * j, cy + ry * hw * i + uy * hh * j]);
}
function fitView(kind, w = sizes.plan.w, h = sizes.plan.h) {
  if (!cur || !w || !h) { view.pending = kind; return; }
  const s = SCENES[SHOTS[cur].set];
  const c = working(cur);
  let bb = [Infinity, Infinity, -Infinity, -Infinity];
  const add = ([x, y]) => { bb = [Math.min(bb[0], x), Math.min(bb[1], y), Math.max(bb[2], x), Math.max(bb[3], y)]; };
  const addBox = (q) => { add([q[0], q[1]]); add([q[2], q[3]]); };
  if (kind === 'room') {
    if (s.planBounds) addBox(s.planBounds);
    for (const r of s.rooms) addBox(roomBox(r));
    for (const sh of s.shots) add(sh.camera.pos);
    add(c.pos);
  } else {
    for (const p of coneEnds(c)) add(p);
    const inside = (r, p) => { const q = roomBox(r); return p[0] >= q[0] && p[0] <= q[2] && p[1] >= q[1] && p[1] <= q[3]; };
    for (const r of s.rooms) if (inside(r, c.pos) || inside(r, c.target)) addBox(roomBox(r));
    const minSpan = 4;
    const mx = (bb[0] + bb[2]) / 2, my = (bb[1] + bb[3]) / 2;
    if (bb[2] - bb[0] < minSpan) { bb[0] = mx - minSpan / 2; bb[2] = mx + minSpan / 2; }
    if (bb[3] - bb[1] < minSpan) { bb[1] = my - minSpan / 2; bb[3] = my + minSpan / 2; }
  }
  const bw = Math.max(bb[2] - bb[0], 1), bh = Math.max(bb[3] - bb[1], 1);
  view.ppm = clamp(Math.min((w - 64) / (bw * 1.08), (h - 64) / (bh * 1.08)), 2, 600);
  view.cx = (bb[0] + bb[2]) / 2;
  view.cy = (bb[1] + bb[3]) / 2;
  view.fit = kind;
}
function zoomAt(sx, sy, factor) {
  const [wx, wy] = S2W(sx, sy);
  view.ppm = clamp(view.ppm * factor, 2, 600);
  view.cx = wx - (sx - sizes.plan.w / 2) / view.ppm;
  view.cy = wy + (sy - sizes.plan.h / 2) / view.ppm;
  requestDraw('plan');
}

// ---------------------------------------------------------------- plan overlay (SVG over the canvas)
function sideFrame(side, r) {
  const [x0, x1] = r.x, [y0, y1] = r.y;
  if (side === 'N') return { p: (u) => [u, y1], n: [0, -1] };
  if (side === 'S') return { p: (u) => [u, y0], n: [0, 1] };
  if (side === 'E') return { p: (u) => [x1, u], n: [-1, 0] };
  return { p: (u) => [x0, u], n: [1, 0] };
}
planSvg.innerHTML = `<g id="plGrid"></g><g id="plBase"></g><g id="plOthers"></g><g id="plSel"></g><g id="plLabels"></g>
<g class="handle h-aim" id="hAim" tabindex="0" role="button" aria-label="Aim point. Drag it, or use the arrow keys to move it 5 cm (Shift: 50 cm)."><circle class="hit" r="16"></circle><circle class="ring" r="6.5"></circle><path class="cross" d="M-11 0H-4M4 0H11M0 -11V-4M0 4V11"></path></g>
<g class="handle h-cam" id="hCam" tabindex="0" role="button" aria-label="Camera position. Drag it, or use the arrow keys to move it 5 cm (Shift: 50 cm). The aim point stays put."><circle class="hit" r="16"></circle><g class="glyph"><rect class="body" x="-10" y="-7" width="13" height="14" rx="2.5"></rect><path class="body" d="M3 -3.5L11 -7.5V7.5L3 3.5Z"></path></g></g>
<g id="plHud"></g>`;
const hCam = $('#hCam'), hAim = $('#hAim');
const n1 = (v) => v.toFixed(1);
function stepFor(ppm, minPx) { for (const s of [0.25, 0.5, 1, 2, 5, 10, 20, 50]) if (s * ppm >= minPx) return s; return 100; }
function conePath(c, stub) {
  const pts = stub ? stubEnds(c, stub) : coneEnds(c);
  const A = angles(c);
  const P = pts.map(([x, y]) => W2S(x, y));
  if (A.top) return `M${P.map((p) => n1(p[0]) + ' ' + n1(p[1])).join('L')}Z`;
  return `M${n1(P[0][0])} ${n1(P[0][1])}L${n1(P[1][0])} ${n1(P[1][1])}L${n1(P[2][0])} ${n1(P[2][1])}Z`;
}
function planOverlay(b, w, h) {
  const s = b.s, k = view.ppm;
  const X = (x) => n1(sizes.plan.w / 2 + (x - view.cx) * k), Y = (y) => n1(sizes.plan.h / 2 - (y - view.cy) * k);
  planSvg.setAttribute('viewBox', `0 0 ${w} ${h}`);
  // grid with axis numbers
  const [wx0, wy1] = S2W(0, 0), [wx1, wy0] = S2W(w, h);
  const step = stepFor(k, 34);
  let g = '';
  const fmtAx = (v) => (Math.abs(v - Math.round(v)) < 1e-6 ? String(Math.round(v)) : v.toFixed(2).replace(/0$/, ''));
  for (let i = Math.ceil(wx0 / step); i * step <= wx1; i++) { const x = i * step; g += `<line x1="${X(x)}" y1="0" x2="${X(x)}" y2="${h}" class="${i === 0 ? 'g0' : 'g'}"/>`; }
  for (let i = Math.ceil(wy0 / step); i * step <= wy1; i++) { const y = i * step; g += `<line x1="0" y1="${Y(y)}" x2="${w}" y2="${Y(y)}" class="${i === 0 ? 'g0' : 'g'}"/>`; }
  const labelStep = step * (step * k < 48 ? 2 : 1);
  for (let i = Math.ceil(wx0 / labelStep); i * labelStep <= wx1; i++) { const x = i * labelStep; const sx = +X(x); if (sx > 22 && sx < w - 50) g += `<text class="ax" x="${n1(sx + 3)}" y="13">${fmtAx(x)}</text>`; }
  for (let i = Math.ceil(wy0 / labelStep); i * labelStep <= wy1; i++) { const y = i * labelStep; const sy = +Y(y); if (sy > 26 && sy < h - 40) g += `<text class="ax" x="4" y="${n1(sy - 3)}">${fmtAx(y)}</text>`; }
  $('#plGrid').innerHTML = g;

  // walls, openings, items above the cut, people
  let base = '';
  const labels = []; // { x, y, text, cls, anchor, prio, size }
  for (const r of s.rooms) {
    const t = r.wallThickness ?? 0.12;
    for (const side of ['N', 'E', 'S', 'W']) {
      if ((r.omit || []).includes(side)) continue;
      const fr = sideFrame(side, r);
      const along = side === 'N' || side === 'S';
      const [a0, a1] = along ? [r.x[0] - t, r.x[1] + t] : [r.y[0], r.y[1]];
      const off = [-fr.n[0] * t / 2, -fr.n[1] * t / 2];
      const ops = (r.openings || []).filter((q) => q.side === side).sort((p, q) => p.from - q.from);
      let at = a0;
      const sw = Math.max(t * k, 2).toFixed(1);
      const seg = (a, c2, cls = 'wall', extra = '') => {
        if (c2 - a <= 0) return;
        const p = fr.p(a), q = fr.p(c2);
        base += `<line x1="${X(p[0] + off[0])}" y1="${Y(p[1] + off[1])}" x2="${X(q[0] + off[0])}" y2="${Y(q[1] + off[1])}" class="${cls}" stroke-width="${cls === 'wall' ? sw : (t * k * 0.45).toFixed(1)}"${extra}/>`;
      };
      for (const op of ops) {
        seg(at, op.from);
        at = op.to;
        const p = fr.p(op.from), q = fr.p(op.to);
        if (op.kind === 'window') seg(op.from, op.to, 'win');
        else if (op.kind === 'glass') {
          base += `<line x1="${X(p[0])}" y1="${Y(p[1])}" x2="${X(q[0])}" y2="${Y(q[1])}" class="glass"/>`;
          for (const u of [op.from, op.to, ...(op.mullions || [])]) { const m = fr.p(u); base += `<rect x="${n1(+X(m[0]) - 3)}" y="${n1(+Y(m[1]) - 3)}" width="6" height="6" class="mull"/>`; }
        } else if (op.kind === 'opening' || op.kind === 'shutter') {
          base += `<line x1="${X(p[0] + off[0])}" y1="${Y(p[1] + off[1])}" x2="${X(q[0] + off[0])}" y2="${Y(q[1] + off[1])}" class="${op.kind === 'shutter' ? 'shut' : 'open'}"/>`;
        } else if (op.kind === 'door' || op.kind === 'doubledoor') {
          const leaves = op.kind === 'doubledoor' ? [[op.from, (op.to - op.from) / 2, 1], [op.to, (op.to - op.from) / 2, -1]] : [[op.hinge === 'to' ? op.to : op.from, op.to - op.from, op.hinge === 'to' ? -1 : 1]];
          for (const [hu, lw, sg] of leaves) {
            const hp = fr.p(hu), tip = fr.p(hu + sg * lw);
            const swp = [hp[0] + fr.n[0] * lw, hp[1] + fr.n[1] * lw];
            base += `<line x1="${X(hp[0])}" y1="${Y(hp[1])}" x2="${X(swp[0])}" y2="${Y(swp[1])}" class="door"/>`;
            const ax = +X(swp[0]) - +X(hp[0]), ay = +Y(swp[1]) - +Y(hp[1]), bx = +X(tip[0]) - +X(hp[0]), by = +Y(tip[1]) - +Y(hp[1]);
            const sweep = ax * by - ay * bx > 0 ? 1 : 0;
            base += `<path d="M${X(swp[0])} ${Y(swp[1])}A${n1(lw * k)} ${n1(lw * k)} 0 0 ${sweep} ${X(tip[0])} ${Y(tip[1])}" class="swing"/>`;
          }
        }
        if (op.tag) {
          const m = fr.p((op.from + op.to) / 2);
          labels.push({ x: +X(m[0] - fr.n[0] * (t + 0.28)), y: +Y(m[1] - fr.n[1] * (t + 0.28)) + 4, text: op.tag, prio: 3 });
        }
      }
      seg(at, a1);
    }
    if (r.label) labels.push({ x: +X((r.x[0] + r.x[1]) / 2), y: +Y(r.y[0]) - 9, text: r.label, cls: 'room-l', prio: 7, size: 11.5 });
  }
  for (const o of s.objects) {
    if (o.kind === 'mark' && o.size && o.plan !== false) {   // a mark is plan only, never built: draw its outline here
      const [sx, sy] = o.size;
      base += `<g transform="translate(${X(o.pos[0])} ${Y(o.pos[1])}) rotate(${o.yaw || 0})"><rect x="${n1(-sx * k / 2)}" y="${n1(-sy * k / 2)}" width="${n1(sx * k)}" height="${n1(sy * k)}" fill="none" stroke="currentColor" stroke-dasharray="4 3" opacity="0.7"/></g>`;
      if (o.tag) { const [lx, ly] = o.tagAt || [0, 0]; labels.push({ x: +X(o.pos[0] + lx), y: +Y(o.pos[1] + ly) + 4, text: o.tag, prio: 4 }); }
      continue;
    }
    if (o.plan === false || !o.size || o.kind === 'light' || o.kind === 'mark') continue;
    const z0 = o.pos[2] || 0;
    if (z0 > CUT) {
      const [sx, sy] = o.size;
      base += `<g transform="translate(${X(o.pos[0])} ${Y(o.pos[1])}) rotate(${o.yaw || 0})"><rect x="${n1(-sx * k / 2)}" y="${n1(-sy * k / 2)}" width="${n1(Math.max(sx * k, 2))}" height="${n1(Math.max(sy * k, 2))}" class="high"/></g>`;
    }
    if (o.tag) { const [lx, ly] = o.tagAt || [0, 0]; labels.push({ x: +X(o.pos[0] + lx), y: +Y(o.pos[1] + ly) + 4, text: o.tag, prio: 4 }); }
  }
  for (const p of s.people) {
    const [fx2, fy2] = dirOf(p.facing || 0);
    const r = Math.max((p.shoulders || 0.44) / 2 * k, 4);
    const px = +X(p.feet[0]), py = +Y(p.feet[1]);
    base += `<circle cx="${n1(px)}" cy="${n1(py)}" r="${n1(r)}" class="person"/>`;
    base += `<line x1="${n1(px)}" y1="${n1(py)}" x2="${X(p.feet[0] + fx2 * 0.42)}" y2="${Y(p.feet[1] + fy2 * 0.42)}" class="face"/>`;
    base += `<circle cx="${X(p.feet[0] + fy2 * 0.2)}" cy="${Y(p.feet[1] - fx2 * 0.2)}" r="3.4" class="rsh"/>`;
    labels.push({ x: px + r + 4, y: py - r - 2, text: p.tag || p.label || p.id, cls: 'ptag', anchor: 'start', prio: 2 });
  }
  $('#plBase').innerHTML = base;

  // other cameras of this location (toggle)
  let others = '';
  if (ui.others) {
    for (const sh of SCENES[SHOTS[cur].set].shots) {
      if (sh.id === cur) continue;
      const c = working(sh.id);
      const [px, py] = W2S(c.pos[0], c.pos[1]);
      const stub = angles(c).top ? '' : `<path class="stub" d="${conePath(c, 0.9)}"/>`;
      others += `<g class="other" data-shot="${esc(sh.id)}"><title>${esc(sh.id)}: select this shot</title><path class="full" d="${conePath(c)}"/>${stub}<circle cx="${n1(px)}" cy="${n1(py)}" r="3.5"/></g>`;
      labels.push({ x: px + 6, y: py - 6, text: sh.planLabel || sh.id, cls: 'other-l', anchor: 'start', prio: 5, size: 11.5, other: sh.id });
    }
  }
  $('#plOthers').innerHTML = others;

  // the selected camera: ghost of the blockout camera when changed, the strong cone, handles
  const c = working(cur), A = angles(c);
  let sel = '';
  if (changedFromScene(cur)) {
    const g0 = sceneCam(cur);
    sel += `<path d="${conePath(g0)}" class="ghost"/>`;
    const [gx, gy] = W2S(g0.pos[0], g0.pos[1]);
    sel += `<circle cx="${n1(gx)}" cy="${n1(gy)}" r="3.5" class="ghost"/>`;
    labels.push({ x: gx + 7, y: gy + 15, text: 'blockout camera', cls: 'ghost-l', anchor: 'start', prio: 1.5, size: 11.5 });
  }
  sel += `<path d="${conePath(c)}" class="cone"/>`;
  const [cx, cy] = W2S(c.pos[0], c.pos[1]), [tx, ty] = W2S(c.target[0], c.target[1]);
  if (!A.top) sel += `<line x1="${n1(cx)}" y1="${n1(cy)}" x2="${n1(tx)}" y2="${n1(ty)}" class="axis-line"/>`;
  $('#plSel').innerHTML = sel;
  hCam.setAttribute('transform', `translate(${n1(cx)} ${n1(cy)})`);
  $('.glyph', hCam).setAttribute('transform', `rotate(${n1(A.bearing - 90)})`);
  hAim.setAttribute('transform', `translate(${n1(tx)} ${n1(ty)})`);
  hAim.style.display = A.top ? 'none' : '';
  const hitR = coarse.matches ? 22 : 16;
  for (const hh of [hCam, hAim]) $('.hit', hh).setAttribute('r', hitR);
  // camera label beside the icon, on the side away from the cone
  const [bx, by] = dirOf(A.bearing);
  const lx = cx - bx * 20, ly = cy + by * 20;
  labels.unshift({ x: lx, y: ly + 4, text: cur, cls: 'cam-l', anchor: bx > 0.3 ? 'end' : bx < -0.3 ? 'start' : 'middle', prio: 0, size: 12.5 });

  // labels: place by priority, hide the ones that would overlap (hover shows them)
  const placed = [[cx - 13, cy - 13, cx + 13, cy + 13]];
  if (!A.top) placed.push([tx - 10, ty - 10, tx + 10, ty + 10]);
  placed.push([w - 44, 0, w, 64], [0, h - 34, 170, h]); // north arrow, scale bar
  let lab = '';
  labels.sort((p, q) => p.prio - q.prio);
  for (const L of labels) {
    const size = L.size || 12;
    const tw = L.text.length * size * 0.58 + 4, th = size + 2;
    const anchor = L.anchor || 'middle';
    let x0 = anchor === 'middle' ? L.x - tw / 2 : anchor === 'end' ? L.x - tw : L.x;
    const shift = x0 < 2 ? 2 - x0 : x0 + tw > w - 2 ? w - 2 - (x0 + tw) : 0;
    if (Math.abs(shift) > tw * 0.6) continue;
    x0 += shift; L.x += shift;
    const bx0 = [x0 - 3, L.y - th + 2, x0 + tw + 3, L.y + 4];
    if (bx0[2] < 0 || bx0[0] > w || bx0[3] < 0 || bx0[1] > h) continue;
    if (L.prio > 0 && placed.some((p) => !(bx0[2] < p[0] || bx0[0] > p[2] || bx0[3] < p[1] || bx0[1] > p[3]))) continue;
    placed.push(bx0);
    lab += `<text x="${n1(L.x)}" y="${n1(L.y)}" text-anchor="${anchor}"${L.cls ? ` class="${L.cls}"` : ''}${L.other ? ` data-shot="${esc(L.other)}" style="cursor:pointer"` : ''}>${esc(L.text)}</text>`;
  }
  $('#plLabels').innerHTML = lab;

  // north arrow and scale bar
  let hud = `<g class="north" transform="translate(${w - 24} 14)"><path d="M0 0L-8 20L0 15L8 20Z"/><text x="0" y="36" text-anchor="middle">N</text></g>`;
  let L = 0.5;
  for (const v of [0.5, 1, 2, 5, 10, 20, 50]) { L = v; if (v * k >= 60) break; }
  const lp = L * k;
  hud += `<g class="scale" transform="translate(14 ${h - 14})"><line x1="0" y1="0" x2="${n1(lp)}" y2="0"/><line class="tick" x1="0" y1="-5" x2="0" y2="3"/><line class="tick" x1="${n1(lp)}" y1="-5" x2="${n1(lp)}" y2="3"/><text x="${n1(lp + 6)}" y="4">${L < 1 ? L * 100 + ' cm' : L + ' m'}</text></g>`;
  $('#plHud').innerHTML = hud;
}

// tooltips: what is under the pointer on the plan
function hitThing(wx, wy) {
  const s = built(cur).s;
  let best = null, bestA = Infinity;
  for (const p of s.people) {
    const r = (p.shoulders || 0.44) / 2 + 0.06;
    if (Math.hypot(wx - p.feet[0], wy - p.feet[1]) <= r) return `${p.tag || p.label || p.id}: ${p.pose || 'stand'}, facing ${Math.round(p.facing || 0)}° (${compassWord(p.facing || 0)})`;
  }
  for (const r of s.rooms) {
    const t = r.wallThickness ?? 0.12;
    for (const op of r.openings || []) {
      const fr = sideFrame(op.side, r);
      const along = op.side === 'N' || op.side === 'S';
      const u = along ? wx : wy, d = along ? Math.abs(wy - fr.p(0)[1]) : Math.abs(wx - fr.p(0)[0]);
      if (u >= op.from && u <= op.to && d <= t / 2 + 0.15) return `${op.tag ? op.tag + ': ' : ''}${op.label || op.kind}, ${Math.round((op.to - op.from) * 100)} cm wide, ${fx(op.z[0])} to ${fx(op.z[1])} m high`;
    }
  }
  for (const o of s.objects) {
    if (!o.size || o.kind === 'light') continue;   // a mark answers a hover too
    if ((o.pos[2] || 0) > CUT && o.plan === false) continue;
    const yaw = (o.yaw || 0) * RAD, dx = wx - o.pos[0], dy = wy - o.pos[1];
    const lx = dx * Math.cos(yaw) - dy * Math.sin(yaw), ly = dx * Math.sin(yaw) + dy * Math.cos(yaw);
    if (Math.abs(lx) <= o.size[0] / 2 && Math.abs(ly) <= o.size[1] / 2) {
      const a = o.size[0] * o.size[1];
      if (a < bestA) { bestA = a; best = o; }
    }
  }
  if (best) return `${best.tag ? best.tag + ': ' : ''}${best.label || best.id}, ${best.size.map((v) => Math.round(v * 100)).join(' x ')} cm${(best.pos[2] || 0) > CUT ? `, ${fx(best.pos[2])} m up` : ''}`;
  return null;
}
const tip = $('#planTip');
let tipTimer = 0;
function showTip(sx, sy, text) {
  if (!text) { tip.hidden = true; return; }
  tip.textContent = text;
  tip.hidden = false;
  const w = sizes.plan.w, tw = tip.offsetWidth, th = tip.offsetHeight;
  tip.style.left = clamp(sx + 14, 4, w - tw - 4) + 'px';
  tip.style.top = clamp(sy + 16, 4, sizes.plan.h - th - 4) + 'px';
}

// ---------------------------------------------------------------- editing the camera
function editCam(c, opts = {}) {
  c = normCam(c);
  const st = S(cur);
  const base = st.camera || sceneCam(cur);
  if (sameCam(c, base)) delete st.draft; else st.draft = c;
  st.at = nowISO();
  writeStore();
  if (!opts.quiet) onCamChange();
}
function planFoot() {
  const sc = SCENES[SHOTS[cur].set];
  $('#planFoot').textContent = `${changedFromScene(cur) ? 'Dashed cone: the blockout camera. ' : ''}North up. Origin: ${sc.originShort || sc.origin || '(0, 0)'}, x east, y north. Cut at ${CUT} m.`;
}
function onCamChange() {
  planFoot();
  updateAngle();
  requestDraw();
  scheduleWords();
  const st = camStatus(cur);
  if (st !== onCamChange.last) { onCamChange.last = st; renderRail(); }
  updateCounts();
}
const snap = (v, free) => (free ? v : Math.round(v / 0.05) * 0.05);
function moveCam(x, y, both) {
  const c = working(cur), A = angles(c);
  if (both || A.top) {
    const dx = x - c.pos[0], dy = y - c.pos[1];
    c.pos = [x, y, c.pos[2]];
    c.target = [c.target[0] + dx, c.target[1] + dy, c.target[2]];
  } else {
    if (Math.hypot(c.target[0] - x, c.target[1] - y) < 0.06) return;
    c.pos = [x, y, c.pos[2]];
  }
  editCam(c);
}
function moveAim(x, y) {
  const c = working(cur);
  if (Math.hypot(c.pos[0] - x, c.pos[1] - y) < 0.06) return;
  c.target = [x, y, c.target[2]];
  editCam(c);
}
function setAngle(key, v) {
  const c = working(cur), A = angles(c);
  if (!Number.isFinite(v)) return;
  if (key === 'x' || key === 'y') {
    const p = key === 'x' ? [v, A.y] : [A.x, v];
    if (A.top) moveCam(p[0], p[1], true); else moveCam(p[0], p[1], false);
    return;
  }
  if (key === 'height') {
    const z = clamp(v, 0.1, 60), dz = z - c.pos[2];
    c.pos = [c.pos[0], c.pos[1], z];
    c.target = [c.target[0], c.target[1], c.target[2] + dz];
    return editCam(c);
  }
  if (key === 'bearing') return editCam(fromAngles(c.pos, ((v % 360) + 360) % 360, A.tilt, A.dist, c.focal, c.roll || 0));
  if (key === 'tilt') return editCam(fromAngles(c.pos, A.bearing, clamp(v, -90, 60), A.dist, c.focal, c.roll || 0));
  if (key === 'roll') { c.roll = clamp(v, -45, 45); return editCam(c); }
  if (key === 'focal') { c.focal = clamp(v, 10, 135); return editCam(c); }
}
function resetCam() {
  const st = S(cur);
  if (st.camera) st.draft = normCam(sceneCam(cur)); else delete st.draft;
  if (st.camera && sameCam(st.draft, st.camera)) delete st.draft;
  writeStore(); onCamChange();
}
function backToSaved() { const st = S(cur); delete st.draft; writeStore(); onCamChange(); }
function saveCam() {
  const st = S(cur);
  if (!st.draft) return;
  if (sameCam(st.draft, sceneCam(cur))) delete st.camera; else st.camera = st.draft;
  delete st.draft;
  st.at = nowISO();
  writeStore(true); onCamChange();
  flash('Camera saved for ' + cur);
}

// ---------------------------------------------------------------- plan pointer and keys
const ptrs = new Map();
let pdrag = null;
const localPt = (e, el) => { const r = el.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
planSvg.addEventListener('pointerdown', (e) => {
  if (e.button > 0) return;
  showTip(0, 0, null);
  const pt = localPt(e, planSvg);
  ptrs.set(e.pointerId, pt);
  if (ptrs.size === 2) {
    const [a, b2] = [...ptrs.values()];
    pdrag = { kind: 'pinch', d0: Math.hypot(a[0] - b2[0], a[1] - b2[1]), ppm0: view.ppm, mid: [(a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2], c0: [view.cx, view.cy] };
    return;
  }
  const handle = e.target.closest && e.target.closest('.handle');
  if (handle) {
    e.preventDefault();
    handle.focus({ preventScroll: true });
    const c = working(cur);
    pdrag = { kind: handle === hCam ? 'cam' : 'aim', id: e.pointerId, c0: c, w0: S2W(...pt) };
    planSvg.setPointerCapture(e.pointerId);
    planStage.classList.add('dragging');
    planStage.style.touchAction = 'none';
    return;
  }
  const other = e.target.closest && (e.target.closest('.other') || e.target.closest('text[data-shot]'));
  pdrag = { kind: e.pointerType === 'touch' ? 'tap' : 'pan', id: e.pointerId, p0: pt, c0: [view.cx, view.cy], moved: false, other: other ? other.dataset.shot : null };
  if (pdrag.kind === 'pan') { planSvg.setPointerCapture(e.pointerId); }
});
planSvg.addEventListener('pointermove', (e) => {
  const pt = localPt(e, planSvg);
  if (ptrs.has(e.pointerId)) ptrs.set(e.pointerId, pt);
  if (!pdrag) {
    if (e.pointerType === 'mouse') {
      const onHandle = e.target.closest && e.target.closest('.handle, .other, text[data-shot]');
      clearTimeout(tipTimer);
      if (onHandle) { showTip(0, 0, null); return; }
      tipTimer = setTimeout(() => showTip(pt[0], pt[1], hitThing(...S2W(...pt))), 60);
    }
    return;
  }
  if (pdrag.kind === 'pinch') {
    if (ptrs.size < 2) return;
    const [a, b2] = [...ptrs.values()];
    const d = Math.hypot(a[0] - b2[0], a[1] - b2[1]);
    const [wx, wy] = [pdrag.c0[0] + (pdrag.mid[0] - sizes.plan.w / 2) / pdrag.ppm0, pdrag.c0[1] - (pdrag.mid[1] - sizes.plan.h / 2) / pdrag.ppm0];
    view.ppm = clamp(pdrag.ppm0 * d / Math.max(pdrag.d0, 1), 2, 600);
    const mid = [(a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2];
    view.cx = wx - (mid[0] - sizes.plan.w / 2) / view.ppm;
    view.cy = wy + (mid[1] - sizes.plan.h / 2) / view.ppm;
    requestDraw('plan');
    return;
  }
  if (e.pointerId !== pdrag.id) return;
  if (pdrag.kind === 'cam' || pdrag.kind === 'aim') {
    const [wx, wy] = S2W(...pt);
    const free = e.altKey;
    if (pdrag.kind === 'aim') return moveAim(snap(wx, free), snap(wy, free));
    const c0 = pdrag.c0;
    if (e.shiftKey) {
      const dx = snap(wx - pdrag.w0[0], free), dy = snap(wy - pdrag.w0[1], free);
      const c = structuredClone(c0);
      c.pos = [c0.pos[0] + dx, c0.pos[1] + dy, c0.pos[2]];
      c.target = [c0.target[0] + dx, c0.target[1] + dy, c0.target[2]];
      return editCam(c);
    }
    return moveCam(snap(wx, free), snap(wy, free), false);
  }
  const moved = Math.hypot(pt[0] - pdrag.p0[0], pt[1] - pdrag.p0[1]);
  if (moved > 4) pdrag.moved = true;
  if (pdrag.kind === 'pan' && pdrag.moved) {
    planStage.classList.add('panning');
    view.cx = pdrag.c0[0] - (pt[0] - pdrag.p0[0]) / view.ppm;
    view.cy = pdrag.c0[1] + (pt[1] - pdrag.p0[1]) / view.ppm;
    view.fit = null;
    requestDraw('plan');
  }
});
function endPlanDrag(e) {
  ptrs.delete(e.pointerId);
  if (!pdrag) return;
  if (pdrag.kind === 'pinch') { if (ptrs.size === 0) pdrag = null; return; }
  if (e.pointerId !== pdrag.id) return;
  const d = pdrag;
  pdrag = null;
  planStage.classList.remove('dragging', 'panning');
  planStage.style.touchAction = '';
  try { planSvg.releasePointerCapture(e.pointerId); } catch (_) { /* not captured */ }
  if ((d.kind === 'pan' || d.kind === 'tap') && !d.moved && e.type === 'pointerup') {
    if (d.other) { go(d.other); return; }
    if (d.kind === 'tap') {
      const pt = localPt(e, planSvg);
      showTip(pt[0], pt[1], hitThing(...S2W(...pt)));
      clearTimeout(tipTimer);
      tipTimer = setTimeout(() => showTip(0, 0, null), 2600);
    }
  }
}
planSvg.addEventListener('pointerup', endPlanDrag);
planSvg.addEventListener('pointercancel', endPlanDrag);
planSvg.addEventListener('pointerleave', (e) => { if (e.pointerType === 'mouse' && !pdrag) { clearTimeout(tipTimer); showTip(0, 0, null); } });
planSvg.addEventListener('touchstart', (e) => {
  if (e.touches.length >= 2) { e.preventDefault(); return; }
  if (e.target.closest && e.target.closest('.handle')) e.preventDefault();
}, { passive: false });
planSvg.addEventListener('wheel', (e) => {
  e.preventDefault();
  const pt = localPt(e, planSvg);
  const dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
  zoomAt(pt[0], pt[1], Math.exp(-dy * 0.0016));
  view.fit = null;
}, { passive: false });
for (const [el, kind] of [[hCam, 'cam'], [hAim, 'aim']]) {
  el.addEventListener('keydown', (e) => {
    const dirs = { ArrowUp: [0, 1], ArrowDown: [0, -1], ArrowLeft: [-1, 0], ArrowRight: [1, 0] };
    const d = dirs[e.key];
    if (!d) return;
    e.preventDefault();
    e.stopPropagation();
    const step = e.shiftKey ? 0.5 : 0.05;
    const c = working(cur);
    if (kind === 'aim') moveAim(c.target[0] + d[0] * step, c.target[1] + d[1] * step);
    else moveCam(c.pos[0] + d[0] * step, c.pos[1] + d[1] * step, e.altKey);
  });
}
$('#fitShotBtn').addEventListener('click', () => { fitView('shot'); requestDraw('plan'); });
$('#fitRoomBtn').addEventListener('click', () => { fitView('room'); requestDraw('plan'); });
$('#zoomIn').addEventListener('click', () => zoomAt(sizes.plan.w / 2, sizes.plan.h / 2, 1.35));
$('#zoomOut').addEventListener('click', () => zoomAt(sizes.plan.w / 2, sizes.plan.h / 2, 1 / 1.35));
$('#othersBtn').addEventListener('click', () => { store.ui.others = !ui.others; writeStore(); syncToggles(); requestDraw('plan'); });

// ---------------------------------------------------------------- camera pane: look, orbit, lens, overlay
const cptrs = new Map();
let cdrag = null;
camStage.addEventListener('pointerdown', (e) => {
  if (e.button > 0) return;
  if (e.target.closest('#wipeBar')) {
    cdrag = { kind: 'wipe', id: e.pointerId };
    camStage.setPointerCapture(e.pointerId);
    e.preventDefault();
    return;
  }
  cptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (cptrs.size === 2) {
    const [a, b2] = [...cptrs.values()];
    cdrag = { kind: 'pinch', d0: Math.hypot(a[0] - b2[0], a[1] - b2[1]), f0: working(cur).focal };
    return;
  }
  if (e.pointerType === 'touch' && !ui.adjust) return;
  const c = working(cur);
  cdrag = { kind: ui.orbit ? 'orbit' : 'look', id: e.pointerId, x: e.clientX, y: e.clientY, c0: c, A0: angles(c) };
  camStage.setPointerCapture(e.pointerId);
  camStage.classList.add('dragging');
  e.preventDefault();
});
camStage.addEventListener('pointermove', (e) => {
  if (cptrs.has(e.pointerId)) cptrs.set(e.pointerId, [e.clientX, e.clientY]);
  if (!cdrag) return;
  if (cdrag.kind === 'wipe') {
    const r = camStage.getBoundingClientRect();
    store.ui.wipe = clamp((e.clientX - r.left) / r.width, 0, 1);
    updateCompare(); writeStore();
    return;
  }
  if (cdrag.kind === 'pinch') {
    if (cptrs.size < 2) return;
    const [a, b2] = [...cptrs.values()];
    const d = Math.hypot(a[0] - b2[0], a[1] - b2[1]);
    const c = working(cur);
    c.focal = clamp(cdrag.f0 * d / Math.max(cdrag.d0, 1), 10, 135);
    editCam(c);
    return;
  }
  if (e.pointerId !== cdrag.id) return;
  const dx = e.clientX - cdrag.x, dy = e.clientY - cdrag.y;
  const { c0, A0 } = cdrag;
  if (cdrag.kind === 'look') {
    const k = hfov(c0.focal) / camStage.clientWidth;
    editCam(fromAngles(c0.pos, A0.bearing - dx * k, A0.tilt + dy * k, A0.dist, c0.focal, c0.roll || 0));
  } else {
    const t = c0.target, v = [c0.pos[0] - t[0], c0.pos[1] - t[1], c0.pos[2] - t[2]];
    const hd = Math.hypot(v[0], v[1]), dist = Math.hypot(v[0], v[1], v[2]);
    const az = (hd > 1e-3 ? compassOf(v[0], v[1]) : (A0.bearing + 180) % 360) - dx * 0.35;
    const el = clamp(Math.atan2(v[2], hd) / RAD + dy * 0.3, -60, 89.4);
    const [ux, uy] = dirOf(az);
    const pos = [t[0] + ux * dist * Math.cos(el * RAD), t[1] + uy * dist * Math.cos(el * RAD), Math.max(0.1, t[2] + dist * Math.sin(el * RAD))];
    editCam({ pos, target: [...t], focal: c0.focal, roll: c0.roll || 0 });
  }
});
function endCamDrag(e) {
  cptrs.delete(e.pointerId);
  if (!cdrag) return;
  if (cdrag.kind === 'pinch') { if (cptrs.size === 0) cdrag = null; return; }
  if (cdrag.id !== undefined && e.pointerId !== cdrag.id && cdrag.kind !== 'wipe') return;
  cdrag = null;
  camStage.classList.remove('dragging');
  try { camStage.releasePointerCapture(e.pointerId); } catch (_) { /* not captured */ }
}
camStage.addEventListener('pointerup', endCamDrag);
camStage.addEventListener('pointercancel', endCamDrag);
camStage.addEventListener('touchstart', (e) => { if (e.touches.length >= 2 || ui.adjust) e.preventDefault(); }, { passive: false });
camStage.addEventListener('wheel', (e) => {
  e.preventDefault();
  let d = e.deltaY || e.deltaX;
  if (e.deltaMode === 1) d *= 16;
  const c = working(cur);
  if (e.shiftKey) {
    const A = angles(c);
    const step = -Math.sign(d) * Math.max(0.05, A.dist * 0.06);
    if (A.dist - step < 0.2) return;
    const u = [(c.target[0] - c.pos[0]) / A.dist, (c.target[1] - c.pos[1]) / A.dist, (c.target[2] - c.pos[2]) / A.dist];
    c.pos = [c.pos[0] + u[0] * step, c.pos[1] + u[1] * step, Math.max(0.1, c.pos[2] + u[2] * step)];
    return editCam(c);
  }
  let f = Math.round(c.focal * Math.exp(-d * 0.0012));
  if (f === c.focal) f = c.focal + (d < 0 ? 1 : -1);
  c.focal = clamp(f, 10, 135);
  editCam(c);
}, { passive: false });
const wipeBar = $('#wipeBar');
wipeBar.addEventListener('keydown', (e) => {
  const d = { ArrowLeft: -0.05, ArrowRight: 0.05 }[e.key];
  if (!d) return;
  e.preventDefault(); e.stopPropagation();
  store.ui.wipe = clamp(ui.wipe + d, 0, 1); updateCompare(); writeStore();
});

function camOverlay(b, pc, w, h) {
  const svg = $('#camSvg');
  if (!ui.labels) { svg.innerHTML = ''; return; }
  svg.setAttribute('viewBox', `0 0 ${w} ${h}`);
  const proj = (p) => { const v = new THREE.Vector3(...p).project(pc); return [(v.x + 1) / 2 * w, (1 - v.y) / 2 * h, v.z]; };
  const front = (p) => { const d = new THREE.Vector3(); pc.getWorldDirection(d); return new THREE.Vector3(...p).sub(pc.position).dot(d) > 0.05; };
  let out = '';
  for (const p of b.s.people) {
    const parts = personParts(p);
    const yaw = (p.facing || 0) * RAD;
    const toWorld = ([lx, ly, lz]) => [p.feet[0] + lx * Math.cos(yaw) + ly * Math.sin(yaw), p.feet[1] - lx * Math.sin(yaw) + ly * Math.cos(yaw), lz + (p.z || 0)];
    for (const part of parts) if (part.hand) {
      const wp = toWorld(part.seg[1]);
      if (!front(wp)) continue;
      const [x, y] = proj(wp);
      out += `<text x="${n1(x + 6)}" y="${n1(y - 6)}" fill="${part.hand === 1 ? '#ff7a66' : '#6fb4ff'}">${part.hand === 1 ? 'R' : 'L'}</text>`;
    }
    const head = parts.find((x) => x.head);
    if (head) {
      const wp = toWorld([head.head[0], head.head[1], head.head[2] + head.r * 2.2]);
      if (front(wp)) { const [x, y] = proj(wp); out += `<text x="${n1(x)}" y="${n1(y)}" fill="#fff" text-anchor="middle">${esc(p.tag || p.id)}</text>`; }
    }
  }
  svg.innerHTML = out;
}

// ---------------------------------------------------------------- compare with the first frame
function frameSrc(id) {
  const m = SHOTS[id];
  if (!m.thumb && !m.full) return null;
  return { thumb: m.thumb || null, full: m.full || null }; // relative URLs written by build_page.py
}
let frameShown = null; // the src currently displayed (thumb, then full once loaded)
function updateCompare() {
  const img = $('#cmpImg'), note = $('#camNote');
  const mode = ui.compare;
  const has = !!frameShown;
  if (has && img.getAttribute('src') !== frameShown) img.src = frameShown;
  img.style.clipPath = '';
  img.style.opacity = '';
  wipeBar.hidden = true;
  note.hidden = true;
  let show = false;
  if (has && ui.holdB) { show = true; note.textContent = 'First frame (b held)'; note.hidden = false; }
  else if (has && mode === 'wipe') {
    show = true;
    const p = ui.wipe;
    img.style.clipPath = `inset(0 ${((1 - p) * 100).toFixed(2)}% 0 0)`;
    wipeBar.hidden = false;
    wipeBar.style.left = (p * 100).toFixed(2) + '%';
    wipeBar.setAttribute('aria-valuenow', Math.round(p * 100));
    note.textContent = 'Left: first frame. Right: blockout.';
    note.hidden = false;
  } else if (has && mode === 'onion') {
    show = true; img.style.opacity = ui.onion;
    note.textContent = `First frame over blockout, ${Math.round(ui.onion * 100)} percent`; note.hidden = false;
  } else if (has && mode === 'blink') {
    show = ui.blinkPhase;
    note.textContent = show ? 'First frame' : 'Blockout'; note.hidden = false;
  }
  img.hidden = !show;
  clearInterval(ui.blinkTimer);
  ui.blinkTimer = 0;
  if (has && mode === 'blink' && !ui.holdB) ui.blinkTimer = setInterval(() => { ui.blinkPhase = !ui.blinkPhase; const on = ui.blinkPhase; img.hidden = !on; note.textContent = on ? 'First frame' : 'Blockout'; }, 700);
  for (const btn of document.querySelectorAll('#framePane [data-cmp]')) btn.setAttribute('aria-pressed', String(btn.dataset.cmp === mode));
  const on = $('#onionWrap');
  if (on) on.hidden = mode !== 'onion';
}
function renderFrame() {
  const pane = $('#framePane');
  const m = SHOTS[cur];
  const src = frameSrc(cur);
  const cap = !src ? '' : m.alt ? `of ${m.base}` : '';
  const seg = ['side:Side by side', 'wipe:Wipe', 'onion:Onion', 'blink:Blink'].map((x) => { const [k, l] = x.split(':'); return `<button type="button" data-cmp="${k}" aria-pressed="false"${src ? '' : ' disabled'}>${l}</button>`; }).join('');
  pane.innerHTML = `<div class="pane-head"><h2>First frame</h2>${cap ? `<span class="lens">${esc(cap)}</span>` : ''}
    <div class="tools"><label class="onion" id="onionWrap" hidden><span class="ot">Opacity</span> <input type="range" id="onionRange" min="0" max="100" value="${Math.round(ui.onion * 100)}" aria-label="Onion opacity"></label>
    <div class="seg" role="group" aria-label="Compare the first frame with the camera view">${seg}</div></div></div>
    <div class="stage frame-stage">${src ? `<a href="${esc(src.full || src.thumb)}" target="_blank" rel="noopener" title="Open the full-size first frame"><img id="frameImg" alt="${esc(m.alt ? `First frame of ${m.base}` : `First frame of ${cur}`)}" src="${esc(src.thumb || src.full)}"></a>` : '<div class="frame-none">No first frame yet</div>'}</div>`;
  frameShown = src ? (src.thumb || src.full) : null;
  if (src && src.full && src.thumb) {
    const want = cur, im = new Image();
    im.onload = () => { if (cur !== want) return; frameShown = src.full; const fi = $('#frameImg'); if (fi) fi.src = src.full; updateCompare(); };
    im.src = src.full;
  }
  for (const btn of pane.querySelectorAll('[data-cmp]')) btn.addEventListener('click', () => { store.ui.compare = btn.dataset.cmp; ui.blinkPhase = false; writeStore(); updateCompare(); });
  $('#onionRange').addEventListener('input', (e) => { store.ui.onion = +e.target.value / 100; writeStore(); updateCompare(); });
  updateCompare();
}

// ---------------------------------------------------------------- angle panel
function focalToSlider(f) { return Math.round(1000 * Math.log(f / 10) / Math.log(13.5)); }
function sliderToFocal(v) { return 10 * Math.pow(13.5, v / 1000); }
let hMax = 6;
function renderAngle() {
  hMax = Math.max(6, Math.ceil(sceneCam(cur).pos[2] * 1.5));
  const field = (key, label, step, unit, word) => `<label class="fld"><span>${label}</span><span class="val"><input class="num" data-k="${key}" type="number" step="${step}" inputmode="decimal" aria-label="${label}${unit ? ' in ' + (unit === 'm' ? 'metres' : unit === '°' ? 'degrees' : unit) : ''}">${unit ? `<span class="unit">${unit}</span>` : ''}${word ? `<span class="word" data-w="${key}"></span>` : ''}</span></label>`;
  const srow = (key, label, min, max, step, unit) => `<div class="srow"><label for="sl-${key}">${label}</label><input type="range" id="sl-${key}" data-s="${key}" min="${min}" max="${max}" step="${step}"><input class="num" data-k="${key}" type="number" step="${key === 'focal' ? 1 : key === 'height' ? 0.05 : 0.5}" inputmode="decimal" aria-label="${label}${unit === 'm' ? ' in metres' : unit === 'mm' ? ' in millimetres' : ' in degrees'}"><span class="unit" data-w="${key}">${unit}</span></div>`;
  $('#angle').innerHTML = `<div class="ro">
      ${field('x', 'x (east)', 0.05, 'm')}${field('y', 'y (north)', 0.05, 'm')}${field('bearing', 'Bearing', 0.5, '°', true)}
      <div class="fld"><span>To aim point</span><span class="ro-static" data-w="dist"></span></div>
    </div>
    <div class="sliders">
      ${srow('height', 'Height', 0.1, hMax, 0.05, 'm')}
      ${srow('tilt', 'Tilt', -90, 60, 0.5, '°')}
      ${srow('roll', 'Roll', -45, 45, 0.5, '°')}
      ${srow('focal', 'Lens', 0, 1000, 1, 'mm')}
    </div>
    <div class="chips" role="group" aria-label="Lens presets"><span>Lens</span>${[16, 18, 24, 28, 35, 50, 85].map((f) => `<button type="button" class="fchip" data-f="${f}" aria-pressed="false">${f}</button>`).join('')}</div>
    <div class="camrow">
      <button type="button" class="btn" id="resetBtn">Reset to blockout</button>
      <button type="button" class="btn" id="backBtn" hidden>Back to my saved camera</button>
      <button type="button" class="btn primary" id="saveBtn">Save my camera</button>
      <span class="pill" id="unsavedPill" hidden role="status">Camera changed, not saved</span>
    </div>`;
  const panel = $('#angle');
  for (const inp of panel.querySelectorAll('input.num')) {
    inp.addEventListener('input', () => { const v = parseFloat(inp.value); if (Number.isFinite(v)) { setAngle(inp.dataset.k, v); } });
    inp.addEventListener('blur', () => updateAngle(true));
    inp.addEventListener('keydown', (e) => { if (e.key === 'Enter') inp.blur(); });
  }
  for (const sl of panel.querySelectorAll('input[type=range]')) {
    sl.addEventListener('input', () => { sliderActive = sl; const v = +sl.value; setAngle(sl.dataset.s, sl.dataset.s === 'focal' ? sliderToFocal(v) : v); sliderActive = null; });
    if (sl.dataset.s === 'roll') sl.addEventListener('dblclick', () => setAngle('roll', 0));
  }
  for (const ch of panel.querySelectorAll('.fchip')) ch.addEventListener('click', () => setAngle('focal', +ch.dataset.f));
  $('#resetBtn').addEventListener('click', resetCam);
  $('#backBtn').addEventListener('click', backToSaved);
  $('#saveBtn').addEventListener('click', saveCam);
  updateAngle(true);
}
let sliderActive = null;
function updateAngle(force) {
  const c = working(cur), A = angles(c);
  const vals = { x: fx(A.x), y: fx(A.y), bearing: fx(half(A.bearing), 1), height: fx(A.z), tilt: fx(Math.abs(half(A.tilt)) < 0.25 ? 0 : half(A.tilt), 1), roll: fx(half(A.roll), 1), focal: String(Math.round(c.focal)) };
  const panel = $('#angle');
  for (const inp of panel.querySelectorAll('input.num')) {
    if (!force && document.activeElement === inp) continue;
    inp.value = vals[inp.dataset.k];
  }
  for (const sl of panel.querySelectorAll('input[type=range]')) {
    if (sl === sliderActive) continue;
    const k = sl.dataset.s;
    if (k === 'height' && A.z > +sl.max) sl.max = Math.ceil(A.z * 1.5);
    sl.value = k === 'focal' ? focalToSlider(c.focal) : k === 'height' ? A.z : k === 'tilt' ? A.tilt : A.roll;
  }
  const word = (k, t) => { const el = panel.querySelector(`[data-w="${k}"]`); if (el) el.textContent = t; };
  word('bearing', A.top ? `${compassWord(A.bearing)} up` : compassWord(A.bearing));
  word('tilt', A.top ? '° down' : Math.abs(A.tilt) < 0.25 ? '° level' : A.tilt < 0 ? '° down' : '° up');
  word('focal', 'mm');
  word('dist', `${fx(A.dist)} m`);
  for (const ch of panel.querySelectorAll('.fchip')) ch.setAttribute('aria-pressed', String(+ch.dataset.f === Math.round(c.focal)));
  const st = peek(cur);
  const changed = changedFromScene(cur);
  $('#resetBtn').disabled = !changed;
  $('#backBtn').hidden = !(st.camera && st.draft);
  $('#saveBtn').disabled = !st.draft;
  $('#unsavedPill').hidden = !st.draft;
  $('#bbPill').hidden = !st.draft;
  $('#lensLabel').innerHTML = `${Math.round(c.focal)} mm, ${Math.round(hfov(c.focal))}°<span class="vf"> x ${Math.round(vfov(c.focal))}°</span>`;
  $('#camFoot').textContent = `x ${fx(A.x)}  y ${fx(A.y)}  h ${fx(A.z)} m  ${Math.round(A.bearing)}° ${compassWord(A.bearing)}  ${A.top ? 'straight down' : `tilt ${fx(half(A.tilt), 1)}°`}${A.roll ? `  roll ${fx(A.roll, 1)}°` : ''}  aim ${fx(A.dist)} m`;
}

// ---------------------------------------------------------------- band: shot, verdict, question, answers
function chipHTML(id) {
  const m = SHOTS[id];
  if (!m.prior) return '<span class="chip" aria-hidden="true"></span>';
  const v = m.prior[0];
  const t = m.alt ? `${CONFIG.priorLabel} verdict of ${m.base}` : `${CONFIG.priorLabel} verdict: ${v}`;
  return `<span class="chip ${v.toLowerCase()}${m.alt ? ' alt' : ''}" title="${esc(t)}" aria-label="${esc(t)}">${v}</span>`;
}
function renderBand() {
  const m = SHOTS[cur], sh = sceneShot(cur), st = peek(cur);
  const q = sh.decision || '';
  const choices = CHOICES[cur] || null;
  const ans = answerOf(cur);
  const fault = m.prior ? `${CONFIG.priorLabel}${m.alt ? ` (${m.base})` : ''}: ${m.prior[2] || 'no fault noted'}` : (m.applied ? `applied review: ${m.applied}` : '');
  let answers = '';
  if (choices) {
    const all = [...choices, { id: 'other', label: 'Other (write a note)' }];
    answers = `<div class="answers" role="group" aria-label="Quick answers">${all.map((c, i) => `<button type="button" class="ans" data-ans="${esc(c.id)}" aria-pressed="${ans && ans.id === c.id ? 'true' : 'false'}"><span class="k" aria-hidden="true">${i + 1}</span>${esc(c.label)}</button>`).join('')}</div>`;
    if (m.group !== cur || SHOTS[cur + '-ALT']) answers = answers.replace(/<\/div>$/, `<span class="ans-note">One answer for ${esc(m.group)} and ${esc(m.group)}-ALT.</span></div>`);
  }
  const metaT = [m.setup, m.place].filter(Boolean).join(' · ');
  $('#band').innerHTML = `<div class="band-top">
      <span class="bset">${esc(m.set)}</span><h2 class="bid">${esc(cur)}</h2>${chipHTML(cur)}<span class="bdesc" title="${esc(fault + (metaT ? '. ' + metaT : ''))}"><span class="fault">${esc(fault)}</span>
      <span class="meta">${esc(metaT)}</span></span>
      <div class="verdict" role="group" aria-label="Is this blockout right?">
        <button type="button" class="vbtn right" id="rightBtn" aria-pressed="${st.verdict === 'right'}">Right</button>
        <button type="button" class="vbtn wrong" id="wrongBtn" aria-pressed="${st.verdict === 'wrong'}">Wrong</button>
      </div></div>
    ${q ? `<div class="ask"><div class="ask-label">For the director</div><p class="q clamp" id="qText">${md(q)}</p><button type="button" class="more" id="moreBtn" hidden>Show all</button>${answers}${sh.brief ? `<p class="bfill" id="bFill" hidden><span class="bl">Brief</span> ${md(sh.brief)}${sh.notes ? ` <span class="bnote">Blockout: ${md(sh.notes)}</span>` : ''}</p>` : ''}</div>`
      : `<div class="ask none"><div class="ask-label">No open question. Brief and blockout notes</div><p class="q clamp" id="qText">${md(sh.brief || 'No brief.')}${sh.notes ? ` <span class="bnote">Blockout: ${md(sh.notes)}</span>` : ''}</p><button type="button" class="more" id="moreBtn" hidden>Show all</button></div>`}`;
  $('#rightBtn').addEventListener('click', () => mark('right'));
  $('#wrongBtn').addEventListener('click', () => mark('wrong'));
  const qt = $('#qText'), more = $('#moreBtn');
  if (qt && more) {
    if (qt.scrollHeight > qt.clientHeight + 2) more.hidden = false;
    more.addEventListener('click', () => { const open = qt.classList.toggle('clamp'); more.textContent = open ? 'Show all' : 'Show less'; fillBand(); fit(); requestDraw(); });
  }
  fillBand();
  for (const b of document.querySelectorAll('#band [data-ans]')) b.addEventListener('click', () => answer(b.dataset.ans));
}
// On a desktop band of fixed height, a short question leaves room: fill it with the brief, as many lines as fit.
function fillBand() {
  const f = $('#bFill'), band = $('#band');
  if (!f) return;
  f.hidden = true;
  const minH = parseFloat(getComputedStyle(band).minHeight) || 0;
  const qt = $('#qText');
  if (!minH || (qt && !qt.classList.contains('clamp'))) return;
  const br = band.getBoundingClientRect();
  const last = band.querySelector('.ask').lastElementChild.previousElementSibling || band.querySelector('.ask');
  const used = last.getBoundingClientRect().bottom - br.top + 14;
  const lh = 20, lines = Math.floor((minH - used - 8) / lh);
  if (lines < 1) return;
  f.style.webkitLineClamp = String(Math.min(lines, 3));
  f.hidden = false;
  if (band.getBoundingClientRect().height > minH + 0.5) f.hidden = true;
}
function mark(v) {
  const st = S(cur);
  st.verdict = st.verdict === v ? null : v;
  st.at = nowISO();
  writeStore();
  for (const [id, val] of [['rightBtn', 'right'], ['wrongBtn', 'wrong']]) $('#' + id).setAttribute('aria-pressed', String(st.verdict === val));
  renderRail(); updateCounts();
}
function answer(aid) {
  const choices = CHOICES[cur];
  if (!choices) return;
  const g = S(groupOf(cur));
  if (aid === 'other') {
    g.answer = g.answer && g.answer.id === 'other' ? null : { id: 'other', label: 'Other (see note)' };
    if (g.answer) setTimeout(() => $('#noteText').focus(), 0);
  } else {
    const c = choices.find((x) => x.id === aid);
    g.answer = g.answer && g.answer.id === aid ? null : { id: c.id, label: c.label };
  }
  g.at = nowISO();
  writeStore();
  const ans = answerOf(cur);
  for (const b of document.querySelectorAll('#band [data-ans]')) b.setAttribute('aria-pressed', String(!!ans && ans.id === b.dataset.ans));
  renderRail();
}

// ---------------------------------------------------------------- notes and details
function renderNotes() {
  $('#notesBox').innerHTML = `<label for="noteText">Notes for this shot</label><textarea id="noteText" rows="3" placeholder="What should change? Saved as you type."></textarea>`;
  const ta = $('#noteText');
  ta.value = peek(cur).note || '';
  const grow = () => { ta.style.height = 'auto'; ta.style.height = clamp(ta.scrollHeight + 2, 70, 190) + 'px'; };
  let t = 0;
  // The note belongs to the shot it was opened for: go() replaces this textarea while it may still have focus,
  // and the blur that follows must not write the old shot's text into the new shot.
  const id = cur;
  ta.addEventListener('input', () => { grow(); clearTimeout(t); t = setTimeout(() => { const st = S(id); st.note = ta.value; st.at = nowISO(); writeStore(); renderRail(); }, 300); });
  ta.addEventListener('keydown', (e) => { if (e.key === 'Escape') ta.blur(); });
  ta.addEventListener('blur', () => { const st = S(id); if ((st.note || '') !== ta.value) { st.note = ta.value; st.at = nowISO(); writeStore(true); renderRail(); } });
  requestAnimationFrame(grow);
}
function renderDetails() {
  const sh = sceneShot(cur), sc = SCENES[SHOTS[cur].set], b = built(cur);
  const rows = legendRows(b.s).map((r) => `<tr><td>${esc(r[0])}</td><td>${esc(r[1])}<br><span style="color:var(--muted)">${esc(r[2])}</span></td></tr>`).join('');
  const open = store.ui.detailsOpen || {};
  const d = (key, title, body) => `<details data-d="${key}"${open[key] ? ' open' : ''}><summary>${title}</summary><div class="dbody">${body}</div></details>`;
  $('#details').innerHTML =
    d('brief', 'Brief and blockout notes', `<p><b>Brief.</b> ${md(sh.brief || '')}</p>${sh.notes ? `<p><b>Blockout.</b> ${md(sh.notes)}</p>` : ''}<p style="color:var(--muted)">Location <code>${esc(SHOTS[cur].set)}</code> (geometry <code>${esc(SHOTS[cur].set)}.json</code>, shots <code>cameras.json</code>), ${esc(sc.name)}. Origin: ${esc(sc.origin || sc.originShort || '(0, 0)')}.</p>`) +
    d('who', 'Who stands where (for this camera)', '<div id="wordsBox"></div>') +
    d('assume', `Assumptions in ${esc(SHOTS[cur].set)} (${(sc.assumptions || []).length})`, `<ul>${(sc.assumptions || []).map((a) => `<li>${md(a)}</li>`).join('')}</ul>`) +
    d('legend', 'Legend: tags on the plan', rows ? `<table class="legend">${rows}</table>` : '<p>No tags in this location.</p>');
  for (const el of document.querySelectorAll('#details details')) el.addEventListener('toggle', () => { store.ui.detailsOpen = { ...(store.ui.detailsOpen || {}), [el.dataset.d]: el.open }; writeStore(); if (el.dataset.d === 'who' && el.open) renderWords(); });
  renderWords();
}
let wordsTimer = 0;
function scheduleWords() { clearTimeout(wordsTimer); wordsTimer = setTimeout(renderWords, 150); }
function renderWords() {
  const box = $('#wordsBox');
  if (!box) return;
  const det = box.closest('details');
  if (det && !det.open) { box.dataset.stale = '1'; return; }
  const b = built(cur);
  const c = effective(working(cur));
  const s2 = { ...b.s, shot: { ...b.s.shot, camera: c } };
  const L = layout(s2, cameraFor(c, 16 / 9));
  const lines = wordsFor(s2, L);
  box.innerHTML = `${changedFromScene(cur) ? '<p class="computed">Computed for your camera, not the blockout camera.</p>' : ''}<p>${esc(lines[0])}</p><ul>${lines.slice(1).map((t) => `<li>${esc(t)}</li>`).join('')}</ul>`;
}

// ---------------------------------------------------------------- rail
function matches(id, f = ui.filter) {
  const st = peek(id);
  if (f === 'open') return !st.verdict;
  if (f === 'wrong') return st.verdict === 'wrong';
  if (f === 'camera') return !!(st.draft || st.camera);
  if (f === 'notes') return !!(st.note && st.note.trim());
  return true;
}
let railRAF = 0;
// what the shot shows, for the rail: the brief after its framing words ("Insert, top down, locked: ...")
function shortBrief(id) {
  const b = (sceneShot(id).brief || '').replace(/[*_`]/g, '').trim();
  const c = b.indexOf(':');
  let t = c > 0 && c < 70 ? b.slice(c + 1).trim() : b;
  t = t.replace(/^(ALTERNATIVE for [^)]*?\)\s*)/i, '');
  return t ? t[0].toUpperCase() + t.slice(1) : '';
}
function renderRail() { if (!railRAF) railRAF = requestAnimationFrame(() => { railRAF = 0; renderRailNow(); }); }
function renderRailNow() {
  const focused = document.activeElement && document.activeElement.closest && document.activeElement.closest('#locs [data-shot], #locs [data-set]');
  const fKey = focused ? (focused.dataset.shot || 'set:' + focused.dataset.set) : null;
  const curSet = cur ? SHOTS[cur].set : null;
  let html = '';
  for (const set of SETS) {
    const done = set.shots.filter((id) => peek(id).verdict).length;
    const open = set.key === curSet;
    const vis = set.shots.filter((id) => matches(id));
    if (ui.filter !== 'all' && !vis.length && !open) continue;
    html += `<li><button type="button" class="loc" data-set="${esc(set.key)}" aria-expanded="${open}"><span class="ln">${esc(set.name)}</span><span class="lk">${esc(set.key)}</span><span class="lp${done === set.shots.length ? ' done' : ''}" aria-label="${done} of ${set.shots.length} reviewed">${done}/${set.shots.length}</span></button>`;
    if (open) {
      html += '<ul class="shots">';
      for (const id of set.shots) {
        if (!matches(id) && id !== cur) continue;
        const st = peek(id), cs = camStatus(id);
        const markT = st.verdict === 'right' ? '<span class="mark right" aria-label="marked right">&#10003;</span>' : st.verdict === 'wrong' ? '<span class="mark wrong" aria-label="marked wrong">&#10007;</span>' : '<span class="mark"></span>';
        const dot = cs ? `<span class="dot ${cs}" title="${cs === 'draft' ? 'Camera changed, not saved' : 'Camera saved'}" aria-label="${cs === 'draft' ? 'camera changed, not saved' : 'camera saved'}"></span>` : '<span></span>';
        html += `<li><a class="shot" href="#${esc(set.key)}/${esc(id)}" data-shot="${esc(id)}"${id === cur ? ' aria-current="true"' : ''}><span class="sid">${esc(id)}</span>${chipHTML(id)}${markT}${dot}<span class="sdesc">${esc(shortBrief(id))}</span></a></li>`;
      }
      if (!vis.length) html += '<li class="empty-note">No shots match the filter here.</li>';
      html += '</ul>';
    }
    html += '</li>';
  }
  $('#locs').innerHTML = html;
  if (fKey) { const el = fKey.startsWith('set:') ? $(`#locs [data-set="${fKey.slice(4)}"]`) : $(`#locs [data-shot="${fKey}"]`); if (el) el.focus({ preventScroll: true }); }
}
$('#locs').addEventListener('click', (e) => {
  const loc = e.target.closest('.loc');
  if (loc) {
    const set = SET_OF[loc.dataset.set];
    if (SHOTS[cur].set === set.key) return;
    const first = set.shots.find((id) => !peek(id).verdict) || set.shots[0];
    go(first);
    return;
  }
  const a = e.target.closest('.shot');
  if (a) { e.preventDefault(); go(a.dataset.shot); if (isDrawer()) closeRail(); }
});
$('#filter').addEventListener('change', (e) => { store.ui.filter = e.target.value; writeStore(); renderRail(); });
function updateCounts() {
  let r = 0, w = 0;
  for (const id of ORDER) { const v = peek(id).verdict; if (v === 'right') r++; else if (v === 'wrong') w++; }
  $('#counts').innerHTML = `<b>${r}</b> right <span class="w"><b>${w}</b> wrong</span> <b>${ORDER.length - r - w}</b> open`;
  $('#counts').setAttribute('aria-label', `${r} right, ${w} wrong, ${ORDER.length - r - w} open`);
}
const isDrawer = () => innerWidth < 1280;
function openRail() {
  $('#rail').classList.add('open'); $('#scrim').hidden = false;
  for (const b of ['#railBtn', '#pickBtn']) $(b).setAttribute('aria-expanded', 'true');
  const curEl = $('#locs [aria-current="true"]');
  (curEl || $('#filter')).focus({ preventScroll: true });
  if (curEl) curEl.scrollIntoView({ block: 'center' });
}
function closeRail() {
  $('#rail').classList.remove('open'); $('#scrim').hidden = true;
  for (const b of ['#railBtn', '#pickBtn']) $(b).setAttribute('aria-expanded', 'false');
}
$('#railBtn').addEventListener('click', () => ($('#rail').classList.contains('open') ? closeRail() : openRail()));
$('#pickBtn').addEventListener('click', openRail);
$('#railClose').addEventListener('click', closeRail);
$('#scrim').addEventListener('click', closeRail);

// ---------------------------------------------------------------- selection and navigation
function go(id) {
  if (!SHOTS[id]) return;
  const h = `#${SHOTS[id].set}/${id}`;
  if (location.hash !== h) location.hash = h; else select(id);
}
function fromHash() {
  const m = decodeURIComponent(location.hash.slice(1)).split('/');
  const id = m[m.length - 1];
  return SHOTS[id] ? id : null;
}
window.addEventListener('hashchange', () => { const id = fromHash(); if (id && id !== cur) select(id); });
function select(id) {
  const prevSet = cur ? SHOTS[cur].set : null;
  cur = id;
  store.ui.lastShot = id;
  writeStore();
  onCamChange.last = camStatus(id);
  renderBand();
  renderAngle();
  renderNotes();
  renderDetails();
  renderFrame();
  planFoot();
  renderRailNow();
  updateCounts();
  const curEl = $('#locs [aria-current="true"]');
  if (curEl && !isDrawer()) {
    if (prevSet !== SHOTS[id].set) { const head = $(`#locs [data-set="${SHOTS[id].set}"]`); const rail = $('#rail'); rail.scrollTop = head.offsetTop - $('.rail-head').offsetHeight; }
    curEl.scrollIntoView({ block: 'nearest' });
  }
  const pos = SET_OF[SHOTS[id].set].shots.indexOf(id) + 1;
  $('#pickLabel').textContent = `${SHOTS[id].set} · ${id}`;
  $('#bbId').textContent = `${id} · ${pos} of ${SET_OF[SHOTS[id].set].shots.length}`;
  document.title = `${id} · ${SHOTS[id].set} · ${CONFIG.title}`;
  const sc = SCENES[SHOTS[id].set];
  fit();
  view.pending = 'shot';
  if (prevSet !== SHOTS[id].set) view.cx = NaN;
  requestDraw();
}
function step(dir) {
  const list = ORDER.filter((id) => matches(id) || id === cur);
  let i = list.indexOf(cur);
  if (i < 0) i = 0;
  const j = i + dir;
  if (j < 0 || j >= list.length) { flash(dir > 0 ? 'This is the last shot' : 'This is the first shot'); return; }
  go(list[j]);
}
$('#prevBtn').addEventListener('click', () => step(-1));
$('#nextBtn').addEventListener('click', () => step(1));

// ---------------------------------------------------------------- toggles in pane headers
function syncToggles() {
  $('#othersBtn').setAttribute('aria-pressed', String(ui.others));
  $('#marksBtn').setAttribute('aria-pressed', String(ui.labels));
  $('#thirdsBtn').setAttribute('aria-pressed', String(ui.thirds));
  $('#orbitBtn').setAttribute('aria-pressed', String(ui.orbit));
  $('#adjustBtn').setAttribute('aria-pressed', String(ui.adjust));
  camStage.classList.toggle('show-thirds', ui.thirds);
  camStage.classList.toggle('adjust', ui.adjust);
}
$('#marksBtn').addEventListener('click', () => { store.ui.labels = !ui.labels; writeStore(); syncToggles(); requestDraw('cam'); });
$('#thirdsBtn').addEventListener('click', () => { store.ui.thirds = !ui.thirds; writeStore(); syncToggles(); });
$('#orbitBtn').addEventListener('click', () => { ui.orbit = !ui.orbit; syncToggles(); flash(ui.orbit ? 'Orbit: drag circles the aim point' : 'Look: drag turns the camera in place'); });
$('#adjustBtn').addEventListener('click', () => { ui.adjust = !ui.adjust; syncToggles(); flash(ui.adjust ? 'Drag the camera view to aim. Tap Adjust again to scroll.' : 'Swipes scroll the page again'); });

// ---------------------------------------------------------------- export
function round(v, n) { const p = 10 ** n; return Math.round(v * p) / p; }
function exportCam(c) {
  const A = angles(c);
  const o = { pos: c.pos.map((v) => round(v, 2)), target: c.target.map((v) => round(v, 2)), focal: Math.round(c.focal), roll: round(c.roll || 0, 1) };
  if (A.top) o.up = (c.up || [...dirOf(A.bearing), 0]).map((v) => round(v, 3));
  return o;
}
function exportJSON() {
  const shots = [];
  for (const id of ORDER) {
    const st = peek(id), ans = CHOICES[id] ? answerOf(id) : null;
    const note = (st.note || '').trim();
    if (!st.verdict && !note && !ans && !st.camera) continue;
    const entry = { shot: id, set: SHOTS[id].set, verdict: st.verdict || null, answer: ans ? { id: ans.id, label: ans.label, ...(ans.byDefault ? { byDefault: true } : {}) } : null, note };
    if (st.camera) entry.camera = exportCam(st.camera);
    entry.cameraFrom = sceneCam(id);
    entry.at = st.at || peek(groupOf(id)).at || null;
    shots.push(entry);
  }
  return { schema: SCHEMA, page: DATA.page, built: DATA.built, pageBuilt: DATA.pageBuilt, exported: nowISO(), shots };
}
function openExport() {
  const data = exportJSON();
  const json = JSON.stringify(data, null, 2).replace(/\[\s*(-?[\d.e-]+),\s*(-?[\d.e-]+)(?:,\s*(-?[\d.e-]+))?\s*\]/g, (m, a, b, c) => `[${a}, ${b}${c !== undefined ? ', ' + c : ''}]`);
  const r = data.shots.filter((s) => s.verdict === 'right').length, w = data.shots.filter((s) => s.verdict === 'wrong').length;
  const a = data.shots.filter((s) => s.answer).length, c = data.shots.filter((s) => s.camera).length, nn = data.shots.filter((s) => s.note).length;
  const drafts = ORDER.filter((id) => peek(id).draft);
  const dlg = $('#exportDlg');
  dlg.innerHTML = `<div class="dlg-head"><h2 id="exportH">Export the review</h2><button type="button" class="btn" data-close>Close</button></div>
    <div class="dlg-body">
      <p>${ORDER.length} shots: ${r} right, ${w} wrong, ${a} answer${a === 1 ? '' : 's'}, ${nn} note${nn === 1 ? '' : 's'}, ${c} camera${c === 1 ? '' : 's'} saved. ${data.shots.length} shot${data.shots.length === 1 ? '' : 's'} in the file.</p>
      ${drafts.length ? `<p class="warn">${drafts.length} shot${drafts.length === 1 ? ' has' : 's have'} camera changes that are not saved, so they are not in the file: ${drafts.map((id) => `<a href="#${SHOTS[id].set}/${id}" data-go="${id}">${id}</a>`).join(', ')}. </p><div class="warn-actions"><button type="button" class="btn primary" id="saveDraftsBtn">Save ${drafts.length === 1 ? 'it' : 'them'} and include</button><span>or open one to check it first.</span></div>` : ''}
      ${storageOK ? '' : '<p class="warn">This browser is not keeping your marks; export before closing.</p>'}
      <textarea id="exportText" readonly aria-label="The review as JSON" spellcheck="false"></textarea>
      <div class="dlg-actions"><button type="button" class="btn primary" id="copyBtn">Copy</button><button type="button" class="btn" id="dlBtn">Download</button><span id="copyMsg" role="status" style="color:var(--muted);font-size:13px"></span></div>
      <p style="color:var(--muted);font-size:12.5px;margin-top:10px">Schema ${SCHEMA}. Saved cameras carry cameraFrom, the scene camera when this page was built, so a script can refuse to apply a camera that has changed in the scene file since. This page never writes scene files: apply_review.py does, after this file is saved in 06-production/reviews/.</p>
    </div>`;
  $('#exportText').value = json;
  dlg.querySelector('[data-close]').addEventListener('click', () => dlg.close());
  for (const l of dlg.querySelectorAll('[data-go]')) l.addEventListener('click', (e) => { e.preventDefault(); dlg.close(); go(l.dataset.go); });
  const sd = $('#saveDraftsBtn');
  if (sd) sd.addEventListener('click', () => {
    for (const id of drafts) { const st = S(id); if (!st.draft) continue; if (sameCam(st.draft, sceneCam(id))) delete st.camera; else st.camera = st.draft; delete st.draft; st.at = nowISO(); }
    writeStore(true); onCamChange(); renderRail(); openExport();
    const m = $('#copyMsg'); if (m) m.textContent = `Saved ${drafts.length} camera${drafts.length === 1 ? '' : 's'}; the file now holds ${drafts.length === 1 ? 'it' : 'them'}.`;
  });
  $('#copyBtn').addEventListener('click', async () => {
    const msg = $('#copyMsg');
    try { await navigator.clipboard.writeText(json); msg.textContent = 'Copied to the clipboard.'; return; } catch (_) { /* fall back */ }
    try { const ta = $('#exportText'); ta.focus(); ta.select(); msg.textContent = document.execCommand('copy') ? 'Copied (by selecting the text).' : 'Copy did not work here: the text is selected, press Ctrl+C.'; } catch (_) { msg.textContent = 'Copy did not work here: select the text and copy it.'; }
  });
  $('#dlBtn').addEventListener('click', () => {
    const d = new Date(), p = (x) => String(x).padStart(2, '0');
    const name = `${CONFIG.exportPrefix}-${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}-${p(d.getHours())}${p(d.getMinutes())}.json`;
    const url = URL.createObjectURL(new Blob([json + '\n'], { type: 'application/json' }));
    const a2 = document.createElement('a'); a2.href = url; a2.download = name; document.body.appendChild(a2); a2.click(); a2.remove();
    setTimeout(() => URL.revokeObjectURL(url), 2000);
    $('#copyMsg').textContent = 'Downloaded ' + name;
  });
  dlg.showModal();
}
$('#exportBtn').addEventListener('click', openExport);

// ---------------------------------------------------------------- help, theme, flash
const KEYS = [['j / k', 'Next / previous shot (follows the filter, crosses locations)'], ['r / w', 'Mark right / wrong (again clears)'], ['1 to 9', 'Pick a quick answer'], ['n', 'Write a note'], ['s', 'Save my camera'], ['z', 'Reset to the blockout camera'], ['o', 'Orbit on or off (drag circles the aim point)'], ['b', 'Hold to show the first frame over the camera view'], ['f', 'Fit the shot on the plan'], ['l', 'Open the locations list (narrow windows)'], ['?', 'This list']];
const MOUSE = [['Plan: drag the camera', 'Moves the camera, the aim point stays (Shift: both move, Alt: no 5 cm snap)'], ['Plan: drag the aim ring', 'Aims the camera'], ['Plan: wheel, drag empty space', 'Zoom, pan'], ['Camera: drag', 'Look around (or orbit)'], ['Camera: wheel', 'Lens; Shift + wheel moves forward and back']];
function openHelp() {
  const dlg = $('#helpDlg');
  dlg.innerHTML = `<div class="dlg-head"><h2 id="helpH">Keyboard and mouse</h2><button type="button" class="btn" data-close>Close</button></div>
    <div class="dlg-body"><table class="keys">${KEYS.map(([k, t]) => `<tr><td>${k.split(' ').map((x) => (x.length <= 2 && x !== 'to' && x !== '/' ? `<kbd>${esc(x)}</kbd>` : esc(x))).join(' ')}</td><td>${esc(t)}</td></tr>`).join('')}</table>
    <table class="keys" style="margin-top:12px">${MOUSE.map(([k, t]) => `<tr><td style="white-space:nowrap">${esc(k)}</td><td>${esc(t)}</td></tr>`).join('')}</table>
    <p style="color:var(--muted);font-size:12.5px;margin-top:10px">Keys do nothing while you type in a field. Your marks, answers, notes and cameras stay in this browser until you export them.</p></div>`;
  dlg.querySelector('[data-close]').addEventListener('click', () => dlg.close());
  dlg.showModal();
}
$('#helpBtn').addEventListener('click', openHelp);
function applyTheme() {
  const t = store.ui.theme || 'auto';
  if (t === 'auto') delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = t;
  const label = { auto: 'Auto', light: 'Light', dark: 'Dark' }[t];
  $('#themeBtn').textContent = `Theme: ${label.toLowerCase()}`;
  $('#themeBtn').setAttribute('aria-label', `Theme: ${label}. Change the theme.`);
  readTheme();
  requestDraw('plan');
}
$('#themeBtn').addEventListener('click', () => { const order = ['auto', 'light', 'dark']; store.ui.theme = order[(order.indexOf(store.ui.theme || 'auto') + 1) % 3]; writeStore(); applyTheme(); });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => { readTheme(); requestDraw('plan'); });
let flashEl = null, flashTimer = 0;
function flash(text) {
  if (!flashEl) { flashEl = document.createElement('div'); flashEl.setAttribute('role', 'status'); flashEl.style.cssText = 'position:fixed;left:50%;bottom:84px;transform:translateX(-50%);z-index:60;background:var(--ink);color:var(--bg);padding:7px 14px;border-radius:8px;font-size:13.5px;pointer-events:none;box-shadow:0 2px 10px rgba(0,0,0,.25)'; document.body.appendChild(flashEl); }
  flashEl.textContent = text; flashEl.hidden = false;
  clearTimeout(flashTimer); flashTimer = setTimeout(() => { flashEl.hidden = true; }, 1800);
}

// ---------------------------------------------------------------- keyboard
const typing = (el) => el && (el.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName));
document.addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (document.querySelector('dialog[open]')) return;
  if (typing(e.target)) return;
  const k = e.key;
  if (k === 'b') { if (!e.repeat && !ui.holdB) { ui.holdB = true; updateCompare(); } e.preventDefault(); return; }
  if (e.repeat && !'jk'.includes(k)) return;
  const act = {
    j: () => step(1), k: () => step(-1), r: () => mark('right'), w: () => mark('wrong'),
    n: () => { $('#noteText').focus(); $('#noteText').scrollIntoView({ block: 'nearest' }); },
    s: () => { if (peek(cur).draft) saveCam(); else flash('No camera change to save'); },
    z: () => { if (changedFromScene(cur)) resetCam(); },
    o: () => $('#orbitBtn').click(),
    f: () => { fitView('shot'); requestDraw('plan'); },
    l: () => { if (isDrawer()) ($('#rail').classList.contains('open') ? closeRail() : openRail()); else { const el = $('#locs [aria-current="true"]'); if (el) el.focus(); } },
    '?': openHelp,
    Escape: () => { if ($('#rail').classList.contains('open')) closeRail(); },
  }[k];
  if (act) { e.preventDefault(); act(); return; }
  if (/^[1-9]$/.test(k)) {
    const ch = CHOICES[cur];
    if (!ch) return;
    const all = [...ch.map((c) => c.id), 'other'];
    const i = +k - 1;
    if (i < all.length) { e.preventDefault(); answer(all[i]); }
  }
});
document.addEventListener('keyup', (e) => { if (e.key === 'b' && ui.holdB) { ui.holdB = false; updateCompare(); } });
window.addEventListener('blur', () => { if (ui.holdB) { ui.holdB = false; updateCompare(); } });

// ---------------------------------------------------------------- layout: fit the four panes into the window
function fit() {
  const root = document.documentElement.style;
  if (innerWidth < 900) { root.removeProperty('--cam-w'); root.removeProperty('--plan-h'); return; }
  const top = $('#top').offsetHeight, band = $('#band').offsetHeight;
  const work = $('#work');
  const workW = work.clientWidth || (innerWidth - (innerWidth >= 1280 ? 272 : 0) - 32);
  const head = $('#camPane .pane-head').offsetHeight || 35;
  const avail = innerHeight - top - 12 - band - 12 - 12;
  const stageH = (avail - 12 - 2 * (head + 2)) / 2;
  let camW = stageH * 16 / 9 + 2;
  camW = clamp(camW, 320, (workW - 12) * 0.58);
  root.setProperty('--cam-w', Math.floor(camW) + 'px');
  const realStageH = (Math.floor(camW) - 2) * 9 / 16;
  const rightH = 2 * (head + 2 + realStageH) + 12;
  const angleH = $('#angle').offsetHeight;
  const foot = $('#planFoot').offsetHeight || 24;
  const planH = Math.max(300, Math.floor(rightH - 12 - angleH - (head + 2 + foot)));
  root.setProperty('--plan-h', planH + 'px');
}
let resizeT = 0;
window.addEventListener('resize', () => { clearTimeout(resizeT); resizeT = setTimeout(() => { fit(); requestDraw(); }, 60); });
const ro = new ResizeObserver(() => requestDraw());
ro.observe(planStage); ro.observe(camStage);

// ---------------------------------------------------------------- start
readStore();
applyTheme();
syncToggles();
$('#filter').value = ui.filter;
const first = fromHash() || (store.ui.lastShot && SHOTS[store.ui.lastShot] ? store.ui.lastShot : ORDER[0]);
if (!fromHash()) { try { history.replaceState(null, '', `#${SHOTS[first].set}/${first}`); } catch (_) { /* file:// may refuse; the hash is optional */ } }
select(first);

// hooks for the acceptance script (review-check.mjs); harmless for people
window.__review = {
  go, select: (id) => select(id), cur: () => cur, working: (id) => working(id || cur), sceneCam, angles, editCam, setAngle, saveCam, resetCam,
  store, view, sizes, W2S, S2W, exportJSON, storageOK: () => storageOK, draws: () => draws, ids: ORDER, sets: SETS.map((s) => s.key),
  flush: () => { need = { plan: true, cam: true }; if (raf) { cancelAnimationFrame(raf); raf = 0; } drawNow(); },
};
