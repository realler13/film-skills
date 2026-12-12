#!/usr/bin/env node
// validate_vtt.mjs: an independent check of a caption file. It shares no code with make_vtt.mjs: it reads the
// .vtt as a player would, rebuilds frame by frame what the inputs say should be on screen, and compares the two.
// Generalised from the validator of the music video "Arch, by the Way" (film 1 in this skill's notes).
// No dependencies beyond Node 18 or newer.

const HELP = `validate_vtt.mjs FILE.vtt [--cards CARDS.json] [--dialogue DIALOGUE.json] [options]

Layout (film-project, references/layout.md): the caption file and its inputs are in src/vfx/data/; sidecars beside a
cut in 11-cut/out/.

Run it after make_vtt.mjs, and on any copy that is about to ship (the sidecar beside an export, a file about to
be uploaded). Give it the same inputs and the same --names, --line and --speaker-gap the file was written with.

  --cards FILE      the sung or narrated words (film frames, zero-based, out exclusive)
  --dialogue FILE   spoken lines and sound descriptions, with "fps" and "filmFrames"
  --fps N, --frames N   when no dialogue file gives them
  --names voice|text    how speakers were written (default voice: <v Name>line</v>; text: "Name: line")
  --line 8%             the cue setting every timing line must carry (default: none allowed)
  --speaker-gap 2       the gap the writer leaves before a new speaker (default 2 frames)

Checks, each printed as ok or FAIL
  file       UTF-8, no byte-order mark, LF line endings, a bare WEBVTT header, one final newline
  blocks     cues numbered in order, a well-formed timing line, text with no blank line and no "-->"
  markup     only whole-line <v Name> spans (voice mode), and no stray & < >
  timing     every stamp is exactly a frame's stamp, start before end, in order, no overlap, inside the film
  content    every cue shows exactly what the inputs put at its frames: sounds above speech above sung words
  coverage   every card and every dialogue cue is on screen for its whole span (but for the speaker gap)
  speakers   a gap between two different voices that follow each other with no time between

With no --cards and no --dialogue it checks the file, the blocks and the markup only, which is still worth doing
on a caption file from somewhere else (it then needs --fps to check that stamps are frame-true; without --fps
the timing check only tests order and overlap).

Exit status: 0 when every check passes, 1 when one fails, 2 on bad arguments.`;

import {readFileSync} from 'node:fs';

const argv = process.argv.slice(2);
if (argv.includes('--help') || argv.includes('-h') || argv.length === 0) { console.log(HELP); process.exit(0); }
const opt = {};
let vttPath = null;
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  if (['--cards', '--dialogue', '--fps', '--frames', '--names', '--line', '--speaker-gap'].includes(a) && i + 1 < argv.length) opt[a] = argv[++i];
  else if (!a.startsWith('--') && vttPath === null) vttPath = a;
  else { console.error(`validate_vtt: unknown or incomplete argument "${a}" (see --help)`); process.exit(2); }
}
const usage = (message) => { console.error('validate_vtt: ' + message + ' (see --help)'); process.exit(2); };
if (!vttPath) usage('name the .vtt file to check');
const readJson = (file) => {
  try { return JSON.parse(readFileSync(file, 'utf8')); }
  catch (e) { usage(`cannot read ${file}: ${e.message}`); }
};
const haveInputs = Boolean(opt['--cards'] || opt['--dialogue']);
const cardDoc = opt['--cards'] ? readJson(opt['--cards']) : {};
const dialogueDoc = opt['--dialogue'] ? readJson(opt['--dialogue']) : {};
const cards = cardDoc.cards ?? [];
const dialogue = dialogueDoc.cues ?? [];
const fpsGiven = opt['--fps'] ?? dialogueDoc.fps ?? cardDoc.fps;
const fps = fpsGiven === undefined ? null : Number(fpsGiven);
const framesGiven = opt['--frames'] ?? dialogueDoc.filmFrames ?? cardDoc.filmFrames;
const filmFrames = framesGiven === undefined ? null : Number(framesGiven);
if (haveInputs && !(fps > 0)) usage('no frame rate: give --fps, or "fps" in the dialogue file');
if (haveInputs && !(Number.isInteger(filmFrames) && filmFrames > 0)) usage('no film length: give --frames, or "filmFrames" in the dialogue file');
const NAMES = opt['--names'] ?? 'voice';
if (!['voice', 'text'].includes(NAMES)) usage('--names is voice or text');
const LINE = opt['--line'] ?? null;
const SPEAKER_GAP = Number(opt['--speaker-gap'] ?? 2);

