#!/usr/bin/env node
// review_check.mjs: the acceptance run for the location review page (film-blockout skill).
//
//   bash scripts/blockout.sh review-check [PAGE] [--project DIR] [--out DIR] [--chromium PATH] [--no-serve]
//
// The default PAGE is the film's 06-production/pages/locations.html (project.json "paths.productionPages").
// Screenshots go to --out (give a folder on disk such as 06-production/blockouts/out/review-check; the default,
// $TMPDIR/blockout-review-check, may be RAM-backed). Chromium runs on SwiftShader only
// (--use-angle=swiftshader --use-gl=angle), never the GPU. The test shots are picked from the page's own data:
// the first shot, the first shot with two or more quick answers, the first straight-down camera, a location
// with several cameras. Fails (exit 1) on: a console or page error; horizontal scroll; the band, plan, camera
// and first-frame panes not all on screen at 1440 x 900 on load; camera and first-frame panes unequal or not
// 16:9; a blank camera canvas; keys j, k, r, w and 2 doing nothing; a camera drag that moves under 0.3 m, moves
// the aim, leaves the view unchanged, shows no pill or ghost, or that the x field does not follow; Save without a
// filled rail dot; Reset not restoring; blink not alternating; "Other cameras" showing the wrong number; a
// straight-down camera without a footprint; an export that does not parse or lacks the dragged camera, the answer
// or cameraFrom; reload losing state; a throwing localStorage breaking the page or not warning; through
// render.mjs --serve, a camera view more than 6 of 255 (mean) from its guide render, a path outside the project
// not refused, a first frame that does not load; an em-dash; a page over 4 MB. Each location's first, middle and
// last shots render a plan and a cone, and the lens and height sliders change both views.
// After it passes, a person looks at every screenshot: desktop and 390 px, light and dark.
// Needs playwright-core (as render.mjs). Exit 0 all passed, 1 a check failed, 2 usage error.
import fs from 'node:fs';
import http from 'node:http';
import os from 'node:os';
import path from 'node:path';
import { spawn } from 'node:child_process';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
if (args.includes('--help') || args.includes('-h')) {
  const src = fs.readFileSync(fileURLToPath(import.meta.url), 'utf8').split('\n');
  console.log(src.slice(1, src.findIndex((l) => l.startsWith('import'))).map((l) => l.replace(/^\/\/ ?/, '')).join('\n'));
  process.exit(0);
}
const VALUED = ['--project', '--out', '--chromium'];
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const positional = args.filter((a, i) => !a.startsWith('--') && !(i > 0 && VALUED.includes(args[i - 1])));
function findProject(start) {
  let d = path.resolve(start);
  for (;;) { if (fs.existsSync(path.join(d, 'project.json'))) return d; const up = path.dirname(d); if (up === d) return null; d = up; }
}
const ROOT = opt('--project') ? path.resolve(opt('--project')) : findProject(positional[0] ? path.dirname(path.resolve(positional[0])) : process.cwd());
let PAGE = positional[0] ? path.resolve(positional[0]) : null;
if (!PAGE) {
  if (!ROOT) { console.error('no PAGE and no project.json found'); process.exit(2); }
  let pp = {};
  try { pp = JSON.parse(fs.readFileSync(path.join(ROOT, 'project.json'), 'utf8')).paths || {}; } catch { /* defaults */ }
  PAGE = path.join(ROOT, pp.productionPages || '06-production/pages', 'locations.html');
}
if (!fs.existsSync(PAGE)) { console.error(`no page at ${PAGE}: run build_page.py first`); process.exit(2); }
const OUT = path.resolve(opt('--out', path.join(os.tmpdir(), 'blockout-review-check')));
fs.mkdirSync(OUT, { recursive: true });
const FILE_URL = pathToFileURL(PAGE).href;
const failures = [];
const fail = (m) => { failures.push(m); console.log('FAIL ' + m); };
const ok = (m) => console.log('ok   ' + m);

