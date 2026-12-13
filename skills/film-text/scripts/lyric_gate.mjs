#!/usr/bin/env node
// lyric_gate.mjs: the data path of a lyric gate for the cards + phrases shape. For every sung word it takes the
// word's sample frame and checks that the data puts the word on screen on that frame. Written for this skill; the
// sample-frame rule and the 35 % opacity floor are the Claudia toolkit's (claudia.gallery), and the cut exception
// and the report shape follow the gate of the music video "Please Approve" (film 2 in this skill's notes).
// No dependencies beyond Node 18 or newer.

const HELP = `lyric_gate.mjs --cards CARDS.json --phrases PHRASES.json [--hooks HOOKS.json] [options]

Layout (film-project, references/layout.md): cards, phrases, hooks and waivers (lyric-waivers.json) are in src/vfx/data/.

Prints "lyrics N/N" and every miss. Exit status: 0 with no unwaived misses or problems, 1 on a miss or unsound data, 2 on bad
arguments.

  --cards FILE        the word data: {"fps", "cards": [{"id", "in", "out", "rows": [[{"t", "in", "out"}]]}]},
                      film frames, zero-based, out exclusive
  --phrases FILE      what the styled layer draws (make_phrases.mjs writes it)
  --hooks FILE        a JSON list of card ids another layer draws. Their words are counted as "claimed": this
                      tool cannot see that layer, so check those frames on stills.
  --fps N             frame rate, when the cards file has no "fps"
  --fade N            frames of the fade a phrase with end "fade" gets after its out (default 4; the layer's own)
  --min-opacity X     the least opacity that counts as drawn (default 0.35)
  --skip LIST         comma-separated card ids that are deliberately not on screen (an ad-lib the sheet leaves
                      out). Say why in the project's notes.
  --waivers FILE      reviewed exceptions: a JSON list of {"card", "word" (index in the card), "text", "why"}.
                      A waiver clears one timing miss, only while its text still matches the word and its why is
                      written. A waiver that clears nothing is reported, so the list cannot go stale.
  --verbose           also list every word that passes, with its sample frame and opacity

The rule. A word sung over [in, out) is sampled at frame floor(in + clamp((out - in) / 2, 0.03 s, 0.12 s)): with
the two time limits converted to frames. The lower limit can pass the midpoint of a short word. It passes when a phrase that holds the word is on screen on that
frame at --min-opacity or more, and the word itself has appeared (a word comes on at its own in, or with its
phrase when the phrase waited for a cut).
The cut exception: when a phrase waited for the picture's cut, a word that was already sounding is sampled on the
phrase's first frame instead, provided the word is still sounding there.

Also checked: every word of every card that is not a hook is in exactly one phrase; no two phrases are on screen
at once (fade frames included).

What it does not prove: that the word can be read. It reads the data, not the picture: it cannot see a word that
sits on a face, under another layer or off the edge of the frame. Render one still per phrase over the delivered
picture and look (see references/lyric-design.md).`;

