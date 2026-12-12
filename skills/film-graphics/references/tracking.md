# Tracking: boxes, points and quads

Contents: 1 what a track is · 2 the base frames · 3 the box tracker · 4 the repeated-frame rule · 5 points ·
6 quads · 7 precise per-shot tracks · 7a lettered props · 8 events · 9 checking a track · 10 validity.

## 1. What a track is

A JSON file of coordinates in plate pixels, **one sample per frame with no gaps**, written by a tool, carrying a
note that says what was measured and the command that makes it again. Shape: `../templates/track.schema.json`.
A track is never typed or edited by hand (except to delete it). Layers read it; nothing is tracked at render time.

| Kind | Per frame | Used for |
|---|---|---|
| Box | `[x, y, w, h]`, top-left and size | a label or bracket on an object, a face box that words must avoid |
| Point | `[x, y]`, or the centre of a small box | a tag's anchor, a fingertip, a contact |
| Quad | `[x0,y0, x1,y1, x2,y2, x3,y3]`: top-left, top-right, bottom-right, bottom-left as seen | drawing on, or replacing, a screen or any flat surface |

## 2. The base frames

Track on the **delivered picture**, not on a plate or a raw take: the base film may be reframed or shifted
relative to its plates.

```bash
mkdir -p 11-cut/out/base-v01-frames     # git-ignored; film 1: about 500 MB for 5,847 frames at 1280x720
ffmpeg -i 11-cut/out/my-film-base-v01.mp4 -start_number 0 -fps_mode passthrough -q:v 3 11-cut/out/base-v01-frames/f%05d.jpg
export BASE_FRAMES=11-cut/out/base-v01-frames
```

