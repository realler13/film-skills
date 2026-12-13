# Branch C: Shorts from real footage

A Short made from the director's own recording: him talking to camera, or a screen recording of a tip. There is no
film picture and no song bed, so the bar-line rules of Branch A do not apply. The cut follows speech instead: whole
thoughts, joins on pauses, punch-ins as edit data.

Status: film 1 made tips Shorts from the director's screen recordings (pack 3, then pack 4 planned on a recording
plan, November 2026). **A Short of the director talking to camera has not been made in any project yet (untested,
Nov 2026).** The speech rules below are written for it; try them on one recording first and write what happened
into the project's `14-shorts/FORMATS.md`.

Idea credit: the speech cut by waveform, punch-in corrections as numbers, two aspects from every edit, a liked
format written back, the teaser with a bleep and a bar, and the source-ranges record follow Claire Vo's How I AI
episode of 30 Nov 2026 and the episode's published workflow guide (How I AI workflows on chatprd.ai, 2026). The rules here are written in our
own words; none of her text is used.

Contents: 1 what may be used · 2 before the recording · 3 intake · 4 transcript and word times · 5 hook candidates ·
6 cuts on silences · 7 punch-ins · 8 the view · 9 the edit file is the record · 10 sample first · 11 the teaser
variant · 12 screen recordings, and punch-ins from logged clicks · 13 checks.

## 1. What may be used

- **Only the director's own footage, recorded with his consent for this use**: the edit file names the recording,
  its hash and a consent line. `scripts/punch_in.py` and `scripts/check_shorts_plan.py` check consent.
  Compare the hash against the original separately. Footage of anyone else (a guest, a colleague, a stranger in frame) needs their written permission,
  recorded the same way; without it, mask them or leave the take out ([real-people.md](real-people.md)).
- **Real footage is labelled as real** and never mixed with a generated face of the director.
- **Never make anyone seem to say what they did not**: no reordering of a person's words that changes their meaning,
  no bleep that turns a sentence into a different one. Cutting a long answer down to its point is fine; joining
  half of one answer to half of another is not.
- **Quotes of other real people** in the Short's picture or text wait for the director's yes, quote by quote
  ([texts.md](texts.md)).

## 2. Before the recording

Fill `templates/recording-plan.md` with the director before he records, as `14-shorts/tasks/recording-plan-NN.md`;
he puts the recordings in `14-shorts/media/`, which is git-ignored and never written by anyone else. It holds the setup, the takes and what
must and must not be in frame. Decide four numbers with him before the first cut, and write them into the format's
entry in `14-shorts/FORMATS.md` (`templates/FORMATS.md.tmpl`):

| Number | Why | Example |
|---|---|---|
| **Recording size** | sets how far a punch-in can go without upscaling | 3840x2160 |
| **`punchInMax`** | the tightest crop allowed. In the credited episode the first automatic cut was far too close to the face | 1.12, "no tighter than the shoulders" |
| **Length range** | per format, agreed, not a runtime to hit | 20 to 60 s |
| **Captions** | a choice per format: none, or speech-timed and kept off faces and off the content on screen | none |

**Resolution headroom.** A 9:16 window of a 3840x2160 frame is 1215x2160, so a 1080x1920 Short can punch in by about
12% (zoom 1.125) before the picture is upscaled. From a 1920x1080 recording the window is 607x1080: upscaled 1.78
times before any punch-in. `punch_in.py` warns on every crop smaller than the output. If the director records at
1920x1080, keep zoom at 1.0 for 9:16, or agree that the upscale is acceptable and write that down.

## 3. Intake

- **The recording is never changed.** Hash it (SHA-256) on arrival, keep it read-only in `14-shorts/media/`, and
  record the hash in the edit file. Every derived file is a new file with a new name.
- **Prepared copies are where masks go.** Film 1 made 30 fps copies of its 60 fps screen recordings and burned the
  privacy masks (a browser, a sudo line that showed the account name) into the copies; promos name only the copies,
  never the original takes, two of which were unmasked. Do the same for a camera recording: blur a document on the
  desk in the copy, not in the original.
