---
name: film-text
description: "Sets every word a viewer reads in a film or music video: sung lyrics timed to the vocal, hooks, lower thirds, slugs, quotes, source tags, labels on generated material, burned-in subtitles, an end-credits crawl, and a WebVTT caption track built from the same word data and shipped off by default. Scores a Codex lyric draft for singability before any Suno credit, times words from what was sung, proves every word on screen with the lyric gate, and owns the credits wording for the tools. Use when asked to 'check the lyrics are singable', 'score the lyrics', 'add lyrics on screen', 'make a lyric video', 'time the words to the song', 'the words are late', 'add subtitles', 'build the captions', 'add lower thirds', 'label the AI shots', 'write the credits', 'how do we credit the tools', 'make the credits roll', or 'the text is too small to read'."
---

# Film text

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to `src/vfx/data/` (cards, phrases, hooks, dialogue, text cards, waivers, the caption file, `audio/` beats and levels) and `11-cut/` (`credits.md`, the flattened caption track and the caption sidecar in `11-cut/out/`), and reads `01-song/`, `02-treatment/words/`, `03-review/analysis/`, `05-research/` and `06-production/shots.json`; never create new top-level folders; run check_layout.py before reporting done.

Every word a viewer reads: sung words, hooks, lower thirds, dates, quotes, source tags, labels on generated
material, credits and the caption file. This skill owns the **data** for those words, their **timing**, their
**wording rules** and their **checks**.

It does not own: the Remotion architecture that draws layers (`film-graphics`), fact-checking the copy
(`film-ideation`), stems and the first word table (`film-takes`), the edit and the cut list (`film-conform`),
transcribing interviews (the installed `transcript` skill), the shot data template (`film-project`), or the
provenance column and its check (`film-director`).

The method comes from four films made in November 2026, used here as labelled worked examples: **film 1** ("Arch,
by the Way": 30 fps, big sung words, hooks, a 69-cue caption track), **film 2** ("Please Approve": 24 fps, a
quiet lyric line placed by a solver, a lyric gate over 338 sung words), **film 3** ("Five Percent (Still Mine)":
no sung words on screen at all, number cards and source tags on real footage, subtitles for the premise line, a
credits crawl, 58 caption cues flattened to 84) and **film 4**, and from the Claudia films' published
notes (adapted from the Claudia kit, MIT, claudia.gallery). Nothing here assumes those films or that character.

The scripts need a shell with Node 18 or newer; three need Python (two of them through `uv`; one reads sound with
ffmpeg). Where there is no shell, as on claude.ai, read them as reference code: the method in the text still
applies.

## The one idea

**Words are data rows, generated and checked. Nothing a viewer reads is typed into a component.**

```
the voice ──> word clock (seconds) ──> cards.json (film frames) ──┬──> phrases.json ──> styled words on screen
   stem          measured, then            kept by hand;          │       generator keeps hand-set layout
                 fixed by hand             never edited           ├──> caption file (.vtt) ──> validated ──> in the film, OFF
                 with evidence             for the look           └──> lyric gate: N/N words on screen at their time

shot data (provenance) ──> text cards (labels, lower thirds, quotes, tags) ──> checked ──> label layer, credits, cue sheet
```

One file says what is heard and when. The styled words and the captions are both built from it, so they cannot
disagree. A word that is late is fixed in that file, never in the drawing code.

## 1. Kinds of text, and who owns each file