let failed = 0;
const report = (label, problems) => {
  if (!problems.length) return console.log('ok    ' + label);
  failed++;
  console.log('FAIL  ' + label);
  problems.slice(0, 12).forEach((problem) => console.log('        ' + problem));
  if (problems.length > 12) console.log(`        and ${problems.length - 12} more`);
};
// The stamp of a frame is its start time with the fraction of a millisecond cut off (see the timing check).
const frameMs = (frame) => Math.floor((frame * 1000) / fps);
const clock = (ms) => {
  const part = (value, width) => String(value).padStart(width, '0');
  return `${part(Math.floor(ms / 60000), 2)}:${part(Math.floor(ms / 1000) % 60, 2)}.${part(ms % 1000, 3)}`;
};
const span = (from, to) => `[${from}, ${to}) ${clock(frameMs(from))}-${clock(frameMs(to))}`;

// 1. The file as bytes. Upload forms and muxers are strict about these.
let bytes;
try { bytes = readFileSync(vttPath); } catch (e) { usage(`cannot read ${vttPath}: ${e.message}`); }
const fileProblems = [];
if (bytes[0] === 0xef && bytes[1] === 0xbb && bytes[2] === 0xbf) fileProblems.push('starts with a byte-order mark');
if (bytes.includes(13)) fileProblems.push('has carriage returns; line endings must be LF');
let text;
try {
  text = new TextDecoder('utf-8', {fatal: true}).decode(bytes);
} catch {
  fileProblems.push('is not valid UTF-8');
  text = bytes.toString('latin1');
}
if (!text.startsWith('WEBVTT\n\n')) fileProblems.push('does not start with a bare WEBVTT line and a blank line');
if (!text.endsWith('\n') || text.endsWith('\n\n')) fileProblems.push('must end with exactly one newline');
report('file: UTF-8, no BOM, LF endings, bare WEBVTT header, one final newline', fileProblems);

// 2. Blocks: a number, a timing line, then one or more lines of text.
const TIMING = /^(\d{2}):(\d{2}):(\d{2})\.(\d{3}) --> (\d{2}):(\d{2}):(\d{2})\.(\d{3})(?: (.+))?$/;
// A line is plain text, or one whole <v Name>...</v> span. & < > appear only as &amp; &lt; &gt;.
const VOICE = /^<v ([^<>\n]+)>([^<>]*)<\/v>$/;
const unescape = (value) => value.replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
const blockProblems = [];
const markupProblems = [];
const cues = [];
text.replace(/\n$/, '').split('\n\n').slice(1).forEach((block, i) => {
  const [id, timing, ...lines] = block.split('\n');
  const what = `block ${i + 1}`;
  if (id !== String(cues.length + 1)) blockProblems.push(`${what}: identifier is "${id}", expected ${cues.length + 1}`);
  const stamps = TIMING.exec(timing ?? '');
  if (!stamps) return blockProblems.push(`${what}: bad timing line "${timing}"`);
  const settings = stamps[9] ?? null;
  const wanted = LINE ? `line:${LINE}` : null;
  if (settings !== wanted) blockProblems.push(`${what}: cue settings are "${settings ?? ''}", expected "${wanted ?? ''}"`);
  if (!lines.length || lines.some((line) => !line.trim())) blockProblems.push(`${what}: needs text, and no blank lines inside it`);
  if (lines.some((line) => line.includes('-->'))) blockProblems.push(`${what}: text contains "-->"`);
  const ms = (at) => ((Number(stamps[at]) * 60 + Number(stamps[at + 1])) * 60 + Number(stamps[at + 2])) * 1000 + Number(stamps[at + 3]);
  const shown = lines.map((line) => {
    const voice = NAMES === 'voice' ? VOICE.exec(line) : null;
    const body = voice ? voice[2] : line;
    if (/[<>]/.test(body) || /&(?!amp;|lt;|gt;)/.test(line)) markupProblems.push(`cue ${cues.length + 1}: "${line}"`);
    return voice ? {speaker: unescape(voice[1]), text: unescape(body)} : {speaker: null, text: unescape(body)};
  });
  cues.push({n: cues.length + 1, startMs: ms(1), endMs: ms(5), lines: shown});
});
if (!cues.length) blockProblems.push('no cues');
report(`blocks: ${cues.length} cues, numbered in order, timing lines ${LINE ? 'with line:' + LINE : 'without settings'}`, blockProblems);
report(NAMES === 'voice' ? 'markup: only whole-line <v Name> spans, and no stray & < >' : 'markup: no tags, and no stray & < >', markupProblems);