async function chromiumOf() {
  const tries = [() => import('playwright-core')];
  if (process.env.PLAYWRIGHT_CORE) tries.push(() => import(pathToFileURL(path.join(process.env.PLAYWRIGHT_CORE, 'index.mjs')).href));
  for (const base of [ROOT, process.cwd()].filter(Boolean)) tries.push(() => import(pathToFileURL(createRequire(path.join(base, 'package.json')).resolve('playwright-core')).href));
  for (const t of tries) { try { const m = await t(); return m.chromium || m.default.chromium; } catch { /* next */ } }
  console.error('playwright-core not found (see render.mjs --help)'); process.exit(2);
}

// ---- static checks on the file
const html = fs.readFileSync(PAGE, 'utf8');
const bytes = fs.statSync(PAGE).size;
if (html.includes('\u2014')) fail('em-dash in the page'); else ok('no em-dash in the page');
if (bytes > 4 * 1024 * 1024) fail(`page is ${bytes} bytes (limit 4 MB)`); else ok(`page size ${(bytes / 1048576).toFixed(2)} MB`);
const DATA = JSON.parse(html.match(/<script type="application\/json" id="review-data">([\s\S]*?)<\/script>/)[1]);
const STAMP = /^\d{4}-\d{2}-\d{2} \d{2}:\d{2} PT$/;   // date and time, director 12 Dec 2026
if (!STAMP.test(DATA.pageBuilt || '')) fail(`pageBuilt is ${JSON.stringify(DATA.pageBuilt)}, not YYYY-MM-DD HH:MM PT`); else ok(`built ${DATA.pageBuilt}`);
const ORDER = DATA.sets.flatMap((s) => s.shots);
const sceneShot = (id) => DATA.scenes[DATA.shots[id].set].shots.find((x) => x.id === id);
const isTop = (id) => { const c = sceneShot(id).camera; const hd = Math.hypot(c.target[0] - c.pos[0], c.target[1] - c.pos[1]); return Math.atan2(c.target[2] - c.pos[2], hd) * 180 / Math.PI <= -89.5; };
const T = {};
T.first = ORDER[0];
T.answer = ORDER.find((id) => (DATA.choices[id] || []).length >= 2 && !isTop(id)) || null;
T.drag = T.answer || ORDER.find((id) => !isTop(id)) || ORDER[0];   // every camera straight down: drag the first
T.top = ORDER.find(isTop) || null;
T.dragSet = DATA.shots[T.drag].set;
T.others = DATA.sets.find((s) => s.key === T.dragSet).shots.length - 1;
T.jk = ORDER.length >= 3 ? ORDER[1] : null;
T.frame = ORDER.find((id) => DATA.shots[id].full || DATA.shots[id].thumb) || null;
console.log(`test shots: first ${T.first}, answers ${T.answer || 'none'}, drag ${T.drag} (${T.others} other cameras in ${T.dragSet}), straight down ${T.top || 'none'}, frame ${T.frame || 'none'}`);

