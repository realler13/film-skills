# Sheets: contact sheets, strips and grids

Use a sheet to compare frames at a glance and to locate a fault precisely. Watch the relevant movement
as well. A gap between sampled frames can hide a one-frame error.

## Which sheet for which question

| Question | Sheet | Tool |
|---|---|---|
| Do the stills of this round hold together? Same face, same prop, same hand? | a grid of stills, labelled with file names and sizes | `film-stills/scripts/contact_sheet.py` (or `magick montage`, below) |
| What happens in this take? Where does the action start and stop? Does the end freeze? | a strip of one take, frame numbers on every tile | `scripts/take_strip.py` |
| Which part of the take does the cut use? | the same strip with the used frames lit | `take_strip.py --used A-B` |
| What does this shot look like in the cut? | eight frames as shown, 4 by 2 | `take_strip.py FILM --from A --to B --frames 8 --cols 4 --width 640` |
| What happens across this cut point, frame by frame? | consecutive film frames | `scripts/film_sheet.sh A B 1 ...` |
| Does this hand, mouth or screen move correctly? | a strip of one region | `CROP=w:h:x:y film_sheet.sh ...` or `take_strip.py --crop` |
| Where exactly is this object, in pixels? | one frame at full size with a grid | `scripts/grid.sh` |
| Is this box where I think it is? | the grid with the box drawn | `grid.sh F OUT.jpg X Y W H` |

Verdicts on what the sheets show belong to the `film-takes` skill; drift checks on faces to `film-characters`.
`film-takes/scripts/take_sheets.py` builds the per-shot sheets its reviewers read (the still, the shot as cut and a
strip per take in one picture); the tools here are for a single question and for what the director is shown.

## Rules

1. **Tile size is a decision.** A screen of 230 px thumbnails once missed a third arm (Claudia kit, `consistency`
   guide). A sheet is for the overview and for comparing; faces, hands, lettering and corners are judged on single
   frames at full size, 800 px or more across. Defaults here: 320 px for reading motion in a strip, 426 px for film
   frames, 640 px when faces or hands matter. When in doubt, fewer and larger tiles on two sheets.
2. **Every tile carries its frame number**, the clip's own or the film's, zero-based. A number read off a sheet goes
   straight into an in point, a crop key or a note. A sheet without numbers produces notes like "about halfway".
3. **Say which clock the numbers are on.** Clip frames and film frames differ by the shot's start. `take_strip.py
   --offset N` relabels a take's frames as film frames; its heading says "film frames".
4. **Light what is used.** A take is longer than the part in the cut. Dim the rest, so nobody reviews frames the
   viewer never sees, and nobody misses that the used window starts mid-gesture.
5. **Read motion from consecutive frames of one region**, not from eight frames across a whole take. A press, a
   blink, a lip closure or a screen change is three to twelve frames long: step 1, a crop, wide tiles.
6. **Look at first and last.** The first and last used frame of every take, and the frame either side of every
   cut, are where faults sit (a take's first frame is its input still, sharper than what follows; last frames
   freeze or drift).
7. **A new round gets a new sheet name.** `take_strip.py` refuses to replace a sheet without `--force`; an old
   sheet is the record of what the last round looked like.
8. **Sheets are scratch, not source.** In the folder standard (film-project, `references/layout.md`) they go in
   the judged stage's ignored `out/` folder (`09-takes/out/sheets/`, `11-cut/out/sheets/`), never in the folders
   that hold the stills and takes themselves, and stay out of the repository unless a decision was made from one
   (then name it in the review in that stage's `reviews/`).
9. **Read frames one at a time.** A tool that loads a whole film into memory can end the session: one job that held
   25 GB of frames did, on film 2. The tools here stream through ffmpeg. See `film-workflows` for memory caps.

## Base frames: split the delivered picture once

Many tools want any film frame quickly. Split the film once into one JPEG per frame, zero-based:

```bash
export BASE_FRAMES="$scratch/base-frames-v04"
bash "$SKILLS/film-conform/scripts/base_frames.sh" 11-cut/out/film-cut-v4.mp4 "$BASE_FRAMES"
```

Use `film-conform` section 7: a fresh scratch folder on disk per revision, outside the project, with
`base-frames.json` recording the film hash. The commands here run from the film root.

- `-fps_mode passthrough` passes frames with their timestamps (FFmpeg documentation checked 12 Dec 2026).
  Verify the frame count against the delivered file. A November 2026 test on n9.1 reported that the old
  `-vsync 0` spelling failed. Keep that report specific to the tested build.
- Size: about 500 MB for 5,847 frames of 1280×720 (film 1). Put the folder on disk, not in a RAM-backed `/tmp`.
- Split **the delivered picture**, the film the viewer gets, not the plates or a preview render. On film 1 the
  delivered base differed from the editor's preview by a 7 px shift and four reframed shots, and layout judged
  anywhere else was wrong (the `film-graphics` skill).
- Redo the split when the picture changes; name the folder after the cut it came from.

## The tools

### `scripts/take_strip.py`: frames of one clip

```bash
python3 "$BOOKS/scripts/take_strip.py" 09-takes/flow/out/S012-t02.mp4 09-takes/out/sheets/S012-t02.jpg          # 8 frames, one row
python3 "$BOOKS/scripts/take_strip.py" 09-takes/flow/out/S012-t02.mp4 09-takes/out/sheets/S012-used.jpg \
        --every 12 --cols 5 --used 30-126