Make the folder again whenever the edit changes (`film-conform`'s `base_frames.sh` writes the same names, counts
the files against the film and records the film's hash beside them). `scripts/sheet.sh A B STEP
OUT.jpg` reads a shot; `scripts/grid.sh F OUT.jpg [X Y W H ...]` draws one frame with a labelled pixel grid and
any boxes you give it, which is how key boxes are read and checked before tracking.

## 3. The box tracker

```
uv run --script scripts/track.py ID --frames DIR --in F0 --out F1 --key F:x,y,w,h [--key ...]
    [--mode flow|lerp] [--smooth 7] [--repeat-threshold 1.0] [--colour vivid|mean]
    [--event NAME=F[,F...]] [--note TEXT] [--outdir DIR] [--debug DIR]
```

- `F1` is exclusive. Boxes are in the pixels of the frames in `DIR`.
- **Keys.** The track is pinned to every key. Between two keys it blends a forward track from the earlier key
  with a backward track from the later one; before the first key and after the last, one track runs alone. The
  smoothing (`--smooth`, default 7 distinct frames) runs afterwards, so a box can end a fraction of a pixel off
  its key, and more where the motion between keys is erratic (2 px on a synthetic test with nothing trackable in
  the box). With `--smooth 0`, and in `retrim.py`'s rebuilds, the keys are exact.
- Per step: good features inside the box, pyramidal Lucas-Kanade forward and back (a point that does not come back
  to where it started is dropped), then a similarity transform fitted with RANSAC; with few points the box moves
  by the median shift and keeps its size.
- `--mode lerp` only joins the keys. `--smooth` is the window over distinct frames (0 is off).
- `--colour` reads the colour inside the box on each frame, for a live readout.
- What it prints tells you whether to trust it: the forward and backward disagreement between keys as a fraction
  of the box (under 0.15 is solid; over 0.4 add a key), the feature points per step (under 8 means the box held or
  slid), a warning about a cut inside the range, and how many frames the box leaves the picture.
- `--debug DIR` writes `ID-sheet.jpg` and `ID-crops.jpg` (section 9).
- `scripts/retrim.py ID --frames DIR --tracks DIR --bottom Y` (or `--top`, `--left`, `--right`) cuts a box off at
  a line, when it runs under words or a band of the layout, by re-running the tracker in lerp mode from keys taken
  every third frame. The file stays tool output.

Checked when this skill was written: on 49 frames of film 1's delivered picture, a lerp rebuild from a shipped
track's own keys gave that track's boxes exactly, and a three-key flow track held a car wheel through a 464 px
move with a forward and backward disagreement of 0.07.

## 4. The repeated-frame rule

Learned on every tracked shot of film 1: takes generated at 24 fps and conformed to 30 fps by frame repetition
repeat every fifth frame, counted from each internal cut. **A correct track holds still on the repeats. Do not
smooth them away.** The tracker finds repeats itself (a frame where nothing anywhere in the picture moved by more
than a threshold), gives a repeat the sample of the frame it repeats, and smooths over distinct frames only. A
later upscale is checked for the same thing: repeats must still be near-copies (`film-finish`).
Footage at the film's own frame rate has no repeats and the rule costs nothing (film 2: native 24 fps).

## 5. Points

Track a small box around the point and use the box's centre, or the tag's `anchor` inside a larger box. For a
contact or a click, read the event frame off the speed of the box, or off the debug sheets, and store it as an
event (section 8).

## 6. Quads (a screen, a panel, a ground plane)

Not packaged as a script here: film 2's quad tracker is about a thousand lines fitted to that film's files. The
method, for whoever builds one:

1. **Keys** of four corners, read off a pixel grid, in a stated order (top-left, top-right, bottom-right,
   bottom-left as seen). Corners may lie outside the picture.
2. **Snap** each side of a key onto the strongest straight edge within a few pixels (the bezel) and move the
   corners to the sides' intersections, so a key read by eye to a few pixels lands on the edge to a tenth of one.
   Fit each side robustly, so a notch, a crack or a reflection does not tilt it.
3. **Register** consecutive frames with ECC as a homography, coarse to fine, over the surface region; for a screen
   whose picture changes, register a ring outside it instead. Keep skin-coloured pixels and listed rectangles out
   of the registration.
4. **Chains forward and backward from every key, blended between keys**, so the track passes exactly through every
   key. A frame only one chain reads is taken from that chain; a frame neither reads (a bloom, a hand) is
   interpolated and listed in the track's quality record.
5. **Reject** a registration whose corners land further than a limit from where the chain's own motion predicts.
6. **A still surface gets one quad on every frame**, written only after measuring that no corner moves more than a
   threshold. A surface another tool measured on every frame is joined from its keys without registration.
7. **Measure what the insert needs** from the same pass: edge blur, the screen's glow and peak colour, a bloom's
   gain per frame, the plate's grain. A drawn screen that ignores these looks pasted on.
8. Things in front of the surface need **mattes** (a finger over a screen), baked per frame from the track. Film
   2's worst defect was a matte that missed the lit underside of a finger by 15 to 20 px: check mattes in motion,
   not only on stills.

Film 1 replaced laptop screens another way: hand-surveyed corner keys, the drawn screen projected and baked into
the plate by the picture pipeline. Baked graphics then do not change when the code they came from changes;
prefer the overlay.

## 7. Precise per-shot tracks (film 1's three "catches")

Where one mark must sit on an edge to within a pixel, a general tracker is not enough. The method that carried
over:

1. Write the plate as stills, one per shot-local frame.
2. A coarse motion model (a chain of ECC homographies, or flow fitted with a similarity transform) predicts where
   to look. It drifts, so it only carries the search windows.
3. The outline itself is then measured on every distinct frame, sub-pixel (the half-height point of an edge's
   profile at 8 or 9 stations per side), so nothing accumulates.
4. Position as measured; size low-passed across distinct frames (Savitzky-Golay over 9 frames).
5. Seeds (an anchor frame, an outline on it, first-move guesses) are read by eye from an enlarged crop with a pixel
   grid. They belong to that plate: a new take needs new seeds, and a take that looks different needs the edge
   reader looked at again, not only new seeds.

## 7a. Lettered props (film 4)

Takes leave props blank (labels, displays, cards, price tags), and the graphics pass letters them. Film 4 lettered
every visible cassette, rack spine, deck display, lid label, card and price across the film.

- **An inventory, one row per visible prop per shot**: what it gets, which tracker, which matte, and a second table
  of props that are visible but not lettered, each with its reason (a label that never faces the lens needs another
  take or a hand rotoscope). A blank-looking prop left blank draws a note ("this pink is for something to be
  written there or?"): give it a purpose or a label. What it says is the continuity bible's (`film-characters`).
- **Trackers by kind.** A prop that sits still rides its shot's measured motion (an ECC affine on a region nothing
  crosses; a frame whose correlation falls under 0.8 keeps its neighbour's motion). A prop in a hand gets its own
  tracker with skin masked. Measure the whole label on every frame: a template match slid by up to 10 px. The bar
  is no slide over 1 px.
- **Rendered alone, then matted back**: the props layer is rendered on its own and laid into the base keeping in
  front whatever differs from the prop's reference frame or is skin. A prop mostly covered (a display behind a
  passing jacket) is gated off: a readout drawn through a jacket was a blocker.
- **Lettering fits a measured band** inside the label, in short forms if needed: words cut to "SLOP '8" at the
  label's edge were a fault.
- **One artwork per prop per track**: the label never changes inside a shot ("the VHS label changes within the one
  shot; not good"). Re-running a tracker moved hand-held tracks by 4 to 7 px; keep a reviewed track unless its prop
  changed.
- After a props-only render, check that every live prop has ink on every frame.

## 8. Events

A track carries the event frames its component reads (`firstFrame`, `exitFrame`, `contact`, `lift`), given with
`--event NAME=F`. Retiming a gesture is then a data change. Events are read off the picture; frames fixed by the
music stay in the layer's data (`references/spec-outline.md`, section 3).

## 9. Checking a track

- **By eye, enlarged.** `--debug` gives the box drawn on the frames and the box's contents frame after frame; a
  good track holds the target still in every crop. For a precise track draw the box over the plate at three times
  size (one pixel of error shows as three) and the corners at eight times. State acceptance in words: "the box
  sits on the outer edge of the rim within about a pixel on every frame, and does not move on repeat frames".
- **By number.** The wobble of the box centre against an independent motion estimate: 0.12 px rms in x and
  0.05 px in y for film 1's best track. Cross-check against a second method where one exists (template matching).
- **By rebuild.** With fixed versions (and a fixed RANSAC seed where one is used) the tool is deterministic:
  rebuild and `diff`. Film 2 used this as its regression test after a tracker fix: 22 of 24 tracks came out
  identical. Other versions may change last digits, so check before keeping a rebuilt file.
- **Then the gesture itself**: stills of the dev bench over the delivered picture, then a short preview clip.
- A rebuild is not finished until someone has looked at the sheets.

## 10. Validity

A track is keyed to one picture. `track.py` records `plate`, the SHA-256 of the frame files it read, and
`scripts/check_tracks.mjs --frames=DIR` recomputes it: a re-conformed, retimed or re-cut shot fails until it is
tracked again. (The hash is over the JPEG files, so a frames folder re-made with another ffmpeg version can also
fail it; film 2 hashed the decoded video frames instead, which only changes when the picture does.) Tracks made on
a base film stay valid over its upscale only if the upscale is proved not to have moved the picture. Keep a
re-track list in the handoff file for every shot that is being re-cut.