const chromium = await chromiumOf();
const launch = { headless: true, args: ['--use-angle=swiftshader', '--use-gl=angle', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox'] };
if (opt('--chromium') || process.env.BLOCKOUT_CHROMIUM) launch.executablePath = opt('--chromium') || process.env.BLOCKOUT_CHROMIUM;
const browser = await chromium.launch(launch);

async function newPage({ vp, scheme, phone, init }) {
  const ctx = await browser.newContext({ viewport: vp, colorScheme: scheme, deviceScaleFactor: 1, ...(phone ? { isMobile: true, hasTouch: true } : {}), acceptDownloads: true });
  if (init) await ctx.addInitScript(init);
  const page = await ctx.newPage();
  page.errors = [];
  page.on('console', (m) => { if (m.type() === 'error') page.errors.push('console: ' + m.text()); });
  page.on('pageerror', (e) => page.errors.push('pageerror: ' + e.message));
  return { ctx, page };
}
const settle = async (page, ms = 250) => { await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r)))); await page.waitForTimeout(ms); };
async function open(page, url) {
  await page.goto(url);
  await page.waitForFunction(() => window.__ready || window.__error, null, { timeout: 90000 });
  const err = await page.evaluate(() => window.__error);
  if (err) throw new Error('boot error: ' + err);
  await settle(page);
}
async function go(page, id) { await page.evaluate((i) => window.__review.go(i), id); await settle(page); }
async function noHScroll(page, label) {
  const r = await page.evaluate(() => ({ sw: document.documentElement.scrollWidth, w: window.innerWidth }));
  if (r.sw > r.w + 1) fail(`${label}: horizontal scroll (${r.sw} > ${r.w})`);
}
const canvasStats = (page, sel) => page.evaluate((s) => {
  window.__review.flush();
  const c = document.querySelector(s);
  const t = document.createElement('canvas'); t.width = 160; t.height = 90;
  const g = t.getContext('2d'); g.drawImage(c, 0, 0, 160, 90);
  const d = g.getImageData(0, 0, 160, 90).data;
  let sum = 0, sum2 = 0, n = 0; const rgb = [0, 0, 0];
  for (let i = 0; i < d.length; i += 4) { const v = (d[i] + d[i + 1] + d[i + 2]) / 3; sum += v; sum2 += v * v; n++; rgb[0] += d[i]; rgb[1] += d[i + 1]; rgb[2] += d[i + 2]; }
  const mean = sum / n, m = rgb.map((v) => v / n);
  const sd = Math.sqrt(Math.max(0, sum2 / n - mean * mean));
  const offBg = Math.hypot(m[0] - 48, m[1] - 53, m[2] - 58); // the empty scene colour, #30353a
  return { mean, sd, blank: sd < 4 && offBg < 10, sig: Array.from(d.filter((_, i) => i % 97 === 0)).join(',') };
}, sel);
async function shot(page, name, full = false) { await settle(page, 120); await page.screenshot({ path: path.join(OUT, name + '.png'), fullPage: full }); }
async function dragHandle(page, sel, dx, dy) {
  const box = await page.locator(sel).boundingBox();
  const x = box.x + box.width / 2, y = box.y + box.height / 2;
  await page.mouse.move(x, y); await page.mouse.down();
  for (let i = 1; i <= 6; i++) await page.mouse.move(x + dx * i / 6, y + dy * i / 6);
  await page.mouse.up(); await settle(page);
}
const PANES = ['#band', '#planPane', '#camPane', '#framePane'];

