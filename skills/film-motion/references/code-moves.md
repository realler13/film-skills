# Code moves: push, pull and pan on a still

A code move computes every frame from one picture. Nothing is invented, the result is the same every time, and the
clip can be rebuilt from one line. Use `scripts/photo_move.sh` first; this file explains what it does and how to do
the same in Remotion when ffmpeg is not exact enough.

## Contents

1. A move needs a reason
2. The script
3. The ffmpeg lines underneath
4. Why oversize first
5. Easing and exact frame counts
6. Shape: crop or background
7. The same move in Remotion
8. Keyed pans (film 1's vertical promos)
9. Treating the clip as a take

## 1. A move needs a reason

Good reasons: reveal a detail the narration is about to name; follow a gaze from one face to what it looks at; land
on a face as its name is said; travel down a letter to the quoted line. No reason: hold the still, or cut. Start a
move on a downbeat or the start of a sentence and let it rest before the cut. One move per shot.

Typical sizes: a push of 5 to 15 % over 4 to 6 seconds is felt without being noticed; 30 % is a statement. A pan
needs a zoom above 1 to have somewhere to travel (the script's default is 1.2).

## 2. The script

```bash
scripts/photo_move.sh IMAGE OUT.mp4 --move push|pull|pan-right|pan-left|pan-down|pan-up --frames N \
    [--fps 30] [--size 1920x1080] [--amount 0.15] [--zoom 1.2] [--focus 0.5,0.5] \
    [--ease smooth|linear] [--fit refuse|cover|pad] [--pad-color black] [--oversize 4] [--crf 16]
```

- `push` starts on the whole picture and ends `--amount` closer; `pull` is its reverse.
- `--focus X,Y` (fractions from the top left) is where the close end is centred. The window's centre travels from
  the picture's centre to the focus as the zoom grows, and is kept inside the picture.
- Pans travel the full free range at the fixed `--zoom`. `pan-right` means the window travels left to right.
- The output is silent H.264, written beside its final name and renamed; an existing name is refused.

Tested on ffmpeg n9.1: all six moves, both easings, the three fits, frame counts of 150 at 30 fps and 48 at 24 fps.

## 3. The ffmpeg lines underneath

Push in 15 % over 5 s at 30 fps, centred, 1920x1080 (tested):

```bash
ffmpeg -loop 1 -i photo.png -vf "scale=7680:-2:flags=lanczos,zoompan=z='1+0.15*on/(150-1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=150:s=1920x1080:fps=30,format=yuv420p" -frames:v 150 -c:v libx264 -crf 16 push.mp4
```

Pan left to right at a fixed 1.2x zoom (tested):

```bash
ffmpeg -loop 1 -i photo.png -vf "scale=-2:2160:flags=lanczos,zoompan=z=1.2:x='(iw-iw/zoom)*on/(150-1)':y='(ih-ih/zoom)/2':d=150:s=1920x1080:fps=30,format=yuv420p" -frames:v 150 -c:v libx264 -crf 16 pan.mp4
```

Cross-dissolve two 5 s clips over half a second; the result is 285 frames (150 + 150 - 15) (tested):

```bash
ffmpeg -i a.mp4 -i b.mp4 -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.5:offset=4.5,format=yuv420p" -c:v libx264 -crf 16 join.mp4
```

In `zoompan`, `on` is the output frame number, `zoom` is the current zoom, `iw` and `ih` are the input size, `d` is
the number of frames made from the one input image and `s` is the output size. `s` forces the output shape, so the
input must already have that shape (section 6).

## 4. Why oversize first

`zoompan` places its window on whole source pixels. A slow move on a picture the size of the output therefore
advances in jumps of a pixel, some frames not at all, and the picture stutters. Scaling the picture up first
(`scale=7680:-2` above; `--oversize 4` in the script) makes each jump a fraction of an output pixel.

Measured with the script on ffmpeg n9.1 (a 5 % linear push over 150 frames at 1920x1080, mean absolute change
between neighbouring frames): without oversizing the change per frame ranged from 0.01 to 9.0 levels (spread 2.8);
at four times it ranged from 1.9 to 3.9 (spread 0.5). The move is the same; the steps are even.

Oversizing costs memory and time (a 7680x4320 working picture). Lower `--oversize` for fast moves, where steps are
many pixels anyway.

## 5. Easing and exact frame counts

- `-loop 1` with `-frames:v N` and `d=N` gives exactly N frames. `on/(N-1)` runs from 0 on the first frame to 1 on
  the last.
- Linear progress `p` starts and stops abruptly. The script's `smooth` replaces it with the smoothstep
  `p*p*(3-2*p)`: slow start, slow end, so the camera rests at both cuts.
- Get N from the edit data: the shot's end frame minus its start frame, at the film's frame rate. The script counts
  the frames it rendered and fails on a mismatch, so a clip can go straight into a conform that refuses wrong
  lengths (`film-conform`).

## 6. Shape: crop or background

A portrait photograph in a 16:9 film needs a decision made per photograph, never a default:

- `--fit cover` crops to fill the frame (centred). Good when the subject survives the crop; a `pan-down` or `pan-up`
  over a covered portrait then shows the rest in time.
- `--fit pad` keeps the whole picture on a plain background (`--pad-color`). Honest for documents and for
  photographs whose edges matter.
- A blurred copy of the picture as background is a design choice for `film-graphics`; the script does not make one.

Never stretch. The script refuses a shape mismatch until one of the two is chosen.

## 7. The same move in Remotion

Use Remotion when the move needs sub-pixel precision, a custom easing curve, a path through several positions, or
must run under graphics in the same composition. This component uses only core Remotion (`Img`, `interpolate`,
`Easing`, `useCurrentFrame`, `useVideoConfig`). It is a pattern written for this skill: it type-checks against Remotion 4.0.545 with
React 19 (strict mode) but was not rendered here, so look at a still of the first and last frame before relying on it.

```tsx
import React from 'react';
import {AbsoluteFill, Easing, Img, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';

// A push from the whole picture to `scaleTo`, landing with the point (focusX, focusY) at the centre of the frame.
// focusX and focusY are fractions of the picture from its top left. The picture must have the composition's shape.
export const StillMove: React.FC<{
  src: string;
  scaleFrom?: number;
  scaleTo?: number;
  focusX?: number;
  focusY?: number;
}> = ({src, scaleFrom = 1, scaleTo = 1.15, focusX = 0.5, focusY = 0.5}) => {
  const frame = useCurrentFrame();
  const {durationInFrames, width, height} = useVideoConfig();
  const p = interpolate(frame, [0, durationInFrames - 1], [0, 1], {
    easing: Easing.inOut(Easing.cubic),
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const scale = scaleFrom + (scaleTo - scaleFrom) * p;
  // Move the focus toward the centre as the picture grows, and never show past an edge.
  const limitX = (width * (scale - 1)) / 2;
  const limitY = (height * (scale - 1)) / 2;
  const x = Math.max(-limitX, Math.min(limitX, (0.5 - focusX) * width * scale * p));
  const y = Math.max(-limitY, Math.min(limitY, (0.5 - focusY) * height * scale * p));
  return (
    <AbsoluteFill style={{backgroundColor: 'black', overflow: 'hidden'}}>
      <Img
        src={src}
        style={{width, height, transform: `translate(${x}px, ${y}px) scale(${scale})`, transformOrigin: 'center'}}
      />
    </AbsoluteFill>
  );
};
```

Use a source picture larger than the output (two to four times) so the scaled picture stays sharp, and pass a
`staticFile()` path or an imported asset as `src`.

## 8. Keyed pans (film 1's vertical promos)

Film 1 reframed its 16:9 picture to 9:16 with pans keyed in data, a pattern worth copying for any move that must
follow a subject:

- Each segment has `keys`: a list of `[film frame, centre x of the window in picture pixels]`.
- Between two keys the window eases with a smoothstep; before the first key and after the last it holds.
- The centre is clamped so the window never leaves the picture.
- One key is a still crop. A check script refuses keys out of frame order.

The keys are data people decide on, so they live with the segments in the stage folder: in
`11-cut/edit-decisions.json` for the film, or in `14-shorts/shorts.json` for a Short's pans. A pan is then a
reviewable line of data, and a change is a diff. If the render code reads its own copy, a tool writes it into
`src/vfx/data/` (film-project's layout, section 9); nobody keeps both by hand.

## 9. Treating the clip as a take

A code-move clip enters the edit like any take: it goes in `10-code/out/moves/` under a name that carries the shot
and the picture's source id (`S031-A07-push-v01.mp4`), the shot's segment in `11-cut/edit-decisions.json` points at
it, and the shot's note records the exact command that made it. Film 2's
note for its code push names only the resulting clip, and the command was lost; record it.

## Snow or a tint on blank lit screens

Stills and takes leave every screen blank (plain light). Where real footage goes on the glass it is set in by the
graphics pass (`film-graphics`, `references/screens.md`). Where nothing belongs there, a glowing empty rectangle
still reads as a mistake: a director's note on film 3 was "empty screens at 10, 14, 20, 22 s".

- Draw grey noise ("snow") or a flat tint inside the glass, in code, tracked like any other screen.
- Set its level to the take's own glow, measured on the glass, so the light the screen throws on the room still
  matches what is on it.
- Seed the noise by the film frame, so a re-render gives the same picture and a still matches the film.
- A set that is off in the story stays dark glass: check the story hour and the power (`film-ideation`).