- Check the first and last frame and any status bar of every take for anything private before it is used.

## 4. Transcript and word times

- Make a transcript with word times from the audio: `film-takes` `scripts/word_times.py` (faster-whisper, then each
  word's start moved to the nearest onset in the audio; written for sung lines on a vocal stem, and it takes spoken
  words too: pass the transcript text as the words), or a whisper-based transcript tool that writes a words TSV
  (`start end word`). Keep the transcript and the word file beside the edit file, as `14-shorts/<id>.words.tsv`.
- **Transcript times are labels, not cut points.** A recogniser puts the word after a pause early (0.2 to 1.2 s on
  a stem, measured in the music films). It says which word is where; the waveform says when.

## 5. Hook candidates

Read the whole transcript and list 5 to 10 candidate hooks for the director, each with its in and out
(seconds), the exact words, and one line on why it would stop a thumb. **He picks; nothing is cut before his pick.**
Write the pick into the edit file (`hook`).

If the candidates miss what he finds funny or useful, he names the moments by hand (a time, or the words) and
assemble his choices in the format. That is faster than a second round of guessing.

## 6. Cuts on silences

```bash
python3 "$SHORTS/scripts/cut_on_silence.py" 14-shorts/media/R1-take1.mp4 --words 14-shorts/rf-01-slug.words.tsv --from 60 --to 180
```

- `cut_on_silence.py` runs ffmpeg's `silencedetect` on the recording (read only) and prints every pause with two
  proposed points: an out point a little after the pause starts (`--pad-out`, default 0.12 s, so the last consonant
  and its tail are kept) and an in point a little before speech resumes (`--pad-in`, default 0.08 s). With
  `--words` it names the word on each side and fails on a point inside a word.
- Set `--noise` a few dB above the room tone you measure on the recording; the default -35 dB is a starting point.
- **A short audio fade at every join** (about 10 ms; `fade` in the edit file), added by `punch_in.py` at the edges of
  each range only, never inside a sentence.
- **Listen to every join** at full volume. A breath cut in half, a clipped "s", a room-tone jump: move the point.
- **Never shorten a thought to hit a runtime.** If the best version runs over the format's range, ask the director
  to widen the range for that Short, or drop a whole thought.
- **Hold a useful frame.** No cut only to create motion.

## 7. Punch-ins

- A punch-in is **a cut to a tighter crop, not a slow zoom**: a key in a range holds until the next key. Use it on a
  key word, a laugh line, or to reset the eye after a long hold.
- Zoom 1.0 is the widest crop of the output's shape; nothing goes above `punchInMax`. `punch_in.py` refuses it.
- **Corrections come as numbers.** "Zoom out by 20%" means the crop gets 20% larger: the new zoom is the old zoom
  divided by 1.2, never under 1.0. Write the director's words and the new value into the edit file (`why` on the
  key), so the next Short starts from the corrected framing. If a correction is ambiguous ("a bit wider"), ask for
  the number.
- Keep the eyes about a third down the frame in 9:16; the 16:9 version may need its own centre (`h` on the key).

## 8. The view

- **Choose the view by what the viewer needs to understand**: the speaker full frame for an introduction, a punch
  line or a reaction; a close crop of the screen only while it stays readable at phone size; a split (speaker above,
  screen below) held fixed through one continuous explanation rather than switched every sentence.
- Both crops must fill their panels. See [render-vertical.md](render-vertical.md), section 2.

## 9. The edit file is the record

`templates/real-short.json.tmpl`, one file per Short, tracked as `14-shorts/<id>.edit.json`: the recordings with hash and consent, the agreed
`punchInMax` and length range, the ranges in play order (seconds of the recording, from `cut_on_silence.py`), the
zoom keys, the outputs. It is the "source time ranges" file: keep it in `14-shorts/` while the export goes to `14-shorts/out/`, and never edit a delivered
Short's file in place (a fix is a new version, as for every Short).

