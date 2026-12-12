# Drift checks

Drift is the character becoming someone else a little at a time. It is caught by looking at pictures at full size
and side by side, on a fixed list, before anything is built on them. The examples come from the Claudia films and
film 2.

## When to check

| Moment | What | Why then |
|---|---|---|
| Sheets made | Every sheet against the canon | Every later image inherits them |
| A still made | The still at full size | A first frame's faults are in every frame of its take |
| A take returned | An early, a middle and a late frame, and the moving take | Faces are redrawn half a second in, on a turn, or after a fast camera move |
| A cut assembled | Lineups across shots | Each shot can pass alone and the film still shows three different people |

## The still checklist

Look at 800 px or more on the long side. A screening on 230 px thumbnails missed a third arm.

1. **The marks**: each present once, on its written side.
2. **An adult face that matches the sheet**: bone structure, skin, eye colour. Reject a rounder, younger face.
3. **The costume as well as the face**: the look's garments exactly; nothing the look does not have; the accent
   colour nowhere else; no lettering, patches, badges or numbers on clothes.
4. **Anatomy**: five fingers, two arms, natural neck and shoulders, one of the character.
5. **No lettering anywhere**, and every corner at full size: a faint made-up caption hid in the corner of four
   picked images.
6. **No drawn border, frame line or rounded corners.** Ask for "the picture fills the whole frame edge to edge".
   "35mm film still" can draw a film frame, which one take turned into a wooden picture frame. A thin border can be
   cropped 3% and scaled back.
7. **Every prop held or resting**, nothing floating; a recurring prop identical to its prop still.
8. **Screens blank.**
9. **Face size** (below).
10. **The shot's own checks** from the shot data.

Do not throw away a bold pose for being bold: reject the unmistakable failures. Once a broken body goes into a video
model the error moves and gets worse.

Film 2's rule for the stills agent: reject and remake, up to three tries, then keep the best and write what is still
wrong in the log.

## Face size

```bash
python3 scripts/eye_distance.py 08-frames/out/current/S220-start.png:702,318,801,320
python3 scripts/eye_distance.py --csv 08-frames/reviews/eyes.csv --json 08-frames/reviews/eyes.json      # file,x1,y1,x2,y2 per line
```

- Give the two **outer eye corners** in pixels of the still as it is on disk.
- The script scales by width to the take's size (`--target`, default 1280x720) and compares with the floor
  (`--floor 75` at `--floor-width 1280`; the floor scales with the target width, so it is 112.5 px at 1920).
- It prints `ok` or `SMALL`, how much larger to frame the face, and a warning when the line between the points
  tilts 8 degrees or more (a tilted head, or misread points) or when the still's aspect differs from the target's.
- Exit status 1 when any face is under the floor, so it can gate a batch.

Where the numbers come from: film 2, takes at 1280x720. About 38 px between the eye corners failed in two rounds
running; a face about 65 px tall was lost by half a second in. The stills were re-framed from mid-thigh up and the
check written as "at least 75 px"; a re-framed walk then held for the whole take, and the sung shots were also moved
to a reference-mode model with the face sheet. So 75 px is a working check from one project and two video models in
November 2026, not a threshold that was tested on its own. Keep your own table of what held and move the floor.

Getting the points: read them at full size. A copy of the frame with a pixel grid (see `film-books`) lets a person
or a model read coordinates; an image viewer that shows the cursor position works too.

## Lineups

```bash
uv run --script scripts/face_lineup.py -o 09-takes/out/lineups/C01-faces.jpg --ref 07-sheets/out/cast/C01.png:40,60,700,700 \
    --pad 0.45 08-frames/out/current/S050-start.png:800,140,160,160 08-frames/out/current/S120-start.png:610,120,220,220 \
    09-takes/flow/out/S120-t01.mp4@0.5:600,110,230,230 09-takes/flow/out/S120-t01.mp4@6:580,100,240,240
uv run --script scripts/face_lineup.py -o 09-takes/out/lineups/C01-walks.jpg --tile 240x400 --cols 9 \
    --manifest 09-takes/reviews/C01-walks.json
```

