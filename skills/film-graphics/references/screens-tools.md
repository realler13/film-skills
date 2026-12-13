# The screens tools: setup and file formats

The tools in `scripts/screens/` are film 4's screens pass (cut v3, November 2026), copied with their
algorithms unchanged and their project paths made into options. They set real footage into the blank glass of
generated television sets, with people, hair and props in front kept by a foreground matte. The method and the
order of commands are in `screens.md` (sections 2 to 4 and 10); this page is the setup and the formats.

Version names in the scripts' comments (v3c, v3e, v3i, v3k) and shot ids (K043, K055) are film 4's history of each
rule, kept so the reason stays with the code. Nothing in the code depends on them.

## 1. Setup

- Use `python3` in a prepared Python 3.12 environment. The dependency headers document the
  original environment. Plain Python does not install packages. `qc-report.py` needs only the standard library.
- **ffmpeg** and **ffprobe** on the PATH (the tools decode takes through ffmpeg; `comp-screens.py` reads sizes with ffprobe).
- Packages, as pinned in the headers: `numpy<2.2`, `opencv-python-headless` (image tools); `scipy` (`track-wall.py`);
  `torch==2.5.1`, `torchvision==0.20.1`, `transformers==4.46.3`, `timm==1.0.11`, `kornia==0.7.4`, `einops`,
  `pillow` (`make-mattes.py` only).
- **Model weights** (`make-mattes.py`): BiRefNet by ZhengPeng7 (all five model cards list MIT, checked 12 Dec 2026), downloaded from Hugging Face on the
  first uncached use of each variant. Review the remote model code before enabling a download. Sizes on disk (Dec 2026): `lite` (BiRefNet_lite) 170 MB,
  `general` (BiRefNet) 425 MB, `matting` and `portrait` 845 MB each; `hr-matting` (2048 px square) was not used.
  No GPU is used: the tool hides CUDA before torch loads.
- **CPU times** (1280x720, 8 threads unless said): `lite` about 6.5 s a frame (6.6 s measured with 6 threads on
  6 Dec 2026, model load 6.4 s); `general` and `portrait` about 17 to 18 s a frame. A 2 s shot at 24 fps is 48
  frames: about 5 minutes with `lite`, about 14 with `general`. Run it capped and under the render slot of
  `film-workflows` (`scripts/render_slot.sh`); `--part K/N` splits one job over N processes.
- The other tools are light: a fit about a second a set, a track about 0.05 s a frame, the composite about 0.1 to
  0.3 s a frame.

## 2. Project options (every screenkit tool; not qc-report.py or inset-tape.py)

Read once by `screenkit.py` when a tool starts, from the command line or the environment, and taken off the command
line before the tool's own options are parsed. Relative paths are taken from the project root.

| Option | Variable | Default | What |
|---|---|---|---|
| `--project DIR` | `SCREENS_PROJECT` | `.` | the film's root; every `file` in the edit and the plan resolves against it |
| `--edit FILE` | `SCREENS_EDIT` | `11-cut/edit-decisions.json` | the edit-decisions file (`film-conform`) |
| `--screens FILE` | `SCREENS_PLAN` | `11-cut/motion/screens-plan.json` | the screens plan (section 4) |
| `--rough FILE` | `SCREENS_ROUGH` | `11-cut/motion/screens-rough.json` | the rough pass `fit-glass.py --seed` starts from (section 5) |
| `--cache DIR` | `SCREENS_CACHE` | `11-cut/out/screens-cache` | mattes, tracks, clean plates, overlays, tape statistics (git-ignored, under `out/`) |
| `--fps N` | `SCREENS_FPS` | the edit's `fps`, else 24 | the cut's frame rate |
| `--size WxH` | `SCREENS_SIZE` | the edit's `size`, else 1280x720 | the cut's frame size; takes are scaled to it |
| (none) | `SCREENS_TRACKS` | unset | a folder of an earlier cut's tracks; a track file there wins (a QC baseline) |

