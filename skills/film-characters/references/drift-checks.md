# Drift checks

Compare sheets to the written canon, then stills to the approved sheets, takes to their planned
inputs and cuts to neighbouring shots. Open full-size originals. A contact sheet at 230 px once
hid a third arm. Inspect early, middle and late frames and the motion between them. A fast zoom
can change a face for only a few frames.

## The still checklist

1. Compare face shape, age, skin and eyes. Reject a face that no longer reads clearly adult.
   Compare expression and mouth with the planned action. A parted mouth in a silent start
   once produced visible teeth throughout the take.
2. Check each visible mark once. In a front view the character's right is the viewer's left.
   In profile check the camera-facing side. Follow the actual reflection in a mirror.
3. Compare the complete wardrobe, including shoes, fastenings, accessory count and accent colour.
   Check shoulder, elbow, hand and prop proportions using `scale.md`. Confirm the number of figures.
4. Review the face size below and the shot's own exclusions. A bold pose alone is no reason to
   reject it. Check actual anatomy, contact, corners, lettering, room and camera with
   `film-stills/references/checks.md`, “Full-size inspection”.

## Face size

Mark the two outer eye corners at native resolution with a cursor or a grid copy
(`film-books/references/sheets.md`, “The tools”). Record x from the left and y from the top.
Run from the film root, supplying real coordinates.

```bash
eyes="$SKILLS/film-characters/scripts/eye_distance.py"
python3 "$eyes" 08-frames/out/current/S050-start.png:702,318,801,320
python3 "$eyes" --size 1664x936 --target 1280x720 612,300,712,302
python3 "$eyes" --csv 08-frames/reviews/eyes.csv --json 08-frames/reviews/eyes.json
```

- CSV columns are `file,x1,y1,x2,y2`. Use `--size` for known dimensions without opening an image.
  The script reads PNG, JPEG, GIF and WebP headers and falls back to ffprobe for other formats.
- It scales by width and compares the result with `--floor 75 --floor-width 1280` by default.
  That works out to 112.5 px at width 1920. A new target alone scales both numbers equally.
  Remeasure after cropping if the aspect differs. Check tilted heads or misread points at 8° or more.
- Exit 1 means at least one SMALL result. Exit 2 means invalid input. Use `--json -` for JSON alone
  on standard output. The report gives the enlargement needed. Use the shot's measured floor and keep a log of which framings held.
- In November 2026, two rounds at about 38 px between the eyes at 1280 wide lost the face.
  Starting the walk face-on from mid-thigh up held. Some sung shots changed modes too, so the
  floor is a working test from film 2. Mark small and large faces in the edit. Use a closer source
  for recognition and avoid relying on a turn back to camera.

## Lineups

Use `scripts/face_lineup.py` with Python 3 and Pillow or ImageMagick 7 (`magick`). Video frames also need ffmpeg.
Supply the boxes yourself. Detectors missed profiles and small faces, leaving gaps that looked like
clean passes. Compare the count to the expected coverage.

```bash
lineup="$SKILLS/film-characters/scripts/face_lineup.py"
python3 "$lineup" -o 09-takes/out/lineups/C01-faces.jpg --ref 07-sheets/out/cast/C01.png:40,60,700,700 \
  --pad 0.45 08-frames/out/current/S050-start.png:800,140,160,160 \
  09-takes/flow/out/S050-t01.mp4@0.5:600,110,230,230 09-takes/flow/out/S050-t01.mp4@6:580,100,240,240
python3 "$lineup" -o 09-takes/out/lineups/C01-walks.jpg --tile 240x400 --cols 9 \
  --manifest 09-takes/reviews/C01-walks.json
```

Use `FILE[@SECONDS][:x,y,w,h]`, or a JSON list such as
`[{"file":"../flow/out/S050-t01.mp4","box":[400,60,300,640],"time":0.5,"label":"S050 start"}]`.
Manifest paths resolve from the manifest folder. Put the approved view first with `--ref`.
Padding grows a tight box to include the hair. Compare square face tiles for identity and age,
then tall whole figures for silhouette, garments, build and height relative to a door or prop.

## What slips in motion

| Symptom | Response |
|---|---|
| First sign of a younger face after a crash zoom | Reject the drift. Check the clean range before it. Avoid that fast move in any replacement. |
| Vanishing streak, duplicate microphone or second figure | Exclude those seconds. Check counts in the source and use “Only one <role description> appears.” |
| Clothes change or lettering appears | Check for a competing reference. Keep the exact wardrobe clause and exclude print, labels and badges. |
| Cut to a different room | Request one continuous shot in the fixed set. Check the planned wall and window ingredients. |
| A turn or whole-frame redraw loses the face | Inspect the start size and reference role in `methods-compared.md`, “Choose by shot”. |
| Figures freeze in a moving crowd | Compare individual regions over time with the blocking plan. Check which stillness is intentional. |

## Repair and report

Lead with the verdict. Cite shot ID, file, frame or time, difference from the reference, lineup tile
and tested remedy. Use `film-takes` sections 2 to 4 for clean seconds, reuse and replacement decisions.
When the source is wrong, request a one-change card with a keep-list and inspect every dependent
shot again. See `film-stills/references/edits.md` sections 4 and 5. Identity drift in a take is fixed in the first frame, not in the
prompt (film 4: a new start frame with the face larger). A painted video frame cannot fix a
source fault. Do not paste mouths onto finished takes or repair individual frames by hand.
