# Bleep and bar: hiding a word in real footage

**(untested, Nov 2026)**: no film has used this yet. Try it on one clip first and record the result here.

A teaser or a Short sometimes hides one word a person says on camera (a result, a name, a swear word) to make the
viewer curious. Hiding it takes two things at once: a **bleep** over the word on the sound, and a **black bar** over
the mouth on every frame the word is spoken, because a hidden word can still be lip-read. The bar follows the head,
including its tilt: a bar that stays level while the head turns reads as a sticker, not a cover.

Idea credit: Claire Vo, How I AI, episode of 30 Nov 2026 (a teaser that bleeps the model names and covers the
mouth, with a bar that had to learn to tilt). The method below is ours; none of her text is used.

Contents: 1 when · 2 the data · 3 word times · 4 tracking the mouth · 5 drawing the bar · 6 the bleep · 7 the check ·
8 review.

## 1. When it may be used

- **Only on footage the director owns or has written permission for**: his own recording, or a clip whose
  permission is written down (`footage.owner` `director` or `written-permission`; the checker fails anything else).
  Never on a real person's archive clip without that permission, and never to make a real person seem to say something they did not
  ([real-people.md](real-people.md)).
- It belongs to the real-footage branch of `film-shorts` (the director talking to camera) and to teasers. It is a
  graphics layer and an audio edit; the cut itself (which words, which range) is `film-shorts`'.
- Generated footage of a generated character has no lips to read worth hiding; use a different gag there.

## 2. The data

One hand file, `src/vfx/data/hide.json` (any name), one row per hidden word. Times are seconds of the piece's own
sound, frame 0 = sample 0, so the frames follow from the times and are never typed.

```json
{
  "fps": 30,
  "pad": 0.08,
  "footage": {"owner": "director", "note": "the director's own recording, <date>"},
  "words": [
    {"id": "HW01", "word": "<the hidden word>", "start": 12.34, "end": 12.71,
     "bleep": [12.26, 12.79],
     "bar": {"left": "hw01-mouth-l", "right": "hw01-mouth-r"}}
  ]
}
```

- `pad` is seconds added on each side of the word for both the bleep and the bar. 0.08 s is a starting value, not a
  measured one: the director's preferred padding and bleep sound are not recorded.
- The bar and the bleep read the same row, so they cannot disagree about which word is hidden.

## 3. Word times

Word onsets come from the audio, never from a transcript's times: `film-takes` `scripts/word_times.py` on the
voice (a stem, or the recording itself when it is only speech) gives each word's onset measured on the waveform.
A word's end is the next word's onset, or at a pause the point where the level drops, read with
`film-takes` `scripts/stem_level.py`. Read the result against the waveform for each hidden word: a bleep that starts one
syllable late gives the word away.

## 4. Tracking the mouth

A tilted bar is a line through two tracked points, so it needs no new tool. Track two small boxes with
`scripts/track.py` over the word's frames plus the padding (references/tracking.md):

```bash
F="$SCRATCH/clip-v01-frames"  # CLIP is footage with written permission in this example
bash "$SKILLS/film-conform/scripts/base_frames.sh" "$CLIP" "$F"
BASE_FRAMES="$F" bash "$GRAPHICS/scripts/grid.sh" 367 11-cut/motion/out/grid-367.jpg   # read the two corner boxes off a pixel grid
python3 "$GRAPHICS/scripts/track.py" hw01-mouth-l --frames "$F" --in 360 --out 392 \
    --key 367:598,402,14,12 --key 391:602,398,14,12 --outdir src/vfx/data/tracks --debug 11-cut/motion/out/tracks
python3 "$GRAPHICS/scripts/track.py" hw01-mouth-r --frames "$F" --in 360 --out 392 \
    --key 367:676,404,14,12 --key 391:680,396,14,12 --outdir src/vfx/data/tracks --debug 11-cut/motion/out/tracks
```

- Track the **mouth corners** when they are visible on every frame. When a hand or a turn hides one, track the
  **two eyes** instead and set the bar below their line by a fixed fraction of the eye distance: the eyes tilt with
  the head and are rarely covered.
- Start each track a few frames before the padded span and end it a few after, so the bar arrives settled.
- Give a key on the first and last frame and wherever the head turns sharply. Look at the `--debug` crops: a good
  track holds the corner still in every crop.
- A recording at one frame rate conformed to another repeats frames; the tracker holds still on them (tracking.md).

