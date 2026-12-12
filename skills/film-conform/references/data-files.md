# The edit data: shots and selects

Two files are edited by hand. Everything else is written by a script from them. In the standard layout they are
`06-production/shots.json` and `11-cut/selects.json`. Templates: `templates/shots.json.tmpl`,
`templates/selects.json.tmpl`.

## The shots file

One row per shot, in film order. It answers: what is this shot, where does it start, where did it come from.

- **Only `startFrame` is authoritative.** A shot's length is the next row's `startFrame` minus its own; the
  last shot ends at `totalFrames` (top of the file). Film 1's table worked this way: 53 rows, shot NN is row NN,
  the last shot ends at 5700.
- If rows also carry `endFrame` (film 2's did, and **film-director**'s template does), it is a convenience that
  must equal the next start. `check_plate.py` and `render_cut.py` refuse a disagreement. Do not let two numbers
  both be "the truth".
- To move a cut, change one `startFrame`. Two shots change length; nothing else moves. To insert time, every
  later start moves, and so does everything on the film clock (captions, graphics data, tracks): say so before
  doing it.
- `id` is a string (`"04"`, `"39a"`). Film 2 grew ids like `39a` and `67a` when shots were split; a list
  position is not an id.
- `provenance`, `label`, `people`, `sourceId`: owned by **film-director** (its template and
  `check_provenance.py`). This skill reads `provenance` and `label` and carries them into the cut record.
- `title` and `prompt` are usually the generation plan. They go stale. What is on screen is recorded in the
  selects file.

## The selects file (edit decisions)

Per shot: which frames of which take fill it.

```json
"04": {
  "onScreen": "Her eyes behind the scratched glass; focus settles toward them.",
  "cutCue": "percussion attack",
  "note": "Round 4: in-point +10, past the take's phone wobble (source 15-27), which the track cannot follow.",
  "segments": [
    {"file": "take-name.mp4", "inFrame": 25, "outFrame": 64, "frames": 37}
  ]
}
```

- `segments` play in order. Each has `file` (a take in `09-takes/<supplier>/out/`), `inFrame` and `outFrame` (source
  frames, out exclusive), `frames` (length on the film's timeline) and optionally `crop` `[x, y, w, h]` in
  source pixels, which must have the plate's shape (16:9 for a 16:9 film).
- **Internal cuts** are simply several segments. Two segments from the same take with a gap is a jump cut;
  two takes is a cut inside the shot.
- **Speed is derived**: `((outFrame - inFrame) / take fps) / (frames / film fps)`. Typing a speed as well would
  be a second truth. The example above is 39 source frames in 37 film frames: 1.054x.
- Segment `frames` must add up to the shot's length from the shots file, or the conform refuses
  (`conform_take.py --shots 06-production/shots.json`).
- `onScreen`: one sentence a reviewer can check against the picture. `note`: why this window, what it avoids,
  what it costs (speed, repeats, softness from a crop), and for a derived source the command that rebuilds it.
- A derived source is a file made from takes that then behaves as a take: a join of two takes with a dissolve,
  a still with a push rendered to a clip (**film-motion**). Its note carries the rebuild line.

### The two films' variants

| | Film 2 | Film 1 |
|---|---|---|
| File | `edit-decisions.json`: `fps`, `sources`, `outFramesExclusive`, `shots{}` | `selects.json`: one entry per shot number |
| In-point | `inFrame`/`outFrame` in source frames | `inSec` in seconds, plus `speed` (default 1) |
| Internal cuts | `segments[]` | `parts[]` with `frames` each |
| Crop | `crop [x,y,w,h]` per segment | `crop [x,y,w,h]` per shot or part |
| What is on screen | `title`, `note`, `cutCue` | `editTitle`, `note` |
| Timing | repeated in both files; the conform refuses if they disagree | only in the shots table |

A third form, for a rough cut with code pieces, archive and open gaps: one edit-decisions file whose segments tile
the master in seconds, each with one source (`take`, `freeze`, `archive`, `slate`, `black`, `code`). Films 3 and 4 used this shape (film 3 also had
`card` and `endScreen` kinds); film 6 a close variant in frames, with code clips and their fallbacks; `templates/edit-decisions.json.tmpl`, `scripts/check_edit.py`, `references/rough-cut.md`.

Film 2 repeated start and end frames in both files and paid for it with a rule ("a timing change goes in
both files"). The template here keeps timing in the shots file only.

## Generated files: name them as generated

Anything a script writes is generated. List each one in the project's `CLAUDE.md` with its writer:

| Generated | Writer | Never |
|---|---|---|
| plates (`11-cut/out/plates/`) | the conform | save a download into the plates folder (downloads go in `09-takes/<supplier>/out/raw/`; film 2 had a stale README telling people to, and the conform would have replaced it) |
| the cut and its cut record | the cut script | edit the record by hand |
| a shot map for graphics (`id, filmIn, filmOut, plate`) | a generator, or at least a checker, from the shots file | keep a hand-made snapshot |
| base frames | `base_frames.sh` | reuse after the cut changed |
| review pages, sheets | **film-books** | |
| check reports | the checker, under a new name per run | let a default name replace the "current" report (film 1's verifier did) |

Where a generated file also holds hand-set fields, its writer must say in its header which fields it owns and
keep the others.

## Checks on the data

- `check_plate.py --shots 06-production/shots.json --plates 11-cut/out/plates`: timeline (starts at 0, starts rise, any `endFrame`
  agrees), and each plate's length, size, rate, format and silence. `--allow-missing` while plates are still
  being made.
- `conform_take.py --selects ... --shots ... --dry-run`: every segment fits its take, crops have the plate's
  shape, segments add up; prints each segment's speed and what it does to motion.
- `render_cut.py --check`: the timeline, the plates and the sound's length together.
- Take file names are data too. Model downloads carry odd characters (five of film 1's take names held a real
  `…`, U+2026, not three dots). Copy names, do not retype them.
- If a type-checker reads the JSON (TypeScript importing it), a missing field fails the build: film 1's check
  required a string `note` on every selects entry. That is a free schema check; keep it.

## Repair keys (film 3's edit data)

Film 3 kept its whole edit in one data file rendered in code: per slot a list of segments, each naming a take and
its `in` (take seconds). Repairs were keys on a segment:

| Key | Value | What it does | Check |
|---|---|---|---|
| `speed` | 0.3 to 1.3 | plays the segment slower or faster; below 1 only on the stillest seconds | the note says why and what moves in frame |
| `zoom`, `zoomCentre` | 1.0 to about 1.9; `[x, y]` in take pixels | a punch-in about that centre | graphics tracked on the shot are mapped through the same transform |
| `plate` (on a freeze) | path to a repaired still | shows that still in place of the take's frame from the freeze on | the file exists and has the take's size; it is a new file |
| `delogo` | `[x, y, w, h]` and a frame range | fills a small patch from its surroundings | only on a locked shot; patch of a few pixels |

Rules: every key has a note with the director's words or the review row it answers; a `--check` fails on a missing
plate, a zoom centre that leaves the frame, or a segment list that does not fill its slot; the edit file's SHA-256
is written into every export's record, so "which edit made this film" always has an answer.

`conform_take.py` in this skill covers trim, crop and retime. A freeze on a plate and a paint-out are small
additions to an edit renderer (an image input for the frozen range; ffmpeg's `delogo` filter over a frame range);
they are described here as data, not shipped as a tool.
