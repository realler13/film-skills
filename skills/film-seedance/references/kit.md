# The kit route: every command

The adapted Claudia kit 0.2.0 is in `scripts/kit/` under MIT (`scripts/kit/LICENSE`).
Read `scripts/kit/ADAPTED.md` for changes. The edited `scripts/kit/README-UPSTREAM.md`
preserves older examples. Treat the kit's October and November 2026 settings as historical.
See `routes-and-costs.md` for checked provider facts and the differences between routes.

## Run it

Use Python 3.10 or newer with NumPy, ffmpeg and ffprobe (Python 3.13 until a paid upload has confirmed the
fixed `.wav` upload label; 3.14 labelled WAV uploads differently). From the film root set `S` as in
`film-seedance` section 3. Every stage takes `--help`. In the tables below prefix each
command with `python3 -m claudia_kit`. `BOOK` stands for the book path, `IDS` for shot ids.

```bash
export PYTHONPATH="$S/kit"
export PYTHONDONTWRITEBYTECODE=1
BOOK=09-takes/seedance/book.json
python3 -m claudia_kit shotbook --help
```

Optional packages, each imported only by the step that needs it (a missing one stops with a message):

| Package | Used by |
|---|---|
| `faster-whisper` | `songmap words` (word labels for the line table) |
| `Pillow` | `shotbook board`, `cut render`, `cut sections` |
| `mediapipe`, `opencv-python` and the model file `face_landmarker.task` | `sync mouth`, `sync lips`, takes without sound |
| `PyYAML` | a shot book written as `.yaml` |
| `demucs` | `songmap separate` (read film-takes first: a version trap) |
| `wordfreq` | `lyric score` |

For a live video job set only the relevant environment variable. Never log its value. Use `HIGGSFIELD_API_KEY` as `id:secret`,
`REPLICATE_API_TOKEN`, `OPENROUTER_API_KEY`. Never put a key in the book, a job file or a handoff note.

## The project folder

The book lives in the film's `09-takes/seedance/`, inside the project layout of film-project
(`film-project/references/layout.md`). Every path in the book is relative to the book's own folder, so the song, the
stems, the sheet and the first frames are reached with `../../` and never copied. The book's `build` and `takes` keys
route the generated files to git-ignored `out/`. Keep the spend record tracked beside the book.

```
09-takes/seedance/
  book.json          the shot book (templates/book.json.tmpl)
  lyric.txt          every line as performed, repeats written out
  prompts/<id>.md    the prompt of each job as pasted, when the take plan names one (promptFile)
  ledger.jsonl       one line per paid submit, takes and stills (the book's ledger key)
  sync/<ID>-tNN.sync.json  a tracked copy of each kept take's sync map (below)
  media/             [ignored] vocal windows cut by hand with cut_window.py
  out/build/         [ignored] written by the kit: lines.json, beats.json, jobs/<id>.json, windows/<id>.wav, uploads.json ...
  out/raw/           [ignored] website downloads under the site's own file names, never renamed or moved
  out/takes/<id>/    [ignored] the kit's take folders: take-N.mp4 (N never reused), take-N.sync.json, requests.json
  out/web-rNN/       [ignored] upload packs and their page (build_web_pack.py)

read through the book, never copied:
  ../../01-song/media/          the master (audio.song)
  ../../01-song/out/stems/      lead (the voice alone), rest, optional group (audio.lead, audio.rest, audio.group)
  ../../07-sheets/out/cast/     the face-on reference sheet (sheet)
  ../../08-frames/out/current/  one first frame per shot, <id>-start.png (first_frame)
```