// 3. Timing. A player draws a cue on each frame whose time is at or after the start stamp and before the end
// stamp. Frame n is at n / fps seconds, so its stamp must be that time cut down to the millisecond: rounded up
// (0.667 for frame 20 at 30 fps, which is at 0.66666) the cue comes and goes a frame late.
const timingProblems = [];
cues.forEach((cue, i) => {
  if (fps) {
    for (const edge of ['start', 'end']) {
      const ms = cue[edge + 'Ms'];
      const frame = Math.ceil((ms * fps) / 1000 - 1e-9);      // the first frame at or after this time
      if (frameMs(frame) !== ms) timingProblems.push(`cue ${cue.n}: ${edge} ${ms} ms is not a frame's stamp (frame ${frame} is ${frameMs(frame)} ms)`);
      cue[edge === 'start' ? 'in' : 'out'] = frame;
    }
    if (filmFrames && cue.out > filmFrames) timingProblems.push(`cue ${cue.n}: ends at frame ${cue.out}, past the film (${filmFrames})`);
  }
  if (cue.startMs >= cue.endMs) timingProblems.push(`cue ${cue.n}: start is not before end`);
  if (i && cue.startMs < cues[i - 1].endMs) timingProblems.push(`cue ${cue.n}: starts before cue ${cue.n - 1} ends`);
});
report('timing: ' + (fps ? 'frame-true, ' : '') + 'start before end, in order, no overlap' + (filmFrames ? `, inside ${clock(frameMs(filmFrames))}` : ''), timingProblems);

