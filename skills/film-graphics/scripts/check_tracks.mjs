#!/usr/bin/env node
// Check a list of tracked marks ("picks") and their track files before rendering anything.
//
//   node check_tracks.mjs [PICKS.json] --tracks=DIR [--shots=SHOTMAP.json] [--size=1280x720] [--safe=L,T,R,B]
//        [--range=IN,OUT] [--max-at-once=4] [--min-frames=12] [--frames=DIR] [--allow-unknown] [--strict]
//
//   node check_tracks.mjs --tracks=src/vfx/data/tracks --frames="$SCRATCH/base-v01-frames"          the tracks alone
//   node check_tracks.mjs src/vfx/data/picks.json --tracks=src/vfx/data/tracks --shots=src/vfx/data/shot-map.json \
//        --size=1280x720 --safe=64,75,1216,636 --frames="$SCRATCH/base-v01-frames"
// (Paths follow film-project's numbered layout: data in src/vfx/data/, base frames in disk scratch.)
//
// Errors are entries the layer cannot draw as written (no track, a range outside its track, a mark across a
// cut, a track whose picture has changed); warnings are things that will draw but are probably not what was
// meant (too many marks at once, a label with no time to be read). Exits 1 on any error; --strict makes a
// warning fail too. It shares no code with the layer or with the tool that writes the list.
//
// Tracks (written by track.py): {id, filmIn, filmOut, space: [W, H], boxes: [[x, y, w, h] per frame], hex?,
// plate?}. Every track is checked: one box per frame of [filmIn, filmOut), finite numbers, the same `space`
// as --size, not spanning a shot boundary (--shots), and, with --frames=DIR (the folder of fNNNNN.jpg base
// frames the tracks were measured on), the same `plate` hash: a track measured on a picture that has since
// been re-cut or re-conformed fails until it is measured again.
//
// Picks (optional; the shape is templates/picks.schema.json): an array of {id, in, out, track?, style?, cut?,
// label?, detail?, conf?, tag?, status?, readout?, count?, value?, timer?, seq?, at?, lite?, note?, ...}.
// `in` and `out` are film frames, out exclusive. Fields the checker does not know are warned about unless
// --allow-unknown is given (a project with its own fields).
//
// --shots: a JSON file, either an array or {shots: [...]}, each row with an id (shot or id) and a range
//          (filmIn/filmOut, in/out or startFrame/endFrame; out exclusive).
// --safe:  the safe area, left,top,right,bottom in the pixels of --size; a chip placed by hand outside it is warned.
// --range: film frames the graphics may use, in,out; a pick outside is warned.
//
// No dependencies. Adapted from film 1's picks checker; the plate hash follows film 2.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const HELP = fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1)
  .filter((line, i, all) => all.slice(0, i + 1).every((l) => l.startsWith('//'))).map((l) => l.replace(/^\/\/ ?/, '')).join('\n');
const opts = {tracks: '', shots: '', size: '', safe: '', range: '', 'max-at-once': '4', 'min-frames': '12', frames: ''};
const bools = {'allow-unknown': false, strict: false};
const positional = [];
for (const arg of process.argv.slice(2)) {
  if (arg === '--help' || arg === '-h') { console.log(HELP); process.exit(0); }
  const flag = /^--([a-z-]+)(?:=(.*))?$/s.exec(arg);
  if (flag && flag[1] in opts && flag[2] !== undefined) opts[flag[1]] = flag[2];
  else if (flag && flag[1] in bools && flag[2] === undefined) bools[flag[1]] = true;
  else if (arg.startsWith('--')) { console.error(`check_tracks.mjs: unknown option ${arg} (see --help)`); process.exit(2); }
  else positional.push(arg);
}
if (!opts.tracks || positional.length > 1) {
  console.error('usage: node check_tracks.mjs [PICKS.json] --tracks=DIR [--shots=FILE] [--size=WxH] [--safe=L,T,R,B] [--range=IN,OUT]\n' +
    '       [--max-at-once=4] [--min-frames=12] [--frames=DIR] [--allow-unknown] [--strict]   (--help for more)');
  process.exit(2);
}
const read = (p) => JSON.parse(fs.readFileSync(p, 'utf8'));
const numbers = (text, n, what) => {
  const v = text.split(/[x,]/).map(Number);
  if (v.length !== n || v.some((x) => !Number.isFinite(x))) { console.error(`check_tracks.mjs: ${what} wants ${n} numbers`); process.exit(2); }
  return v;
};
const size = opts.size ? numbers(opts.size, 2, '--size') : null;
const safe = opts.safe ? numbers(opts.safe, 4, '--safe') : null;
const range = opts.range ? numbers(opts.range, 2, '--range') : null;
const maxAtOnce = Number(opts['max-at-once']), minFrames = Number(opts['min-frames']);

