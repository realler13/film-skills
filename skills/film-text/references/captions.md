# Captions: a WebVTT track built from the film's own data

A caption track is a second, plain rendering of the same words the film styles on screen, plus speech and sounds.
It is generated, validated by a tool that shares no code with the generator, shipped inside the film switched
**off**, and shipped beside the film as a sidecar.

Worked examples: film 1 ("Arch, by the Way", 30 fps): 69 cues from 52 lyric cards, 11 spoken lines and 7 sound
descriptions. Film 2 ("Please Approve", 24 fps): one cue per lyric line, set at the top of the frame.

## Contents

1. Inputs
2. Build and validate
3. What the writer guarantees
4. Into the film: mux, then switch the track off
5. The sidecar and its name
6. Where captions sit
7. Speakers
8. Captions for a documentary
9. A copy for watching with captions instead of styled words
10. Traps

## 1. Inputs

Both on the film clock: zero-based frames, out exclusive (`clocks.md`).

- **`cards.json`**: the sung or narrated words. One caption per card, one line per row. The same file the styled
  words are built from, which is why it is never edited for the look. Template: `templates/cards.json.tmpl`.
- **`dialogue.json`**: spoken lines and significant sounds. Template: `templates/dialogue.json.tmpl`.

```json
{"fps": 24, "filmFrames": 480, "cues": [
  {"in": 0, "out": 48, "speaker": null, "text": "[Rain on a window]", "note": "what this cue rests on"},
  {"in": 240, "out": 330, "speaker": "Interviewer", "text": "When did you first see the house?", "note": "recording, timecode"}]}
```

- `speaker` is a name, or `null` for a bracketed sound description.
- **Every cue has a `note` saying what it rests on**: the transcript and timecode, a measured level, a correlation
  with the source. Film 1's notes record, for each read of its opener, the lag and correlation against the source
  clip and the exact seconds of the source it came from. A caption is a claim about what is heard; the note is its
  evidence.
- Describe a sound only as far as the audio supports. Film 1 captioned `[Music]` and named no instrument, because
  the audio did not settle it.
- A documentary without sung words uses the dialogue file alone.

## 2. Build and validate

```bash
node scripts/make_vtt.mjs --cards src/vfx/data/cards.json --dialogue src/vfx/data/dialogue.json --out src/vfx/data/film.en.vtt
node scripts/validate_vtt.mjs src/vfx/data/film.en.vtt --cards src/vfx/data/cards.json --dialogue src/vfx/data/dialogue.json
```

Put both lines at the top of the export script, before anything is rendered: "the caption file must match the
lyric cards before anything ships". Run the validator again on **any copy about to ship** (the sidecar in
`11-cut/out/`, a file about to be uploaded), with the same options the file was written with.

The validator reads the file as a player would and prints one line per check:

```
ok    file: UTF-8, no BOM, LF endings, bare WEBVTT header, one final newline
ok    blocks: 69 cues, numbered in order, timing lines without settings
ok    markup: only whole-line <v Name> spans, and no stray & < >
ok    timing: frame-true, start before end, in order, no overlap, inside 03:14.900
ok    content: every cue shows exactly what the inputs put at its frames
ok    coverage: every card and every dialogue cue is on screen for its whole span
ok    speaker changes: at least a 2-frame gap between different voices
```

followed by facts that do not fail the run: the longest line, the most lines in a cue, the shortest cue, the
fastest read in characters a second. Look at those: a cue of 12 frames with two lines is a caption nobody can
read, even though it is correct.

Checked for this skill: with film 1's cards and dialogue the generalised writer produces a file byte for byte
equal to the film's own caption file, and the validator passes it; a stamp moved by one millisecond fails the
timing and coverage checks.

With no inputs, `validate_vtt.mjs FILE.vtt --fps N` still checks the file's form and that its stamps are
frame-true: useful on a caption file from somewhere else.

## 3. What the writer guarantees