| Text | Data | Written by | Checked by |
|---|---|---|---|
| Sung or narrated words | `src/vfx/data/cards.json`: one card per line, word-level film frames | hand (first built by `words_to_cards.mjs`) | `check_card_timing.mjs` |
| What is on screen at once | `src/vfx/data/phrases.json` | `make_phrases.mjs`; a person owns `rows`, `place`, `accent`, `size`, `dx`, `dy`, `span` | `make_phrases.mjs --check`, `lyric_gate.mjs` |
| Hooks set huge | `src/vfx/data/hookCards.json`: ids the lyric layer skips | hand | stills |
| Speech and sounds | `src/vfx/data/dialogue.json`: cues with speaker, text and a note of evidence | hand | `validate_vtt.mjs` |
| Captions | `src/vfx/data/film.<lang>.vtt`; sidecar `11-cut/out/<slug>-cut-vNN-captions.<lang>.vtt` | `make_vtt.mjs` | `validate_vtt.mjs` |
| Lower thirds, slugs, quotes, source tags, labels, titles | `src/vfx/data/text-cards.json` | hand | `check_text_cards.mjs` |
| Credits | `11-cut/credits.md` (copied into `13-final/FINAL.md`) | hand, from the shot data, in the wording of section 6a | the director; `film-director`'s provenance check |

Templates for each are in `templates/`. Data the film code reads lives in `src/vfx/data/` and data people decide on in its stage folder (film-project, `references/layout.md`, section 9); the word table is `03-review/analysis/words.json`, the stems are in `01-song/out/stems/`, and a lyric draft is `02-treatment/words/lyrics-vNN.md`. A file written by a generator is never edited by hand: change its input
and run the writer. `references/hooks-and-cards.md` is film 1's set of files as a full worked example.

## 2. Before the song: the lyric score

**Who writes what.** Codex drafts the lyrics and the first treatment with the director; `film-ideation` owns that
stage (step 1, checkpoint C1), writes the Codex task and carries this skill's singability rules into it. Claude
does not write the lyrics. This skill gives the review its numbers: **Claude scores every draft Codex returns,
before the Suno yes and before any Suno credit or generation** (`film-ideation`: the Suno yes comes right after
C1). A song service sets words to a grid whether they fit or not; the score finds that on paper.

```bash
python3 scripts/lyric_score.py fetch-dict                # once; CMUdict, needs the network
python3 scripts/lyric_score.py score 02-treatment/words/lyrics-vNN.md           # per line, per section, and the song
python3 scripts/lyric_score.py rewrite-loop 02-treatment/words/lyrics-vNN.md --line 7 --candidates /path/to/scratch/cand.txt
```

- Two numbers, 0 to 100: **scansion** (how the stresses sit on a 4/4 grid) and **assonance** (whether line ends
  ring). Finished songs in the worked examples scored 75 to 84 and 39 to 66. Compare drafts; there is no pass mark.
- It flags digits, acronyms, symbols, runs without a breath, rare words that will be misheard.
- The rewrite loop ranks candidate lines from a file or from any command, and prints the prompt for the next
  round. The scorer ranks; a person chooses; the song is still picked by ear (`film-ideation`, checkpoint C2).
- **English only** (CMUdict). Without the dictionary the tool guesses and says so.
- Rewrite candidates go back to Codex as suggestions, with the line's numbers and the problem named; the director
  and Codex choose the words.
- **Lyrics written from a facts list are checked like screen copy.** A sung line that states a fact needs a kept
  `05-research/RESEARCH.md` entry and passes `film-ideation`'s facts checks (`check_research.py`; a line that also appears on
  screen gets a facts-file row checked by `check_facts.py`): true as sung, no figure it does not need, true for
  the life of the film. Lyrics from a facts list is an idea credited to Claire Vo (How I AI, 30 Nov 2026); none
  of her text is used.

Detail, the model of a line and the lyric file format: `references/lyric-gate.md`, part 1.

## 3. The word clock

When each word starts, measured. Full method: `references/word-clock.md`.

**The sung words, not the written ones.** Once the director has picked the song by ear, what the take actually
sings replaces the lyric sheet as the source for the word clock, the cards and the captions. `film-ideation`'s
`lyric_diff.py` lists what the pick dropped, added or changed against the sheet; every flagged line is confirmed by
ear, then the word table and `cards.json` carry the words as sung. The sheet stays a spelling reference only.

1. **Labels from a recogniser**: which word is where. Its times are labels only: after a pause it puts the next
   word early, by 0.2 to 1.2 s on a stem.