- An item is `FILE`, `FILE:x,y,w,h`, `FILE@SECONDS` or `FILE@SECONDS:x,y,w,h`. A manifest is a JSON list of
  `{"file", "box", "time", "label"}`; keep it beside the shot data so the lineup can be rebuilt each round.
- `--ref` puts the sheet (or its main portrait) first, marked REF. `--pad 0.45` turns a tight face box into head and
  hair. Labels carry the file name, the time and the box size, so a small face is visible as a number too.
- You supply the boxes. Film 2's scratch tool found faces with a detector; detectors miss profiles and small faces
  and then the missing shots look fine by absence. A box per shot in a file is slower once and reliable after.
- Make two lineups: **faces** (square tiles) and **figures** (tall tiles, the whole body). The figure lineup is what
  showed in film 2 that the walks were not one woman.
- Read a lineup left to right for: face shape and age, eye colour, skin, each mark and its side, hair length, build
  and height against a door or a prop, the garments.

## What slips in motion

Checked take by take in the example films:

| Slip | Seen as | Response |
|---|---|---|
| A mark lost | The streak missing on some looks | Re-roll; say what must stay |
| A second mark | A white streak beside the coloured one, a second microphone tip | Do not use those seconds; re-roll |
| Age | After a crash zoom at about 4.5 s the face came back rounder and younger | Use only the seconds before; avoid the fast move |
| Clothes | A printed fabric in the wrong colour; changed clothes; lettering printed on a chest | Wardrobe text in the video prompt; "no letters, numbers, badges or logos ever appear on it" |
| Mouth | Parted lips and teeth from stills with parted lips | Closed or just-parted lips in the still for a silent shot |
| Set | A cut to another room | "One continuous shot, no cuts"; say the set stays as the first frame |
| A turn to the lens | The face redrawn when the head comes back | Start face-on; attach the sheet |
| Doubling | Two of the character | "Only one <name or description> appears." |
| Whole-shot redraws | A finished shot re-drawn by a video edit lost the face | Give the edit a face reference with its role sentence |

The sentence the first films used to state what must stay (adapt the marks):

> Use the first image as the first frame. This first frame defines her appearance and wardrobe, her pose, the set,
> the light and the camera direction. Keep her identity, face, hair, <marks> and wardrobe exactly as in the first
> image throughout. Only one <character> appears. Natural anatomy: natural neck and shoulders, hands with five
> fingers, no extra or fused fingers, no distorted limbs; normal eyes.

How each video model wants this written belongs to `film-flow` and `film-seedance`.

## Repair: fix the source, not the frame

- **Re-roll** with the same prompt first.
- **A one-change edit** of the still, with an explicit keep-list ("keep her face, hair, <marks>, her clothes, the
  set, the light and the framing exactly"); the prompt shape is in `film-stills`.
- **Put a face back on its sheet** with an image-model edit: the frame first, the sheets after.

  > Keep this photograph exactly as it is: <set, light, clothes, pose>. Change only <the character>'s head and face,
  > to match <the character> in the second and third images. <canon text, word for word>. <side sentences>.

- **Then re-make everything made from that still.** A fix in the still carries into every take made from it; a
  patch in a video frame carries nowhere.
- **Never paint by hand, never patch video frames, never put a generated mouth on a finished take.**
- When a fix is found, change the cause: a clause in the prompt, a sentence in the rules file, the look's text in
  the data. Note it in the stills log.

## Reporting drift

One line per finding, so a reviewer who has not read the prompts can check it: shot id, file, time or frame, what
differs from the sheet in plain words, and the lineup tile it shows in. Verdict shapes and review rounds belong to
`film-takes`.