- **The file never overlaps.** The timeline is cut at every in and out, and each stretch becomes one cue carrying
  everything audible during it, in a fixed order: sound descriptions above speech above sung words. Players differ
  in how they stack overlapping cues, and an MP4 text track cannot hold them at all. So a `[Music]` cue that
  spans ten spoken lines becomes an extra first line on each of them.
- **Stamps are frame-true.** A frame's stamp is its start time with the fraction of a millisecond cut off. A
  boundary two cues share gets the same stamp on both sides: no gap, no overlap.
- **A blink between speakers.** When a different speaker follows with no time between, the earlier cue ends two
  frames early. Most players hide the speaker's name, so without the blink two voices read as one held line
  (film 1 opens with ten people saying one word back to back).
- **Escaping.** `&`, `<` and `>` in text or names are written as entities. A blank line or `-->` inside a text is
  refused: the first would end the cue early, the second would be read as a timing line.
- **Sung captions do not overlap each other.** It stops if two cards do.
- **Plain output**: a bare `WEBVTT` header and numbered cues, for upload forms and muxers alike. UTF-8, LF, no
  byte-order mark, one final newline.

## 4. Into the film: mux, then switch the track off

An MP4 cannot carry WebVTT; ffmpeg converts it to `mov_text` (3GPP timed text). Film 1's mux options, added to
the final encode where the caption file is the third input:

```bash
-i "$VTT" ... -map 2:0 -c:s mov_text -metadata:s:s:0 language=eng -metadata:s:s:0 title=English -disposition:s:0 0
```

Then, on the file just written and **before it is renamed into place**:

```bash
node scripts/caption_track_off.mjs "$OUT.next.mp4"
node scripts/caption_track_off.mjs --check "$OUT.next.mp4"     # exit 1 if a track would show
```

Why: ffmpeg's MP4 muxer sets the "enabled" bit on the first subtitle track whatever `-disposition` says, and
players read that bit as "show by default". Without the change the captions are drawn over the film's own styled
words. The tool flips one byte per subtitle track: bit 0 of the track header's flags. Confirmed for this skill on
ffmpeg n9.1 (November 2026): a file muxed with `-disposition:s:0 0` reported "ON by default" until the tool ran.

It writes in place. A file with hard links changes under all its names, so run it only on the temporary file.

## 5. The sidecar and its name

Ship the `.vtt` beside the film as well: sites that take a caption file want it, and some browsers do not show an
MP4's embedded text track at all.

- **Give the sidecar another basename**: `<film>-captions.en.vtt`. mpv loads `<film>.vtt` or `<film>.en.vtt` by
  itself and would draw it over the styled words.
- Copy it beside the film by write-then-rename, like every export: in the layout,
  `11-cut/out/<slug>-cut-vNN-captions.en.vtt` beside `11-cut/out/<slug>-cut-vNN.mp4`, and the final one in
  `13-final/master/out/<slug>.en.vtt`.
- Record it in the cut's record file with the film (base, hash, props).
- **Say what the viewer has.** The director's browser did not show the embedded track in film 2's reviews: when
  captions matter in a review, hand over the sidecar, or a preview copy with the captions burned in, and say
  which.

## 6. Where captions sit

Captions default to the bottom of the frame, which is where lower thirds, source tags, credits and fine print
live.

- In the sidecar: `make_vtt.mjs --line 8%` adds `line:8%` to every cue, so a caption sits at the top (film 2).
  Validate with the same `--line 8%`.
- In the MP4: `mov_text` has no cue settings. `caption_track_off.mjs --top 8` sets the track's text box to start
  8 % down and top-justifies it, and gives the text track the picture's size (ffmpeg leaves it 0×0). Players may
  ignore it; check in the player the audience uses.
- Lay out lower thirds and labels knowing where captions will be drawn, and look at one frame with both on.

## 7. Speakers

- `--names voice` (the default) writes WebVTT voice tags: `<v Name>line</v>`. Most players, and the text track
  inside an MP4, drop the name. Confirmed here: a `<v>` cue read back from a muxed MP4 has only its text.