2. **Onsets from the stem's level**: when a sound starts, within about 0.06 s.
3. **A hand-fix file** on top, each entry with the word's text, the measurement it was reviewed against, and
   evidence in words. The builder refuses a fix whose word or measurement has changed.

Steps 1 to 3 produce a word table; `film-takes` owns the tools (`separate_stems.sh`, `word_times.py`). From there:

```bash
node scripts/words_to_cards.mjs 03-review/analysis/words.json --fps 24 --offset 0 --out src/vfx/data/cards.json     # seconds to film frames
node scripts/check_card_timing.mjs src/vfx/data/cards.json 03-review/analysis/words.json --fps 24                   # after any hand edit
uv run --script scripts/inspect_vocal.py VOCALS.wav 1160 1190 /path/to/scratch/w.png --fps 24 --cards src/vfx/data/cards.json
uv run --script scripts/analyze_audio.py /path/to/scratch/sound.wav --fps 24 --outdir src/vfx/data/audio --bpm-min 110 --bpm-max 150
```

- `inspect_vocal.py` prints band levels and draws a spectrogram with the cards' word times on it: the instrument
  behind every hand fix. A stop is a gap then a burst; s and sh are energy above 3.5 kHz; a vowel is strong low
  bands.
- `analyze_audio.py` measures beats, bars and per-frame levels for motion that follows the music. Beats are where
  they fall, not a fixed grid: film 1's tempo drifted from about 123 to 129 BPM.
- Learned on film 2: a whole line was one word late in the table, the spec and the design at once. Read every line
  after a pause, and every run of short words, a second time on the stem.

## 4. Timing rules

- **A word first shows on film frame `ceil(fps × seconds) + offset`.** Never round: rounding shows a word before
  it is sung. Out points are exclusive. `references/clocks.md` has the clocks and the three conversions.
- **Onset** is the voiced onset. An unvoiced consonant before it is a **lead**: a typed-on word may start there.
- **No word flashes on the tail of an outgoing shot.** A phrase due just before a cut waits for the cut.
- **Nothing crosses a cut unless its data row says so.** A line sung across a cut is marked and keeps its place.
- **Minimum holds**, from film 2's reading tiers: text read at speed stays at least max(0.75 s, 0.25 s a word);
  text read on pause at least max(1.5 s, 1/16 s a character). A sung line holds as long as the song does.
- **The reading floor and two classes (film 3), for anything that is not a sung word.** *Class A*, what must be
  read at speed: at most two strings on screen at once, 44 px or more on a 720p frame, each held still for at least
  `max(36 frames, 24 frames + 2 frames per character)` at 24 fps. *Class B*, the record (source, date, place):
  28 px or more, legible on pause, not counted as read. **Nothing smaller than 28 px at 720p.** The rule came from a
  director's note on a preview: "14 customers does not read as anything ... i also missed some captions for news,
  those did not read for me". If it doesn't read, it isn't there. A checker enforces sizes, zones and the floor;
  an audit lists every string meant to be read at speed. Film 2's tiers above and this floor are two worked
  examples; pick one per film and write it into the spec. **A string under its floor fails unless its row carries
  a waiver that the director signs** (film 4: the field stays empty until he does, and a strict run fails until
  then); a deliberately fast credits crawl is the usual waiver.
- **Two floors that hold whatever the film's text rule is** (film 8, Dec 2026: screens and cards of 2 to 12 frames
  drew a note). **A word card is held at least one beat** (13 frames at 136 BPM and 30 fps). **A screen, sign or
  dialog whose words must be read stays at least 1 s, longer with more text** (the audit uses film 4's floor,
  max(24, 12 + 2.2 x characters) frames at 24 fps, scaled by fps / 24; never under 1 s). Contiguous
  shots of one screen count as one run. Audit them on every cut, and measure the built cut for flashes (picture
  states of 4 frames or less): film-graphics `scripts/reading_audit.py` (`"kind": "card"` or `"screen"` per string,
  `--bpm`, `--flashes CUT.mp4`; each flash it lists is looked at in motion against its source).
