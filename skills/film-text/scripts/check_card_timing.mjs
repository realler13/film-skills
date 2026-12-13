#!/usr/bin/env node
// check_card_timing.mjs: compare the word times in a cards file with where each word starts in the measured word
// table, without repeating the acoustic pass. Run it after any hand edit of the cards.
// Generalised from the card-timing check of the music video "Arch, by the Way" (film 1 in this skill's notes).
// No dependencies beyond Node 18 or newer.

const HELP = `check_card_timing.mjs CARDS.json WORDS.json --fps N [--offset FRAMES] [--threshold 2] [--strict]

  Layout (film-project, references/layout.md): CARDS.json is src/vfx/data/cards.json, WORDS.json is
  03-review/analysis/words.json.
  CARDS.json   the word data the film draws from: film frames, zero-based, out exclusive
  WORDS.json   the measured word clock, in seconds: {"lines": [{"words": [{"w", "onset", "lead"?, "src"?}]}]}
               (the film-takes skill's word_times.py writes it, hand fixes applied)
  --fps N            the film's frame rate
  --offset FRAMES    film frame of second 0 of the word table (default 0)
  --threshold F      tolerance in frames (default 2, film 1's at 30 fps; about 67 ms)
  --strict           exit 1 for late, early or unknown words. Dropped words are reported only.

It never writes. For every word on the cards it finds its measurement (by position when the text still agrees,
otherwise the same text nearest in time) and prints:
  late     the card comes after the word has started: the viewer hears it before reading it
  early    the card is ahead of the voice
  lead     the card sits on the voiced onset and an unvoiced consonant ("lead" in the table) runs ahead of it:
           on the beat, so not an error. It matters only where type should land with the first sound.
  not in the table       new or reworded words: these need measuring
  measured, not on cards words the table has that the cards dropped

A card frame is compared with the frame the rule gives: ceil(fps x onset) + offset. When you move a word's in,
pull the previous word's out back to match.

Exit status: 0 (or 1 with --strict when words are off), 2 on bad arguments.`;

import {readFileSync} from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const opt = {};
const files = [];
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--strict') opt.strict = true;
  else if (['--fps', '--offset', '--threshold'].includes(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else if (!a.startsWith('--')) files.push(a);
  else { console.error(`check_card_timing: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
const fps = Number(opt['--fps']);
const offset = Number(opt['--offset'] ?? 0);
const THRESHOLD = Number(opt['--threshold'] ?? 2);
if (files.length !== 2 || !(fps > 0) || !(THRESHOLD >= 0) || !Number.isFinite(offset)) {
  console.error('check_card_timing: give CARDS.json, WORDS.json and --fps (see --help)');
  process.exit(2);
}
const readJson = (file) => {
  try { return JSON.parse(readFileSync(file, 'utf8')); }
  catch (e) { console.error(`check_card_timing: cannot read ${file}: ${e.message}`); process.exit(2); }
};
const {cards} = readJson(files[0]);
const table = readJson(files[1]);
const lines = Array.isArray(table) ? table : table.lines;
if (!Array.isArray(cards) || !Array.isArray(lines)) { console.error('check_card_timing: the cards file needs "cards", the word table "lines"'); process.exit(2); }

// A word moved further than this from its measured onset is treated as a different word (film 1: 20 frames at 30 fps).
const SAME_WORD_REACH = Math.round((20 * fps) / 30);
const bare = (text) => String(text).toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
const measured = [];
lines.forEach((line, n) => (line.words ?? []).forEach((w, k) => {
  if (typeof w.onset !== 'number') return;
  measured.push({line: line.line ?? n + 1, k, t: w.w, onset: w.onset * fps + offset,
    lead: typeof w.lead === 'number' ? w.lead * fps + offset : undefined, src: w.src ?? ''});
}));
const byPlace = new Map(measured.map((w) => [`${w.line}/${w.k}`, w]));
const used = new Set();
const rows = [];
const unknown = [];
for (const card of cards) {
  (card.rows ?? []).flat().forEach((now, k) => {
    let word = byPlace.get(`${card.id}/${k}`);
    if (!word || bare(word.t) !== bare(now.t) || used.has(word) || Math.abs(word.onset - now.in) > SAME_WORD_REACH) {
      word = measured
        .filter((c) => !used.has(c) && bare(c.t) === bare(now.t) && Math.abs(c.onset - now.in) <= SAME_WORD_REACH)
        .sort((a, b) => Math.abs(a.onset - now.in) - Math.abs(b.onset - now.in))[0];
    }
    if (!word) return unknown.push({card: card.id, t: now.t, in: now.in});
    used.add(word);
    // The frame the rule gives this word: the first frame at or after its onset.
    const due = Math.ceil(word.onset - 1e-9);
    const delta = due - now.in;               // negative: the card comes late
    let status = 'ok';
    if (delta > THRESHOLD) status = 'early';
    else if (delta < -THRESHOLD) status = 'late';
    else if (word.lead !== undefined && now.in - word.lead > THRESHOLD) status = 'lead';
    rows.push({card: card.id, t: now.t, in: now.in, word, due, delta, status});
  });
}

const line = (row) => `  card ${String(row.card).padStart(3)}  ${row.t.padEnd(14)} in ${String(row.in).padStart(5)}  starts ${row.word.onset.toFixed(1).padStart(7)}`
  + `  due ${String(row.due).padStart(5)}  ${(row.delta > 0 ? '+' : '') + row.delta}`
  + (row.word.lead !== undefined ? `  lead ${row.word.lead.toFixed(1)}` : '') + (row.word.src ? `  (${row.word.src})` : '');
const list = (title, status, hint) => {
  const found = rows.filter((row) => row.status === status);
  console.log(`\n${title}: ${found.length}`);
  if (found.length && hint) console.log('  ' + hint);
  found.forEach((row) => console.log(line(row)));
  return found.length;
};
console.log(`check_card_timing: ${rows.length + unknown.length} words on the cards, ${rows.length} matched to the word table, tolerance ${THRESHOLD} frames at ${fps} fps`);
console.log(`${rows.filter((row) => row.status === 'ok').length} words are within tolerance`);
const late = list('Late, the card comes after the word has started', 'late', 'Set the word\'s in to "due", and pull the previous word\'s out back to match.');
const early = list('Early, the card is ahead of the voice', 'early');
list('Consonant leads, the card is on the voiced onset and the opening consonant runs ahead', 'lead', 'On the beat, so not an error.');
if (unknown.length) {
  console.log(`\nNot in the table (new or reworded; these need measuring): ${unknown.length}`);
  unknown.forEach((word) => console.log(`  card ${String(word.card).padStart(3)}  ${word.t.padEnd(14)} in ${word.in}`));
}
const dropped = measured.filter((word) => !used.has(word));
if (dropped.length) {
  console.log(`\nMeasured, not on the cards: ${dropped.length}`);
  dropped.forEach((word) => console.log(`  line ${String(word.line).padStart(3)}  ${String(word.t).padEnd(14)} starts ${word.onset.toFixed(1)}`));
}
process.exit(opt.strict && (late || early || unknown.length) ? 1 : 0);
