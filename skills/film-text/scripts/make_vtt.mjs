#!/usr/bin/env node
// make_vtt.mjs: write a WebVTT caption file from the film's own word data.
// Generalised from the caption writer of the music video "Arch, by the Way" (film 1 in this skill's notes); the
// --line setting is from "Please Approve" (film 2). No dependencies beyond Node 18 or newer.

const HELP = `make_vtt.mjs --out FILE.vtt [--cards CARDS.json] [--dialogue DIALOGUE.json] [options]

Layout (film-project, references/layout.md): inputs and the output in src/vfx/data/ (film.en.vtt); the sidecar
shipped with a cut is 11-cut/out/<slug>-cut-vNN-captions.en.vtt.

Then check what was written with validate_vtt.mjs, which shares no code with this tool.

Inputs, both on the film clock (zero-based frames, out exclusive). At least one is needed.
  --cards FILE      sung or narrated words: {"cards": [{"id", "in", "out", "rows": [[{"t"}]]}]}. One caption per
                    card, one line per row.
  --dialogue FILE   spoken lines and sound descriptions:
                    {"fps", "filmFrames", "cues": [{"in", "out", "speaker", "text", "note"}]}
                    speaker is a name, or null for a bracketed sound description such as "[Music]".
                    note says what the cue rests on (the transcript, a measured level); it is not written out.
  --fps N           frame rate, when no dialogue file gives it (a cards file may carry "fps" too)
  --frames N        the film's length in frames, when no dialogue file gives "filmFrames"

Options
  --names voice     speakers as WebVTT voice tags, <v Name>line</v> (default). Players can omit the name.
                    A November 2026 MP4 test showed only the text.
  --names text      speakers written into the cue text, "Name: line". Use it when the picture does not name the
                    speaker (an interview heard over other footage).
  --line 8%         add the cue setting line:8% to every cue, so captions sit at the top, clear of lower thirds
                    and fine print at the foot. Sidecar files only: an MP4 text track has no cue settings.
  --speaker-gap 2   frames taken off the end of a cue when a different speaker follows with no time between
                    (default 2), so two voices do not read as one held line. 0 turns it off.

What it does
  - The file never overlaps. The timeline is cut at every in and out, and each stretch becomes one cue carrying
    everything heard during it: sound descriptions above speech above sung words. Players differ in how they
    stack overlapping cues. In the tested mov_text track a later cue cut the first short.
  - A frame's stamp is its start time with the fraction of a millisecond cut off, never rounded up: frame 20 at
    30 fps is at 0.66666 s, and a cue stamped 00:00.667 would come up on frame 21.
  - & < > are escaped. A blank line or "-->" inside a text is refused.
  - Sung captions must not overlap each other; it stops if two cards do.
  - Written beside its final name and renamed into place.

Exit status: 0 written, 1 unsound input, 2 bad arguments.`;

