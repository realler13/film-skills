#!/usr/bin/env node
// render.mjs: headless renders of a film's location blockouts (film-blockout skill).
//
//   bash scripts/blockout.sh render [L01 L02 ...] [--project DIR]     every shot of the named locations (default: all of them)
//   bash scripts/blockout.sh render L01 --shot S070                    one shot (the location's plan is redrawn too)
//   bash scripts/blockout.sh render --check                            no browser: list renders that are missing or stale
//   bash scripts/blockout.sh render --serve [--port 3141]              serve the viewer, the merged scenes and the project root
//   bash scripts/blockout.sh render --scenes DIR --out DIR             one-file scenes (shots inside), as film 7 kept them
//
// Reads 06-production/blockouts/<L##>/<L##>.json (geometry) and <L##>/cameras.json (shots), found through the
// film's project.json "paths.blockouts" (default 06-production/blockouts), and writes into
// 06-production/blockouts/out/<L##>/ (git-ignored):
//   plan.png            the plan with every camera cone of the location and a legend of tags
//   <ID>-guide.png      the clean camera view, 1280 x 720, no labels: the one attached to the image prompt
//   <ID>-card.png       plan cone, labelled view (R and L hands, tags), the question and the words: director only
//   layout.json         per shot: camera angles, every item and person projected, the words, and sceneHash
//   SHOTS.md            per shot the brief, notes, question, guide path and the layout in words
// sceneHash is a hash of the location's geometry plus that shot (its review and history left out), computed the
// same way by check_cameras.py and codex_lines.py, so a render made before a scene edit is reported as stale.
//
// Options: --blockouts DIR, --out DIR, --shot ID, --w 1280 --h 720, --max-kb 300 (a larger PNG is re-saved as a
// 256-colour PNG through Pillow with python3 when available. Oversize files give exit 2), --chromium PATH
// (a Chromium binary instead of Playwright's own build), --port N (with --serve).
// Chromium runs on SwiftShader (--use-angle=swiftshader --use-gl=angle): the GPU is never used.
// Needs Node 18+ and playwright-core (npm install playwright-core@1.65.1 in this folder or in the film; or set
// PLAYWRIGHT_CORE to its folder). Exit 0 done, 1 stale (--check) or a render error, 2 usage or files over the cap.
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import crypto from 'node:crypto';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { spawnSync } from 'node:child_process';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const VALUED = ['--shot', '--port', '--w', '--h', '--project', '--blockouts', '--out', '--scenes', '--max-kb', '--chromium'];
if (args.includes('--help') || args.includes('-h')) {
  const src = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n');
  console.log(src.slice(1, src.findIndex((l) => l.startsWith('import'))).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  process.exit(0);
}
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const flags = new Set(args.filter((a) => a.startsWith('--')));
const positional = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && VALUED.includes(args[i - 1])));
const W = +opt('--w', 1280), H = +opt('--h', 720);
const MAX_BYTES = +opt('--max-kb', 300) * 1024;
const die = (m, code = 2) => { console.error(m); process.exit(code); };

// ---------------------------------------------------------------- where things are
function findProject(start) {
  let d = path.resolve(start);
  for (;;) {
    if (fs.existsSync(path.join(d, 'project.json'))) return d;
    const up = path.dirname(d);
    if (up === d) return null;
    d = up;
  }
}
const ROOT = opt('--project') ? path.resolve(opt('--project')) : findProject(process.cwd());
let projectPaths = {};
if (ROOT && fs.existsSync(path.join(ROOT, 'project.json'))) {
  try { projectPaths = JSON.parse(fs.readFileSync(path.join(ROOT, 'project.json'), 'utf8')).paths || {}; } catch { /* no paths map */ }
}
const SCENES_DIR = opt('--scenes') ? path.resolve(opt('--scenes')) : null;
const BLOCKOUTS = opt('--blockouts') ? path.resolve(opt('--blockouts'))
  : ROOT ? path.join(ROOT, projectPaths.blockouts || '06-production/blockouts') : null;