// ---- 1. per viewport and theme
const VIEWS = [{ tag: 'desk', vp: { width: 1440, height: 900 }, phone: false }, { tag: 'phone', vp: { width: 390, height: 844 }, phone: true }];
for (const V of VIEWS) for (const scheme of ['light', 'dark']) {
  const label = `${V.tag}-${scheme}`;
  const { ctx, page } = await newPage({ vp: V.vp, scheme, phone: V.phone });
  try {
    await open(page, FILE_URL);
    const first = await page.evaluate(() => window.__review.cur());
    if (first !== T.first) fail(`${label}: first load selects ${first}, not ${T.first}`);
    if (V.phone) await shot(page, `${label}-00-first-load-whole-page`, true);
    await shot(page, `${label}-01-first-load`);
    await noHScroll(page, label + ' first load');
    if (!V.phone) {
      const boxes = await page.evaluate((P) => Object.fromEntries(P.map((s) => [s, document.querySelector(s).getBoundingClientRect().toJSON()])), PANES);
      for (const [s, b] of Object.entries(boxes)) if (b.top < 0 || b.left < 0 || b.bottom > 900.5 || b.right > 1440.5) fail(`${label}: ${s} not fully visible on load`);
    }
    const eq = await page.evaluate(() => { const a = document.querySelector('#camStage').getBoundingClientRect(), b = document.querySelector('.frame-stage').getBoundingClientRect(); return { a: [a.width, a.height], b: [b.width, b.height] }; });
    if (Math.abs(eq.a[0] - eq.b[0]) > 1 || Math.abs(eq.a[1] - eq.b[1]) > 1) fail(`${label}: camera and first frame panes differ in size`);
    if (Math.abs(eq.a[0] / eq.a[1] - 16 / 9) > 0.01) fail(`${label}: camera pane is not 16:9`);
    if ((await canvasStats(page, '#camCanvas')).blank) fail(`${label}: camera canvas looks blank`);

    await go(page, T.drag);
    if (T.answer) {
      await page.keyboard.press('2'); await settle(page);
      const ans = await page.evaluate(() => [...document.querySelectorAll('#band [data-ans][aria-pressed="true"]')].map((b) => b.dataset.ans));
      if (ans.join() !== DATA.choices[T.answer][1].id) fail(`${label}: key 2 on ${T.answer} picked ${ans}, not ${DATA.choices[T.answer][1].id}`);
      await shot(page, `${label}-02-${T.answer}-answers`);
    }
    if (V.phone) await page.locator('#planPane').scrollIntoViewIfNeeded();
    const before = await page.evaluate(() => window.__review.working());
    const sig0 = (await canvasStats(page, '#camCanvas')).sig;
    await dragHandle(page, '#hCam', 70, 40);
    const after = await page.evaluate(() => window.__review.working());
    const moved = Math.hypot(after.pos[0] - before.pos[0], after.pos[1] - before.pos[1]);
    if (moved < 0.3) fail(`${label}: dragging the camera moved it only ${moved.toFixed(2)} m`);
    if (Math.abs(after.target[0] - before.target[0]) > 1e-6 || Math.abs(after.target[1] - before.target[1]) > 1e-6) fail(`${label}: the aim point moved during a camera drag`);
    if ((await canvasStats(page, '#camCanvas')).sig === sig0) fail(`${label}: camera view did not change after the drag`);
    const u1 = await page.evaluate(() => ({ pill: !document.querySelector('#unsavedPill').hidden, ghost: !!document.querySelector('#plSel .ghost'), x: document.querySelector('#angle [data-k="x"]').value }));
    if (!u1.pill) fail(`${label}: no "Camera changed, not saved" pill`);
    if (!u1.ghost) fail(`${label}: no ghost cone after the drag`);
    if (Math.abs(+u1.x - after.pos[0]) > 0.006) fail(`${label}: x field does not follow the camera`);
    await shot(page, `${label}-03-dragged-unsaved`);
    if (V.phone) await page.evaluate(() => window.scrollTo(0, 0));
    await page.keyboard.press('s'); await settle(page);
    const saved = await page.evaluate((id) => ({ cam: (window.__review.store.shots[id] || {}).camera, dot: !!document.querySelector(`#locs [data-shot="${id}"] .dot.saved`) }), T.drag);
    if (!saved.cam) fail(`${label}: s did not save the camera`);
    if (!saved.dot) fail(`${label}: the rail has no filled dot for the saved camera`);
    await shot(page, `${label}-04-saved`);

    await page.click('#exportBtn'); await settle(page);
    const exp = await page.evaluate(() => document.querySelector('#exportText').value);
    try {
      const j = JSON.parse(exp);
      const e = j.shots.find((x) => x.shot === T.drag);
      if (j.schema !== 'film-blockout-review/1') fail(`${label}: export schema ${j.schema}`);
      if (!STAMP.test(j.pageBuilt || '')) fail(`${label}: export pageBuilt ${JSON.stringify(j.pageBuilt)}`);
      if (!e || !e.camera || Math.abs(e.camera.pos[0] - after.pos[0]) > 0.006) fail(`${label}: export lacks the dragged camera`);
      if (T.answer && (!e || !e.answer || e.answer.id !== DATA.choices[T.answer][1].id)) fail(`${label}: export lacks the answer`);
      if (!e || !e.cameraFrom) fail(`${label}: export lacks cameraFrom`);
      if (label === 'desk-light') fs.writeFileSync(path.join(OUT, 'export-sample.json'), exp + '\n');
    } catch (err) { fail(`${label}: export does not parse (${err.message})`); }
    await shot(page, `${label}-05-export-dialog`);
    await page.keyboard.press('Escape'); await settle(page);

    await page.click('#resetBtn'); await settle(page);
    const rs = await page.evaluate((id) => ({ same: JSON.stringify(window.__review.working().pos) === JSON.stringify(window.__review.sceneCam(id).pos), back: !document.querySelector('#backBtn').hidden }), T.drag);
    if (!rs.same) fail(`${label}: Reset did not restore the blockout camera`);
    if (!rs.back) fail(`${label}: no "Back to my saved camera" after Reset`);
    await shot(page, `${label}-06-reset`);
    await page.click('#backBtn'); await settle(page);

    if (T.frame) {
      await go(page, T.frame);
      if (V.phone) await page.locator('#camPane').scrollIntoViewIfNeeded();
      await page.click('#framePane [data-cmp="wipe"]'); await settle(page, 400);
      await shot(page, `${label}-07-wipe`);
      await page.click('#framePane [data-cmp="onion"]'); await settle(page, 300);
      await shot(page, `${label}-08-onion`);
      await page.click('#framePane [data-cmp="blink"]');
      await page.waitForFunction(() => document.querySelector('#camNote').textContent === 'First frame', null, { timeout: 3000 }).catch(() => fail(`${label}: blink never showed the first frame`));
      await page.waitForFunction(() => document.querySelector('#camNote').textContent === 'Blockout', null, { timeout: 3000 }).catch(() => fail(`${label}: blink never returned to the blockout`));
      await page.click('#framePane [data-cmp="side"]');
      if (V.phone) await page.evaluate(() => window.scrollTo(0, 0));
      await go(page, T.drag);
    }

    await page.click('#othersBtn'); await settle(page);
    const nOthers = await page.evaluate(() => document.querySelectorAll('#plOthers .other').length);
    if (nOthers !== T.others) fail(`${label}: Other cameras shows ${nOthers} in ${T.dragSet} (expected ${T.others})`);
    if (V.phone) await page.locator('#planPane').scrollIntoViewIfNeeded();
    await page.click('#fitRoomBtn');
    await shot(page, `${label}-09-other-cameras`);
    await page.click('#othersBtn');
    if (V.phone) await page.evaluate(() => window.scrollTo(0, 0));

    if (T.top) {
      await go(page, T.top);
      const foot = await page.evaluate(() => document.querySelector('#hAim').style.display === 'none' && !!document.querySelector('#plSel .cone'));
      if (!foot) fail(`${label}: straight-down ${T.top} should show a footprint and no aim handle`);
      await shot(page, `${label}-10-${T.top}-straight-down`);
    }

    if (T.jk) {
      await go(page, T.jk);
      await page.keyboard.press('j'); await settle(page);
      const aj = await page.evaluate(() => window.__review.cur());
      await page.keyboard.press('k'); await settle(page);
      const ak = await page.evaluate(() => window.__review.cur());
      await page.keyboard.press('r'); await settle(page);
      const vr = await page.evaluate((id) => (window.__review.store.shots[id] || {}).verdict, T.jk);
      await page.keyboard.press('w'); await settle(page);
      const vw = await page.evaluate((id) => (window.__review.store.shots[id] || {}).verdict, T.jk);
      if (aj !== ORDER[2] || ak !== T.jk || vr !== 'right' || vw !== 'wrong') fail(`${label}: keys j/k/r/w gave ${aj}/${ak}/${vr}/${vw}`);
    }
    await page.keyboard.press('?'); await settle(page);
    await shot(page, `${label}-11-help`);
    await page.keyboard.press('Escape');
    if (V.phone) { await page.click('#pickBtn'); await settle(page, 400); await shot(page, `${label}-12-location-sheet`); await page.click('#railClose'); }

    await page.reload();
    await page.waitForFunction(() => window.__ready);
    const kept = await page.evaluate(([j, d]) => ({ v: j ? (window.__review.store.shots[j] || {}).verdict : 'wrong', cam: !!(window.__review.store.shots[d] || {}).camera }), [T.jk, T.drag]);
    if (kept.v !== 'wrong' || !kept.cam) fail(`${label}: reload lost state (${JSON.stringify(kept)})`);
    await noHScroll(page, label + ' after reload');
    if (page.errors.length) fail(`${label}: ${page.errors.length} console/page errors: ${page.errors.slice(0, 3).join(' | ')}`);
    else ok(`${label}: states and checks done`);
  } catch (err) { fail(`${label}: ${err.stack || err}`); }
  await ctx.close();
}