## 10. Sample first

Render the first 10 s of the first Short in both aspects and show it to the director before cutting the set. The
framing, the length of the pauses and the caption choice are cheapest to change there.

## 11. The teaser variant: bleep and bar

A teaser hides one or two words (a result, a name) to make the viewer curious. The word gets a bleep on the sound
and a black bar over the mouth on every frame it is spoken, a bar that follows the head's tilt. The layer, its data
and its check are `film-graphics` (`film-graphics/references/bleep-and-bar.md`, `scripts/check_hidden_words.py`):
only on footage the director owns or has written permission to use, the bleep spanning the word's measured times plus padding.
**(untested, Nov 2026).**

## 12. Screen recordings

From film 1's recording sessions (November 2026), for tips Shorts:

- Whole display, no audio unless the plan says so, at the display's own size. The recorder capped the rate at
  60 fps there. The edit used 30 fps copies. For silent footage use picture timing and add the planned audio
  to a prepared copy before `punch_in.py`, which expects an audio stream.
- **Notifications silenced**, night light and idle lock off, a neutral folder outside the home folder, an empty
  workspace, nothing personal in frame (history, clipboard, account names, other windows, file lists of private
  folders). Clear the clipboard history before a take that shows it.
- Hold still about 2 s before the first key and after the last, and leave about 1 s between presses, so each action
  can be placed on its own.
- A 10-second test take first, checked with `ffprobe` and stepped through.
- Name each take as it is saved into `14-shorts/media/` (`R13-take2.mp4`; never renamed after) and tick the best
  take in the plan.
- Every key in the plan is checked on the machine it is recorded on: film 1's plan found a key that did not exist
  on the director's laptop, a menu item that never showed, and a card naming a window the take did not show.
- **Recorders**: any screen recorder that saves a constant frame rate file on the recording machine. The idea
  of placing zooms from logged clicks (seen in the OpenScreen recorder, December 2026) is taken below, in our
  own words.

### Punch-ins placed from logged clicks **(untested, December 2026)**

By eye, a punch-in on a screen recording lands a little late or a little off the thing clicked. A log fixes both.

- **Log the pointer beside each take**: a small logger started with the recorder writes one line per click (time
  in seconds, x, y, button) and, if wanted, the pointer position a few times a second, to
  `14-shorts/media/<take>.pointer.tsv`, saved by the director with the take, never inside it. Any logger will do
  if it reads the pointer only and records nothing typed.
- **Line the log up with the picture**: the first click of the take is found by eye on its frame; the difference
  between that frame's time and the logged time is the offset for the whole log. Write the offset in the edit file.
- **Place the keys from the log**: each punch-in key on a click takes its time from the logged click (a few frames
  before it, so the viewer sees the pointer arrive) and its centre from the logged x, y, scaled from the display's
  size to the recording's. Write the click it came from in the key's `why`.
- **The punch-in stays a cut** (section 7) and stays under `punchInMax`. If the window must follow the pointer while
  punched in, its centre moves along a smoothed path of the logged positions (an average over about half a second),
  never jumping with every small move, and held still while the pointer rests. `scripts/punch_in.py` does not do
  this yet; until it does, use one still key per click.
- Every placed key is still checked on its frame: a click the log has and the picture does not show (a menu that
  never opened) is no reason for a punch-in.

## 13. Checks on the output

- `punch_in.py` passes (consent, `punchInMax`, ranges, keys); `check_shorts_plan.py` passes for the Short (ranges,
  length range, consent).
- Agree speech loudness per format in `14-shorts/FORMATS.md`. Apply the main skill's section 4 to speech joins.
- Use [render-vertical.md](render-vertical.md), section 12 on both aspects and any second edit. Include
  every punch-in, join and caption at full size and 390 px. Inspect each upscale warning. Check the click
  or speaker stays in view, captions clear the face, screen text reads and no private detail is visible.