if (!SCENES_DIR && !BLOCKOUTS) die('no project.json found above this folder: pass --project DIR, --blockouts DIR or --scenes DIR');
const OUT = opt('--out') ? path.resolve(opt('--out')) : SCENES_DIR ? null : path.join(BLOCKOUTS, 'out');
if (!OUT && !flags.has('--serve')) die('with --scenes, pass --out DIR');
const relRoot = (f) => (ROOT && f.startsWith(ROOT + path.sep) ? path.relative(ROOT, f) : f).split(path.sep).join('/');

// a location: { key, files: [paths read], geo, cams }
function locations() {
  const out = [];
  if (SCENES_DIR) {
    for (const f of fs.readdirSync(SCENES_DIR).filter((x) => x.endsWith('.json')).sort()) {
      const scene = JSON.parse(fs.readFileSync(path.join(SCENES_DIR, f), 'utf8'));
      const { shots, ...geo } = scene;
      out.push({ key: f.slice(0, -5), files: [path.join(SCENES_DIR, f)], geo, cams: { shots: shots || [] } });
    }
    return out;
  }
  if (!fs.existsSync(BLOCKOUTS)) die(`no blockouts folder at ${BLOCKOUTS}`);
  for (const d of fs.readdirSync(BLOCKOUTS).sort()) {
    const g = path.join(BLOCKOUTS, d, d + '.json');
    if (d === 'out' || !fs.existsSync(g)) continue;
    const c = path.join(BLOCKOUTS, d, 'cameras.json');
    const geo = JSON.parse(fs.readFileSync(g, 'utf8'));
    const cams = fs.existsSync(c) ? JSON.parse(fs.readFileSync(c, 'utf8')) : { shots: [] };
    out.push({ key: d, files: fs.existsSync(c) ? [g, c] : [g], geo, cams });
  }
  return out;
}
const merged = (L) => ({ ...L.geo, set: L.geo.set || L.geo.location || L.key, shots: L.cams.shots || [] });

// the same canonical JSON as blockout_data.py: sorted keys, no spaces, JSON.stringify numbers
const canon = (v) => (Array.isArray(v) ? `[${v.map(canon).join(',')}]`
  : v && typeof v === 'object' ? `{${Object.keys(v).sort().map((k) => JSON.stringify(k) + ':' + canon(v[k])).join(',')}}`
    : JSON.stringify(v));
function shotHash(geo, shot) {
  const { shots, ...g } = geo;
  const { review, history, ...s } = shot;
  return crypto.createHash('sha256').update(canon(g) + '\n' + canon(s)).digest('hex').slice(0, 16);
}

// ---------------------------------------------------------------- server: /code/ (this folder), /scene/, project root
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.png': 'image/png', '.svg': 'image/svg+xml', '.css': 'text/css', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.md': 'text/plain' };
function send(res, code, body, type = 'text/plain') { res.writeHead(code, { 'content-type': type, 'cache-control': 'no-store' }); res.end(body); }
function serve(port, withRoot) {
  const server = http.createServer((req, res) => {
    if (!['GET', 'HEAD'].includes(req.method)) return send(res, 404, 'not found');
    let u;
    try { u = decodeURIComponent(new URL(req.url, 'http://x').pathname); } catch { return send(res, 404, 'not found'); }
    if (u === '/scene/index.json') return send(res, 200, JSON.stringify(locations().map((L) => L.key)), TYPES['.json']);
    const m = u.match(/^\/scene\/([^/]+)\.json$/);
    if (m) {
      const L = locations().find((x) => x.key === m[1]);
      return L ? send(res, 200, JSON.stringify(merged(L)), TYPES['.json']) : send(res, 404, 'no such location');
    }
    let root, rel;
    if (u.startsWith('/code/')) { root = HERE; rel = u.slice(6); } else if (withRoot && ROOT) { root = ROOT; rel = u === '/' ? '' : u.slice(1); } else return send(res, 404, 'not found');
    const f = path.normalize(path.join(root, rel));
    if (!f.startsWith(root + path.sep) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) return send(res, 404, 'not found');
    res.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' });
    fs.createReadStream(f).pipe(res);
  });
  return new Promise((ok) => server.listen(port, '127.0.0.1', () => ok(server)));
}