python3 "$BOOKS/scripts/take_strip.py" 09-takes/seedance/out/S025-t01.mp4 09-takes/out/sheets/S025-mouth.jpg \
        --from 20 --to 44 --every 2 --crop 360:240:460:180 --width 360                  # the mouth, every 2nd frame
python3 "$BOOKS/scripts/take_strip.py" 11-cut/out/film-rough-v4.mp4 11-cut/out/sheets/shot-17.jpg \
        --from 595 --to 644 --frames 8 --cols 4 --width 640
```

Standard library, ffmpeg and ffprobe. Frame numbers are counted, not derived from time, so they are right for a take at any
frame rate. It decodes up to the last frame of the range: for a long film use base frames.

Review strips on film 2 showed every 6th or 12th frame of a take; its per-shot review sheet put the seed still and
seven frames of the shot (labelled with film frames) above a strip of each take the shot used, used frames lit.
Build that with two or three `take_strip.py` calls per shot and stack them (`magick a.jpg b.jpg -append out.jpg`; ImageMagick 7).

### `scripts/film_sheet.sh`: film frames from the base-frames folder

```bash
export BASE_FRAMES="$scratch/base-frames-v04"
bash "$BOOKS/scripts/film_sheet.sh" 595 644 4 11-cut/out/sheets/s17.jpg               # A B STEP OUT [COLS=4] [W=426]
bash "$BOOKS/scripts/film_sheet.sh" 1450 1463 1 11-cut/out/sheets/strip.jpg 7 640     # consecutive frames, large
CROP=480:300:0:380 bash "$BOOKS/scripts/film_sheet.sh" 1451 1464 1 11-cut/out/sheets/press.jpg 7 480
```

`B` is exclusive. It stops with the missing file's name if a frame is not in the folder. `PATTERN` sets another
file pattern, so it also reads a folder of composited preview stills.

### `scripts/grid.sh`: one frame with pixel coordinates

```bash
BASE_FRAMES="$scratch/base-frames-v04" bash "$BOOKS/scripts/grid.sh" 660 11-cut/out/sheets/f660-grid.jpg              # film frame 660, an 80 px grid
BASE_FRAMES="$scratch/base-frames-v04" bash "$BOOKS/scripts/grid.sh" 660 11-cut/out/sheets/f660-box.jpg 412 188 96 120  # with a box X Y W H
GRID=100 bash "$BOOKS/scripts/grid.sh" 08-frames/out/current/S012-start.png 08-frames/out/grids/S012-grid.jpg     # any image file
```

The picture is not scaled, so a coordinate read off it is the frame's own. Used on film 1 before tracking every
label (read the box off the grid, draw it back with the same tool, then hand it to the tracker) and wherever a face
height, a crop or a word position has to be a number.

### A grid of stills without Python packages

```bash
magick montage -label '%f' 08-frames/out/b03/tries/*.png -tile 4x -geometry 640x360+4+4 -background '#101010' \
        -fill '#f0f0f0' 08-frames/out/b03/contact.jpg
```

Labels each tile with its file name. `film-stills/scripts/contact_sheet.py` does more (pixel sizes, a mark on stills
of the wrong aspect ratio, no enlarging) and is the one to use for a round of stills.

## Showing a sheet

- To an agent: give the path; the agent opens the JPEG with its image tool. Tell it the tile size and the clock.
- To the director: put the sheet on a page or send it with the one question it answers. Say what the numbers are.
- A wide strip (eight 640 px tiles) is 5,000 px across: fine for an agent at full size, too wide for a chat. Use
  `--cols 4` for people.
