#!/usr/bin/env node
// make_phrases.mjs: build the list a sung-word layer draws (phrases.json) from the word data (cards.json).
// Generalised from the phrase builder of the music video "Arch, by the Way" (film 1 in this skill's notes).
// No dependencies beyond Node 18 or newer.

const HELP = `make_phrases.mjs --cards CARDS.json --out PHRASES.json [options]

Layout (film-project, references/layout.md): CARDS, HOOKS, the shot map and PHRASES all live in src/vfx/data/.

  (no mode)   rebuild: keep the hand-tuned fields of the existing PHRASES.json, redo the timing
  --check     change nothing; exit 1 if PHRASES.json is out of date or unsound
  --fresh     forget the hand-tuning and split every card again

Inputs
  --cards FILE      what is sung and when: {"cards": [{"id", "in", "out", "rows": [[{"t", "in", "out"}]]}]}
                    in film frames, zero-based, out exclusive. The caption track is built from the same
                    file, so it is never edited for the look.
  --hooks FILE      a JSON list of card ids that another layer draws (hooks set huge); they are left out
  --cuts FILE       the picture's cuts, so words do not flash on the tail of a shot. A JSON list of film
                    frames, or {"cuts": [...]}, or a shot map {"shots": [{"filmIn"}]} (also "startFrame",
                    and "parts": [{"localIn"}] for cuts inside a shot). Without it, no cut rules apply.
  --not-cuts LIST   comma-separated film frames listed as cuts where the framing carries straight on

Numbers (frames; the defaults are film 1's, at 30 fps: scale them for another rate)
  --row-chars 18    what one row holds at the film's type size
  --snap 3          a phrase due this many frames or fewer before a cut waits for the cut
  --back 2          a phrase due to be replaced this many frames or fewer after a cut leaves on the cut
  --hold 8          frames a card's last phrase stays after the card's out
  --fade 4          length of the fade the layer draws after out (keep equal to the layer's constant)
  --min-read 8      the last word needs this long on screen before a cut may take the phrase away
  --first 0         nothing is drawn before this film frame (an opener, a title)
  --places LIST     allowed places (default bottom-left,bottom-right,middle-left,middle-right,top-left,top-right)
  --place NAME      the place given to a card nobody has tuned yet (default: the first of --places)
  --small LIST      small words a row should not end on (default: English articles and prepositions)

Who owns which field of a phrase
  by hand    rows    the words, as indexes into the card's words in sung order, one array per row (1 or 2 rows)
             place   one of --places
             accent  index (into the card) of the one word set in the accent colour, or null
             size, dx, dy   optional: a smaller type size for a word that cannot fit; a nudge in plate pixels
             span    optional {in, out, end}: any of the three, to overrule the timing below
  by script  id, card, text, in, out, end

Timing rules (film frames, out exclusive)
  in    the first word's in; when the picture cuts within --snap frames after it, the cut. A word whose own
        in is earlier than its phrase's in comes on with the phrase.
  out   the next phrase of the same card replaces it (end "cut"); or the picture's cut, when one falls before
        that and the last word has had --min-read frames. A card's last phrase stays --hold frames past the
        card's out and then fades (end "fade"), unless the picture cuts first or the next card arrives.
A card that is new, or whose word count no longer matches its phrases, is split automatically (rows of at
most --row-chars characters, broken at . ? ! and before small words) and reported, so it can be tuned by hand.

The file is written beside its final name and renamed into place. Exit status: 0 sound, 1 problems (or, with
--check, out of date), 2 bad arguments.`;

import fs from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const FLAGS = new Set(['--check', '--fresh']);
const VALUED = new Set(['--cards', '--out', '--hooks', '--cuts', '--not-cuts', '--row-chars', '--snap', '--back', '--hold',
  '--fade', '--min-read', '--first', '--places', '--place', '--small']);