An agent working on one film sets the variables once (`export SCREENS_PROJECT=...`), so each command stays short.

## 3. The edit (read, never written)

`film-conform`'s `edit-decisions.json` as it is (`templates/edit-decisions.json.tmpl` there). The tools use
`fps`, `size` and `segments`; of each segment `n`, `in` and `out` (master seconds; a frame is
`floor(seconds x fps + 0.5)`) and `source`:

- `{"kind": "take", "file": ..., "in": seconds into the take, "speed": 1.0, "rect": [x, y, w, h], "zoom": z}`
  (`rect` and `zoom` optional: the reframe, applied before scaling to the cut size);
- `{"kind": "freeze", "file": ..., "at": seconds}`: one take frame held.

A screens moment is found by its segment's `in` (its "at"). Segment names in reports are
`<n, three digits>-<take file stem>`. `--alt FILE` on the QC tools replaces segments by `n` from another file (a
test of an alternative edit).

## 4. The screens plan (`--screens`)

Hand data, written by the fit tools and by hand. The full field list, with what each repair does, is the docstring
at the top of `screenkit.py`; the shape:

```json
{
 "note": ["newest first: what changed"],
 "look": {},
 "tapes": {
  "NEWS1": {"file": "04-archive/<source-id>/media/clip.mp4", "credit": "Station, programme, date",
            "crop": [0.0, 0.0, 1.0, 0.88], "zoom": 1.0, "focus": [0.5, 0.5], "fit": "contain"}
 },
 "moments": [
  {"at": 11.4, "out": 13.26, "take": "S12-t01", "ref": 0, "aspect": 1.3333,
   "camera": "static",
   "sets": {
     "s1": {"c": [[88, 76], [520, 76], [520, 375], [89, 375]], "r": 0.32, "b": [0.15, 0.16]},
     "s2": {"c": [[540, 76], [972, 76], [972, 375], [541, 375]], "r": 0.32, "b": [0.15, 0.16]}
   },
   "matte": {"model": "lite", "levels": [0.06, 0.9], "grow": 2, "soft": 1.5,
             "drop": [], "add": [], "override": [{"frames": [20, 31], "model": "general"}],
             "dark": {"polys": [[[600, 80], [700, 80], [700, 200], [600, 200]]], "near": 4, "glass": 0.19}},
   "plays": [{"sets": ["s1"], "tape": "NEWS1", "in": 0.0}],
   "dark": {"s2": "the treatment line that says this set is off at this beat"}}
 ]
}
```

- `c`: the glass's bounding quad at the `ref` take frame, corners top left, top right, bottom right, bottom left, in
  cut pixels; `r` the corner radius as a part of the half height; `b` the bow of the side and top edges.
