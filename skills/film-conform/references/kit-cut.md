# The adapted kit's `cut` stage

The kit maps each film frame into a take on the song clock. For a few mapped shots in a plate cut,
render just their `--from` and `--to` intervals, inspect them with sound and conform the clips as takes.
For the shot book use film-seedance section 3 and its `references/kit.md`. For maps use film-takes section 6.
The implementation is in film-seedance `scripts/kit/claudia_kit/cut.py` (Claudia kit, MIT, claudia.gallery).

## Running it

Use Python 3 with NumPy, Pillow, FFmpeg and FFprobe. Run from the film root. Set `book` to the book file.

```bash
export PYTHONPATH="$SKILLS/film-seedance/scripts/kit"
python3 -m claudia_kit cut --help
python3 -m claudia_kit cut edl "$book"
python3 -m claudia_kit cut audit "$book"
```

| Command | Options | Does |
|---|---|---|
| `cut edl BOOK` | | Prints the cut list: show spans, shot, kind, take, gaps and overlaps |
| `cut render BOOK OUT.mp4` | `--from S`, `--to S`, `--draft`, `--grain`, `--no-fade` | The film. H.264 CRF 16 (23 and half size with `--draft`), AAC 256k |
| `cut sections BOOK DIR [N ...]` | `--draft`, `--grain` | The film in parts, picture only (`s01.mp4` ...), so a new take re-renders one part |
| `cut join BOOK DIR OUT.mp4` | | The parts joined without re-encoding the picture, with the song (AAC 320k) |
| `cut sheets BOOK FILM.mp4 OUTDIR` | `--film-start S` | One review sheet per shot: eight frames as shown, 4 by 2 |
| `cut flash FILM.mp4` | | A flash screen (see limits below), prints JSON; exit code 1 on a failure. Needs no book |
| `cut audit BOOK` | | Faults in the cut list (below) |

Times are **seconds of song time**, not frames: the kit's clock is the song. The frame rate is the book's
`fps` (default 24) and the size is the book's `size`, else 1920x1080 (1080x1920 when the default aspect ratio
is 9:16).

## The book's edit keys

| Key | Meaning |
|---|---|
| `picks {"S01": 2}` | which take of a shot is used |
| `nudge {"S01": 0.04}` | seconds added to clip time |
| `knots {"S01": [[song, clip], ...]}` | a hand map in place of the measured one between its first and last song times |
| `crop {"S01": [x, y, w, h]}` | in the take's pixels |
| `sections [[0, 62.5], ...]` | the parts for `cut sections`; without it, cuts at shot boundaries about every 45 s |
| per shot `dissolve` | frames of dissolve from the shot before |
| per shot `blend` | mix neighbouring frames where the map slows a take, so a slow push does not judder |

## Rules built into the renderer

- **A take's first two frames are never shown.** The first is the input still, sharper than what follows, and
  it pops. This applies to any image-to-video take: in the selects file, start `inFrame` at 2 or later unless
  the pop is wanted.
- **A take of another shape fills the frame and is cropped, never stretched** (a 480p model returned 736x400);
  a `crop` in the book decides instead.
- The kit applies gain toward -14 LUFS with a -1 dBFS sample peak limit. It reports a result below
  -16 LUFS. Use [Sound](export.md#sound) for the decision on a peak-limited master.
- It writes a frame cache (`build/framecache/`, each take decoded once at film size) and `build/loudness.json`.
  Both are scratch: keep the book's `build/` folder on disk.

## `cut audit`: what it flags

- a take that holds at a shot's head or tail (the map asks for frames before the take starts or after it ends);
- one take used in two shots;
- a map bent more than 0.3 away from 1x over half a second ("set blend, or look at it");
- a take that is not the film's shape;
- black before the first shot or after the last;
- gaps and overlaps between shots.

Run the audit before each review render. For a plate cut check durations and speeds with the
film-conform section 3 commands and inspect holds in motion.

## `cut flash`

The kit samples any film at 96×54 and 24 fps. It looks for pairs of opposing linear luminance
changes of at least 10%, with the darker state below 0.8, over at least a quarter of the image.
More than three in a one-second window fails this screen. It is a heuristic and cannot establish
compliance. Report times and counts to the director and review the actual sequence.

## Output safety

The kit render, sections and join paths use `ffmpeg -y`. Give them new names and a fresh directory,
including for section files. Freeze the book and record the inputs with the cut under film-conform
section 6. An in-place encode can overwrite all names of a hard-linked file.

The original sheet command failed on FFmpeg n9.1 in November 2026. The adapted version uses
`-fps_mode passthrough` for numbered frames.
