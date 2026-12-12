#!/usr/bin/env node
// Render many frames of one Remotion composition as PNG stills, from a single bundle and a single browser.
//
// `remotion still` bundles the project again for every frame it writes. Checking a title, a label or a
// tracked mark means looking at dozens of frames across its span, so this bundles once and renders them
// back to back. Adapted from the tool of the same name in the worked example "film 1" (see
// references/worked-example-film1.md); the --passes and --chromium-flags options come from "film 2".
//
//   node stills.mjs <out-dir> <frame | first-last> [more...] --entry=<file> [options]
//
//   node stills.mjs 11-cut/motion/out/titles 432 440 5714-5725 --entry=src/vfx/dev/titles.entry.tsx
//   node stills.mjs 11-cut/motion/out/film 660 --entry=src/index.ts --id=FilmVfx --props='{"picture":false}' --scale=0.6666666666666666
//   node stills.mjs 11-cut/motion/out/passes 1453 1950 --entry=src/index.ts --id=FilmVfx --passes=over,light
//
// In film-project's numbered layout stills go in 11-cut/motion/out/ (git-ignored), never at the project root.
//
// Options (all --name=value):
//   --root=DIR            the Remotion project (the folder holding package.json and node_modules); default: the
//                         current directory. --entry is resolved against it, <out-dir> against the current directory.
//   --entry=FILE          the entry file that calls registerRoot (required)
//   --id=NAME             the composition to render (default Dev, the name every dev bench registers)
//   --scale=N             render scale (default 1). canvas 1920x1080 at 0.6666666666666666 gives 1280x720.
//   --props=JSON          input props (default {})
//   --passes=A,B          render once per name with {"pass": name} added to the props, into <out-dir>/<name>/
//   --digits=N            zero-padding of the frame number in file names (default 5: f00432.png)
//   --browser=PATH        a Chromium to use; default /usr/bin/chromium when it exists, else Remotion's own
//   --chromium-flags=JSON flags for Chromium (default {"disable-partial-raster":true}: without it a frame can keep
//                         a few antialiased edge pixels from an earlier partial paint and differ between two runs;
//                         measured on film 2). Pass {} to send none.
//   --gl=NAME             Chromium's OpenGL backend (default swangle, the software renderer; "default" leaves the
//                         choice to Remotion). Keep swangle unless the composition needs the GPU: stills fired in
//                         bursts on the GPU by several agents timed out a desktop's GPU driver and ended the whole
//                         session. Use angle-egl only for a one-off check, never in a batch.
//   --cache=false         do not use the bundler's cache (it lives in the project's node_modules/.cache)
//
// Frame numbers are the composition's own. Ranges include both ends. Files are written as
// <out-dir>/f<frame>.png and replace earlier ones of the same name. A still from here is what
// `npx remotion still` writes for the same entry, frame, scale and flags.
//
// To read motion, tile a run of consecutive frames into one strip (left to right, then down); crop is
// width:height:x:y in output pixels, tile is columns x rows:
//   ffmpeg -start_number 5712 -i 11-cut/motion/out/titles/f%05d.png -vf "crop=820:180:240:478,tile=2x6" -frames:v 1 11-cut/motion/out/strip.png
//
// Needs @remotion/bundler and @remotion/renderer in the project's node_modules (both are installed with
// @remotion/cli). Checked with Remotion 4.0.545 (November 2026); re-check option names on another version.
import fs from 'node:fs';
import {createRequire} from 'node:module';
import path from 'node:path';

const HELP = fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').slice(1)
  .filter((line, i, all) => all.slice(0, i + 1).every((l) => l.startsWith('//'))).map((l) => l.replace(/^\/\/ ?/, '')).join('\n');
const usage = (message) => {
  if (message) console.error('stills.mjs: ' + message);
  console.error('usage: node stills.mjs <out-dir> <frame | first-last> [more...] --entry=<file> [--root=<dir>] [--id=<composition>]\n' +
    '       [--scale=<n>] [--props=<json>] [--passes=a,b] [--digits=<n>] [--browser=<path>] [--chromium-flags=<json>] [--gl=<name>]\n' +
    '       [--cache=false]\n' +
    '       node stills.mjs --help');
  process.exit(2);
};

// -- arguments --
const flags = {root: process.cwd(), entry: '', id: 'Dev', scale: '1', props: '{}', passes: '', digits: '5', browser: '',
  'chromium-flags': '{"disable-partial-raster":true}', gl: 'swangle', cache: 'true'};