let errors = 0, warnings = 0;
const err = (id, msg) => { errors++; console.log(`ERROR ${id}: ${msg}`); };
const warn = (id, msg) => { warnings++; console.log(`warn  ${id}: ${msg}`); };
const isFrame = (v) => Number.isInteger(v) && v >= 0;

// -- the shot map --
let shots = [];
if (opts.shots) {
  const raw = read(opts.shots);
  shots = (Array.isArray(raw) ? raw : raw.shots ?? []).map((s) => ({
    id: String(s.shot ?? s.id), in: s.filmIn ?? s.in ?? s.startFrame, out: s.filmOut ?? s.out ?? s.endFrame}));
  if (!shots.length || shots.some((s) => !isFrame(s.in) || !isFrame(s.out) || s.out <= s.in)) {
    console.error(`check_tracks.mjs: ${opts.shots} has no usable rows (want an id and filmIn/filmOut, in/out or startFrame/endFrame)`);
    process.exit(2);
  }
}
const crossed = (a, b) => shots.find((s) => s.out > a && s.out < b);

// -- the tracks --
const tracks = new Map();
if (!fs.existsSync(opts.tracks)) { console.error(`check_tracks.mjs: no folder ${opts.tracks}`); process.exit(2); }
for (const name of fs.readdirSync(opts.tracks).filter((n) => n.endsWith('.json')).sort()) {
  const id = name.slice(0, -5);
  let t;
  try { t = read(path.join(opts.tracks, name)); } catch (e) { err(`track ${id}`, `not JSON: ${e.message}`); continue; }
  // track.schema.json allows boxes [x,y,w,h], quads [8 numbers] or points [x,y]; this checker accepted only boxes until 12 Dec 2026
  const key = ['boxes', 'quads', 'points'].find((k) => Array.isArray(t[k]));
  if (!isFrame(t.filmIn) || !isFrame(t.filmOut) || t.filmOut <= t.filmIn || !key) {
    err(`track ${id}`, 'wants filmIn, filmOut (out > in) and boxes, quads or points'); continue;
  }
  const n = { boxes: 4, quads: 8, points: 2 }[key], arr = t[key];
  if (arr.length !== t.filmOut - t.filmIn) err(`track ${id}`, `${arr.length} ${key} for ${t.filmOut - t.filmIn} frames`);
  if (arr.some((b) => !Array.isArray(b) || b.length !== n || b.some((v) => !Number.isFinite(v)))) err(`track ${id}`, `every entry of ${key} is ${n} finite numbers`);
  if (Array.isArray(t.hex) && t.hex.length !== arr.length) err(`track ${id}`, `${t.hex.length} colours for ${arr.length} ${key}`);
  tracks.set(id, t);
  if (t.id !== undefined && t.id !== id) warn(`track ${id}`, `the file says its id is "${t.id}"`);
  if (size && Array.isArray(t.space) && (t.space[0] !== size[0] || t.space[1] !== size[1])) err(`track ${id}`, `measured in ${t.space.join('x')}, the layers draw in ${size.join('x')}`);
  const cut = crossed(t.filmIn, t.filmOut);
  if (cut) warn(`track ${id}`, `runs across the cut at film ${cut.out} (end of shot ${cut.id}); only use it on one side`);
  if (opts.frames) {
    if (typeof t.plate !== 'string') warn(`track ${id}`, 'no plate hash: cannot tell whether its picture has changed');
    else {
      const digest = crypto.createHash('sha256');
      let missing = null;
      for (let f = t.filmIn; f < t.filmOut && !missing; f++) {
        const file = path.join(opts.frames, `f${String(f).padStart(5, '0')}.jpg`);
        if (fs.existsSync(file)) digest.update(fs.readFileSync(file)); else missing = file;
      }
      if (missing) err(`track ${id}`, `no base frame ${missing}`);
      else if ('sha256:' + digest.digest('hex') !== t.plate) err(`track ${id}`, `the picture over [${t.filmIn}, ${t.filmOut}) is not the one it was measured on: track it again`);
    }
  }
}