- `--names text` writes the name into the cue text: `Name: line`. Use it whenever the picture does not show who
  is speaking: an interview heard over other footage, a phone call, an off-screen voice.
- Name people as they agreed to be named (`documentary-text.md`).

## 8. Captions for a documentary

- Interview speech is found and transcribed with the installed `transcript` skill (`speech.py` writes a `.vtt`
  and a per-word `.words.tsv`; `quote.py` finds where a sentence is spoken). Those times are on the **source
  recording's** clock: add the offset of each used excerpt to put them on the film clock, with `ceil`.
- An automatic transcript garbles names, places, numbers and jargon. Correct every cue by ear against the
  recording before it becomes a caption. One film's source captions dropped a swear word that the speaker's own
  publisher's captions kept: check against the best source and record which one in the note.
- Captions are **verbatim**. Do not tidy a speaker's grammar in a caption; if a line is cut for length in the
  edit, the caption follows the edit.
- A reconstruction or generated scene is not made honest by a caption. Its label is on the picture
  (`credits-and-labels.md`).
- Captions are one language at a time: `<film>-captions.<language>.vtt`, one track each, each validated against
  its own dialogue file. A translation is a new dialogue file with the same spans.

## 9. A copy for watching with captions instead of styled words

Film 1 could render a cut without the sung words and hooks (`"lyrics":false,"hooks":false` in the composition's
props), for watching with the caption track on. Layers switched by props make that one export line
(`film-graphics`).

## 10. Traps

| Trap | What to do |
|---|---|
| The caption track shows by default over the styled words | `caption_track_off.mjs` after the mux; `--check` in the export |
| mpv auto-loads `<film>.en.vtt` | name the sidecar `<film>-captions.en.vtt` |
| A browser shows no captions for an MP4 | hand over the sidecar or a burned-in preview |
| A stamp rounded up puts a cue a frame late | floor the millisecond; the validator's timing check finds it |
| Speaker names vanish in the player | `--names text` |
| Captions cover lower thirds | `--line 8%` and `--top 8`, and a frame checked with both on |
| The cards changed and the caption file did not | build and validate at the top of the export script |
| Editing the caption file by hand | never: change the inputs and build again |
| Two tools convert seconds differently | one rule per purpose, written in the data note (`clocks.md`) |

## Two files from one source: the rich sidecar and the flat track (film 3)

The rule above ("the file never overlaps") holds for a film whose captions are one voice at a time. Film 3 had
three things at once: a sung line, speech heard from a screen in the picture, and a `[Source: ...]` line for the
real clip that was playing. Its caption file therefore has overlapping cues, and that is correct for a sidecar:
players stack them.

The MP4 track is different. `mov_text` shows one cue at a time; a cue that starts while another is showing cuts the
first one short. So the track muxed into the film is flattened:

```bash
python3 scripts/flatten_vtt.py src/vfx/data/film.en.vtt 11-cut/out/<slug>-cut-vNN-flat.en.vtt
ffmpeg -i /path/to/scratch/<slug>-cut-vNN-picture.mp4 -i 11-cut/out/<slug>-cut-vNN-flat.en.vtt -map 0 -map 1 -c copy -c:s mov_text -metadata:s:s:0 language=eng 11-cut/out/<slug>-cut-vNN.next.mp4
node scripts/caption_track_off.mjs 11-cut/out/<slug>-cut-vNN.next.mp4     # then rename it to <slug>-cut-vNN.mp4
```

- The timeline is split at every cue boundary; each piece carries the text of every cue active in it, in start
  order, one per line. Film 3: 58 cues became 84 pieces.
- The sidecar beside the film is the original file, not the flattened one. Upload the original to a video
  platform.
- Validate the original (`validate_vtt.mjs`); then check the flattened one has no overlap and the same total text.
- **Source cues**: one `[Source: publisher, title or event, place, date]` cue per real clip, for as long as the
  clip shows. The picture's own tag can then be short (publisher and date), and the full line is still readable
  without pausing.
- Captions end with the sound: nothing runs into a silent end screen.