// ---- 2. drawer layout (900 to 1279 px)
{
  const { ctx, page } = await newPage({ vp: { width: 1100, height: 800 }, scheme: 'light' });
  await open(page, `${FILE_URL}#${T.dragSet}/${T.drag}`);
  await shot(page, 'drawer-light-01');
  await page.keyboard.press('l'); await settle(page, 300);
  await shot(page, 'drawer-light-02-open');
  await noHScroll(page, 'drawer');
  if (page.errors.length) fail('drawer: ' + page.errors.join(' | '));
  await ctx.close();
}

// ---- 3. every location: first, middle and last shot render; sliders update both views
{
  const { ctx, page } = await newPage({ vp: { width: 1440, height: 900 }, scheme: 'light' });
  await open(page, FILE_URL);
  let tested = 0;
  for (const set of DATA.sets) {
    const ids = set.shots;
    const sample = [...new Set([ids[0], ids[Math.floor(ids.length / 2)], ids[ids.length - 1]])];
    for (const id of sample) {
      await go(page, id);
      const cs = await canvasStats(page, '#camCanvas'), ps = await canvasStats(page, '#planCanvas');
      const cone = await page.evaluate(() => { const c = document.querySelector('#plSel .cone'); const h = document.querySelector('#hCam').getBoundingClientRect(), st = document.querySelector('#planStage').getBoundingClientRect(); return { d: c ? c.getAttribute('d') : '', inside: h.left >= st.left - 2 && h.right <= st.right + 2 && h.top >= st.top - 2 && h.bottom <= st.bottom + 2 }; });
      if (cs.blank) fail(`${set.key} ${id}: camera view blank`);
      if (ps.sd < 2) fail(`${set.key} ${id}: plan canvas blank`);
      if (!cone.d || cone.d.length < 10) fail(`${set.key} ${id}: no cone on the plan`);
      if (!cone.inside) fail(`${set.key} ${id}: the camera icon is outside the plan after fit`);
      tested++;
    }
    await go(page, sample[0]);
    const c0 = (await canvasStats(page, '#camCanvas')).sig;
    const k0 = await page.evaluate(() => document.querySelector('#plSel .cone').getAttribute('d'));
    await page.evaluate(() => { const s = document.querySelector('#sl-focal'); s.value = String(+s.value > 500 ? 200 : 800); s.dispatchEvent(new Event('input', { bubbles: true })); });
    await settle(page);
    const c1 = (await canvasStats(page, '#camCanvas')).sig;
    if (c1 === c0) fail(`${set.key} ${sample[0]}: lens slider did not change the camera view`);
    if (await page.evaluate(() => document.querySelector('#plSel .cone').getAttribute('d')) === k0) fail(`${set.key} ${sample[0]}: lens slider did not change the plan cone`);
    await page.evaluate(() => { const s = document.querySelector('#sl-height'); s.value = String(+s.value + 0.5); s.dispatchEvent(new Event('input', { bubbles: true })); });
    await settle(page);
    if ((await canvasStats(page, '#camCanvas')).sig === c1) fail(`${set.key} ${sample[0]}: height slider did not change the camera view`);
    await page.click('#resetBtn'); await settle(page);
  }
  ok(`${DATA.sets.length} locations, ${tested} shots: camera and plan render, cone drawn, sliders update both views`);
  if (page.errors.length) fail('locations sweep: ' + page.errors.slice(0, 3).join(' | '));
  await ctx.close();
}