- **No residual chips.** Text never carries into the next shot as a leftover label; it ends with its shot unless its
  row says otherwise. Sung words, where a film shows them, light up in time with the voice (karaoke), and a cameo
  must be plainly visible, not hidden under text. Showing sung words at all is a choice per film: films 3 and 4
  drew none.
- **A phrase's last word gets time to be read** before a cut takes the phrase (film 1: 8 frames at 30 fps), and a
  card's last phrase stays a moment past the line and fades (8 frames, then 4).
- Frame counts belong to the film they came from. Convert through seconds for another frame rate.
- Text data holds absolute film frames: when a shot moves, re-run the generators against the new cut list.

Build the phrases; the generator rewrites timing and keeps every hand-set layout field:

```bash
node scripts/make_phrases.mjs --cards src/vfx/data/cards.json --hooks src/vfx/data/hookCards.json --cuts src/vfx/data/shot-map.json --out src/vfx/data/phrases.json
node scripts/make_phrases.mjs --cards src/vfx/data/cards.json --hooks src/vfx/data/hookCards.json --cuts src/vfx/data/shot-map.json --out src/vfx/data/phrases.json --check
```

## 5. Placement and look

First ask whether the film shows its lyrics at all: **a lyric video is a question, not a default**
(`film-ideation`, at the board). If yes: **composition, not karaoke by default**: no per-syllable highlight,
unless karaoke is itself the look the director asks for (film 4, set in 1988: a bouncing-ball line, as period
style; `references/lyric-design.md`, section 2).

- **Ways to carry a word**: on a surface the story already draws (film 2: 38 words on titles, labels, a chat
  bubble); a quiet line drawn after (film 2: 300 words); big sung words (film 1); a hook set huge.
- **The quiet line**: one line at a time, low and centred, sentence case, one fixed colour that carries no
  meaning, an under-stroke and a soft shadow that deepens over bright picture (dark ink over a pale wall), in half
  a beat before the first word, out 0.4 s after the last or with the cut, the whole line up before its first word.
- **A slot solver keeps words off faces and marks**: the centre slot is home; a line moves to a left, right or
  two-line slot only when the centre is blocked on any of its frames by a face box (+12 px), a tracked screen or
  device (+8 px), a hand (+24 px), a tracked point (±40 px) or another graphic's zone; it keeps one slot for its
  whole life. Without tracks, choose `place` per phrase by looking at stills. The rule is the same.
- **Three type voices**: a display face for the hook, a bold sans for the lines, a mono for readouts, dates,
  sources and labels. No fourth.
- **Sizes**: sung type at least 40 px at 1920×1080, never over a face. Text read at speed: cap height at least
  16 px on a 720-high plate; on pause, at least 9 px. Render type at delivery size.
- **One lyric block per frame; never the same string twice on a frame; nothing covers the lyric.**
- **Hooks** are drawn by their own layer from a small placement table, timed by the card's word times; the lyric
  layer and the generator skip those cards.

**The lyric gate** proves every sung word is on screen at its time. Run it on every check:

```bash
node scripts/lyric_gate.mjs --cards src/vfx/data/cards.json --phrases src/vfx/data/phrases.json --hooks src/vfx/data/hookCards.json
```

It samples each word at `floor(on + clamp((end − on) / 2, 0.03 s, 0.12 s))` and prints `lyrics N/N`; anything less
fails. Film 2's design-stage gate counted 338 of 338; its fuller gate, which also reads size and mattes, then found
four words the first had passed (two too small on a phone in the picture, one under a finger, one waiting for a
data fix). This skill's gate is the first kind: it proves presence and timing, **not legibility**. So every
revision also gets a **full set of check frames** over the delivered picture: one still per phrase or line, the frames around every word on a
surface, a bright and a dark picture per slot (`film-graphics` and `film-books` have the still and sheet tools).