A take run by hand on a website stays in `out/raw/` under the site's name; a hard link to it (`ln`, never `mv` or a
copy) is made as `out/takes/<id>/take-N.mp4` with the next free N, and `sync` then treats it like any other. film-takes'
`ingest_takes.py` records every take in `09-takes/takes.json` and makes the standard's `out/<ID>-tNN.mp4` names. After
`sync align`, the kept take's `take-N.sync.json` is copied to `sync/<ID>-tNN.sync.json` so the measurement is tracked.
Without a `takes` key the kit uses `takes/` beside the book, without `build` it uses `build/`, and without `ledger` it
uses `<build>/ledger.jsonl`, as upstream does: in a film always set all three, or media lands outside `out/` (and
check_layout.py fails) or the spend record ends up git-ignored.

## The order of work

```bash
python3 -m claudia_kit songmap words "$BOOK"   # optional, may fetch a model
python3 -m claudia_kit songmap all "$BOOK"     # inspect edges, correct line_fixes, repeat
python3 -m claudia_kit shotbook build "$BOOK"
python3 -m claudia_kit shotbook lint "$BOOK"
python3 -m claudia_kit shotbook show "$BOOK" S01
python3 -m claudia_kit shotbook board "$BOOK"
```

Resolve errors, read warnings, inspect the board and check the current quote. For hand upload
use `web-pack.md`. After a take comes back run `sync align` and `sync check` on that shot.

## shotbook