// ---- 4. localStorage that throws
{
  const init = () => { for (const m of ['getItem', 'setItem', 'removeItem', 'clear', 'key']) Storage.prototype[m] = function () { throw new Error('storage blocked'); }; };
  const { ctx, page } = await newPage({ vp: { width: 1440, height: 900 }, scheme: 'light', init });
  try {
    await open(page, `${FILE_URL}#${T.dragSet}/${T.drag}`);
    await page.keyboard.press('r'); await settle(page);
    const r = await page.evaluate((id) => ({ v: document.querySelector('#rightBtn').getAttribute('aria-pressed'), mark: !!document.querySelector(`#locs [data-shot="${id}"] .mark.right`) }), T.drag);
    if (r.v !== 'true' || !r.mark) fail('throwing localStorage: marking a shot did not work');
    if ((await canvasStats(page, '#camCanvas')).blank) fail('throwing localStorage: camera canvas blank');
    await page.click('#exportBtn'); await settle(page);
    if (!(await page.evaluate(() => document.querySelector('#exportDlg').textContent.includes('not keeping your marks')))) fail('throwing localStorage: the export dialog does not warn');
    await shot(page, 'storage-blocked-export');
    if (page.errors.length) fail('throwing localStorage: ' + page.errors.slice(0, 3).join(' | ')); else ok('page works with a localStorage that throws');
  } catch (err) { fail('throwing localStorage: ' + err.message); }
  await ctx.close();
}