Detail: `references/lyric-design.md` (film 2's lyrics addendum as a worked example), `references/lyric-gate.md`
part 2, `templates/LyricLayer.outline.tsx`.

## 6. Documentary text

Read `references/real-people.md` first. Then `references/documentary-text.md` and
`references/credits-and-labels.md`.

- **Lower thirds**: name and role as the person approved them, spelled from their own message. One slot for the
  whole film, never over the face. A lower third that belongs to a programme on a screen in the story is drawn
  inside that screen's picture and appears as broadcast graphics would, not synced to the cuts (the screens
  reference of `film-graphics`, section 5d).
- **Dates and places** are facts: each has a source id, or stays off screen (`film-ideation` checks the copy).
- **Quotes** are word for word, with an attribution on screen and a source id and timecode in the data.
- **Source tags** say where a clip or figure comes from while it plays: holder, item, date or timecode. A tag sits
  beside or under a screen in the picture, never inside its glass; it is clear of props on every frame (a flag in
  its row, checked); and it never runs on over a fictional shot: it ends with the footage.
- **Burned-in subtitles for speech the story depends on.** A director's note: "we need to add [the speaker's] words in
  the beginning to be able to read those". The premise line was drawn on the picture: word for word as the caption
  file has it (a check compares the two), timed from a forced alignment of the clip's own sound, as phrases that
  **build up and stay** (phrases shown one after another could not hold the reading floor: 96 characters in six
  seconds), placed beside the screen that speaks. The rule reached: no speech is heard without its words on screen.
  `references/documentary-text.md`.
- **Labels**: every reconstruction carries "Reconstruction · AI-generated" (or the film's wording) **on screen
  from the moment the shot plays**, and again in the **credits with the tools named**. Generated B-roll with no
  person in it and no claim to be record is labelled on screen, or in the credits only if the director decides so. The label is a data row keyed to its
  shot and copied from the shot data, so the build fails without it:

```bash
node scripts/check_text_cards.mjs src/vfx/data/text-cards.json --shots 06-production/shots.json
```

- **Never**: a generated picture dressed as archive (grain, date stamps, channel logos); a real person made to
  say something in a synthetic voice or a generated mouth; a likeness without consent. A label does not repair
  any of the three.
- Credits: `templates/credits.md`, kept as `11-cut/credits.md`, with the lines for generated material. The same lines go in every upload's
  description, in the wording of section 6a. A fan film carries a "Fan work. Not affiliated with or endorsed by
  ..." line naming every company, person and artist involved; the crawl may carry a short form with the full list
  in the description.
- **End credits as a crawl that eases to a held card**, in the middle third of the frame so a platform's end-screen
  elements can sit left and right: `references/credits-and-labels.md`, "The end crawl".

## 6a. Credits wording for the tools (this skill is the one owner)

Every other skill (`film-flow`, `film-seedance`, `film-finish`, `film-launch`, `film-shorts`) points here and does
not restate it. The director's series wording, dated November 2026 (films 5 and 6 use it word for word; film 1's
published description has the shorter "AI-assisted lyrics" and "OpenAI image generation"; re-check the picker's
name before each upload):

| Craft | Wording | When |
|---|---|---|
| Song | "Song made in Suno, with AI-assisted (OpenAI) lyrics." | every Suno song |
| Stills | "Stills: OpenAI image generation via Codex." | any generated still or sheet |
| Video | "Video: Google Flow with Omni 1.2." Never "Veo", even where folders and older notes say Veo | generated takes from Flow |
| Sung shots | "Seedance 2.5 on Higgsfield for the sung shots." | only in a film that used it (film 2) |
| Upscale | "upscaled with Topaz" | only of the file that was upscaled |
| Code-made picture | named by its engine: Three.js, Blender, Remotion (film 1: "The edit is code too, in Remotion."; film 5: "a Three.js scene built and rendered by Codex") | each engine that made published picture |

The rules behind it (name the model the picker showed on the day, one sentence per craft, an engine named only if
its render is in the published film) and the worked examples: `references/credits-and-labels.md`, "Credit
wording".

## 7. Captions