const opt = {};
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (FLAGS.has(a)) opt[a] = true;
  else if (VALUED.has(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else { console.error(`make_phrases: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
if (!opt['--cards'] || !opt['--out']) { console.error('make_phrases: --cards and --out are required (see --help)'); process.exit(2); }
if (opt['--check'] && opt['--fresh']) { console.error('make_phrases: --check and --fresh do not go together'); process.exit(2); }
const num = (name, dflt) => {
  if (opt[name] === undefined) return dflt;
  const v = Number(opt[name]);
  if (!Number.isInteger(v) || v < 0) { console.error(`make_phrases: ${name} must be a whole number of 0 or more`); process.exit(2); }
  return v;
};
const read = (file) => {
  try { return JSON.parse(fs.readFileSync(file, 'utf8')); }
  catch (e) { console.error(`make_phrases: cannot read ${file}: ${e.message}`); process.exit(2); }
};

const OUT_FILE = opt['--out'];
const ROW_CHARS = num('--row-chars', 18);
const SNAP = num('--snap', 3);
const BACK = num('--back', 2);
const HOLD = num('--hold', 8);
const FADE = num('--fade', 4);
const MIN_READ = num('--min-read', 8);
const FIRST = num('--first', 0);
const PLACES = (opt['--places'] ?? 'bottom-left,bottom-right,middle-left,middle-right,top-left,top-right').split(',').map((s) => s.trim()).filter(Boolean);
const DEFAULT_PLACE = opt['--place'] ?? PLACES[0];
if (!PLACES.includes(DEFAULT_PLACE)) { console.error(`make_phrases: --place "${DEFAULT_PLACE}" is not one of --places`); process.exit(2); }
const SMALL = new Set((opt['--small'] ?? 'a,an,and,at,by,for,from,in,of,on,or,so,the,till,to,where,with').split(',').map((s) => s.trim().toLowerCase()).filter(Boolean));

const cardDoc = read(opt['--cards']);
if (!Array.isArray(cardDoc.cards)) { console.error('make_phrases: the cards file needs a "cards" list'); process.exit(2); }
const cards = cardDoc.cards.map((c) => ({...c, words: (c.rows ?? []).flat()}));
const inputProblems = [];
const seen = new Set();
for (const c of cards) {
  const what = `card ${c.id}`;
  if (c.id === undefined || seen.has(c.id)) inputProblems.push(`${what}: ids must be present and unique`);
  seen.add(c.id);
  if (!Number.isInteger(c.in) || !Number.isInteger(c.out) || c.in >= c.out) inputProblems.push(`${what}: in and out must be whole frames, in before out`);
  if (!c.words.length) inputProblems.push(`${what}: has no words`);
  c.words.forEach((w, k) => {
    if (typeof w.t !== 'string' || !w.t.trim()) inputProblems.push(`${what} word ${k}: no text`);
    if (!Number.isInteger(w.in) || !Number.isInteger(w.out) || w.in >= w.out) inputProblems.push(`${what} word ${k} ("${w.t}"): in and out must be whole frames, in before out`);
    if (k && w.in < c.words[k - 1].in) inputProblems.push(`${what} word ${k} ("${w.t}"): starts before the word in front of it`);
  });
}
if (inputProblems.length) { inputProblems.forEach((p) => console.error('PROBLEM:', p)); console.error('make_phrases: the cards file is unsound; nothing written'); process.exit(1); }

const hooks = new Set(opt['--hooks'] ? read(opt['--hooks']) : []);
const notCuts = new Set((opt['--not-cuts'] ?? '').split(',').filter(Boolean).map(Number));
let cuts = [];
if (opt['--cuts']) {
  const doc = read(opt['--cuts']);
  if (Array.isArray(doc)) cuts = doc;
  else if (Array.isArray(doc.cuts)) cuts = doc.cuts;
  else if (Array.isArray(doc.shots)) {
    cuts = doc.shots.flatMap((s) => {
      const start = s.filmIn ?? s.startFrame;
      return [start, ...(s.parts ?? []).slice(1).map((p) => start + p.localIn)];
    });
  } else { console.error('make_phrases: --cuts needs a list of frames, {"cuts": [...]} or {"shots": [...]}'); process.exit(2); }
  if (cuts.some((f) => !Number.isInteger(f))) { console.error('make_phrases: every cut must be a whole film frame'); process.exit(2); }
}
cuts = [...new Set(cuts)].filter((f) => !notCuts.has(f)).sort((a, b) => a - b);

const mode = opt['--check'] ? '--check' : opt['--fresh'] ? '--fresh' : '';
const previous = mode !== '--fresh' && fs.existsSync(OUT_FILE) ? (read(OUT_FILE).phrases ?? []) : [];
const notes = [];

// The automatic split, for a card nobody has tuned yet.
const len = (words, idx) => idx.map((i) => words[i].t).join(' ').length;
const autoSplit = (card) => {
  const words = card.words;
  // Clauses end on . ? ! (a closing quote may follow).
  const clauses = [];
  let run = [];
  words.forEach((w, i) => { run.push(i); if (/[.?!][”"']?$/.test(w.t)) { clauses.push(run); run = []; } });
  if (run.length) clauses.push(run);
  const phrases = [];
  for (const clause of clauses) {
    let rest = clause;
    const rows = [];
    while (rest.length) {
      if (len(words, rest) <= ROW_CHARS) { rows.push(rest); break; }
      // The longest row that fits, pulled back so that it does not end on a small word.
      let n = 1;
      while (n < rest.length && len(words, rest.slice(0, n + 1)) <= ROW_CHARS) n++;
      while (n > 1 && SMALL.has(words[rest[n - 1]].t.toLowerCase())) n--;
      rows.push(rest.slice(0, n));
      rest = rest.slice(n);
    }
    for (let r = 0; r < rows.length; r += 2) phrases.push(rows.slice(r, r + 2));
  }
  return phrases.map((rows) => ({rows, place: DEFAULT_PLACE, accent: rows.flat().pop()}));
};

// Hand-tuned fields, or the automatic split.
const drafts = [];
const pad = Math.max(2, ...cards.map((c) => String(c.id).length));
for (const card of cards) {
  if (hooks.has(card.id)) continue;
  let kept = previous.filter((p) => p.card === card.id);
  const covered = kept.flatMap((p) => p.rows.flat());
  const whole = covered.length === card.words.length && covered.every((w, i) => w === i);
  if (!whole) {
    if (kept.length) notes.push(`card ${card.id}: its phrases no longer cover its ${card.words.length} words in order; split again automatically`);
    else if (previous.length) notes.push(`card ${card.id}: new; split automatically`);
    kept = autoSplit(card);
  }
  if (kept.length > 26) { console.error(`make_phrases: card ${card.id} splits into more than 26 phrases; break the card up`); process.exit(1); }
  kept.forEach((p, n) => drafts.push({card, hand: p, id: String(card.id).padStart(pad, '0') + (kept.length > 1 ? 'abcdefghijklmnopqrstuvwxyz'[n] : '')}));
}

// Timing.
const snap = (f) => { const cut = cuts.find((k) => k > f && k <= f + SNAP); return Math.max(FIRST, cut ?? f); };
const starts = drafts.map(({card, hand}) => hand.span?.in ?? snap(card.words[hand.rows[0][0]].in));
const phrases = drafts.map(({card, hand, id}, i) => {
  const idx = hand.rows.flat();
  const next = drafts[i + 1];
  let out, end;
  const lastIn = Math.max(starts[i], card.words[idx[idx.length - 1]].in);
  if (next && next.card === card) {
    // Replaced by the next phrase. When the picture cuts before that, once the last word has been
    // read or within BACK frames of the replacement, it leaves on the cut instead.
    out = cuts.find((k) => k >= Math.min(lastIn + MIN_READ, starts[i + 1] - BACK) && k < starts[i + 1]) ?? starts[i + 1];
    end = 'cut';
  } else {
    const natural = card.out + HOLD;
    // Whatever comes next, hook cards included: a phrase never stands under the next line.
    const following = cards.find((c) => c.in >= card.out && c !== card);
    const nextIn = following ? (next && next.card === following ? starts[i + 1] : snap(following.in)) : Infinity;
    const cut = cuts.find((k) => k >= Math.max(card.out - 2, lastIn + MIN_READ));
    if (cut !== undefined && cut <= natural + FADE && cut <= nextIn) { out = cut; end = 'cut'; }
    else if (nextIn <= natural + FADE) { out = nextIn; end = 'cut'; }
    else { out = natural; end = 'fade'; }
  }
  out = hand.span?.out ?? out;
  end = hand.span?.end ?? end;
  const phrase = {id, card: card.id, text: hand.rows.map((row) => row.map((w) => card.words[w].t).join(' ')).join(' / '),
    rows: hand.rows, place: hand.place, accent: hand.accent, in: starts[i], out, end};
  for (const key of ['size', 'dx', 'dy', 'span']) if (hand[key] !== undefined) phrase[key] = hand[key];
  return phrase;
});

// Soundness.
const problems = [];
phrases.forEach((p, i) => {
  const say = (what) => problems.push(`phrase ${p.id} (${p.text}): ${what}`);
  const card = cards.find((c) => c.id === p.card);
  if (!PLACES.includes(p.place)) say(`place "${p.place}" is not one of ${PLACES.join(', ')}`);
  if (p.rows.length < 1 || p.rows.length > 2 || p.rows.some((row) => row.length === 0)) say('needs one or two rows of words');
  if (p.accent !== null && !p.rows.flat().includes(p.accent)) say('its accent word is not one of its words');
  if (p.out <= p.in) say(`is on screen for no time (${p.in} to ${p.out})`);
  if (p.end !== 'cut' && p.end !== 'fade') say('end must be "cut" or "fade"');
  const prev = phrases[i - 1];
  if (prev && p.in < prev.out + (prev.end === 'fade' ? FADE : 0)) say(`starts while ${prev.id} is still on screen`);
  p.rows.forEach((row) => { const n = len(card.words, row); if (n > ROW_CHARS + 1 && !p.size) notes.push(`phrase ${p.id}: row "${row.map((w) => card.words[w].t).join(' ')}" is ${n} characters; check that it fits`); });
});

// One phrase to a line, so that a hand edit is easy to find and to compare.
const header = 'What is on screen at once, built from the cards file by make_phrases.mjs (its --help says which fields are tuned by hand and which it rewrites). '
  + `rows and accent are indexes into the card's words in sung order; in and out are film frames, zero-based, out exclusive; end "fade" is drawn over the ${FADE} frames after out.`;
const body = '{\n  "note": ' + JSON.stringify(header) + ',\n  "phrases": [\n'
  + phrases.map((p) => '    {' + Object.entries(p).map(([k, v]) => `"${k}": ${JSON.stringify(v)}`).join(', ') + '}').join(',\n') + '\n  ]\n}\n';

notes.forEach((n) => console.log('note:', n));
problems.forEach((n) => console.error('PROBLEM:', n));
const current = fs.existsSync(OUT_FILE) ? fs.readFileSync(OUT_FILE, 'utf8') : '';
if (mode === '--check') {
  if (current !== body) console.error(`${OUT_FILE} is out of date: run make_phrases.mjs again with the same arguments, without --check`);
  else if (!problems.length) console.log(`${OUT_FILE}: up to date, ${phrases.length} phrases, sound`);
  process.exit(current !== body || problems.length ? 1 : 0);
}
// Beside the target and renamed into place, so a hard-linked or half-written file is never the result.
fs.writeFileSync(OUT_FILE + '.new', body);
fs.renameSync(OUT_FILE + '.new', OUT_FILE);
console.log(`${phrases.length} phrases from ${new Set(phrases.map((p) => p.card)).size} cards -> ${OUT_FILE}`
  + (current === body ? ' (unchanged)' : '') + (cuts.length ? '' : '; no --cuts given, so no cut rules were applied'));
process.exit(problems.length ? 1 : 0);
