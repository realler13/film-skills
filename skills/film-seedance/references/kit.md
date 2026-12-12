# The kit route: every command

Contents: [Run it](#run-it) · [The project folder](#the-project-folder) · [The order of work](#the-order-of-work) ·
[shotbook](#shotbook) · [run](#run-paid-takes) · [songmap](#songmap) · [sync](#sync) · [cut](#cut) ·
[frames and lyric](#frames-and-lyric) · [book.json](#bookjson) · [Pronouns and delivery](#pronouns-and-delivery) ·
[The ffmpeg fix and the Python fix](#the-ffmpeg-fix-and-the-python-fix) · [The free demo](#the-free-demo) ·
[Limits](#limits)

`scripts/kit/` is an adapted copy of the Claudia kit (adapted from the Claudia kit, MIT, claudia.gallery; the licence
is `scripts/kit/LICENSE`). `scripts/kit/ADAPTED.md` lists every change. The package is still called `claudia_kit`, so
the upstream documentation (`scripts/kit/README-UPSTREAM.md`) applies to everything not listed there.

## Run it

Python 3.10 or newer, numpy, and `ffmpeg` and `ffprobe` on `PATH`. From `scripts/kit/` (or with it on `PYTHONPATH`):

```sh
uv run --no-project --python 3.13 --with numpy --with pillow python -m claudia_kit <stage> ...
```

or, with numpy installed, `python3 -m claudia_kit <stage> ...`. To keep Python's bytecode folders out of the skill,
set `PYTHONDONTWRITEBYTECODE=1` first. Every stage has `--help`. Stages: `lyric`, `songmap`,
`frames`, `shotbook`, `run`, `sync`, `cut`. Below, `kit` stands for that command and `BOOK` for the path to
`book.json`. `IDS` are shot ids; none means every shot.

Optional packages, each imported only by the step that needs it (a missing one stops with a message):

| Package | Used by |
|---|---|
| `faster-whisper` | `songmap words` (word labels for the line table) |
| `Pillow` | `shotbook board`, `cut render`, `cut sections` |
| `mediapipe` and the model file `face_landmarker.task` | `sync mouth`, `sync lips`, takes without sound |
| `demucs` | `songmap separate` (read film-takes first: a version trap) |
| `wordfreq` | `lyric score` |
| `PyYAML` | a book written as `book.yaml` |

Keys come from the environment only and are never printed or written: `HIGGSFIELD_API_KEY` as `id:secret`,
`REPLICATE_API_TOKEN`, `OPENROUTER_API_KEY`. Never put a key in the book, a job file or a handoff note.

## The project folder

The book lives in the film's `09-takes/seedance/`, inside the project layout of film-project
(`film-project/references/layout.md`). Every path in the book is relative to the book's own folder, so the song, the
stems, the sheet and the first frames are reached with `../../` and never copied. The book's `build` and `takes` keys
put every media file the kit writes into `out/`, which is git-ignored and is the only place media may sit; the `ledger`
key keeps the spend record beside the book, where git sees it.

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

```sh
kit songmap words BOOK                 # optional, recommended
kit songmap all BOOK                   # read the table; fix edges with line_fixes after `songmap prof`
kit shotbook build BOOK                # jobs and windows; read each printed line
kit shotbook lint BOOK                 # until 0 errors; read every warning
kit shotbook show BOOK S01             # read one prompt in full
kit shotbook board BOOK                # 09-takes/seedance/out/build/board.jpg: show it and the quote to the director
kit run BOOK --provider higgsfield --max-usd 20 --rate <today's $/s> --dry-run
kit run BOOK S01 --provider higgsfield --max-usd 20 --rate <today's $/s>     # after an explicit yes
kit sync align BOOK ; kit sync check BOOK
```

## shotbook

| Command | Does |
|---|---|
| `shotbook build BOOK [IDS]` | For each shot: `<build>/jobs/<id>.json` and, for a sung shot, `<build>/windows/<id>.wav` (the gated voice, exactly the take's length, 48 kHz stereo). Prints one line a shot |
| `shotbook show BOOK ID` | Prints one prompt in full. Writes nothing |
| `shotbook lint BOOK [IDS]` | Prints `shot level message` rows and `N notes, M errors`; exit code 1 on any error |
| `shotbook board BOOK [OUT.jpg]` | A contact sheet, four columns: first frame, window, show span, the lines, the goal. Default `board.jpg` in the book's build folder (`out/build/` with the template); an `OUT.jpg` you give is relative to the folder you run from, not to the book. Needs Pillow |

What `build` computes: the window (opens `lead_in` before the first word, whole seconds, at least 4, reaching 0.9 s
past the last word and 0.05 s past the end of the show span, unless the shot sets `duration`); the gated voice; the timeline in whole seconds (a rest under 0.9 s folds into the next line);
punctuation (a stop where the stem does not pause becomes a comma; `"punctuation": "as written"` on a shot turns this
off); the show span (from the last beat before the first word to where the next shot starts); the phrases (sung
spans joined across gaps under 0.45 s, for sync).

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

`run BOOK [IDS] --provider replicate|higgsfield|openrouter --max-usd N`

| Option | Meaning |
|---|---|
| `--provider` | `higgsfield` (Seedance 2.5, reference-to-video or image-to-video), `replicate` (`bytedance/seedance-2.5`, or a first-frame model), `openrouter` (first-frame models) |
| `--model ID` | Replicate or OpenRouter only. By default the book's `video_model` |
| `--max-usd N` | Required. The most the ledger may reach. A submit that would pass it is refused and nothing is sent |
| `--takes N` | Takes per shot, default 1 |
| `--rate R` | US$ per second, overriding the built-in list price. Pass today's price |
| `--dry-run` | Prints exactly what would be sent and its price, stopping at the shot that would pass the cap |
| `--collect` | Polls what was submitted and downloads what has finished |
| `--ledger` | Prints the list-price spend so far, takes and stills |
| `--timeout 3600` | Seconds to wait for takes |

It writes `<takes>/<id>/take-N.mp4`, `<takes>/<id>/requests.json`, the ledger (one line per paid submit; takes and
stills share it and one cap), `<build>/uploads.json` (upload URLs reused for 20 hours) and `<build>/sent/`,
where `<takes>` and `<build>` are the book's keys (`out/takes` and `out/build` in the template) and the ledger is the
`ledger` key (`ledger.jsonl` beside the book).

A dry run of a 5 s take at 720p, as this copy prints it:

```
--- A1: higgsfield bytedance/seedance-2.5/reference-to-video, 5 s at 720p, $2.31 list (ledger and this run $0.00 -> $2.31, cap $3.00)
    price: $0.4622 a second (list price, October 2026)
```

and with `--rate 0.2647`: `$1.32 list ... price: $0.2647 a second (--rate)`. The built-in list is October 2026; see
`routes-and-costs.md`.

Built-in discipline: no submit without a cap; a paid submit is never retried; a dropped connection or a 5xx during a
submit is recorded as `uncertain` and you are told to check the provider's dashboard; polls and uploads (free calls)
do retry.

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
| `sync lips BOOK [IDS]` | `--take N`, `--face-model` | The consonant check: are the lips shut on every b, m and p? |

Cost 0 is the same sound; 0.05 to 0.2 a clean copy; 0.2 to 0.4 re-sung (look at it); above that it sang something
else. A rate more than 18% off 1 is flagged as drift. What the numbers mean for placing a take is film-takes' subject.

## cut

`cut edl BOOK`, `cut render BOOK OUT.mp4 [--from S] [--to S] [--draft] [--grain] [--no-fade]`,
`cut sections BOOK DIR [N ...]`, `cut join BOOK DIR OUT.mp4`, `cut sheets BOOK FILM.mp4 OUTDIR [--film-start S]`,
`cut flash FILM.mp4` (the photosensitivity check; exit code 1 on a failure), `cut audit BOOK`. The renderer never
shows a take's first two frames, crops a take of another shape rather than stretching it, and lays the song over with
one plain gain toward −14 LUFS with the peak under −1 dBFS. A film assembled from mixed sources (Veo takes, stills,
graphics) is cut with film-conform instead; the kit's `cut` suits a film made only of kit takes.

## frames and lyric

`frames make BOOK [IDS] --max-usd N [--quality low|medium|high|xhigh|max|auto] [--again] [--dry-run]`,
`frames edit BOOK ID --from SRC`, `frames list BOOK`: stills from the book's `stills` block with one image model on
one provider, on the same ledger and cap. film-stills covers stills in general, including briefing another agent.
`frames` writes `frames/<id>.png` beside the book, a media folder the layout does not allow in `09-takes/seedance/`;
in a film the first frames come from film-stills into `08-frames/`, so `frames` is not used there.
`lyric score|line|rewrite-loop|fetch-dict`: scores lyric lines for singability before a song is made (film-text).
Without `lyric fetch-dict`, every stage that imports the lyric model prints a warning that stresses are guessed; the
comma rule still works.

## book.json

`templates/book.json.tmpl` is a full skeleton.

| Key | What |
|---|---|
| `title`, `lyric`, `build`, `fps` | The film's name, the lines file, the build folder (default `build`; `out/build` in a film), the cut's frame rate (default 24) |
| `takes` | New in this copy: the folder the takes go in, one subfolder per shot (default `takes`; `out/takes` in a film) |
| `ledger` | New in this copy: the spend ledger, one line per paid submit (default `<build>/ledger.jsonl`; `ledger.jsonl` beside the book in a film, tracked) |
| `audio` | `song` (the mix), `lead` (the voice alone), `rest` (everything else), optional `group` (other voices alone) and `words` (a transcription `[{"w","t0","t1"}]` from any tool) |
| `character` | The name the prompts use. **Required in this copy** |
| `pronouns`, `delivery` | New in this copy: see below |
| `subject` | `<name>: <identity text>`, word for word, once (film-characters) |
| `sheet` | The face-on reference sheet |
| `looks` | Named outfits: `"wearing <every garment that can come into view>"`. A worn microphone belongs here |
| `world`, `manner` | The world in one paragraph; the default register in one mood |
| `video_model` | `seedance-2.5` (default: sheet and voice go with each take). Any name without "seedance" gets the first-frame form |
| `defaults` | `lead_in` (0.7), `resolution`, `aspect_ratio`, `sound` |
| `lint` | `names` (real names and brands to keep out) and `allow` |
| `stills` | Per still: `prompt` (with `{subject}`, `{world}`, `{look:NAME}`), `images`, `aspect`, `quality`, `from` |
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

## The ffmpeg fix and the Python fix

- **ffmpeg.** Upstream `cut sheets` passes `-vsync 0`, an option removed from recent ffmpeg: on n9.1 it stops with
  "Unrecognized option 'vsync'". This copy passes `-fps_mode passthrough` and was run on n9.1.
- **Python.** Film 2's notes say to run the kit under Python 3.13 "because 3.14 labels WAV uploads wrongly". Checked
  here: `mimetypes.guess_type("a.wav")` is `audio/x-wav` on 3.13 and `audio/vnd.wave` on 3.14. This copy labels
  uploads from a fixed table (`.wav` as `audio/x-wav`), so the label no longer depends on the Python version. No
  upload was made with the patched code; until one has been, run it under 3.13 as the `uv` line above does.

## The free demo

Spends nothing and sends nothing; a few minutes. Run it from `scripts/kit/`, with `DEMO` a scratch folder on disk:

```sh
kitpy="uv run --no-project --python 3.13 --with numpy --with pillow python"
$kitpy examples/demo.py audio DEMO         # a synthetic song with stems, colour cards as first frames, a book
$kitpy -m claudia_kit songmap all DEMO/book.json
$kitpy -m claudia_kit shotbook build DEMO/book.json
$kitpy -m claudia_kit shotbook lint DEMO/book.json
$kitpy -m claudia_kit run DEMO/book.json A1 A2 --provider higgsfield --max-usd 3 --dry-run
$kitpy examples/demo.py takes DEMO         # stand-in takes that sing their windows 0.12 s late and 4% slow
$kitpy -m claudia_kit sync align DEMO/book.json ; $kitpy -m claudia_kit sync check DEMO/book.json
```

As run on this copy: lint reported one note (a 460-word prompt), the dry run priced a 5 s take at $2.31 on the
built-in list and refused the second shot at a $3 cap, and `sync check` reported costs of 0.04 to 0.09 at rate 1.04 (run again in review, 23 November 2026, with the
same results).

## Limits

- English in practice: the lyric dictionary, the b, m and p check, the lint patterns.
- One performer per shot; no kind for dialogue between two people.
- Three HTTP providers and one image model. Web-only tools are outside it: use `scripts/build_web_pack.py`.
- `cut render` goes frame by frame: render a long film in `sections` and `join` them.
- Placing by lips can misread a long hold: pin such a take to its window with `knots`.