## 5. Drawing the bar

The bar is a layer like any other (references/layer-contract.md): a pure function of the frame, timing from data.
For each frame, from the two box centres L and R:

- centre: the midpoint of L and R (for the eyes: that midpoint moved down, at right angles to the line, by the set
  fraction of the eye distance);
- angle: `atan2(R.y - L.y, R.x - L.x)`;
- width: the distance from L to R times a margin (1.6 to 2.0 for the corners, so the lips are covered at their
  widest); height: a fixed share of the width (about 0.45), never less than the open mouth;
- on from the padded start frame to the padded end frame, with no fade: a bar that fades in shows the first
  syllable.

A sketch of the layer, not compiled (shapes from `templates/track.schema.json`; the spans from `templates/spans.tsx`):

```tsx
// MouthBar: one black bar per hidden word, rotated through two tracked points. Draw inside PlateSpace.
const c = (b: number[]) => [b[0] + b[2] / 2, b[1] + b[3] / 2];
export const MouthBar: React.FC<{clock: number; left: Track; right: Track; f0: number; f1: number}> = ({clock, left, right, f0, f1}) => {
  const f = clock + useCurrentFrame();
  if (f < f0 || f >= f1) return null;
  const [lx, ly] = c(left.boxes[f - left.filmIn]);
  const [rx, ry] = c(right.boxes[f - right.filmIn]);
  const w = Math.hypot(rx - lx, ry - ly) * 1.8, h = w * 0.45;
  const deg = (Math.atan2(ry - ly, rx - lx) * 180) / Math.PI;
  return <div style={{position: 'absolute', left: (lx + rx) / 2 - w / 2, top: (ly + ry) / 2 - h / 2, width: w, height: h,
    background: '#000', transform: `rotate(${deg}deg)`}} />;
};
```

Export it as any overlay (references/export.md). In a vertical cut the bar is drawn in the crop's own pixels after
the punch-in, so the tracks are measured on the frames the cut actually shows (or mapped through the crop).

## 6. The bleep

Mute the voice over the bleep span and lay a tone over the same span, in one ffmpeg pass that leaves the rest of the
sound alone:

```bash
S="between(t,12.26,12.79)"          # one between(t,A,B) per word, joined with +, generated from hide.json
ffmpeg -i in.wav -filter_complex \
  "[0:a]aeval='val(ch)*not($S)':c=same[m];
   aevalsrc='0.25*sin(2*PI*1000*t)*($S)':s=48000:c=stereo[b];
   [m][b]amix=inputs=2:duration=first:normalize=0[o]" -map "[o]" out.wav
```

Use the per-sample filters (`aeval`, `aevalsrc`), not `volume=enable=...`: timeline `enable` is decided once per
audio buffer, so a `volume` mute starts and ends on buffer edges and let part of a syllable through in our test.
Checked on ffmpeg n9.1 on a stereo 48 kHz test tone with two spans: the output keeps the input's length, channels
and rate, the source is exactly zero from the first to the last sample of each span, and the 1 kHz tone is there
only inside them. Set `s` and `c` to the input's rate and layout. Generate `S` from `hide.json`, never type the
times twice. The tone, its level and whether the director
wants a tone or a sound effect are not recorded: ask before the first one ships. The muted mix is a new file beside
the original; the original recording is never overwritten.

## 7. The check

```bash
python3 "$GRAPHICS/scripts/check_hidden_words.py" src/vfx/data/hide.json --tracks src/vfx/data/tracks --report 11-cut/motion/reviews/hide-check.json
```

It fails when a word's bleep does not cover the word plus padding, when either bar track is missing or misses a
frame of the padded span, when the two tracks were measured on different frame sizes, or when the footage owner is
not the director or written permission. It reports the largest tilt per word, so a bar that should tilt and does
not stands out. Put it in the export's `CHECK` line so a cut cannot ship with a word heard or seen.

What it cannot see: whether the bar really covers the lips. Look at it (8).

## 8. Review

- A strip of every frame of each padded span over the delivered picture (references/preview.md, `sheet.sh` with
  `CROP` on the face): the lips never show at the bar's edges, on the first frame or the last.
- The clip played with sound at full size, in every aspect it ships in: the word is neither heard nor readable,
  and the bleep and the bar start and stop together.
- The director approves the hidden words and the gag before the cut is shared (`film-director`).