Built from the same cards, plus a dialogue and sounds file; validated by a tool that shares no code with the
writer; inside the film but **off until selected**; beside the film as a sidecar. `references/captions.md`.

```bash
node scripts/make_vtt.mjs --cards src/vfx/data/cards.json --dialogue src/vfx/data/dialogue.json --out src/vfx/data/film.en.vtt
node scripts/validate_vtt.mjs src/vfx/data/film.en.vtt --cards src/vfx/data/cards.json --dialogue src/vfx/data/dialogue.json
# in the export, after the mux (-c:s mov_text), on the temporary file before it is renamed:
node scripts/caption_track_off.mjs 11-cut/out/<slug>-cut-vNN.next.mp4     # then rename it to <slug>-cut-vNN.mp4
```

- The file never overlaps: sounds above speech above sung words, one cue per stretch.
- **Where cues must overlap** (a sung line under speech from a screen, a `[Source: ...]` line over both), keep two
  files from one source: the sidecar `.vtt` keeps the overlapping cues, and the track muxed into the MP4 is
  **flattened**. `mov_text` shows one cue at a time and cuts an overlapped cue short, so the timeline is split at
  every cue boundary and each piece carries every cue active in it:

  ```bash
  python3 scripts/flatten_vtt.py src/vfx/data/film.en.vtt 11-cut/out/<slug>-cut-vNN-flat.en.vtt     # film 3: 58 cues became 84
  ```
- **Source cues.** Each real clip's full source line can be a `[Source: publisher, title, date]` cue, so the date is
  readable without pausing while the picture carries the publisher alone.
- Stamps are a frame's start time with the millisecond **cut off**, not rounded.
- **The one-byte change**: ffmpeg's MP4 muxer marks the first subtitle track "enabled" whatever `-disposition`
  says, and players then draw the captions over the styled words. `caption_track_off.mjs` clears that bit;
  `--check` reports.
- **Sidecar naming**: `<film>-captions.en.vtt`, not `<film>.en.vtt`, which mpv loads by itself. In the layout it sits
  beside its cut: `11-cut/out/<slug>-cut-vNN-captions.en.vtt`.
- **Some browsers do not show an MP4's embedded text track.** When someone must see captions, give them the
  sidecar or a burned-in preview, and say which.
- Players drop speaker names: `--names text` writes "Name: line" when the picture does not show who speaks.
- Lower thirds live where captions default to: `--line 8%` in the sidecar and `--top 8` in the MP4 move captions
  to the top.
- Every dialogue cue has a note saying what it rests on. Correct automatic transcripts by ear before they become
  captions.

## 8. Vertical re-sets

Shorts and vertical promos belong to `film-shorts`: the plan, the branches, the rendering and the checks. This
skill keeps only the type rules a re-set must follow (`references/lyric-design.md`, section 10): the words are set
again for the tall frame, not cropped; film 1 used the same face at about 96 px on 1080×1920, at most 14 characters
a row and three rows, inside the safe area (x 64 to 940, y 240 to 1420; recorded November 2026, re-check per
platform); a re-set needs its own placement check and gate; labels on generated material travel into every Short.

## 9. What never fades with the picture unless coded to

Text layers are separate from the picture. Film 1's end fade wrapped only the plates: the sung words, captions and
every graphic stayed at full strength over black. Mount text layers under whatever applies the fade (film 2: one
root fade for every layer), or give them the same opacity, and look at the last second of the film. The same goes
for a dissolve between shots, and for an effect that dims the picture.

## Order of work

1. Score each Codex lyric draft (`02-treatment/words/lyrics-vNN.md`) before the Suno yes (section 2). After the song is picked by ear: the sung words
   from `film-ideation`'s lyric diff, then stems and a word table (`film-takes`).
2. Cards on the film clock; audit against the stem; fix by hand with evidence (section 3).
3. Decide with the director how words are carried; write it into the graphics spec (`film-ideation`,
   `film-graphics`).