const positional = [];
for (const arg of process.argv.slice(2)) {
  if (arg === '--help' || arg === '-h') { console.log(HELP); process.exit(0); }
  const flag = /^--([a-z-]+)=(.*)$/s.exec(arg);
  if (flag && flag[1] in flags) flags[flag[1]] = flag[2];
  else if (arg.startsWith('--')) usage('unknown option ' + arg);
  else positional.push(arg);
}
const [outArg, ...frameArgs] = positional;
if (!outArg || frameArgs.length === 0) usage('give an output folder and at least one frame');
if (!flags.entry) usage('--entry is required');
const frames = frameArgs.flatMap((arg) => {
  const range = /^(\d+)(?:-(\d+))?$/.exec(arg);
  if (!range) usage(`"${arg}" is not a frame or a first-last range`);
  const first = Number(range[1]), last = Number(range[2] ?? range[1]);
  if (last < first) usage(`range ${arg} runs backwards`);
  return Array.from({length: last - first + 1}, (_, i) => first + i);
});
const scale = Number(flags.scale);
if (!(scale > 0)) usage('--scale must be a positive number');
const digits = Number(flags.digits);
if (!Number.isInteger(digits) || digits < 1) usage('--digits must be a whole number');
let baseProps, chromiumFlags;
try { baseProps = JSON.parse(flags.props); } catch { usage('--props is not JSON'); }
try { chromiumFlags = JSON.parse(flags['chromium-flags']); } catch { usage('--chromium-flags is not JSON'); }
const passes = flags.passes ? flags.passes.split(',') : [null];
if (passes.some((p) => p !== null && !/^[a-z0-9_-]+$/i.test(p))) usage('--passes is a comma-separated list of names');
const ROOT = path.resolve(flags.root);
const entryPoint = path.resolve(ROOT, flags.entry);
if (!fs.existsSync(entryPoint)) usage(`no entry file ${entryPoint}`);
const outDir = path.resolve(outArg);

// The project's own Remotion, not one beside this script.
const require = createRequire(path.join(ROOT, 'package.json'));
let bundle, renderer;
try {
  ({bundle} = require('@remotion/bundler'));
  renderer = require('@remotion/renderer');
} catch (e) {
  console.error(`stills.mjs: cannot load @remotion/bundler and @remotion/renderer from ${ROOT} (${e.code ?? e.message}).\n` +
    'Run it from the Remotion project, or pass --root=<project>; install with npm ci.');
  process.exit(1);
}
const {ensureBrowser, openBrowser, renderStill, selectComposition} = renderer;

// -- bundle once --
// The bundle lands in a new temporary folder. `symlinkPublicDir` links public/ into it instead of
// copying the picture files, which can run to gigabytes.
const started = Date.now();
const serveUrl = await bundle({entryPoint, rootDir: ROOT, symlinkPublicDir: true, enableCaching: flags.cache !== 'false'});
console.log(`bundled ${path.relative(ROOT, entryPoint)} in ${((Date.now() - started) / 1000).toFixed(1)} s`);

const systemChromium = '/usr/bin/chromium';
const browserExecutable = flags.browser || (fs.existsSync(systemChromium) ? systemChromium : null);
const chromiumOptions = Object.keys(chromiumFlags).length ? {flags: chromiumFlags} : {};
if (flags.gl && flags.gl !== 'default') chromiumOptions.gl = flags.gl;
let browser;
let failed = false;
try {
  await ensureBrowser({browserExecutable});
  // `remotion still` and `remotion render` start Chromium with the scale forced, and so must this:
  // without it the scale is only emulated per page, and antialiased edges come out a few levels
  // different from the real render whenever the scale is not 1.
  browser = await openBrowser('chrome', {browserExecutable, forceDeviceScaleFactor: scale, chromiumOptions});
  for (const pass of passes) {
    const inputProps = pass ? {...baseProps, pass} : baseProps;
    const dir = pass ? path.join(outDir, pass) : outDir;
    const composition = await selectComposition({serveUrl, id: flags.id, puppeteerInstance: browser, inputProps, chromiumOptions});
    const outside = frames.filter((frame) => frame >= composition.durationInFrames);
    if (outside.length) throw new Error(`${flags.id} has ${composition.durationInFrames} frames; asked for ${outside.join(', ')}`);
    fs.mkdirSync(dir, {recursive: true});
    console.log(`${flags.id}${pass ? ` (${pass})` : ''}: ${Math.round(composition.width * scale)}x${Math.round(composition.height * scale)} at ${composition.fps} fps, ${frames.length} frame${frames.length === 1 ? '' : 's'}`);
    for (const frame of frames) {
      const output = path.join(dir, `f${String(frame).padStart(digits, '0')}.png`);
      await renderStill({composition, serveUrl, output, frame, scale, inputProps, imageFormat: 'png', puppeteerInstance: browser, chromiumOptions});
      console.log('wrote', output);
    }
  }
} catch (e) {
  failed = true;
  console.error('stills.mjs: ' + (e.stack ?? e.message ?? e));
} finally {
  if (browser) await browser.close({silent: true});
  // Take the temporary bundle away again. Its `public` entry is a link to the project's public/:
  // remove the link itself first, so that nothing can ever recurse through it into the picture files.
  const linked = path.join(serveUrl, 'public');
  if (fs.lstatSync(linked, {throwIfNoEntry: false})?.isSymbolicLink()) fs.unlinkSync(linked);
  if (path.basename(serveUrl).startsWith('remotion-webpack-bundle-')) fs.rmSync(serveUrl, {recursive: true, force: true});
}
process.exit(failed ? 1 : 0);