| Command | Does |
|---|---|
| `shotbook build BOOK [IDS]` | For each shot: `<build>/jobs/<id>.json` and, for a sung shot, `<build>/windows/<id>.wav` (the gated voice, exactly the take's length, 48 kHz stereo). Prints one line a shot |
| `shotbook show BOOK ID` | Prints one prompt in full. Writes nothing |
| `shotbook lint BOOK [IDS]` | Prints `shot level message` rows and `N notes, M errors`; exit code 1 on any error |
| `shotbook board BOOK [OUT.jpg]` | A contact sheet, four columns: first frame, window, show span, the lines, the goal. Default `board.jpg` in the book's build folder (`out/build/` with the template); an `OUT.jpg` you give is relative to the folder you run from, not to the book. Needs Pillow |

`build` uses the defaults in `windows.md`. A rest under 0.9 s folds into the next line.
A stop at an uninterrupted phrase becomes a comma unless `"punctuation": "as written"`.
The display span starts on the preceding beat and ends at the next shot by default.
For sync, gaps under 0.45 s join phrases.

What `lint` flags:

| Level | Check |
|---|---|
| ERROR | A window outside 4 to 15 whole seconds (1 to 15 for a wordless shot on a first-frame model) |
| ERROR | The prompt names `@ImageN` or `@AudioN` with no such input, or an input has no role in the prompt |
| ERROR | A missing image file; events or timeline not contiguous from 0 to the duration |
| ERROR | A last frame on a model that takes a first frame only |
| warn | Two or more mood words; a posture rule in a performance |
| warn | A real name or brand in the prompt (the book's `lint.names` plus a built-in brand list; `lint.allow` exempts) |
| warn | The same first frame in two shots (unless one `continues` the other) |
| warn | A segment that quotes words sounding outside it; a "silent" segment with more than 0.4 s of voice; a full stop between two lines performed straight through |
| warn | A lead-in outside 0.5 to 1.0 s; a gate that opens or closes inside sound |
| info | Over about 450 words for a sung take; a smile on the mouth during the words; a look past the lens or behind; a sung segment with no movement written; sound off |

Lint does not know what the cut shows after the shot's own line: check each shot's show span against the line table
yourself (`windows.md`, "What goes wrong").

## run (paid takes)

The kit uses USD. Respect the hold and funding checks in `routes-and-costs.md`. For Seedance
this route cannot confirm cashback, so use 720p. With current USD values in `cap` and `rate`,
inspect a single named job. Higgsfield dry runs are local. OpenRouter queries its model list
even on a dry run. Read the whole prompt with `shotbook show` because the preview truncates it.

```bash
python3 -m claudia_kit run "$BOOK" S01 --provider higgsfield --max-usd "$cap" --rate "$rate" --dry-run
```

Only after the hold, a fresh quote and the director's explicit request and approval for the
job, model, duration and cost, replace `--dry-run` with `--approved-job S01` to submit once.
The flag records your confirmation to the script. Keep the director's actual answer in
`DECISIONS.md`. A cap alone previously allowed a batch.

| Option | Meaning |
|---|---|
| `--provider` | (kit defaults, November 2026) `higgsfield` (Seedance 2.5, reference-to-video or image-to-video), `replicate` (`bytedance/seedance-2.5`, or a first-frame model), `openrouter` (first-frame models) |
| `--model ID` | Replicate or OpenRouter only. By default the book's `video_model` |
| `--approved-job ID` | Required to submit: the one job the director approved, with `--takes 1` and `--rate`. Without it, pass `--dry-run` to preview; otherwise `run` stops with an error |
| `--max-usd N` | Required. The most the ledger may reach. A submit that would pass it is refused and nothing is sent |
| `--takes N` | One for submission. Larger counts only for dry runs |
| `--rate R` | US$ per second, overriding the built-in list price. Required on a live job |
| `--dry-run` | Prints a preview and estimate, stopping at the shot that would pass the cap |
| `--collect` | Polls what was submitted and downloads what has finished |
| `--ledger` | Prints the list-price spend so far, takes and stills |
| `--timeout 3600` | Seconds to wait for takes |

The template puts `take-N.mp4` and `requests.json` in `out/takes/<id>/`. The tracked
`ledger.jsonl` beside the book counts each paid submit, including any historical still charges.
The uploader caches returned input URLs in `out/build/uploads.json` for 20 hours locally.
This cache cannot guarantee availability. It stores resized files under `out/build/sent/`
only when the chosen provider needs an uploaded JPEG.

In October 2026 the fallback for five seconds at 720p was $2.31. The same calculation
with the November rate was $1.32. See `routes-and-costs.md` before using any estimate.
A dropped connection or 5xx during submission creates an uncertain record. Check the dashboard
before doing anything else. Use `--collect` for known pending requests. Never submit to resume.

## songmap

| Command | Options | Writes into the build folder (`<build>`) |
|---|---|---|
| `songmap all BOOK` | `--bpm N` | `beats.json`, `hits.json`, `phrases.json`, `lines.json`; prints the line table |
| `songmap beats\|hits\|phrases\|lines BOOK` | `--bpm` for beats | One of those files |
| `songmap words BOOK` | `--model small` | `words.json`: faster-whisper word labels on the lead stem (the book's `language`, default `en`) |
| `songmap prof BOOK A B` | `--stem lead` (or `group`, `rest`, `song`) | Prints the stem's level from A to B seconds, 50 ms a column |
| `songmap separate IN.wav OUTDIR` | | Runs demucs `htdemucs --two-stems vocals` |

A book with only `audio.lead` (a narration, with no song) can be timed with `songmap phrases` and `songmap lines`;
`shotbook build` runs without `beats.json`.

## sync

| Command | Options | Does |
|---|---|---|
| `sync align BOOK [IDS]` | `--take N`, `--face-model FILE`, `--by sound\|lips` | Writes `<takes>/<id>/take-N.sync.json`. Prints `S1 take 1: sound, 56 knots` |
| `sync check BOOK [IDS]` | `--take N` | Per phrase: cost, rate, offsets at start, middle and end, and flags |
| `sync mouth BOOK [IDS] --face-model FILE` | `--take N` | The mouth's opening per frame: `take-N.mouth.json` |
| `sync lips BOOK [IDS]` | `--take N`, `--face-model` | The consonant check: sample lip closures on eligible b, m and p words |

The kit flags a rate more than 18% off 1. Costs around 0.05 to 0.2 suggest a clean copy,
0.2 to 0.4 deserve inspection, and larger values suggest changed words or timing. Film 2
kept material scoring 0.06 to 0.39 and retried one at 0.88. Never cut automatically on a
score. See `windows.md` for the clock error that biased a later film.

## cut

`cut edl BOOK`, `cut render BOOK OUT.mp4 [--from S] [--to S] [--draft] [--grain] [--no-fade]`,
`cut sections BOOK DIR [N ...]`, `cut join BOOK DIR OUT.mp4`, `cut sheets BOOK FILM.mp4 OUTDIR [--film-start S]`,
`cut flash FILM.mp4` (the photosensitivity check; exit code 1 on a failure), `cut audit BOOK`. The renderer never
shows a take's first two frames, crops a take of another shape rather than stretching it, and lays the song over with
one plain gain toward −14 LUFS with the peak under −1 dBFS. Treat this gain-adjusted output as a review copy only. For the final cut follow
`film-conform` section 4 and preserve the approved sound.

## frames and lyric

Legacy books only. `frames list BOOK` inspects local records. `frames make BOOK [IDS]`
and `frames edit BOOK ID --from SRC` require `--dry-run --max-usd N` for offline validation
against the November schema. `--quality` and `--again` let you inspect alternate settings.
They cannot make images. Use `film-director` section 4 for new pictures.

`lyric score|line|rewrite-loop|fetch-dict`: scores lyric lines for singability before a song is made (film-text).
Without `lyric fetch-dict`, every stage that imports the lyric model prints a warning that stresses are guessed; the
comma rule still works.

## book.json

`templates/book.json.tmpl` is a full skeleton. Write the shot entries by hand from the take plan rows (`id`,
`first_frame`, `duration`): no converter exists, and the take plan stays the source of seconds and credits.

| Key | What |
|---|---|
| `title`, `lyric`, `build`, `fps` | The film's name, the lines file, the build folder (default `build`; `out/build` in a film), the cut's frame rate (default 24) |
| `takes` | New in this copy: the folder the takes go in, one subfolder per shot (default `takes`; `out/takes` in a film) |
| `ledger` | New in this copy: the spend ledger, one line per paid submit (default `<build>/ledger.jsonl`; `ledger.jsonl` beside the book in a film, tracked) |
| `audio` | `song` (the mix), `lead` (the voice alone), `rest` (everything else), optional `group` (other voices alone) and `words` (a transcription `[{"w","t0","t1"}]` from any tool) |
| `character` | A descriptive role such as “the singer”. Story names can appear as lettering. **Required in this copy** |
| `pronouns`, `delivery` | New in this copy: see below |
| `subject` | `<role>: <identity text>`, word for word, once (film-characters) |
| `sheet` | The face-on reference sheet |
| `looks` | Named outfits: `"wearing <every garment that can come into view>"`. A worn microphone belongs here |
| `world`, `manner` | The world in one paragraph; the default register in one mood |
| `video_model` | `seedance-2.5` (kit default, November 2026: sheet and voice go with each take). Any name without "seedance" gets the first-frame form |
| `defaults` | `lead_in` (0.7), `resolution`, `aspect_ratio`, `sound` |
| `lint` | `names` (real names and brands to keep out) and `allow` |
| `stills` | Legacy inspection only. Per still: `prompt` (with `{subject}`, `{world}`, `{look:NAME}`), `images`, `aspect`, `quality`, `from` |
| `line_fixes` | `{"L14": [t0, t1]}`; `null` keeps the measured edge |
| `picks`, `nudge`, `knots`, `crop`, `sections` | Edit keys: the chosen take per shot; seconds added to clip time; a hand map of `[song, clip]` pairs; a crop `[x, y, w, h]`; the film's parts |

**Four keys the kit reads that its own table omits:** `bpm` (a tempo hint for `songmap beats`), `downbeat_phase`
(overrides the measured downbeat), `language` (for `songmap words`, default `en`) and `size` (the cut's `[width,
height]`; default 1920×1080, or 1080×1920 when the default aspect ratio is 9:16).

Keys the kit ignores are safe for notes: film 2's book carried `line_fixes_why` and `notes`.

A shot:

| Kind | Needs | Inputs sent |
|---|---|---|
| `sung` | `timeline` of `["rest", action]` and `["L05", action]`. Optional `sound: false`, `manner`, `lead_in`, `duration`, `show`, `w0`, `punctuation`, `delivery` | first frame, sheet, the gated voice; reference-to-video |
| `silent` | `duration`, `events` in contiguous whole-second steps (`"0-2s: ..."`), and `at` (a line to start near), `w0` or `show` | first frame and sheet |
| `noface` | The same, plus `first` (what the first frame shows) and `keep` | first frame only, image-to-video; an optional last frame |

Shared keys: `id`, `first_frame`, `look`, `goal`, `place`, `camera`; optional `last_frame` and `last` (what it shows;
becomes `@Image3`), `dissolve`, `blend`, `resolution`, `aspect_ratio`, `continues`.

A job file (`<build>/jobs/<id>.json`, `out/build/jobs/` in a film): `id`, `kind`, `model`, `form`, `mode`, `prompt`, `first_frame`, `last_frame`,
`images`, `audio`, `window`, `duration`, `resolution`, `aspect_ratio`, `generate_audio`, `sync`, `w0`, `show`,
`lines`, `segments`, `phrases`, `gate`.

## Pronouns and delivery

The upstream kit writes she and her into every prompt. This copy reads them from the book:

```json
"pronouns": "he"
"pronouns": {"subj": "they", "obj": "them", "poss": "their", "own": "theirs", "plural": true}
```

Presets: `"she"` (default), `"he"`, `"they"`. The strings they change, in `shotbook.py` (functions `prompt` and
`prompt_ff`): "use it for **her** face, **her** hair and **her** skin"; "**Her** mouth follows @Audio1"; "**Her**
manner is"; "**she sings** "..."; **her** lips form each of those words"; "**her** mouth is closed"; "**her** mouth
rests closed"; "**her** lips stay closed"; "never **hers**"; and in the first-frame form "**she sings**", "**her**
lips closed", "a smile in **her** eyes". The actions you write in a timeline are sent as written: use the right
pronoun there yourself, then read one prompt with `shotbook show` before building the rest.

`"delivery": "spoken"` on the book or a shot changes "sings" to "says", "@Image1 sings @Audio1" to "@Image1 speaks
@Audio1" and "re-sing" to "re-voice". That wording has never been sent to a model: see `spoken.md`.

## Runtime compatibility

See `scripts/kit/ADAPTED.md` for the fixes for rejected WAV content types and the removed
ffmpeg option that stopped sheet generation.

## The free demo

Set `DEMO` to a fresh external scratch directory. The synthetic audio and stand-in takes
exercise the timing workflow locally. The two-job dry run below is **expected to refuse**
the second job under the historical $3 test cap. Proceed to the synthetic takes after checking it.

```bash
python3 "$S/kit/examples/demo.py" audio "$DEMO"
python3 -m claudia_kit songmap all "$DEMO/book.json"
python3 -m claudia_kit shotbook build "$DEMO/book.json"
python3 -m claudia_kit shotbook lint "$DEMO/book.json"
python3 -m claudia_kit run "$DEMO/book.json" A1 A2 --provider higgsfield --max-usd 3 --dry-run
python3 "$S/kit/examples/demo.py" takes "$DEMO"
python3 -m claudia_kit sync align "$DEMO/book.json"
python3 -m claudia_kit sync check "$DEMO/book.json"
```

The example book (fictional `Mara`) produced two length notes and no lint errors in the offline test on
12 Dec 2026. The October 2026 fallback still gives $2.31 for the first 5 s job. The second
exceeds the test cap. `sync check` reported a rate of 1.04 for A1, matching the synthetic drift.

## Limits

- English in practice: the lyric dictionary, the b, m and p check, the lint patterns.
- One performer per shot; no kind for dialogue between two people.
- Three historical video adapters. Web-only tools are outside it: use `scripts/build_web_pack.py`.
- `cut render` goes frame by frame: render a long film in `sections` and `join` them.
- Placing by lips can misread a long hold: pin such a take to its window with `knots`.
