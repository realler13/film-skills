# Shots and selects

Use film-project `templates/shots.json.tmpl` for production data. [The minimal shots example](../templates/shots.json.tmpl)
and [selects](../templates/selects.json.tmpl) pair at 24 fps, 1280×720 and 432 frames. Shot 03 uses
a still with `--stills`. Supply the actual sources and a plate instead when ready.

## The shots file

Write one row per shot in film order. Convert [song-relative starts](clocks.md#the-convention) to film
frames first. The first plate starts at zero. Include an opener as a shot when the song starts later.

- Each shot ends at the next `startFrame`. Set `totalFrames` or the last row's exclusive `endFrame`.
  Derive any intermediate ends from starts. `check_plate.py` and `render_cut.py` reject disagreement.
- To move a cut, change one `startFrame` and refresh derived ends. This changes two lengths. Inserting
  time shifts every later start, caption, graphic and track. Flag those dependencies before the edit.
- `id` is a string (`"04"`, `"39a"`). Film 2 grew ids like `39a` and `67a` when shots were split; a list
  position is not an id.
- `provenance`, `label`, `people`, `sourceId`: use film-director section 6. This skill reads `provenance` and `label` and carries them into the cut record.
- `title` and `prompt` are usually the generation plan. They go stale. What is on screen is recorded in the
  selects file.

## The selects file (edit decisions)

Per shot: which frames of which take fill it.

```json
{"04": {
  "onScreen": "Her eyes behind the scratched glass; focus settles toward them.",
  "cutCue": "percussion attack",
  "note": "Round 4: in-point +10, past the take's phone wobble (source 15-24), which the track cannot follow.",
  "segments": [
    {"file": "S040-t02.mp4", "inFrame": 25, "outFrame": 64, "frames": 37}
  ]
}}
```

- `segments` play in order. Each has `file` (a take in `09-takes/<supplier>/out/`), `inFrame` and `outFrame` (source
  frames, out exclusive), `frames` (length on the film's timeline) and optionally `crop` `[x, y, w, h]` in
  source pixels, which must have the plate's shape (16:9 for a 16:9 film).
- **Internal cuts** are simply several segments. Two segments from the same take with a gap is a jump cut;
  two takes is a cut inside the shot.
- **Speed is derived**: `((outFrame - inFrame) / take fps) / (frames / film fps)`. Typing a speed as well would
  be a second truth. At equal rates 39 source frames in 37 film frames give 1.054×.
- Segment `frames` must add up to the shot's length from the shots file, or the conform refuses
  (`conform_take.py --shots 06-production/shots.json`).
- `onScreen`: one sentence a reviewer can check against the picture. `note`: why this window, what it avoids,
  what it costs (speed, repeats, softness from a crop), and for a derived source the command that rebuilds it.
- A derived source is a file made from takes that then behaves as a take: a join of two takes with a dissolve,
  a still with a push rendered to a clip (film-motion section 3). Its note carries the rebuild line.

Resolve `file` against `--takes` from the working directory or against `sources` relative to the
selects file. With `11-cut/selects.json` that means `../09-takes/flow/out`. Keep the exact filename.
Five downloads contained the single ellipsis character `…` and could not be located with three dots.

### Older forms

Film 1 used `inSec`, `speed`, `parts[]` and `editTitle`. Film 2 called its frame selects
`edit-decisions.json` and repeated timing in two files, requiring two edits per change.
Identify the schema by fields. Convert before using this plate builder. For the current mixed
master-seconds schema see [rough cut](rough-cut.md#2-the-edit-file).

## Generated files

Record each writer and its inputs in `HANDOFF.md`. Generate `id, filmIn, filmOut, plate` from shot
data for tracking. Document any fields the writer must preserve. Keep plate, base frame and review
outputs separate from source media. Film-conform sections 3 and 4 give the three checks in order.

- Use `--allow-missing` on `check_plate.py` only during assembly or when inspecting a known still fallback.
  Review every missing id. The check also tests silence, pixel format and timeline agreement.
- Keep schema checks in project builds. One TypeScript import caught a missing selects `note`.

## Repair keys (film 3's edit data)

Film 3 kept its whole edit in one data file rendered in code: per slot a list of segments, each naming a take and
its `in` (take seconds). Repairs were keys on a segment:

| Key | Value | What it does | Check |
|---|---|---|---|
| `speed` | 0.3 to 1.3 | plays the segment slower or faster; below 1 only on the stillest seconds | the note says why and what moves in frame |
| `zoom`, `zoomCentre` | 1.0 to about 1.9; `[x, y]` in take pixels | a punch-in about that centre | graphics tracked on the shot are mapped through the same transform |
| `plate` (on a freeze) | path to a repaired still | shows that still in place of the take's frame from the freeze on | the file exists and has the take's size; it is a new file |
| `delogo` | `[x, y, w, h]` and a frame range | fills a small patch from its surroundings | only a few pixels on a static shot, never a provenance mark |

For that project every key had a note with the director's words or the review row it answers; its `--check` failed on a missing
plate, a zoom centre that leaves the frame, or a segment list that does not fill its slot; the edit file's SHA-256
was written into every export's record, so "which edit made this film" always has an answer.

`conform_take.py` in this skill covers trim, crop and retime. A freeze on a plate and a paint-out are small
additions to an edit renderer (an image input for the frozen range; ffmpeg's `delogo` filter over a frame range);
they are described here as data, not shipped as a tool.
