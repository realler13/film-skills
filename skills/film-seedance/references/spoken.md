# A spoken line run as a sung line

The November 2026 synthetic exercise tested timing, window, prompt and lint. A generated spoken
performance remains unverified. Get one approved test before planning a film around this.

## When this is the right tool

A generated or consented on-screen figure says a line whose audio already exists: a fictional narrator, a host
character, a reconstruction in which a consenting person's recorded words are spoken by a clearly labelled stand-in.

It is the wrong tool for a real interview. If the person was filmed, use the footage. If only their audio exists, the
honest options are the audio over archive, photographs moved in code, or graphics (film-motion, film-text), not a
generated face.

## Rules for real people

Use `film-director` section 6 for consent, provenance and reconstruction and `film-text`
section 6 for labels. A generated face can make original words look like filmed evidence.
Keep the exact words in order and never trim a gate so the meaning changes. Put real names
in `lint.names` and keep them out of prompts. Preserve the unedited recording.

## The voice file

The voice alone: a clean recording, or the dialogue stem of a mix (film-takes for separation). Music or room tone
under the voice is what the model will try to copy. Check its level first; `scripts/cut_window.py` refuses a silent
file.

## With the kit

In the book: `"delivery": "spoken"` (or on single shots), `"pronouns"`, and `audio.lead` set to the voice file. The
lines file is the transcript, one sentence or clause a line, exactly as spoken. Use the setup in `kit.md`. A voice-only book needs no song.

```sh
python3 -m claudia_kit songmap phrases "$BOOK"
python3 -m claudia_kit songmap lines "$BOOK"          # read the table; speech pauses are long, so check every edge with `songmap prof`
python3 -m claudia_kit shotbook build "$BOOK"
python3 -m claudia_kit shotbook lint "$BOOK"
python3 -m claudia_kit shotbook show "$BOOK" N1
```

Shots stay `"kind": "sung"`: the kind means "performs lines from the audio". The prompt then reads:

```
【Audio Policy】 The soundtrack is @Audio1 itself, copied sample for sample with the same timing, pitch and level; do not re-voice or re-generate it, and add no music, other voices or sound effects.
【Generation Goal】 @Image1 speaks @Audio1: <goal>. His manner is calm and natural.
...
1-6s: in @Audio1 he says "<the exact words>"; his lips form each of those words when it sounds in @Audio1; <action>.
```

The lines file must hold **every** line in the recording, in order: the table matches lines to voiced phrases in
sequence, and a missing line shifts every time after it (seen in the synthetic run: one line listed against a
longer recording was timed across about three of its lines, and lint then refused the 17 s window).

## Without the kit

Set `voice` to the clean recording. Cut the window by hand and fill `templates/seedance-sung.md`
with the spoken substitutions listed there (`says`, `speaks`, `re-voice`):

```sh
python3 "$S/cut_window.py" "$voice" 09-takes/seedance/media/N1-vocal-window.wav \
    --start 12.40 --end 17.85 --mp3 --json
```

## What to expect

These are predictions from the sung takes, not results:

- For the November 2026 kit range of 4 to 15 s, split a long answer at its pauses, one take a sentence, and cut between takes on a
  cutaway.
- Speech is faster than singing (about 3.3 syllables a second against 2.9, measured on one generated song), and fast
  singing was given one line a take: prefer one sentence a take.
- The consonant check (lips shut on b, m and p) applies to English speech as it does to song.
- "A smile in the eyes" is a singing direction. For speech the default manner in this copy is "calm and natural";
  choose one mood on purpose.
- A take that re-voices the line instead of copying it may show a sync cost above about 0.2. The take's own sound
  is thrown away either way: the original recording is laid back over.

## What to do instead

If the first trial fails, ask the director about a cutaway. Recommend the original recording
over the figure listening, turned away or at work, with captions. A talking portrait would
require a new method decision and its own approval.
