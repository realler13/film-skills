#!/usr/bin/env node
// words_to_cards.mjs: turn a measured line-and-word table (seconds) into the cards file (film frames) that the
// phrase builder, the lyric gate and the caption writer read. Written for this skill; the frame rule is the one
// both films used. No dependencies beyond Node 18 or newer.

const HELP = `words_to_cards.mjs WORDS.json --fps N --out CARDS.json [--offset FRAMES] [--row-chars N] [--force]

Layout (film-project, references/layout.md): WORDS.json is 03-review/analysis/words.json, CARDS.json is src/vfx/data/cards.json.

WORDS.json is a word clock in seconds: {"lines": [{"text", "words": [{"w", "onset", "end"}]}]}, as written by the
film-takes skill's word_times.py (recogniser labels, stem onsets, hand fixes). Any table of that shape works.

  --fps N          the film's frame rate (required)
  --offset FRAMES  the film frame on which second 0 of the table falls (default 0). If the table already carries
                   an offset in seconds (word_times.py --offset), leave this at 0.
  --row-chars N    break a line into rows of at most N characters (default 0: one row per line). Rows are the
                   lines of a caption cue; the styled layer re-splits cards into phrases on its own.
  --force          replace an existing CARDS.json. Without it the tool refuses, because a cards file is kept by
                   hand after this first build.

The frame rule: a word that starts at s seconds first shows on film frame ceil(fps x s) + offset. Never round:
rounding puts the word on screen up to half a frame before it is sung. A word's out is the next word's in, or the
frame after its measured end for the last word of a line; a card's in and out are its first word's in and its
last word's out. Frames are zero-based and out is exclusive.

It refuses a table in which a word has no onset ("onset": null): that word was not heard, and a guessed time is
worse than a missing one. Measure it (inspect_vocal.py), add it to the word clock's hand-fix file, rebuild the
table, then run this again.

Exit status: 0 written, 1 refused, 2 bad arguments.`;

import fs from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const opt = {};
let input = null;
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--force') opt.force = true;
  else if (['--fps', '--out', '--offset', '--row-chars'].includes(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else if (!a.startsWith('--') && input === null) input = a;
  else { console.error(`words_to_cards: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
const fps = Number(opt['--fps']);
const offset = Number(opt['--offset'] ?? 0);
const rowChars = Number(opt['--row-chars'] ?? 0);
if (!input || !opt['--out'] || !(fps > 0)) { console.error('words_to_cards: WORDS.json, --fps and --out are required (see --help)'); process.exit(2); }
if (!Number.isInteger(offset) || !Number.isInteger(rowChars) || rowChars < 0) { console.error('words_to_cards: --offset and --row-chars must be whole numbers'); process.exit(2); }
if (fs.existsSync(opt['--out']) && !opt.force) {
  console.error(`words_to_cards: ${opt['--out']} exists. A cards file is kept by hand after its first build; pass --force to replace it.`);
  process.exit(1);
}
let doc;
try { doc = JSON.parse(fs.readFileSync(input, 'utf8')); }
catch (e) { console.error(`words_to_cards: cannot read ${input}: ${e.message}`); process.exit(2); }
const lines = Array.isArray(doc) ? doc : doc.lines;
if (!Array.isArray(lines)) { console.error('words_to_cards: the table needs a "lines" list'); process.exit(2); }

// The first frame at or after a time. The small epsilon keeps a time that is exactly a frame's start on that frame.
const frameOf = (seconds) => Math.ceil(seconds * fps - 1e-9) + offset;

const unheard = [];
lines.forEach((line, n) => (line.words ?? []).forEach((w) => {
  if (typeof w.onset !== 'number') unheard.push(`line ${line.line ?? n + 1} ("${line.text ?? ''}"): "${w.w}" has no onset`);
}));
if (unheard.length) {
  unheard.forEach((u) => console.error('REFUSED:', u));
  console.error(`words_to_cards: ${unheard.length} word(s) were not heard. Measure them and add hand fixes to the word clock; nothing written.`);
  process.exit(1);
}

const warnings = [];
const cards = [];
lines.forEach((line, n) => {
  const src = line.words ?? [];
  if (!src.length) return;
  const id = line.line ?? n + 1;
  const words = src.map((w) => ({t: w.w, in: frameOf(w.onset)}));
  words.forEach((w, k) => {
    const measuredEnd = typeof src[k].end === 'number' ? Math.max(frameOf(src[k].end), w.in + 1) : null;
    const nextIn = k + 1 < words.length ? words[k + 1].in : null;
    let out = nextIn !== null ? (measuredEnd !== null ? Math.min(nextIn, measuredEnd) : nextIn) : (measuredEnd ?? w.in + 1);
    if (out <= w.in) {
      warnings.push(`card ${id}: "${w.t}" and the next word start on the same frame (${w.in}); one of them needs a hand fix in the word clock`);
      out = w.in + 1;
    }
    w.out = out;
  });
  for (let k = 1; k < words.length; k++) if (words[k].in < words[k - 1].in) warnings.push(`card ${id}: "${words[k].t}" starts before "${words[k - 1].t}"`);
  let rows = [words];
  if (rowChars > 0) {
    rows = [];
    let run = [];
    for (const w of words) {
      const would = [...run, w].map((x) => x.t).join(' ').length;
      if (run.length && would > rowChars) { rows.push(run); run = []; }
      run.push(w);
    }
    if (run.length) rows.push(run);
  }
  cards.push({id, in: words[0].in, out: Math.max(...words.map((w) => w.out)), rows});
});
for (let i = 1; i < cards.length; i++) {
  if (cards[i].in < cards[i - 1].out) {
    warnings.push(`card ${cards[i - 1].id} ran into card ${cards[i].id}; its out was pulled back from ${cards[i - 1].out} to ${cards[i].in}`);
    cards[i - 1].out = cards[i].in;
    const last = cards[i - 1].rows.at(-1).at(-1);
    if (last.out > cards[i].in) last.out = Math.max(last.in + 1, cards[i].in);
  }
}

const note = `What is heard and when, on the film clock: zero-based frames at ${fps} fps, out exclusive. One card per line; rows are the lines of its caption cue. `
  + `First built by words_to_cards.mjs from ${input.split('/').pop()} (a word that starts at s seconds shows on frame ceil(${fps} x s)${offset ? ' + ' + offset : ''}); kept by hand since. `
  + 'The caption track and the styled words are both built from this file, so it is never edited for the look.';
const body = '{\n "note": ' + JSON.stringify(note) + `,\n "fps": ${fps},\n "cards": [\n`
  + cards.map((c) => `  {"id": ${JSON.stringify(c.id)}, "in": ${c.in}, "out": ${c.out}, "rows": [\n`
    + c.rows.map((row) => '    [' + row.map((w) => `{"t": ${JSON.stringify(w.t)}, "in": ${w.in}, "out": ${w.out}}`).join(', ') + ']').join(',\n')
    + '\n  ]}').join(',\n') + '\n ]\n}\n';
fs.writeFileSync(opt['--out'] + '.new', body);
fs.renameSync(opt['--out'] + '.new', opt['--out']);
warnings.forEach((w) => console.log('warning:', w));
const count = cards.reduce((sum, c) => sum + c.rows.flat().length, 0);
console.log(`${cards.length} cards, ${count} words, film frames ${cards[0]?.in ?? '-'} to ${cards.at(-1)?.out ?? '-'} -> ${opt['--out']}`);