4. Phrases or lines; the layer; the gate at N/N; check frames over the delivered picture (sections 4 and 5).
5. Text cards for names, dates, quotes, tags and labels; check against the shot data (section 6).
6. Dialogue file; captions built and validated (section 7).
7. Credits, in the wording of section 6a. Then the export (`film-conform`, `film-graphics`): captions rebuilt and validated first, the track
   switched off, the sidecar beside the film under its own name.
8. After any change to the edit: re-run the generators and every check.

## Scripts

All take paths as arguments and print `--help`. None writes into a project unless told where; in a project, pass
the layout's paths (`src/vfx/data/`, `03-review/analysis/`, `06-production/shots.json`, `11-cut/`) as above.

| Script | Does | Needs |
|---|---|---|
| `lyric_score.py` | scansion and assonance scores, lint, rewrite loop (wraps the Claudia kit's lyric module, shipped beside it) | Python 3 |
| `words_to_cards.mjs` | a word table in seconds to cards in film frames, with `ceil` | Node |
| `check_card_timing.mjs` | cards against the measured word table: late, early, lead | Node |
| `inspect_vocal.py` | band levels and a spectrogram of a stretch, with word times drawn on | uv, ffmpeg |
| `analyze_audio.py` | beats, bars and per-frame levels on the film clock | uv |
| `make_phrases.mjs` | phrases from cards; keeps hand-set fields; `--check` changes nothing | Node |
| `lyric_gate.mjs` | `lyrics N/N`: every sung word on screen at its sample frame; reviewed waivers | Node |
| `make_vtt.mjs` | the caption file from cards and dialogue | Node |
| `validate_vtt.mjs` | an independent check of a caption file against the same inputs | Node |
| `caption_track_off.mjs` | marks an MP4's caption track off by default; `--top` moves it up | Node |
| `flatten_vtt.py` | a caption file with overlapping cues to one with none, for the MP4 track; the sidecar keeps the original | Python 3 |
| `check_text_cards.mjs` | lower thirds, quotes, tags and labels: fields, holds, slots, cuts, labels against shot data | Node |

What was run for this skill, and on what: `references/verification.md`.

## Templates

`cards.json.tmpl`, `hookCards.json.tmpl`, `phrases.schema.json` (ownership written into every field),
`dialogue.json.tmpl`, `lower-third.json.tmpl` (all kinds of text card), `lyric-waivers.json.tmpl`, `credits.md`
(with the generated-material lines), `LyricLayer.outline.tsx`, `LabelLayer.outline.tsx`.

## References

| File | Read when |
|---|---|
| `references/clocks.md` | words are a frame off; setting up a project's frame convention |
| `references/word-clock.md` | timing words to a voice; fixing a word; beats and levels |
| `references/lyric-gate.md` | scoring a lyric before the song; proving words are on screen |
| `references/lyric-design.md` | deciding how sung words look and where they sit |
| `references/hooks-and-cards.md` | setting up cards, phrases and hooks; film 1's files in full |
| `references/captions.md` | building, validating, muxing and shipping captions |
| `references/documentary-text.md` | lower thirds, dates, quotes, source tags |
| `references/credits-and-labels.md` | labelling generated material; credits; the cue sheet |
| `references/real-people.md` | anything that names or depicts a real person |
| `references/verification.md` | what was checked by running, and what was not |

## Related skills

`film-director` (the pipeline, provenance, the rules for real people), `film-project` (the shot data template), `film-ideation` (the Codex
lyric task and C1, the Suno candidates and the lyric diff, the decision to show lyrics, a source for every fact on
screen or sung), `film-hook` (a song that does not hook; its new lyrics are scored here), `film-takes` (stems,
the word table, lip sync), `film-conform` (the edit, the cut list, the export), `film-graphics` (the Remotion pass
that draws these layers, stills over the delivered picture), `film-shorts` (vertical re-sets and every Short),
`film-launch` (the upload pack that carries the credits and the caption sidecar), `film-books` (contact sheets
and review pages), and the installed `transcript` and `archive-footage` skills for interviews and sources.
