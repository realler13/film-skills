#!/usr/bin/env node
// caption_track_off.mjs: mark the caption track inside an MP4 or MOV as off by default, in place. The track stays
// in the file and in every player's subtitle menu; it just stops being drawn unless the viewer asks for it.
// Generalised from the tools of two music videos: the one-byte change is from "Arch, by the Way" (film 1 in this
// skill's notes), the --top option from "Please Approve" (film 2). No dependencies beyond Node 18 or newer.

const HELP = `caption_track_off.mjs [--check] [--top PERCENT] FILM.mp4

Layout (film-project, references/layout.md): run it on the temporary export in 11-cut/out/ (or 13-final/master/out/)
before it is renamed into place.

  (no option)     clear the "enabled" bit of every subtitle track: one byte per track
  --check         report only; exit 1 if a caption track is on by default (nothing is written)
  --top PERCENT   also make each mov_text track top-justified, in a text box that starts PERCENT of the picture's
                  height down (film 2 used 8), and give the text track the picture's size. For films with lower
                  thirds or fine print at the foot. Players are free to ignore it.

Why this exists. ffmpeg's MP4 muxer sets the "enabled" bit on the first subtitle track whatever -disposition
says, and players read that bit as "show by default" (seen in mpv). The captions are then drawn over the film's
own styled words. This flips bit 0 of the track header's flags.

Run it only on a file that was just written and has no other name yet: it changes bytes in place, so every hard
link of the file changes with it. In an export script, run it on the temporary file, before the rename.

Two more facts, both seen in practice:
  - mpv loads a sidecar named <film>.vtt or <film>.en.vtt by itself. Give a sidecar meant for upload another
    basename (<film>-captions.en.vtt), or it is drawn over the styled words too.
  - Some browsers do not show an MP4's embedded text track at all. When someone must see the captions in a
    browser, give them the sidecar or a copy with the captions burned in, and say which they have.

Exit status: 0 done (or, with --check, nothing on), 1 with --check when a track is on, 2 bad arguments or not an MP4.`;

import {closeSync, fstatSync, openSync, readSync, writeSync} from 'node:fs';

const args = process.argv.slice(2);
if (args.includes('--help') || args.includes('-h') || args.length === 0) { console.log(HELP); process.exit(0); }
const checkOnly = args.includes('--check');
let top = null;
let path = null;
for (let i = 0; i < args.length; i++) {
  const a = args[i];
  if (a === '--check') continue;
  if (a === '--top' && i + 1 < args.length) { top = Number(args[++i]); continue; }
  if (!a.startsWith('--') && path === null) { path = a; continue; }
  console.error(`caption_track_off: unknown or incomplete argument "${a}" (see --help)`);
  process.exit(2);
}
if (!path) { console.error('caption_track_off: name the film (see --help)'); process.exit(2); }
if (top !== null && !(top >= 0 && top < 100)) { console.error('caption_track_off: --top is a percentage from 0 to 99'); process.exit(2); }
const die = (message) => { console.error('caption_track_off: ' + message); process.exit(2); };

let fd;
try { fd = openSync(path, checkOnly ? 'r' : 'r+'); } catch (e) { die(`cannot open ${path}: ${e.message}`); }
const fileSize = fstatSync(fd).size;
const readAt = (position, length) => {
  const buffer = Buffer.alloc(length);
  if (readSync(fd, buffer, 0, length, position) !== length) die(`short read at ${position}`);
  return buffer;
};

// An MP4 is a tree of boxes: 4 bytes of size, 4 of type, then the payload. Size 1 means a 64-bit size follows
// the type; size 0 means the box runs to the end of its parent.
const header = (buffer, at, end) => {
  let size = buffer.readUInt32BE(at);
  let payload = at + 8;
  if (size === 1) {
    size = Number(buffer.readBigUInt64BE(at + 8));
    payload = at + 16;
  } else if (size === 0) {
    size = end - at;
  }
  if (size < payload - at || at + size > end) die(`${path} is not a well-formed MP4`);
  return {type: buffer.toString('latin1', at + 4, at + 8), payload, end: at + size};
};
const children = (buffer, from, to) => {
  const found = [];
  for (let at = from; at + 8 <= to; ) {
    const box = header(buffer, at, to);
    found.push(box);
    at = box.end;
  }
  return found;
};

// Find moov at the top level without reading the picture data around it.
let moovAt = -1;
let moov = null;
for (let at = 0; at + 8 <= fileSize; ) {
  const head = readAt(at, Math.min(16, fileSize - at));
  let size = head.readUInt32BE(0);
  if (size === 1) size = Number(head.readBigUInt64BE(8));
  else if (size === 0) size = fileSize - at;
  if (size < 8 || at + size > fileSize) die(`${path} is not a well-formed MP4`);
  if (head.toString('latin1', 4, 8) === 'moov') {
    moovAt = at;
    moov = readAt(at, size);
    break;
  }
  at += size;
}
if (!moov) die(`no moov box in ${path}`);

