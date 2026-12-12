# Clocks: frames, seconds and who counts from where

The convention every film skill follows (`film-conform` has a page of the same name, written from the edit's side;
the two agree). Every timing bug in the two worked films came from two tools disagreeing about one of
the things on this page. Write the convention down once, in the project's `CLAUDE.md`, and repeat it in the `note`
of every data file.

## The convention

**Zero-based frames at the film's frame rate; out points are exclusive.** A span `[in, out)` is on screen on frame
`in` and gone on frame `out`. Its length is `out - in`. Two spans that share a boundary neither overlap nor leave a
gap.

## The clocks of a film

| Clock | What frame 0 is | Who uses it |
|---|---|---|
| **Film frame** | the first frame of the exported film | all text and graphics data, captions, tracks measured on the delivered picture |
| **Sound clock** (song, narration, interview) | the first sample of that recording | the word table, lyric seconds, beat times as first measured |
| **Shot-local frame** | the first frame of one shot's plate | plates, tracks measured on a single plate |

- `film frame = sound frame + offset`, where the offset is the film frame on which the recording's first sample
  falls. Film 1 ("Arch, by the Way", 30 fps): the song starts 57 frames into the film, under an opener. Film 2
  ("Please Approve", 24 fps): film frame N is composition frame N and the sound starts on frame 0.
- `shot-local frame = film frame - the shot's first film frame`.
- Keep one number for each offset, in one data file, and have every tool read it. Film 1 repeated its constants
  (duration, fade length, background colour) across seven files and had to change them in seven places.

## Seconds to frames

Tools that listen (a recogniser, a stem analysis) answer in seconds. The picture is in frames. Three conversions
were used, each for a reason. Pick per purpose, and say which in the data file's note.

| Purpose | Rule | Why |
|---|---|---|
| The first frame a heard thing may show on | `ceil(fps × seconds) + offset` | The first frame at or after the sound. Rounding would show a word up to half a frame before it is sung. Film 1: "a caption starting at `s` first shows on film frame `ceil(30·s) + 57`". |
| A caption file's time stamp for a frame | `floor(frame × 1000 / fps)` milliseconds | A player shows a cue on every frame whose time is at or after the start stamp. Frame 20 at 30 fps is at 0.66666 s; stamped `00:00.667` the cue comes up on frame 21 (measured in mpv and in ffmpeg's burn-in). Cut the millisecond off; never round it up. |
| A window that must contain a sung span | `in` rounds down, `out` rounds up | Film 2's quiet line: the line's window always contains what is sung in it. |

Film 2 also used round-half-up (`floor(seconds × fps + 0.5)`) for display frames and for its caption cues, to match
its picture cut script. That is a valid convention too. What is not valid is two tools in one film using different
ones without saying so: the words then drift a frame against the captions.

Keep measured times **fractional** in the measurement files (`1898.9`, an onset inside frame 1898), and convert to
whole frames only in the file a layer draws from.

## In a Remotion composition

`useCurrentFrame()` means different things depending on where a component is mounted: the film frame at the root,
the sound frame inside a sequence that starts with the sound, the shot-local frame inside a shot's sequence. So:

- Give every layer a `clock` prop: the film frame at which its parent's frame 0 falls (film 1: 57 inside the song
  sequence, 0 at film level).
- Place things with a span helper that takes film frames and the clock (`FilmSpan` in film 1). Inside the span,
  `useCurrentFrame() + span.in` is the film frame again.
- The `film-graphics` skill owns these helpers.

## Shot ranges

- Only a shot's **start** is authoritative; its length is the next start minus its own.
- Text data holds absolute film frames. When a shot moves in the edit, the words, labels and captions do not move
  with it. Either generate the shot map from the edit on every build and have the checks read it (film 2), or
  expect to re-time by hand (film 1's shot map was a snapshot with no generator, which is the lesson).
- A cut list for the text tools is the list of shot starts, plus cuts inside a shot, minus edits where the framing
  carries straight on.

## Frame rates

- Numbers quoted in frames belong to the film they came from. Film 1's phrase timing (snap 3, hold 8, fade 4,
  minimum read 8) is at 30 fps; film 2's reading rules (18 frames, 6 frames a word) are at 24 fps. Convert through
  seconds before reusing one: 8 frames at 30 fps is 0.27 s, which is 6 frames at 24.
- Generated takes often arrive at 24 fps and are conformed to 30. Every fifth frame of such a plate repeats the one
  before; anything tracked to the picture holds still on it (`film-graphics`, `film-conform`).
- A sound file's sample rate must divide by the frame rate for per-frame analysis: 48000 Hz works for 24, 25, 30,
  50 and 60 fps; 44100 Hz does not divide by 24.

## A checklist when words are a frame off

1. Which clock is the number on, and was the offset added exactly once?
2. `ceil`, `floor` or round, and does the other tool use the same?
3. Is the out point exclusive in both tools?
4. Did a shot move after the data was written?
5. Is the picture you are looking at the delivered one, with the same offset and length as the data assumes?