import fs from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const opt = {};
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--verbose') opt.verbose = true;
  else if (['--cards', '--phrases', '--hooks', '--fps', '--fade', '--min-opacity', '--skip', '--waivers'].includes(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else { console.error(`lyric_gate: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
if (!opt['--cards'] || !opt['--phrases']) { console.error('lyric_gate: --cards and --phrases are required (see --help)'); process.exit(2); }
const read = (file) => {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); }
  catch (e) { console.error(`lyric_gate: cannot read ${file}: ${e.message}`); process.exit(2); }
};
const cardDoc = read(opt['--cards']);
const phrases = read(opt['--phrases']).phrases ?? [];
const hooks = new Set(opt['--hooks'] ? read(opt['--hooks']) : []);
const skip = new Set((opt['--skip'] ?? '').split(',').filter(Boolean).map((s) => (Number.isNaN(Number(s)) ? s : Number(s))));
const fps = Number(opt['--fps'] ?? cardDoc.fps);
if (!(fps > 0)) { console.error('lyric_gate: give --fps, or put "fps" in the cards file'); process.exit(2); }
const FADE = Number(opt['--fade'] ?? 4);
const MIN = Number(opt['--min-opacity'] ?? 0.35);

const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
const sampleOf = (w) => Math.floor(w.in + clamp((w.out - w.in) / 2, 0.03 * fps, 0.12 * fps));
// Opacity of a phrase on a frame, as the film-1 layer draws it: full over [in, out), then, for end "fade",
// 1 - (f - out + 1) / (FADE + 1) over the FADE frames after out.
const opacityAt = (p, f) => {
  if (f < p.in) return 0;
  if (f < p.out) return 1;
  if (p.end === 'fade' && f < p.out + FADE) return 1 - (f - p.out + 1) / (FADE + 1);
  return 0;
};

const waivers = opt['--waivers'] ? read(opt['--waivers']) : [];
if (!Array.isArray(waivers)) { console.error('lyric_gate: the waivers file must be a JSON list'); process.exit(2); }
const bare = (t) => String(t).toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
const usedWaivers = new Set();
const waived = [];
const problems = [];
const misses = [];
const passes = [];
let total = 0, claimed = 0, skipped = 0;

// Two phrases at once.
const ordered = [...phrases].sort((a, b) => a.in - b.in);
ordered.forEach((p, i) => {
  const prev = ordered[i - 1];
  if (prev && p.in < prev.out + (prev.end === 'fade' ? FADE : 0)) problems.push(`phrases ${prev.id} and ${p.id} are on screen together from frame ${p.in}`);
});

for (const card of cardDoc.cards ?? []) {
  const words = (card.rows ?? []).flat();
  if (skip.has(card.id)) { skipped += words.length; continue; }
  total += words.length;
  if (hooks.has(card.id)) { claimed += words.length; continue; }
  const mine = phrases.filter((p) => p.card === card.id);
  const holder = new Map();
  mine.forEach((p) => p.rows.flat().forEach((k) => {
    if (holder.has(k)) problems.push(`card ${card.id}: word ${k} ("${words[k]?.t}") is in phrases ${holder.get(k).id} and ${p.id}`);
    holder.set(k, p);
  }));
  words.forEach((w, k) => {
    const what = `card ${card.id} "${w.t}"`;
    const p = holder.get(k);
    if (!p) { misses.push(`${what}: no phrase holds it (run make_phrases.mjs)`); return; }
    const miss = (text) => {
      const w8 = waivers.find((x) => x.card === card.id && x.word === k);
      if (w8 && bare(w8.text) === bare(w.t) && typeof w8.why === 'string' && w8.why.trim()) { usedWaivers.add(w8); waived.push(`${what}: ${w8.why}`); }
      else misses.push(text + (w8 ? ' (its waiver does not match the word, or has no why)' : ''));
    };
    const appears = Math.max(w.in, p.in);
    let f = sampleOf(w);
    let how = '';
    if (p.in > w.in && f < p.in) {
      if (p.in < w.out) { f = p.in; how = ' (sampled at its phrase\'s first frame: the phrase waited for a cut)'; }
      else { miss(`${what}: sung over [${w.in}, ${w.out}) but phrase ${p.id} only comes on at ${p.in}, after the word has ended`); return; }
    }
    const o = f >= appears ? opacityAt(p, f) : 0;
    if (o >= MIN) { passes.push(`${what}: frame ${f}, phrase ${p.id}, opacity ${o.toFixed(2)}${how}`); return; }
    const why = f < appears ? `the word appears at ${appears}` : f >= p.out ? `phrase ${p.id} left at ${p.out}${p.end === 'fade' ? ' and has faded' : ''}` : 'not drawn';
    miss(`${what}: sample frame ${f}, ${why} (opacity ${o.toFixed(2)})`);
  });
}

if (opt.verbose) passes.forEach((p) => console.log('ok    ' + p));
problems.forEach((p) => console.log('PROBLEM  ' + p));
misses.forEach((m) => console.log('MISS  ' + m));
waived.forEach((m) => console.log('waived  ' + m));
waivers.filter((x) => !usedWaivers.has(x)).forEach((x) => problems.push(`waiver for card ${x.card} word ${x.word} ("${x.text}") clears nothing: delete it`));
problems.filter((p) => p.startsWith('waiver')).forEach((p) => console.log('PROBLEM  ' + p));
const passed = total - misses.length - waived.length;
console.log(`lyrics ${passed}/${total}` + (waived.length ? `  (+ ${waived.length} waived)` : '') + (claimed ? `  (${claimed} of them on hook cards: claimed, not seen by this tool)` : '')
  + (skipped ? `  (${skipped} words on skipped cards not counted)` : ''));
if (!misses.length && !problems.length) console.log('Timing data only. Check hooks, wording and legibility on the delivered picture.');
process.exit(misses.length || problems.length ? 1 : 0);
