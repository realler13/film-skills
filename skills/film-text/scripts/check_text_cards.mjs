#!/usr/bin/env node
// check_text_cards.mjs: check the data behind a film's read text (lower thirds, name and date slugs, quotes,
// source tags, labels on generated or reconstructed shots, titles) before a layer draws it.
// Written for this skill. The hold rules are the reading tiers of the music video "Please Approve" (film 2 in this
// skill's notes), converted from its 24 fps frame counts to seconds; the label rule is the one every film skill
// states for generated material. No dependencies beyond Node 18 or newer.

const HELP = `check_text_cards.mjs TEXT-CARDS.json [--shots SHOTS.json] [--cuts FILE] [options]

Layout (film-project, references/layout.md): TEXT-CARDS.json is src/vfx/data/text-cards.json, SHOTS.json is
06-production/shots.json.

TEXT-CARDS.json (templates/lower-third.json.tmpl):
  {"fps", "filmFrames", "cards": [{"id", "kind", "in", "out", ...}]}     film frames, zero-based, out exclusive
  kind          needs                                    notes
  lower-third   name, role                               a person named on screen, as they wish to be named
  slug          text                                     a place, a date, a time: "source" if it states a fact
  quote         text, attribution, source                word for word; "source" is an id in the sources log
  source-tag    text, source                             where a clip or a figure comes from
  label         text, and shot (or a span)               "Reconstruction · AI-generated" and the like
  title         text                                     titles, chapter cards
  credit        text                                     an on-picture credit
  Optional on any card: "tier" ("A", the default: read at speed; "B": read on pause), "slot" (a name: two cards
  in one slot may not overlap), "crossesCut": true, "arrive" (frames), "shot", "note".

Checks (FAIL exits 1)
  shape      unique ids, a known kind, the fields its kind needs, whole frames inside the film, in before out
  hold       tier A: at least max(0.75 s, 0.25 s per word); tier B: at least max(1.5 s, 1/16 s per character)
  slots      no two cards in the same slot at once
  sources    a quote or a source tag without a source; a slug marked "fact": true without one
  cuts       with --cuts: a card crosses a cut without "crossesCut": true; a tier A card is complete less
             than 0.25 s before a cut it ends on ("arrive": frames it takes to type or wipe on, default 0)
  labels     with --shots: every shot whose provenance is "reconstruction" or "generated-broll" (and whose
             labelWhere is not "credits") has a label card with the shot's own label text, up from the shot's
             first frame, for the whole shot (or for at least --label-hold seconds, when given)
Warnings (printed; they fail the run only with --strict)
  a reconstruction labelled only in the credits; a label card on a shot that is real material; a quote that
  is not marked "verbatim": true; a lower third longer than 8 seconds.

  --shots FILE        the shot data with a provenance column (the film-director skill's shots.json; 06-production/shots.json):
                      {"shots": [{"id", "startFrame", "endFrame", "provenance", "label", "labelWhere"}]}
  --cuts FILE         a JSON list of cut frames, {"cuts": [...]} or a shot map {"shots": [{"filmIn"}]}
                      (--shots also supplies cuts when --cuts is not given)
  --label-hold S      accept a label that stays S seconds from the shot's first frame, not the whole shot
  --label-kinds LIST  provenance values that need a label (default reconstruction,generated-broll)
  --strict            warnings fail the run

It checks data, not pixels: whether the text can be read where it sits is judged on stills over the delivered
picture. Exit status: 0 pass, 1 failures, 2 bad arguments.`;