// ---- 5. through render.mjs --serve: the page loads, frames load, guide renders match, nothing outside the root
if (!args.includes('--no-serve') && ROOT && PAGE.startsWith(ROOT + path.sep)) {
  const port = 3150 + Math.floor(Math.random() * 400);
  const srv = spawn(process.execPath, [path.join(HERE, 'render.mjs'), '--serve', '--port', String(port), '--project', ROOT], { stdio: ['ignore', 'pipe', 'inherit'], env: process.env });
  await new Promise((r) => { srv.stdout.on('data', (d) => { if (String(d).includes('viewer:')) r(); }); setTimeout(r, 4000); });
  const rel = path.relative(ROOT, PAGE).split(path.sep).join('/');
  const { ctx, page } = await newPage({ vp: { width: 1440, height: 900 }, scheme: 'light' });
  try {
    await open(page, `http://127.0.0.1:${port}/${rel}#${T.dragSet}/${T.frame || T.drag}`);
    if (T.frame) await page.waitForFunction(() => { const i = document.querySelector('#frameImg'); return i && i.complete && i.naturalWidth > 0; }, null, { timeout: 15000 }).then(() => ok('served: the first frame loads')).catch(() => fail('served: the first frame did not load'));
    const trav = await new Promise((r) => http.get(`http://127.0.0.1:${port}/..%2F..%2F..%2Fetc%2Fhostname`, (res) => { res.resume(); r(res.statusCode); }).on('error', () => r(0)));
    if (trav !== 404) fail(`served: a path outside the project returned ${trav}`); else ok('served: a path outside the project is refused');
    const withGuide = ORDER.filter((id) => fs.existsSync(path.resolve(path.dirname(PAGE), DATA.shots[id].guide || '__none__')));
    const pick = [...new Set([T.first, T.drag, T.top, withGuide[Math.floor(withGuide.length / 2)]].filter((id) => id && withGuide.includes(id)))];
    if (!pick.length) fail('served: no guide renders found next to the page data (run render.mjs)');
    for (const id of pick) {
      await go(page, id);
      const diff = await page.evaluate(async (src) => {
        window.__review.flush();
        const img = new Image(); img.src = src; await img.decode();
        const W = 320, H = 180;
        const read = (s) => { const t = document.createElement('canvas'); t.width = W; t.height = H; const g = t.getContext('2d'); g.drawImage(s, 0, 0, W, H); return g.getImageData(0, 0, W, H).data; };
        const a = read(document.querySelector('#camCanvas')), b = read(img);
        let sum = 0; for (let k = 0; k < a.length; k += 4) sum += (Math.abs(a[k] - b[k]) + Math.abs(a[k + 1] - b[k + 1]) + Math.abs(a[k + 2] - b[k + 2])) / 3;
        return sum / (W * H);
      }, DATA.shots[id].guide);
      if (diff > 6) fail(`served: ${id} camera view differs from its guide render (mean ${diff.toFixed(2)} of 255)`);
      else ok(`served: ${id} matches its guide render (mean difference ${diff.toFixed(2)} of 255)`);
    }
    await shot(page, 'served-desk-light');
    if (page.errors.length) fail('served: ' + page.errors.slice(0, 3).join(' | '));
  } catch (err) { fail('served: ' + err.message); }
  await ctx.close();
  srv.kill();
}

// ---- 6. the frames load from file:// too
if (T.frame) {
  const { ctx, page } = await newPage({ vp: { width: 1440, height: 900 }, scheme: 'light' });
  await open(page, `${FILE_URL}#${DATA.shots[T.frame].set}/${T.frame}`);
  await page.waitForFunction(() => { const i = document.querySelector('#frameImg'); return i && i.complete && i.naturalWidth > 0; }, null, { timeout: 15000 }).then(() => ok('file://: the first frame loads')).catch(() => fail('file://: the first frame did not load'));
  await ctx.close();
}

await browser.close();
console.log(`\nscreenshots: ${OUT}`);
console.log(failures.length ? `${failures.length} FAILED` : 'ALL CHECKS PASSED');
process.exitCode = failures.length ? 1 : 0;