if (haveInputs) {
  // 4. What should be on screen at each frame, straight from the inputs: sound descriptions above speech above
  // sung words, each in file order. This is the specification the writer implements.
  const expected = Array.from({length: filmFrames}, () => []);
  const lay = (cue, lines, what) => {
    if (!Number.isInteger(cue.in) || !Number.isInteger(cue.out) || cue.in < 0 || cue.in >= cue.out || cue.out > filmFrames) {
      console.error(`validate_vtt: ${what} has a bad span [${cue.in}, ${cue.out})`);
      process.exit(1);
    }
    for (let frame = cue.in; frame < cue.out; frame++) expected[frame].push(...lines);
  };
  // `who` is kept beside each expected line whatever the markup, for the speaker checks.
  const said = (cue) => (NAMES === 'voice' ? {speaker: cue.speaker, text: cue.text, who: cue.speaker} : {speaker: null, text: `${cue.speaker}: ${cue.text}`, who: cue.speaker});
  dialogue.filter((cue) => cue.speaker === null).forEach((cue) => lay(cue, [{speaker: null, text: cue.text, who: null}], `sound "${cue.text}"`));
  dialogue.filter((cue) => cue.speaker !== null).forEach((cue) => lay(cue, [said(cue)], `line "${cue.text}"`));
  cards.forEach((card) => lay(card, card.rows.map((row) => ({speaker: null, text: row.map((word) => word.t).join(' '), who: null})), `card ${card.id}`));

  const same = (a, b) => a.length === b.length && a.every((line, i) => line.speaker === b[i].speaker && line.text === b[i].text);
  const plain = (lines) => lines.map((line) => (line.speaker ? `${line.speaker}: ${line.text}` : line.text)).join(' / ') || 'nothing';
  const covered = new Array(filmFrames).fill(false);
  const contentProblems = [];
  for (const cue of cues) {
    let reported = false;
    for (let frame = Math.max(0, cue.in); frame < Math.min(cue.out, filmFrames); frame++) {
      covered[frame] = true;
      if (!reported && !same(cue.lines, expected[frame])) {
        contentProblems.push(`cue ${cue.n} at frame ${frame}: shows "${plain(cue.lines)}", inputs say "${plain(expected[frame])}"`);
        reported = true;
      }
    }
  }
  report('content: every cue shows exactly what the inputs put at its frames', contentProblems);

  // 5. Nothing left out. The only frames allowed to go uncaptioned are the gap before a new speaker.
  const soleSpeakerAt = (frame) => {
    if (frame < 0 || frame >= filmFrames) return null;
    const voices = expected[frame].filter((line) => line.who);
    return voices.length === 1 ? voices[0].who : null;
  };
  const soleSpeaker = (cue) => (cue ? soleSpeakerAt(cue.in) : null);
  const coverageProblems = [];
  for (let frame = 0; frame < filmFrames; frame++) {
    if (covered[frame] || !expected[frame].length) continue;
    let end = frame;
    while (end < filmFrames && !covered[end] && expected[end].length) end++;
    const before = cues.find((cue) => cue.out === frame);
    const after = cues.find((cue) => cue.in === end);
    const handover = end - frame <= SPEAKER_GAP && soleSpeaker(before) && soleSpeaker(after) && soleSpeaker(before) !== soleSpeaker(after);
    if (!handover) coverageProblems.push(`no cue over ${span(frame, end)}: "${plain(expected[frame])}"`);
    frame = end - 1;
  }
  report('coverage: every card and every dialogue cue is on screen for its whole span', coverageProblems);

  // 6. Most players hide the voice name: without a blink between speakers, two voices read as one held caption.
  const gapProblems = [];
  cues.forEach((cue, i) => {
    const next = cues[i + 1];
    const a = soleSpeaker(cue);
    const b = soleSpeaker(next);
    if (SPEAKER_GAP && next && a && b && a !== b && next.in === cue.out && cue.out - cue.in > 2 * SPEAKER_GAP) {
      gapProblems.push(`cue ${cue.n} (${a}) runs straight into cue ${next.n} (${b})`);
    }
  });
  report(`speaker changes: at least a ${SPEAKER_GAP}-frame gap between different voices`, gapProblems);

  // Facts for the reader. None of these fail the run.
  if (cues.length && cards.length) {
    const single = cards.filter((card) => cues.some((cue) => cue.in === card.in && cue.out === card.out)).length;
    console.log(`      ${single} of ${cards.length} cards are one cue from their own in to their own out`);
  }
}
if (cues.length && fps && cues.every((cue) => cue.out > cue.in)) {
  const lengths = cues.flatMap((cue) => cue.lines.map((line) => line.text.length));
  const shortest = cues.reduce((a, b) => (b.out - b.in < a.out - a.in ? b : a));
  const rate = (cue) => cue.lines.reduce((sum, line) => sum + line.text.length, 0) / ((cue.out - cue.in) / fps);
  const fastest = cues.reduce((a, b) => (rate(b) > rate(a) ? b : a));
  console.log(`      ${cues.length} cues, ${clock(cues[0].startMs)} to ${clock(cues.at(-1).endMs)}` + (filmFrames ? ` (frame ${cues.at(-1).out} of ${filmFrames})` : ''));
  console.log(`      longest line ${Math.max(...lengths)} characters, at most ${Math.max(...cues.map((cue) => cue.lines.length))} lines in a cue`);
  console.log(`      shortest cue ${shortest.out - shortest.in} frames (cue ${shortest.n}); fastest read ${rate(fastest).toFixed(1)} characters a second (cue ${fastest.n})`);
}
console.log(failed ? `validate_vtt: ${failed} check${failed > 1 ? 's' : ''} FAILED for ${vttPath}` : `validate_vtt: all checks passed for ${vttPath}`);
process.exit(failed ? 1 : 0);
