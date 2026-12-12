# The web pack: takes run by hand on a website

Contents: [When](#when) · [Build it](#build-it) · [From the take plan](#from-the-take-plan) ·
[What a pack holds](#what-a-pack-holds) · [The page](#the-page) · [Hand-written jobs](#hand-written-jobs) ·
[The round](#the-round) · [What the builder checks](#what-the-builder-checks)

## When

The provider's website is where plan perks live: free seconds, and "unlimited" on models a plan includes. A person
has to click there. The pack makes that five minutes a take with no decisions left: the files in upload order, the
prompt to paste, the settings to choose, and a page that keeps count. Film 2 ran its sung takes this way and paid
nothing.

The pack sends nothing and spends nothing. The director uploads, generates and downloads.

## Build it

From kit jobs (after `shotbook build`):

```sh
python3 scripts/build_web_pack.py 09-takes/seedance/out/build/jobs --out 09-takes/seedance/out/web-r04 \
    --round r4 --budget 60 --notes 09-takes/seedance/notes-r04.json --save-to "09-takes/seedance/out/raw/" \
    --title "Sung takes, round 4" --lead "The four hooks, each from the new first frame."
```

| Option | Meaning |
|---|---|
| `JOBS_DIR` | A folder of job files, `<id>.json` |
| `--out DIR` | The pack folder, `09-takes/seedance/out/web-rNN/` (it holds copies of the media and the page, so it lives in `out/`). Nothing is written outside it; every file is written beside its final name and renamed |
| `--root DIR` | What the jobs' paths are relative to. Default: the nearest folder above `JOBS_DIR` that holds `book.json` (the kit's book folder, `09-takes/seedance/`), else two folders above `JOBS_DIR` |
| `--ids A B` | Only these jobs, in this order |
| `--round TAG` | Done ticks are keyed `<id>-<TAG>`, so a tick from an earlier round does not carry over |
| `--budget N` | The free seconds available; the page shows seconds ticked against it, and the builder warns when the plan is over it |
| `--notes FILE` | Per-job notes and states (below), kept as `09-takes/seedance/notes-rNN.json` |
| `--title`, `--lead` | The page's heading and one paragraph under it |
| `--save-to TEXT` | Where the downloads should go, as text on the page |
| `--model-label`, `--image-label` | The model and mode as the site names them, for jobs in reference mode and in image mode. Defaults: "Seedance 2.5, reference (omni) mode" and "Seedance 2.5, image-to-video from a first frame" |
| `--force` | Package jobs whose checks fail, with the failures shown on their cards |

Notes file:

```json
{"S48": {"note": "Run: the new first frame, stand mic only. It replaces the take in the cut.", "state": "go", "title": "Second hook, close"},
 "S30": {"note": "Not needed: the other take is on the song to the frame.", "state": "skip"},
 "S22": {"note": "Wait: its first frame is being re-made.", "state": "wait"}}
```

`skip` greys the card, removes its tick and leaves its seconds out of the plan. Keep such cards on the page with the
reason: the director should see why a shot is not being run.

## From the take plan

In a project with the pre-production package, the take plan is the `take` object of each row of
`06-production/shot-inputs.json`. film-motion owns the schema (`film-motion/references/take-plan.md`, example rows in
`film-motion/templates/take-plan.json.tmpl`); if its field names change, film-motion's schema wins and this builder
follows. `--plan` reads the rows whose `take.supplier` is `seedance` instead of a jobs folder:

```sh
python3 scripts/build_web_pack.py --plan 06-production/shot-inputs.json \
    --out 09-takes/seedance/out/web-r01 --round r1 --budget 60 --save-to "09-takes/seedance/out/raw/" \
    --generate-now 09-takes/generate-now.json
```

The fields it reads (paths relative to the project root: the folder holding `project.json` above the plan, else the
plan's folder, or `--root`):

```json
{"id": "S040", "title": "First hook", "stillVerdict": "GO",
 "take": {"supplier": "seedance", "model": "Seedance 2.5, reference mode", "approach": "seedance-reference",
          "inputs": {"still": "08-frames/out/current/S040-start.png",
                     "references": ["07-sheets/out/cast/C01.png"],
                     "stem": "09-takes/seedance/media/S040-vocal-window.wav"},
          "stillSha256": "<sha256 of the still when the prompt was written>",
          "promptFile": "09-takes/seedance/prompts/S040.md", "outputs": 1, "retries": 1, "secondsPerOutput": 5,
          "rate": {"amount": 0, "per": "second", "unit": "credits", "read": "<date, from the provider's own quote>"},
          "ceiling": 0}}
```

| Field | Use |
|---|---|
| `approach` | `seedance-reference` only. `seedance-elements` and `seedance-start-end` are refused (`untested.md`) |
| `inputs.still` | `@Image1`, the first frame |
| `inputs.references` | one face sheet, `@Image2`. Empty: an image-to-video job from the still (no sheet, no `@Image`). Two or more: refused, that is elements |
| `inputs.stem` | the gated vocal window, `@Audio1`, in `09-takes/seedance/media/`; must be exactly `secondsPerOutput` long. Cut it from the stem with `cut_window.py` first. None is refused unless `silent` is true (sound off) |
| `promptFile` | read whole into `prompt.txt`. An empty field stops the build: Claude writes the prompt from the still first |
| `secondsPerOutput` | the duration, whole seconds |
| `outputs`, `retries`, `rate`, `ceiling` | first pass = outputs x seconds x `rate.amount` (or x `rate.amount` when `rate.per` is `output`); full retries uses outputs + retries and must stay within the ceiling. A rate amount of 0 (not filled) prices nothing; film-motion's checker warns on it |
| `stillSha256` | compared with the still on disk; a different file stops the build ("look at the new still and rewrite the prompt") |
| `resolution`, `aspectRatio` | optional additions of this skill; default 720p and 16:9 (everything is made at 720p first) |

`--ids` picks rows; `--notes` works as below. Rows of other suppliers are ignored. film-motion's
`check_take_plan.py` checks the whole plan and its budget; this builder checks only the Seedance rows it packs.

**The generate-now clips.** With `--generate-now FILE` the builder merges one clip per packed job into the list
film-flow's `make_flow_cards.py` writes, a JSON object whose `clips` list film-books renders. Each Seedance clip has
`id`, `title`, `supplier` ("seedance"), `model`, `approach`, `paid`, `seconds`, `outputs`, `retries`, `credits`,
`creditsWithRetries`, `unit`, `ceiling`, `first`, `firstSha256`, `firstOnDisk`, `prompt`, `promptFile`, `pack` (the
folder in the pack), `reason` ("no-take"), `wait` (a `--notes` state of wait, or no still on disk) and `problems`.
Earlier Seedance clips are replaced; every other clip and the file's other keys are kept. Skipped jobs and rows whose
`stillVerdict` is not GO, PASS or APPROVE are left out. `make_flow_cards.py` likewise keeps every non-Flow clip, so the
two builders may run in either order.

Nothing runs until the director's C7 yes with a number for the plan (film-director).

## What a pack holds

One folder per job, `<id>-<title>/`, with the files **named in upload order**:

```
1-first-frame.png      @Image1
2-face-sheet.png       @Image2
3-last-frame.png       @Image3, when the job has one (or the role named in image_roles, for a trial)
audio-<id>.wav         @Audio1, exactly the take's length
audio-<id>.mp3         the same at 320 kb/s, in case the site refuses WAV
prompt.txt             pasted whole
settings.txt           model and mode, duration, resolution, aspect ratio, sound, which upload is which, where to save
```

## The page

`index.html` is one file with no dependencies. At the top, five steps:

1. Open the model in the mode that takes reference images and audio.
2. Upload in the order on the card.
3. Set duration, resolution, aspect ratio and sound as on the card. **If the site names the uploads differently from
   @Image1, @Image2 and @Audio1, keep the order and use the site's names in the prompt.**
4. Paste the whole prompt. Generate one take. Check that the lips move on the words and nowhere else. Tick done.
5. Download under any name.

Each card has both images with links to open them, an audio player with the window's length and peak level, the
settings line, a copy button for the prompt and one for the folder path, the note, and a done tick. Ticks live in the
browser (localStorage) and add up the seconds used, shown against the plan and the allowance ("first passes only; add
your retries").

The page holds each job folder's absolute path on the machine it was built on (for the copy button). It is a working
page for the person running the takes: do not publish it or send it on without rebuilding it elsewhere.

## Hand-written jobs

No kit needed: copy `templates/settings.json.tmpl` to `09-takes/seedance/jobs/<id>.json`, fill it (its paths are
relative to the film's root), cut the window with `scripts/cut_window.py` into `09-takes/seedance/media/`, and pass
`--root <film>`. The builder needs `id`, `prompt`, `duration`, `resolution`,
`aspect_ratio`, `images` (first frame, sheet, optional last frame) or `first_frame`, `audio` (one window, or empty)
and `generate_audio`. An untested trial with more images (`untested.md`) adds `image_roles`, one name per image in
upload order. The other keys in the template are what the kit's `run` and `sync` read, so a hand-written job
can move to the API route later.

## The round

1. Build the pack; open nothing that plays unless the director is there.
2. The director runs the cards and saves the downloads.
3. The downloads stay in `09-takes/seedance/out/raw/` under the site's own names, never renamed or moved; the
   director logs them in `09-takes/log.md`. film-takes' `ingest_takes.py` (`--takes-dir 09-takes/seedance/out`)
   matches each to its shot, records it in `09-takes/takes.json` and makes `out/<ID>-tNN.mp4`. For the kit, hard-link
   each one (`ln`) as `09-takes/seedance/out/takes/<id>/take-N.mp4` with the next free N (never reuse a number; the
   book's `takes` key names that folder).
4. Place and review each take (film-takes): `sync align`, `sync check`, then eyes on the take with the song laid
   over. Copy the kept take's sync map to `09-takes/seedance/sync/<ID>-tNN.sync.json`.
5. Record the result on the card for the next build: "Done: in the cut (sync cost 0.15)", "Not needed: ...".
6. A new round gets a new `--round` tag.

A downloaded take of unknown origin is matched to its shot by its first frame (film-takes).

## What the builder checks

Before the first file is written: every file a job names exists; the audio is as long as the take (within 0.05 s)
and is not silent; the prompt names every input the job has and no input it lacks; the duration is a whole number.
From `--plan`, also: the first frame's SHA-256 equals `stillSha256` when given, and the planned credits are within
the row's ceiling.
Any failure stops the build with nothing written, unless `--force`.
