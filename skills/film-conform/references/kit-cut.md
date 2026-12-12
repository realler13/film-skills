# The adapted kit's `cut` stage

The plates-and-shots pipeline in this skill suits a film whose shots are fixed ranges filled by trimmed takes.
A lip-synced music video made the claudia.gallery way is cut differently: every take is laid on the song along
its own **sync map**, and each film frame is the take's frame at the mapped time. The kit's `cut` stage does
that. It lives in the **film-seedance** skill (`scripts/kit/`, adapted from the Claudia kit, MIT,
claudia.gallery), which also owns the shot book it reads; the sync maps come from the measurements in
**film-takes**.

The commands below are described from the kit's own help text and source and from a demo run recorded in the
research for these skills; they were not run again on a film while writing this file.

## Running it

From the kit folder (or with it on `PYTHONPATH`): `python3 -m claudia_kit cut <command> ...`. It needs Python
3.10 or newer, numpy, ffmpeg and ffprobe; rendering also needs Pillow. Where the system Python has no numpy:

```
cd <film-seedance>/scripts/kit
uv run --no-project --python 3.13 --with numpy --with pillow python -m claudia_kit cut --help
```

| Command | Options | Does |
|---|---|---|
| `cut edl BOOK` | | Prints the cut list: show spans, shot, kind, take, gaps and overlaps |
| `cut render BOOK OUT.mp4` | `--from S`, `--to S`, `--draft`, `--grain`, `--no-fade` | The film. H.264 CRF 16 (23 and half size with `--draft`), AAC 256k |
| `cut sections BOOK DIR [N ...]` | `--draft`, `--grain` | The film in parts, picture only (`s01.mp4` ...), so a new take re-renders one part |
| `cut join BOOK DIR OUT.mp4` | | The parts joined without re-encoding the picture, with the song (AAC 320k) |
| `cut sheets BOOK FILM.mp4 OUTDIR` | `--film-start S` | One review sheet per shot: eight frames as shown, 4 by 2 |
| `cut flash FILM.mp4` | | The photosensitivity check; prints JSON; exit code 1 on a failure. Needs no book |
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
- **The song goes over with one plain gain toward -14 LUFS**, measured with ffmpeg's `ebur128`, the peak kept
  under -1 dBFS, nothing else. If the result sits below -16 LUFS the renderer says the song's peak stopped the
  gain: master the song louder before the cut, or keep it if it sounds right.
- It writes a frame cache (`build/framecache/`, each take decoded once at film size) and `build/loudness.json`.
  Both are scratch: keep the book's `build/` folder on disk.

## `cut audit`: what it flags

- a take that holds at a shot's head or tail (the map asks for frames before the take starts or after it ends);
- one take used in two shots;
- a map bent more than 0.3 away from 1x over half a second ("set blend, or look at it");
- a take that is not the film's shape;
- black before the first shot or after the last;
- gaps and overlaps between shots.

A plates cut can have the same faults under other names: frames held at a shot's end, a take reused, a hard
retime (`conform_take.py --dry-run` prints each segment's speed), the wrong shape, a gap (`check_plate.py`).
Run the audit before any kit render that someone will watch.

## `cut flash`

After WCAG 2.3.1's general flash threshold. The film is read at 96x54 and 24 fps in linear relative luminance;
a flash is a pair of opposing changes of at least 10% of the range, with the darker state under 0.8, over at
least a quarter of the frame; any one-second window with more than three fails. It prints the failing times.
Shipping a film that fails is the director's decision, taken knowing the time and the count. It reads any film
file, so it works on a cut from `render_cut.py` too.

## When to use which cut

| Situation | Use |
|---|---|
| shots are fixed ranges; takes are trimmed, cropped and sometimes retimed | `conform_take.py` and `render_cut.py` |
| archive, interview and photograph material with exact in and out points | `conform_take.py` and `render_cut.py` |
| most shots are sung or spoken takes placed by a measured map with bends | the kit's `cut` |
| a plates film with a few mapped shots | render those shots to clips with the kit (`cut render --from --to`, picture checked by eye), then conform the clips as takes |

Whichever cut is used, section 6 of the skill applies to its outputs: a new name per render, nothing written
into an existing media file, and a record of what the film was made from. The kit's `cut render`, `cut sections` and `cut join` run
`ffmpeg -y` straight onto the path they are given and keep no cut record. Given an existing name they write
into it, which on a hard-linked file rewrites every name (`references/safe-writes.md`). So: a new name each
time, never the name of a film someone has watched, and a checkpoint of `book.json` noted beside the film.

## A defect fixed in the adapted copy

The original kit's `cut sheets` passed `-vsync 0` to ffmpeg, an option removed from recent builds; under ffmpeg
n9.1 it stopped with "Unrecognized option 'vsync'". The adapted copy in **film-seedance** uses
`-fps_mode passthrough`.