// ---------------------------------------------------------------- --check: stale or missing renders, no browser
function check() {
  let bad = 0, n = 0;
  for (const L of locations()) {
    if (positional.length && !positional.includes(L.key)) continue;
    const dir = path.join(OUT, L.key);
    const lf = path.join(dir, 'layout.json');
    const lay = fs.existsSync(lf) ? JSON.parse(fs.readFileSync(lf, 'utf8')) : {};
    for (const sh of L.cams.shots || []) {
      n++;
      const want = shotHash(L.geo, sh), got = lay[sh.id] && lay[sh.id].sceneHash;
      const missing = ['guide', 'card'].filter((k) => !fs.existsSync(path.join(dir, `${sh.id}-${k}.png`)));
      if (missing.length || got !== want) {
        bad++;
        console.log(`${L.key} ${sh.id}: ${missing.length ? 'missing ' + missing.join(' and ') : !got ? 'no sceneHash in layout.json' : 'stale (scene changed since the render)'}`);
      }
    }
  }
  console.log(`${n} shots checked, ${bad} to render again${bad ? `: bash scripts/blockout.sh render <L##> [--shot ID]` : ''}`);
  process.exit(bad ? 1 : 0);
}

async function chromiumOf() {
  const tries = [() => import('playwright-core')];
  if (process.env.PLAYWRIGHT_CORE) tries.push(() => import(pathToFileURL(path.join(process.env.PLAYWRIGHT_CORE, 'index.mjs')).href));
  for (const base of [ROOT, process.cwd()].filter(Boolean)) tries.push(() => import(pathToFileURL(createRequire(path.join(base, 'package.json')).resolve('playwright-core')).href));
  for (const t of tries) { try { const m = await t(); return m.chromium || m.default.chromium; } catch { /* next */ } }
  die(`playwright-core not found: run "npm install playwright-core@1.65.1" in ${HERE} or in the film, or set PLAYWRIGHT_CORE`);
}
const CHROMIUM_ARGS = ['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox'];

// ---------------------------------------------------------------- main
if (flags.has('--check')) check();
else if (flags.has('--serve')) {
  const port = +opt('--port', 3141);
  await serve(port, true);
  const page = ROOT && path.join(ROOT, projectPaths.productionPages || '06-production/pages', 'locations.html');
  console.log(`viewer: http://127.0.0.1:${port}/code/viewer.html${page && fs.existsSync(page) ? `   review: http://127.0.0.1:${port}/${relRoot(page)}` : ''}   (Ctrl+C to stop)`);
} else {
  const all = locations();
  const keys = positional.length ? positional : all.map((L) => L.key);
  for (const k of keys) if (!all.some((L) => L.key === k)) die(`no location ${k} (have: ${all.map((L) => L.key).join(', ') || 'none'})`);
  const onlyShot = opt('--shot');
  const chromium = await chromiumOf();
  const server = await serve(0, false);
  const base = `http://127.0.0.1:${server.address().port}`;
  const launch = { headless: true, args: CHROMIUM_ARGS };
  if (opt('--chromium') || process.env.BLOCKOUT_CHROMIUM) launch.executablePath = opt('--chromium') || process.env.BLOCKOUT_CHROMIUM;
  const browser = await chromium.launch(launch);
  const ctx = await browser.newContext({ viewport: { width: 1760, height: 1400 }, deviceScaleFactor: 1 });
  const page = await ctx.newPage();
  page.on('pageerror', (e) => console.error('page error:', e.message));
  const open = async (q) => {
    await page.goto(`${base}/code/viewer.html?${q}`);
    await page.waitForFunction(() => window.__ready || window.__error, null, { timeout: 120000 });
    const err = await page.evaluate(() => window.__error);
    if (err) throw new Error(err);
  };
  const big = [];
  const shrink = (f) => {
    let n = fs.statSync(f).size;
    if (n > MAX_BYTES) {
      spawnSync('python3', ['-c', 'import sys\nfrom PIL import Image\nim=Image.open(sys.argv[1]).convert("RGB")\nim.quantize(256, method=Image.Quantize.MEDIANCUT).save(sys.argv[1], optimize=True)', f], { stdio: ['ignore', 'ignore', 'inherit'] });   // show a missing Pillow
      n = fs.statSync(f).size;
    }
    if (n > MAX_BYTES) big.push(`${relRoot(f)} ${Math.round(n / 1024)} KB`);
  };
  let count = 0;
  for (const L of all.filter((x) => keys.includes(x.key))) {
    const shots = L.cams.shots || [];
    if (onlyShot && !shots.some((s) => s.id === onlyShot)) continue;
    const out = path.join(OUT, L.key);
    fs.mkdirSync(out, { recursive: true });
    await open(`mode=plan&scene=${encodeURIComponent(L.key)}`);
    await page.locator('#shot-plan').screenshot({ path: path.join(out, 'plan.png') });
    shrink(path.join(out, 'plan.png'));
    const layoutFile = path.join(out, 'layout.json');
    const layouts = fs.existsSync(layoutFile) && onlyShot ? JSON.parse(fs.readFileSync(layoutFile, 'utf8')) : {};
    delete layouts._about;
    for (const shot of shots) {
      if (onlyShot && shot.id !== onlyShot) continue;
      const q = `scene=${encodeURIComponent(L.key)}&shot=${encodeURIComponent(shot.id)}&w=${W}&h=${H}`;
      await open(`mode=guide&${q}`);
      await page.locator('#guide').screenshot({ path: path.join(out, `${shot.id}-guide.png`) });
      layouts[shot.id] = { ...(await page.evaluate(() => window.__layout)), sceneHash: shotHash(L.geo, shot) };
      await open(`mode=card&${q}`);
      await page.locator('#card').screenshot({ path: path.join(out, `${shot.id}-card.png`) });
      shrink(path.join(out, `${shot.id}-guide.png`)); shrink(path.join(out, `${shot.id}-card.png`));
      count++;
      console.log(`${L.key} ${shot.id}`);
    }
    const src = L.files.map(relRoot).join(' and ');
    const ordered = { _about: `generated by film-blockout scripts/render.mjs from ${src}; do not edit. sceneHash: geometry plus the shot, review and history left out.` };
    for (const sh of shots) if (layouts[sh.id]) ordered[sh.id] = layouts[sh.id];
    fs.writeFileSync(layoutFile, JSON.stringify(ordered, null, 1) + '\n');
    const md = [`# ${L.key} shots in words`, '', `<!-- generated by film-blockout scripts/render.mjs from ${src}; do not edit -->`, '',
      'Picture sides and hands are computed from the shot camera; occlusion is not (a person or prop listed may be hidden behind furniture: check the guide). Paste the relevant lines into the image prompt after the place sheet and the guide render (codex_lines.py does it per shot).', ''];
    for (const shot of shots) {
      const Lo = ordered[shot.id];
      if (!Lo) continue;
      md.push(`## ${shot.id}${shot.setup ? ` (setup ${shot.setup})` : ''}`, '', `Brief: ${Lo.brief || ''}`, '');
      if (Lo.notes) md.push(`Blockout notes: ${Lo.notes}`, '');
      if (Lo.decision) md.push(`For the director: ${Lo.decision}`, '');
      md.push(`Guide: \`${relRoot(path.join(out, shot.id + '-guide.png'))}\` · card: \`${relRoot(path.join(out, shot.id + '-card.png'))}\` · sceneHash ${Lo.sceneHash}`, '');
      for (const w of Lo.words) md.push(`- ${w}`);
      md.push('');
    }
    fs.writeFileSync(path.join(out, 'SHOTS.md'), md.join('\n'));
  }
  await browser.close();
  server.close();
  if (onlyShot && !count) die(`no shot ${onlyShot} in ${keys.join(', ')}`);
  if (big.length) { console.log(`Over ${MAX_BYTES / 1024} KB:\n  ` + big.join('\n  ')); process.exitCode = 2; }
}