// -- the picks --
const KNOWN = new Set(['id', 'in', 'out', 'cut', 'style', 'track', 'label', 'detail', 'conf', 'pad', 'labelAt', 'readout',
  'readoutAt', 'tag', 'status', 'count', 'value', 'timer', 'seq', 'at', 'align', 'size', 'note', 'lite']);
const STYLES = ['box', 'corners', 'chip', 'panel'];
const PLACES = ['above', 'below', 'inside'];
const READOUTS = ['hex', 'xy', 'count', 'value', 'timer'];
const SIDES = ['left', 'right', 'up', 'down'];
let picks = [];
if (positional.length) {
  try { picks = read(positional[0]); } catch (e) { console.log(`ERROR ${positional[0]}: ${e.message}`); process.exit(1); }
  if (!Array.isArray(picks)) { console.log(`ERROR ${positional[0]} must be an array of entries`); process.exit(1); }
}
const seen = new Set();
for (const [i, p] of picks.entries()) {
  const id = typeof p.id === 'string' && p.id ? p.id : `#${i}`;
  if (id.startsWith('#')) err(id, 'no "id"');
  if (seen.has(id)) err(id, 'duplicate id');
  seen.add(id);
  if (!bools['allow-unknown']) for (const k of Object.keys(p)) if (!KNOWN.has(k)) warn(id, `unknown field "${k}"`);
  if (!isFrame(p.in) || !isFrame(p.out) || p.out <= p.in) { err(id, '"in" and "out" must be film frames with out > in'); continue; }
  if (range && (p.in < range[0] || p.out > range[1])) warn(id, `runs outside the graphics range [${range[0]}, ${range[1]})`);
  const style = p.style ?? 'box';
  if (!STYLES.includes(style)) { err(id, `style "${style}" is not one of ${STYLES.join(', ')}`); continue; }

  // A mark never spans a cut. Only shot boundaries are known here; cuts inside a shot are the writer's to respect.
  const cut = crossed(p.in, p.out);
  if (cut) err(id, `spans the cut at film ${cut.out} (end of shot ${cut.id})`);
  const boxed = style !== 'chip' && style !== 'panel';
  if (p.out - p.in < minFrames && boxed) warn(id, `only ${p.out - p.in} frames long: a label needs about ${minFrames} to type on`);

  const count = p.count;
  if (count) {
    for (const f of count.at ?? []) if (!isFrame(f) || f < p.in || f >= p.out) warn(id, `count.at frame ${f} is outside [${p.in}, ${p.out})`);
    for (const row of count.values ?? []) {
      if (!Array.isArray(row) || row.length !== 2 || !isFrame(row[0])) err(id, 'count.values wants [frame, value] pairs');
      else if (row[0] < p.in || row[0] >= p.out) warn(id, `count.values frame ${row[0]} is outside [${p.in}, ${p.out})`);
    }
  }
  if (!boxed) {
    if (!p.label) warn(id, `a ${style} without a "label"`);
    if (p.at && (!Array.isArray(p.at) || p.at.length !== 2)) err(id, '"at" wants [x, y]');
    else if (p.at && safe && (p.at[0] < safe[0] || p.at[0] > safe[2] || p.at[1] < safe[1] || p.at[1] > safe[3])) warn(id, '"at" is outside the safe area');
    if (p.track !== undefined) warn(id, `"track" does nothing on a ${style}`);
    continue;
  }

  const trackId = p.track ?? id;
  const t = tracks.get(trackId);
  if (!t) { err(id, `no track file ${path.join(opts.tracks, trackId + '.json')}`); continue; }
  if (p.in < t.filmIn || p.out > t.filmOut) err(id, `[${p.in}, ${p.out}) is outside its track [${t.filmIn}, ${t.filmOut})`);
  if (!p.label && !p.seq?.some((s) => s.label)) warn(id, 'no "label": the box will be bare');
  if (p.conf !== undefined && p.conf !== null && (typeof p.conf !== 'number' || p.conf < 0 || p.conf > 1)) err(id, '"conf" is a number from 0 to 1');
  for (const k of ['labelAt', 'readoutAt']) if (p[k] !== undefined && !PLACES.includes(p[k])) err(id, `"${k}" is one of ${PLACES.join(', ')}`);
  const readouts = p.readout === undefined ? [] : Array.isArray(p.readout) ? p.readout : [p.readout];
  for (const r of readouts) {
    if (!READOUTS.includes(r)) err(id, `readout "${r}" is not one of ${READOUTS.join(', ')}`);
    if (r === 'hex' && !Array.isArray(t.hex)) err(id, `readout "hex" needs a track made with --colour (${trackId}.json has no hex)`);
    if (['count', 'value', 'timer'].includes(r) && !p[r]) err(id, `readout "${r}" needs a "${r}" object`);
  }
  if (p.tag) {
    if (typeof p.tag.text !== 'string' || !p.tag.text) err(id, 'tag needs "text"');
    if (p.tag.side !== undefined && !SIDES.includes(p.tag.side)) err(id, `tag.side is one of ${SIDES.join(', ')}`);
    if (p.tag.at !== undefined && (p.tag.at < p.in || p.tag.at >= p.out)) warn(id, `tag.at ${p.tag.at} is outside [${p.in}, ${p.out})`);
    if (p.tag.anchor && p.tag.anchor.some((v) => v < 0 || v > 1)) warn(id, 'tag.anchor is a point inside the box: both numbers from 0 to 1');
  }
  let last = p.in - 1;
  for (const s of p.seq ?? []) {
    if (!isFrame(s.at) || s.at <= p.in || s.at >= p.out) err(id, `seq step at ${s.at} is not inside (${p.in}, ${p.out})`);
    if (s.at <= last) err(id, 'seq steps must be in film order');
    last = s.at;
  }
  if (p.value && (!Array.isArray(p.value.keys) || p.value.keys.length === 0)) err(id, 'value needs "keys": [[frame, number], ...]');
  if (p.timer && (!isFrame(p.timer.from) || p.timer.from >= p.out)) err(id, 'timer.from must be a film frame before "out"');
  if (size && Array.isArray(t.boxes)) {
    const boxes = t.boxes.slice(Math.max(0, p.in - t.filmIn), Math.max(0, p.out - t.filmIn));
    if (boxes.some(([x, y, w, h]) => x + w < 0 || x > size[0] || y + h < 0 || y > size[1])) warn(id, 'the box is wholly out of frame on some frames');
  }
}

// Many boxes at once is clutter.
const busy = new Map();
let end = 0;
for (const p of picks) {
  if (!isFrame(p.in) || !isFrame(p.out) || p.out <= p.in) continue;
  for (let f = p.in; f < p.out; f++) busy.set(f, (busy.get(f) ?? 0) + 1);
  end = Math.max(end, p.out);
}
let runStart = null;
for (let f = 0; f <= end; f++) {
  const over = (busy.get(f) ?? 0) > maxAtOnce;
  if (over && runStart === null) runStart = f;
  if (!over && runStart !== null) { warn('layer', `more than ${maxAtOnce} marks on screen over film [${runStart}, ${f})`); runStart = null; }
}

console.log(`${tracks.size} track(s), ${picks.length} pick(s), ${errors} error(s), ${warnings} warning(s)`);
process.exit(errors || (bools.strict && warnings) ? 1 : 0);