// Subtitle tracks are the ones whose media handler is sbtl (mov_text), text, subt or clcp.
const SUBTITLE_HANDLERS = ['sbtl', 'text', 'subt', 'clcp'];
const tracks = [];
let picture = null;
for (const trak of children(moov, header(moov, 0, moov.length).payload, moov.length).filter((box) => box.type === 'trak')) {
  const inside = children(moov, trak.payload, trak.end);
  const tkhd = inside.find((box) => box.type === 'tkhd');
  const mdia = inside.find((box) => box.type === 'mdia');
  const mdiaKids = mdia ? children(moov, mdia.payload, mdia.end) : [];
  const hdlr = mdiaKids.find((box) => box.type === 'hdlr');
  // hdlr payload: version and flags (4 bytes), pre_defined (4), then the handler type.
  const handler = hdlr ? moov.toString('latin1', hdlr.payload + 8, hdlr.payload + 12) : '';
  if (!tkhd) continue;
  // tkhd ends with the track's width and height in 16.16 fixed point.
  if (handler === 'vide' && !picture) picture = {w: moov.readUInt32BE(tkhd.end - 8) / 65536, h: moov.readUInt32BE(tkhd.end - 4) / 65536};
  if (!SUBTITLE_HANDLERS.includes(handler)) continue;
  const minf = mdiaKids.find((box) => box.type === 'minf');
  const stbl = minf ? children(moov, minf.payload, minf.end).find((box) => box.type === 'stbl') : null;
  const stsd = stbl ? children(moov, stbl.payload, stbl.end).find((box) => box.type === 'stsd') : null;
  // stsd payload: version and flags (4), entry count (4), then the sample entries.
  const tx3g = stsd ? children(moov, stsd.payload + 8, stsd.end).find((box) => box.type === 'tx3g') : null;
  // tkhd payload starts with one byte of version and three of flags; "enabled" is the lowest bit.
  tracks.push({handler, tkhd, flagByte: tkhd.payload + 3, tx3g});
}

let on = 0;
for (const track of tracks) {
  const flags = moov[track.flagByte];
  const where = track.tx3g ? `, text box from ${moov.readInt16BE(track.tx3g.payload + 18)} px, ${moov.readInt8(track.tx3g.payload + 13) === 0 ? 'top' : moov.readInt8(track.tx3g.payload + 13) === -1 ? 'bottom' : 'centre'}-justified` : '';
  if (flags & 1) {
    on++;
    if (checkOnly) console.log(`${track.handler} track: ON by default${where}`);
    else {
      writeSync(fd, Buffer.from([flags & ~1]), 0, 1, moovAt + track.flagByte);
      console.log(`${track.handler} track: now off by default`);
    }
  } else {
    console.log(`${track.handler} track: ${checkOnly ? '' : 'already '}off by default${checkOnly ? where : ''}`);
  }
  if (!checkOnly && top !== null) {
    if (!track.tx3g || !picture) { console.log(`${track.handler} track: --top needs a mov_text track and a video track; left as it is`); continue; }
    const {w, h} = picture;
    const patch = Buffer.from(moov.subarray(track.tkhd.end - 8, track.tkhd.end));
    patch.writeUInt32BE(Math.round(w * 65536), 0);      // the picture's size, so the box means pixels
    patch.writeUInt32BE(Math.round(h * 65536), 4);
    writeSync(fd, patch, 0, 8, moovAt + track.tkhd.end - 8);
    // tx3g payload: reserved (6), data reference index (2), display flags (4), horizontal (1) and vertical (1)
    // justification, background RGBA (4), then the default text box: top, left, bottom, right (int16 each).
    const p = track.tx3g.payload;
    const box = Buffer.alloc(14);
    moov.copy(box, 0, p + 12, p + 26);
    box.writeInt8(1, 0);                                 // centred
    box.writeInt8(0, 1);                                 // top-justified
    box.writeInt16BE(Math.round((h * top) / 100), 6);    // top
    box.writeInt16BE(0, 8);                              // left
    box.writeInt16BE(Math.round(h), 10);                 // bottom
    box.writeInt16BE(Math.round(w), 12);                 // right
    writeSync(fd, box, 0, 14, moovAt + p + 12);
    console.log(`${track.handler} track: top-justified from ${Math.round((h * top) / 100)} px of ${w}x${h}`);
  }
}
closeSync(fd);
if (!tracks.length) console.log(`no caption track in ${path}`);
process.exit(checkOnly && on ? 1 : 0);
