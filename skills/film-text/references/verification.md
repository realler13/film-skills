# What was checked by running, and what was not

Recorded in November 2026 on one Linux machine (ARM, ffmpeg n9.1, Node 22, the system Python 3 and uv-managed Python,
TypeScript 5.9 with Remotion 4 and React 19 for the type check). Nothing was written into either film project;
every run wrote to a scratch folder. Re-check after changing a script.

## Scripts

| Script | Run | Result |
|---|---|---|
| `make_phrases.mjs` | on film 1's cards, hook list and shot map, with its seven "not cuts" and `--first 208`, over a copy of its phrases file | 89 phrases from 45 cards, identical to the film's own; `--check` then exits 0; `--fresh` without `--cuts` splits all 52 cards and says no cut rules were applied |
| `words_to_cards.mjs` | on a small invented word table at 24 fps, with `--offset` and `--row-chars` | a word at 8.3334 s lands on frame 201 (plus offset): `ceil`, not round; refuses an existing output without `--force`; refuses a table with an unheard word |
| `check_card_timing.mjs` | on the invented table with two cards moved by hand; on film 1's cards against its saved audit converted to seconds | reports the late and the early word and a consonant lead; matches all 311 of film 1's words |
| `lyric_gate.mjs` | on film 1's cards and phrases; on the templates | film 1: `lyrics 306/311`, five short pickup words that appear after they were sung (their phrase waits for a cut); the templates: 16/16; a matching waiver clears one miss and a stale waiver is reported |
| `make_vtt.mjs` | on film 1's cards and dialogue; on the templates with `--names text`; with `--line 8%` | film 1: 69 cues, byte for byte equal to the film's own caption file |
| `validate_vtt.mjs` | on those files; on a copy with one stamp moved by a millisecond; with no inputs | all checks pass; the broken copy fails timing and coverage; a file validated with the wrong `--names` or `--line` fails |
| `caption_track_off.mjs` | on a 20-second test film muxed by ffmpeg n9.1 with `-c:s mov_text -disposition:s:0 0` | `--check` reports "ON by default" and exits 1; after the run it reports off and exits 0; `--top 8` sets a text box from 29 px of 640×360, top-justified; the film still decodes; refuses a file that is not an MP4 |
| `inspect_vocal.py` | on film 1's vocal stem, frames 1160 to 1190, with `--offset 57` and its cards, beside the film's own tool | band levels within 0.1 dB of the original's; the zero-crossing column differs in quiet passages (this version decodes through ffmpeg's mono downmix); the spectrogram with word lines was looked at |
| `analyze_audio.py` | on film 1's soundtrack (film mix), on the song alone with `--offset 57`, and on the song at 24 fps; twice for determinism | song alone: 400 beats, 389 identical to the film's own beat file, the rest within 0.7 frame; film mix: levels identical, but the first eight beats under the opener's voices differ and two are missed (film 1's tool read the song alone there); two runs give the same bytes; at 24 fps the same 400 beats at 0.8 times the frame numbers |
| `lyric_score.py` | `fetch-dict` into a scratch cache, then `line`, `score` and `rewrite-loop --candidates` on an invented lyric | scores print; without the dictionary it warns that stresses are guessed |
| `check_text_cards.mjs` | on `templates/lower-third.json.tmpl` with the shot data template (now in the film-project skill), its `{{...}}` placeholders filled (the raw template is not JSON; film-project's `init_project.py` writes the filled file); on a copy with a late, short label, a quote without a source and a label on an archive shot | the template passes; the broken copy fails shape and labels and warns about the archive shot |

## Templates

- Every JSON template parses. `cards.json.tmpl`, `hookCards.json.tmpl` and `dialogue.json.tmpl` run end to end
  through `make_phrases.mjs`, `lyric_gate.mjs`, `make_vtt.mjs` and `validate_vtt.mjs`.
- `LyricLayer.outline.tsx` and `LabelLayer.outline.tsx` pass `tsc --noEmit` (strict) against Remotion 4.0 and
  React 19 with stub `film.ts` and `PlateSpace.tsx` files and the JSON templates as data. **They were not
  rendered.** They are outlines: expect to adjust the look and the imports.

## Not checked

- `lyric_score.py rewrite-loop --llm-cmd` was not run (it calls an outside model).
- `caption_track_off.mjs --top` was checked by reading the bytes back, not in a range of players. Film 2 used the
  same patch; players are free to ignore it.
- The statement that some browsers do not show an MP4's embedded text track rests on one director's browser in
  film 2's reviews. Test in the browser your audience uses.
- `analyze_audio.py` assumes 4/4 and was only run on one song. Its windows were tuned at 30 fps and are scaled by
  frame rate; the 24 fps run above is the only test of that scaling.
- `lyric_gate.mjs` reads data only: it does not check the safe area, covering layers or size (rules 3 to 5 in
  `lyric-gate.md`). Film 2's gate did, with a model of its own layers that is specific to that film.
- `check_text_cards.mjs` was run on invented data only; no documentary has used it yet.
- The hold rules (0.75 s, 0.25 s a word; 1.5 s, 1/16 s a character) are film 2's reading tiers converted from
  24 fps frame counts. They were tuned for a music video's graphics, not tested on documentary lower thirds.
- Platform and legal statements in `credits-and-labels.md` and `real-people.md` come from secondary summaries
  read in November 2026.
- Film 2's lyric builder (slots, luma, shadows) and its gate are described from its spec and tool notes; they are
  not generalised into scripts here, because they depend on that film's tracks and layers.

## Second pass (a reviewer, 23 November 2026, same machine)

Re-run from a scratch folder: every script's `--help` (exit 0); `make_phrases.mjs` on film 1's data (89 phrases,
identical; `--check` exits 0); `lyric_gate.mjs` on the same (`lyrics 306/311`, the five pickups); `make_vtt.mjs`
(byte for byte equal to film 1's caption file) and `validate_vtt.mjs` (all checks pass); `caption_track_off.mjs`
on a new 13-second test film (on by default until it ran; `--top 8`; still decodes); `check_text_cards.mjs` with
and without the label row (pass; then `FAIL labels`, exit 1); and one chain on an invented word table in the
shape `film-takes`' `word_times.py` writes: `words_to_cards.mjs`, `check_card_timing.mjs`, `make_phrases.mjs`,
`lyric_gate.mjs` (7/7), `make_vtt.mjs`, `validate_vtt.mjs`. `inspect_vocal.py` and `analyze_audio.py` were not
run again beyond `--help`. Film 2's own gate was run read-only to confirm its count (334 of 338 on that day).