import fs from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const opt = {};
let file = null;
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (a === '--strict') opt.strict = true;
  else if (['--shots', '--cuts', '--label-hold', '--label-kinds'].includes(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else if (!a.startsWith('--') && file === null) file = a;
  else { console.error(`check_text_cards: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
if (!file) { console.error('check_text_cards: name the text cards file (see --help)'); process.exit(2); }
const read = (path) => {
  try { return JSON.parse(fs.readFileSync(path, 'utf8')); }
  catch (e) { console.error(`check_text_cards: cannot read ${path}: ${e.message}`); process.exit(2); }
};
const doc = read(file);
const fps = Number(doc.fps);
const filmFrames = Number(doc.filmFrames);
if (!(fps > 0) || !Number.isInteger(filmFrames) || !Array.isArray(doc.cards)) {
  console.error('check_text_cards: the file needs "fps", "filmFrames" and a "cards" list');
  process.exit(2);
}
const shotsDoc = opt['--shots'] ? read(opt['--shots']) : null;
const shots = shotsDoc ? (Array.isArray(shotsDoc) ? shotsDoc : shotsDoc.shots ?? []) : [];
if (shotsDoc && !Array.isArray(shotsDoc) && shotsDoc.fps !== undefined && Number(shotsDoc.fps) !== fps) {
  console.error(`check_text_cards: the shot data is at ${shotsDoc.fps} fps, the text cards at ${fps}`);
  process.exit(2);
}
let cuts = null;
if (opt['--cuts']) {
  const c = read(opt['--cuts']);
  cuts = Array.isArray(c) ? c : c.cuts ?? (c.shots ?? []).map((s) => s.filmIn ?? s.startFrame);
} else if (shots.length) cuts = shots.map((s) => s.startFrame).filter((f) => Number.isInteger(f));
if (cuts) cuts = [...new Set(cuts)].filter((f) => f > 0 && f < filmFrames).sort((a, b) => a - b);
const labelKinds = new Set((opt['--label-kinds'] ?? 'reconstruction,generated-broll').split(',').map((s) => s.trim()).filter(Boolean));
const labelHold = opt['--label-hold'] === undefined ? null : Number(opt['--label-hold']);
if (labelHold !== null && !(labelHold > 0)) { console.error('check_text_cards: --label-hold is a number of seconds'); process.exit(2); }

const NEEDS = {
  'lower-third': ['name', 'role'], slug: ['text'], quote: ['text', 'attribution', 'source'], 'source-tag': ['text', 'source'],
  label: ['text'], title: ['text'], credit: ['text'],
};
const results = [];
const group = (label) => { const g = {label, fails: [], warns: []}; results.push(g); return g; };
const textOf = (c) => (c.kind === 'lower-third' ? `${c.name ?? ''} ${c.role ?? ''}` : `${c.text ?? ''} ${c.attribution ?? ''}`).trim();
const seconds = (frames) => (frames / fps).toFixed(2) + ' s';
const has = (v) => (typeof v === 'string' ? v.trim() !== '' : v !== undefined && v !== null);

const shape = group('shape: unique ids, known kinds, required fields, spans inside the film');
const ids = new Set();
const sound = [];
doc.cards.forEach((c, i) => {
  const what = `card ${c.id ?? '#' + (i + 1)}`;
  let ok = true;
  const bad = (m) => { shape.fails.push(`${what}: ${m}`); ok = false; };
  if (!has(c.id)) bad('no id'); else if (ids.has(c.id)) bad('its id is used twice');
  ids.add(c.id);
  if (!NEEDS[c.kind]) bad(`kind "${c.kind}" is not one of ${Object.keys(NEEDS).join(', ')}`);
  else NEEDS[c.kind].filter((k) => !has(c[k])).forEach((k) => bad(`a ${c.kind} needs "${k}"`));
  if (c.kind === 'label' && !has(c.shot) && shots.length) shape.warns.push(`${what}: a label without "shot" cannot be matched to the shot data`);
  if (!Number.isInteger(c.in) || !Number.isInteger(c.out)) bad('in and out must be whole frames');
  else if (c.in < 0 || c.out > filmFrames || c.in >= c.out) bad(`[${c.in}, ${c.out}) is not inside the film (0 to ${filmFrames})`);
  if (c.tier !== undefined && !['A', 'B'].includes(c.tier)) bad('tier is "A" or "B"');
  if (ok) sound.push(c);
});

const hold = group('hold: tier A at least max(0.75 s, 0.25 s a word); tier B at least max(1.5 s, 1/16 s a character)');
for (const c of sound) {
  const text = textOf(c);
  const words = text.split(/\s+/).filter(Boolean).length;
  const need = (c.tier ?? 'A') === 'A' ? Math.max(0.75, 0.25 * words) : Math.max(1.5, text.length / 16);
  const got = (c.out - c.in) / fps;
  if (got + 1e-9 < need) hold.fails.push(`card ${c.id} ("${text.slice(0, 40)}"): on for ${got.toFixed(2)} s, needs ${need.toFixed(2)} s (${words} words, ${text.length} characters, tier ${c.tier ?? 'A'})`);
  if (c.kind === 'lower-third' && got > 8) hold.warns.push(`card ${c.id}: a lower third up for ${got.toFixed(1)} s; it usually leaves once it has been read`);
}

const slots = group('slots: no two cards in one slot at once');
const bySlot = new Map();
sound.filter((c) => has(c.slot)).forEach((c) => bySlot.set(c.slot, [...(bySlot.get(c.slot) ?? []), c]));
for (const [slot, list] of bySlot) {
  list.sort((a, b) => a.in - b.in);
  list.forEach((c, i) => { if (i && c.in < list[i - 1].out) slots.fails.push(`slot "${slot}": ${list[i - 1].id} [${list[i - 1].in}, ${list[i - 1].out}) and ${c.id} [${c.in}, ${c.out}) overlap`); });
}

const sources = group('sources: every quote, source tag and stated fact names its source');
for (const c of sound) {
  if (c.kind === 'slug' && c.fact === true && !has(c.source)) sources.fails.push(`card ${c.id}: a slug marked as a fact needs "source"`);
  if (c.kind === 'quote' && c.verbatim !== true) sources.warns.push(`card ${c.id}: the quote is not marked "verbatim": true; check it word for word against its source`);
}

if (cuts) {
  const cutCheck = group('cuts: nothing crosses a cut unless it says so; tier A text is up 0.25 s before a cut');
  for (const c of sound) {
    const inside = cuts.filter((k) => k > c.in && k < c.out);
    if (inside.length && c.crossesCut !== true) cutCheck.fails.push(`card ${c.id} [${c.in}, ${c.out}) crosses the cut at ${inside.join(', ')} without "crossesCut": true`);
    // "arrive" is how many frames the card takes to be complete (a typed-on line, a wipe); 0 when it cuts in.
    const complete = c.in + (Number.isInteger(c.arrive) ? c.arrive : 0);
    const cut = c.crossesCut === true ? undefined : cuts.find((k) => k > c.in && k <= c.out);
    if ((c.tier ?? 'A') === 'A' && cut !== undefined && (cut - complete) / fps < 0.25) cutCheck.fails.push(`card ${c.id}: complete at ${complete}, only ${seconds(cut - complete)} before the cut at ${cut}`);
  }
}

if (shots.length) {
  const labels = group('labels: every generated or reconstructed shot carries its label while it plays');
  const labelCards = sound.filter((c) => c.kind === 'label');
  const known = new Set(shots.map((s) => s.id));
  for (const s of shots) {
    if (!labelKinds.has(s.provenance)) continue;
    const what = `shot ${s.id} (${s.provenance})`;
    if (!Number.isInteger(s.startFrame) || !Number.isInteger(s.endFrame)) { labels.fails.push(`${what}: no startFrame and endFrame`); continue; }
    if (!has(s.label)) { labels.fails.push(`${what}: the shot data gives it no label`); continue; }
    if (s.labelWhere === 'credits') {
      if (s.provenance === 'reconstruction') labels.warns.push(`${what}: labelled only in the credits; a reconstruction is labelled on screen`);
      continue;
    }
    const mine = labelCards.filter((c) => c.shot === s.id || (!has(c.shot) && c.in <= s.startFrame && c.out > s.startFrame));
    if (!mine.length) { labels.fails.push(`${what} [${s.startFrame}, ${s.endFrame}): no label card`); continue; }
    const c = mine[0];
    if (c.text.trim() !== s.label.trim()) labels.fails.push(`${what}: the card says "${c.text}", the shot data says "${s.label}"`);
    if (c.in > s.startFrame) labels.fails.push(`${what}: its label comes on at ${c.in}, ${seconds(c.in - s.startFrame)} after the shot starts at ${s.startFrame}`);
    const until = labelHold === null ? s.endFrame : Math.min(s.endFrame, s.startFrame + Math.ceil(labelHold * fps));
    if (c.out < until) labels.fails.push(`${what}: its label leaves at ${c.out}, before ${until}` + (labelHold === null ? ' (the end of the shot; see --label-hold)' : ''));
  }
  for (const c of labelCards) {
    if (!has(c.shot)) continue;
    const s = shots.find((x) => x.id === c.shot);
    if (!known.has(c.shot)) labels.fails.push(`card ${c.id}: names shot ${c.shot}, which is not in the shot data`);
    else if (!labelKinds.has(s.provenance)) labels.warns.push(`card ${c.id}: labels shot ${c.shot}, whose provenance is "${s.provenance}"; never label real material as generated, or the reverse`);
  }
}

let failed = 0, warned = 0;
for (const g of results) {
  console.log((g.fails.length ? 'FAIL  ' : 'ok    ') + g.label);
  g.fails.forEach((f) => console.log('        ' + f));
  g.warns.forEach((w) => console.log('        warning: ' + w));
  failed += g.fails.length; warned += g.warns.length;
}
const kinds = {};
doc.cards.forEach((c) => { kinds[c.kind] = (kinds[c.kind] ?? 0) + 1; });
console.log(`      ${doc.cards.length} cards (${Object.entries(kinds).map(([k, n]) => `${n} ${k}`).join(', ')})`
  + (shots.length ? `; ${shots.filter((s) => labelKinds.has(s.provenance)).length} of ${shots.length} shots need a label` : '; no --shots given, so labels were not checked against the shot data'));
console.log(failed ? `check_text_cards: ${failed} failure(s), ${warned} warning(s)` : `check_text_cards: passed${warned ? ` with ${warned} warning(s)` : ''}`);
process.exit(failed || (opt.strict && warned) ? 1 : 0);
