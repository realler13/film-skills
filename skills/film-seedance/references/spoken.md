# A spoken line run as a sung line

**Status: untested.** No spoken take was generated in either film. The method below is the sung method applied to
speech: nothing in it depends on the voice being sung, and the kit only needs a clean voice file and a list of
lines. The mechanics were run here on a synthetic voice file (timing, window, prompt, lint);
no model has seen the spoken wording. Run **one** take and review it before planning a film around this.

Contents: [When this is the right tool](#when-this-is-the-right-tool) · [Rules for real people](#rules-for-real-people) ·
[The voice file](#the-voice-file) · [With the kit](#with-the-kit) · [Without the kit](#without-the-kit) ·
[What to expect](#what-to-expect) · [What to do instead](#what-to-do-instead)

## When this is the right tool

A generated or consented on-screen figure says a line whose audio already exists: a fictional narrator, a host
character, a reconstruction in which a consenting person's recorded words are spoken by a clearly labelled stand-in.

It is the wrong tool for a real interview. If the person was filmed, use the footage. If only their audio exists, the
honest options are the audio over archive, photographs moved in code, or graphics (film-motion, film-text), not a
generated face.

## Rules for real people

- **No likeness of a real person without their consent**: face, body or voice, as a first frame, a reference sheet or
  an audio window. Consent should be written, specific to this use and revocable before release. For someone who has
  died, ask the estate and say so.
- **A real person's recorded voice on a generated face is a reconstruction.** Label it on screen while it plays
  (for example "Reconstruction · AI-generated picture, original audio") and again in the credits (film-text).
- **Never present it as archive.** No period grain, date stamps or channel marks on a generated speaking shot.
- **Keep generated characters clearly fictional or consented.** Do not give an invented speaker a real person's name.
- **Never put words in a real person's mouth**: the window holds only what they said, in the order they said it. Do
  not gate a sentence so that its meaning changes.
- **Put every real name in the book's `lint.names`** so no prompt carries one, and never route around a provider's
  refusal.
- Record the shot's provenance in the shot data (film-director) so the label cannot be left off.

## The voice file

The voice alone: a clean recording, or the dialogue stem of a mix (film-takes for separation). Music or room tone
under the voice is what the model will try to copy. Check its level first; `scripts/cut_window.py` refuses a silent
file.

## With the kit

In the book: `"delivery": "spoken"` (or on single shots), `"pronouns"`, and `audio.lead` set to the voice file. The
lines file is the transcript, one sentence or clause a line, exactly as spoken. No song is needed:

```sh
kit songmap phrases BOOK
kit songmap lines BOOK          # read the table; speech pauses are long, so check every edge with `songmap prof`
kit shotbook build BOOK
kit shotbook lint BOOK
kit shotbook show BOOK N1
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

Cut the window by hand and fill `templates/seedance-sung.md` with `says` for `sings`:

```sh
python3 scripts/cut_window.py 04-archive/<source-id>/media/interview-voice.wav 09-takes/seedance/media/N1-vocal-window.wav \
    --start 12.40 --end 17.85 --mp3 --json
```

## What to expect

These are predictions from the sung takes, not results:

- The 4 to 15 s range holds: split a long answer at its pauses, one take a sentence, and cut between takes on a
  cutaway.
- Speech is faster than singing (about 3.3 syllables a second against 2.9, measured on one generated song), and fast
  singing was given one line a take: prefer one sentence a take.
- The consonant check (lips shut on b, m and p) applies to English speech as it does to song.
- "A smile in the eyes" is a singing direction. For speech the default manner in this copy is "calm and natural";
  choose one mood on purpose.
- A take that re-voices the line instead of copying it will show as a sync cost above about 0.2. The take's own sound
  is thrown away either way: the original recording is laid back over.

## What to do instead

If the first take fails: a model made for talking heads from one image and an audio file (the higgsfield-generate
skill lists what the account has), or no mouth at all: the voice over a silent take of the figure listening, turned
away or at work, with the words in captions.