import {readFileSync, renameSync, writeFileSync} from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const opt = {};
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (['--out', '--cards', '--dialogue', '--fps', '--frames', '--names', '--line', '--speaker-gap'].includes(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else { console.error(`make_vtt: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
const usage = (message) => { console.error('make_vtt: ' + message + ' (see --help)'); process.exit(2); };
const fail = (message) => { console.error('make_vtt: ' + message); process.exit(1); };
if (!opt['--out']) usage('--out is required');
if (!opt['--cards'] && !opt['--dialogue']) usage('give --cards, --dialogue or both');
const NAMES = opt['--names'] ?? 'voice';
if (!['voice', 'text'].includes(NAMES)) usage('--names is voice or text');
const LINE = opt['--line'];
if (LINE !== undefined && !/^\d{1,3}%$/.test(LINE)) usage('--line is a percentage such as 8%');
const SPEAKER_GAP = Number(opt['--speaker-gap'] ?? 2);
if (!Number.isInteger(SPEAKER_GAP) || SPEAKER_GAP < 0) usage('--speaker-gap is a whole number of frames');

const readJson = (file) => {
  try { return JSON.parse(readFileSync(file, 'utf8')); }
  catch (e) { usage(`cannot read ${file}: ${e.message}`); }
};
const cardDoc = opt['--cards'] ? readJson(opt['--cards']) : {cards: []};
const dialogueDoc = opt['--dialogue'] ? readJson(opt['--dialogue']) : {cues: []};
const cards = cardDoc.cards ?? [];
const spoken = dialogueDoc.cues ?? [];
const fps = Number(opt['--fps'] ?? dialogueDoc.fps ?? cardDoc.fps);
const filmFrames = Number(opt['--frames'] ?? dialogueDoc.filmFrames ?? cardDoc.filmFrames);
if (!(fps > 0)) usage('no frame rate: give --fps, or "fps" in the dialogue file');
if (!Number.isInteger(filmFrames) || filmFrames <= 0) usage('no film length: give --frames, or "filmFrames" in the dialogue file');
for (const doc of [dialogueDoc, cardDoc]) {
  if (doc.fps !== undefined && Number(doc.fps) !== fps) fail(`an input says ${doc.fps} fps, the run says ${fps}`);
}

// WebVTT reads a raw &, < or > in cue text or in a voice name as markup.
const escape = (text) => text.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');

const checkSpan = (what, cue) => {
  if (!Number.isInteger(cue.in) || !Number.isInteger(cue.out)) fail(`${what}: in and out must be whole frames`);
  if (cue.in < 0 || cue.out > filmFrames || cue.in >= cue.out) fail(`${what}: [${cue.in}, ${cue.out}) is not inside the film (0 to ${filmFrames})`);
};
const checkText = (what, text, rows = false) => {
  // A blank line would end the cue early and "-->" would be read as a timing line. A card's rows are the lines of
  // one cue (validate_vtt.mjs reads them so); any other text is one line, since a line break inside it would make a
  // second caption line the validator does not expect.
  const lines = typeof text === 'string' ? text.split('\n') : [];
  if (!lines.length || lines.some((l) => !l.trim() || /\r/.test(l)) || (!rows && lines.length > 1) || text.includes('-->'))
    fail(`${what}: bad caption text (${rows ? 'no empty row' : 'one line'}, no "-->")`);
};

// One source cue per thing heard. `layer` decides the line order when several sound at once:
// sound descriptions above speech above sung words.
const sources = [];

cards.forEach((card, i) => {
  const what = `card ${card.id}`;
  checkSpan(what, card);
  const next = cards[i + 1];
  if (next && card.out > next.in) fail(`${what} runs into card ${next.id}; sung captions must not overlap`);
  const text = (card.rows ?? []).map((row) => row.map((word) => word.t).join(' ')).join('\n');
  checkText(what, text, true);
  sources.push({in: card.in, out: card.out, layer: 2, kind: 'lyric', text: escape(text)});
});

spoken.forEach((cue, i) => {
  const what = `dialogue cue ${i + 1} ("${cue.text}")`;
  checkSpan(what, cue);
  checkText(what, cue.text);
  if (cue.speaker === null) {
    sources.push({in: cue.in, out: cue.out, layer: 0, kind: 'sound', text: escape(cue.text)});
  } else {
    if (typeof cue.speaker !== 'string' || !cue.speaker.trim() || /[\n\r]/.test(cue.speaker)) fail(`${what}: bad speaker (a name, or null for a sound description)`);
    // <v Name> is WebVTT's speaker tag. Players that ignore it show the bare line.
    const text = NAMES === 'voice' ? `<v ${escape(cue.speaker)}>${escape(cue.text)}</v>` : escape(`${cue.speaker}: ${cue.text}`);
    sources.push({in: cue.in, out: cue.out, layer: 1, kind: 'voice', speaker: cue.speaker, text});
  }
});
if (!sources.length) fail('the inputs hold no cards and no cues');

// The timeline cut at every in and out; each stretch is one cue with everything audible during it.
const cuts = [...new Set(sources.flatMap((cue) => [cue.in, cue.out]))].sort((a, b) => a - b);
const cues = [];
for (let i = 0; i + 1 < cuts.length; i++) {
  const [from, to] = [cuts[i], cuts[i + 1]];
  const heard = sources.filter((cue) => cue.in <= from && to <= cue.out).sort((a, b) => a.layer - b.layer);
  if (!heard.length) continue;
  const speakers = heard.filter((cue) => cue.kind === 'voice').map((cue) => cue.speaker);
  cues.push({in: from, out: to, text: heard.map((cue) => cue.text).join('\n'), speaker: speakers.length === 1 ? speakers[0] : null});
}

// When the speaker changes with no time between, the earlier cue ends a little early: the usual minimum gap for
// a new caption. (Film 1 opens on ten people saying one word back to back.)
cues.forEach((cue, i) => {
  const next = cues[i + 1];
  const handover = next && next.in === cue.out && cue.speaker && next.speaker && cue.speaker !== next.speaker;
  if (handover && SPEAKER_GAP && cue.out - cue.in > 2 * SPEAKER_GAP) cue.out -= SPEAKER_GAP;
});

const stamp = (frame) => {
  const ms = Math.floor((frame * 1000) / fps);
  const part = (value, width) => String(value).padStart(width, '0');
  return `${part(Math.floor(ms / 3600000), 2)}:${part(Math.floor(ms / 60000) % 60, 2)}:${part(Math.floor(ms / 1000) % 60, 2)}.${part(ms % 1000, 3)}`;
};

// Final guard on what is about to be written, whatever the inputs were.
cues.forEach((cue, i) => {
  if (cue.in >= cue.out) fail(`cue ${i + 1} is empty`);
  if (i && cue.in < cues[i - 1].out) fail(`cue ${i + 1} starts before cue ${i} ends`);
});
if (cues.at(-1).out > filmFrames) fail('the last cue runs past the end of the film');

// Nothing but the header and numbered cues: the plainest WebVTT, for upload forms and muxers alike.
const setting = LINE ? ` line:${LINE}` : '';
const body = cues.map((cue, i) => `${i + 1}\n${stamp(cue.in)} --> ${stamp(cue.out)}${setting}\n${cue.text}\n`);
writeFileSync(opt['--out'] + '.new', 'WEBVTT\n\n' + body.join('\n'));
renameSync(opt['--out'] + '.new', opt['--out']);

const count = (kind) => sources.filter((cue) => cue.kind === kind).length;
console.log(`${opt['--out']}: ${cues.length} cues from ${count('lyric')} cards, ${count('voice')} spoken lines and ` +
  `${count('sound')} sound descriptions; ${stamp(cues[0].in)} to ${stamp(cues.at(-1).out)}`);