- `camera`: `static` (no corner moves 0.4 px over the take: measure it) or `tracked` (a track file in the cache).
- `plays`: which tape on which sets, from which second; `"wall": [[row], ...]` lays one picture across the sets.
- `look` overrides `screenkit.LOOK`, the one look of every set (scanlines per glass height, levels, bloom,
  reflection strength). Film 4 needed no override; a film with another kind of screen will.
  Film 8's approved look for code-drawn interfaces on LCDs and CRTs: `{"lines": 100, "lineDepth": 0.0,
  "vignette": 0, "reflect": 0.08, "bloom": 0.04, "halo": 0, "levels": false}`. `"levels": false` passes a code tape
  through ungraded: its colours are already the film's, and levelling turned a pale LCD ground grey.
- A tape's `"bars": false`: nothing in the tape is read as a black bar. A code tape with a dark ground (a bank
  terminal's green-black, a city at night) was otherwise taken for a letterbox, cropped and zoomed 1.6x. `"fit":
  "contain"` also stops the crop, and fits the whole tape inside the glass instead of covering it.
- A code UI as a tape: render the piece with alpha at the glass's own aspect, then `inset-tape.py FRAMES OUT.mp4
  --inset 0.04 --top '#e9fbff' --bottom '#c6eef4' --fps 24` lays it on a ground in the screen's colours that fills
  the glass, with a 4 % margin on every side. Tape frame n = piece frame n; at the take's 24 fps, event frames in the
  piece are take frames.
- Film-specific switches kept in the code: `"pink"` (film 4's pink bench leather added to the matte) and
  `track-wall.py --features brass` (rigid features found as brass by colour). On another film use
  `--features all` and leave `pink` out.

## 5. The rough pass (`--rough`, only for `fit-glass.py --seed`)

The first, by-eye placement of the sets, from which `--seed` starts a moment:
`{"tapes": {...}, "moments": [{"at", "out", "take", "plays": [...], "measured": {"sets": {name: {"c": quad}}},
"hand": {"sets": {name: {"c": quad} or {"like": name, "dx", "dy"}}}}]}`. A film can skip it and write the first
quads into the plan by hand, then run `--fit`.

## 6. The cache (`--cache`)

| Path | Written by | What |
|---|---|---|
| `mattes/<model>/<take key>/tNNNN.png` | `make-mattes.py` | 8-bit grey alpha per take frame, white in front; the take key is the file stem plus `-rect...`/`-zoom...` for a reframe |
| `tracks/<take key>-ref<ref>.json` | `fit-glass.py --track`, `track-wall.py --write` | `{"take", "ref", "frames": {take frame: 3x3 homography from the ref frame}}` |
| `clean/*.npy` | `comp-screens.py` (via `screenkit.clean_plate`) | the clean glass for the difference key |
| `geom/` | `fit-glass.py --overlay` | outlines over the plate, whole and per set at 3x, for the eye |
| `tape-stats.json`, `tape-bars.json` | `comp-screens.py` | each tape's levels and black bars |

## 7. The QC files

- `qc-geom.py OUT` writes `OUT/geom.json` (per segment: `frames`, per set and side the `off` readings, `flags` with
  `kind` FIT, JITTER, DRIFT, SLIDE, ZOOM or MISMATCH; blank glass and overrun are recorded per set as `cover`, not flagged) and `OUT/<segment>-outline.jpg`.
- `qc-bleed.py OUT` writes `OUT/bleed.json` (per segment: `frames`, `rows` per film frame with the area per witness
  A to D and `flag`) and a 3x crop pair per flagged frame in `OUT/<segment>/`.
- `--frames DIR` on both reads the export's own frames, `fNNNNN.jpg` or `.png` by film frame (extract them from the
  export with ffmpeg), so the check is of what the director plays.
- The answers file for `qc-report.py` (`11-cut/motion/reviews/qc-review.json`):
  `{"about": {RUN: "what this run is"}, "runs": {RUN: [{"tool": "geom", "seg": "006-S12-t01", "kind": "FIT",
  "set": "s1.left", "answer": "FIXED: ..."}, {"tool": "bleed", "seg": "...", "kind": "BLEED", "frames": [a, b],
  "answer": "SEEN: ..."}]}}`. Under `--strict` missing or empty measurements fail. A rule without its segment, kind, set (geom) or frames (bleed), or
  any wildcard, is an error; a flag no rule answers fails the run; a rule that answers nothing is listed as stale.
  `qc-report.py` also reads a `logos.json` (film 4's station-mark check, not part of this skill) when a run has one.

## 8. What is not here

- The project supplies its own cut renderer. `comp-screens.py --at AT --indices ...` is
  the filter it called: raw yuv420p frames at the cut size on stdin, as many out on stdout. A film's own renderer
  (or `film-conform`'s) pipes the segment's frames through it the same way; that wiring was not tested outside
  film 4.
- Film 4's station-mark check and its screens board builder are film-specific and were not copied.
