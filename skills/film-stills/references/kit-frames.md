# Making stills from the command line: the kit's `frames`

The Claudia kit (MIT, claudia.gallery; installed with the `claudia` skill at `~/.claude/skills/claudia/kit`) has a
`frames` stage that makes stills with GPT Image on Replicate from a block of the shot book. It is character-agnostic:
the identity text, looks and world are the book's own words. Use it when no second agent with an image tool is doing
the stills, or to re-make a few with a hard spending cap.

Everything here was read from the kit's code and its help in November 2026. A dry run and `frames list` were run for
this note; **no paid still was made**, so the submit path is unverified here. Model names and prices are dated;
re-check them.

## Contents

1. Running it
2. The `stills` block of `book.json`
3. Commands
4. Money and safety
5. How it fits the data file of this skill

## 1. Running it

Needs Python 3.10 or newer with `numpy`, and `ffmpeg` on `PATH`. From the `kit/` folder (or with it on `PYTHONPATH`):

```bash
python3 -m claudia_kit frames --help
```

Where the system Python has no numpy, this works without installing anything:

```bash
uv run --no-project --python 3.13 --with numpy python -m claudia_kit frames --help
```

The key is read from the environment variable `REPLICATE_API_TOKEN` only. Never print it, never write it into a file
of the project, never copy an `.env` into a checkpoint.

## 2. The `stills` block of `book.json`

Every path is relative to the book's folder. With the book at `08-frames/out/kit/` (section 5), the sheets are three
folders up, in `07-sheets/out/`.

```json
{
 "subject": "<name>: <identity text, word for word, once>",
 "sheet": "../../../07-sheets/out/cast/C01.png",
 "looks": {"coat": "wearing <every garment that can come into view>"},
 "world": "One paragraph: the place, the light, the medium.",
 "defaults": {"aspect_ratio": "16:9"},
 "stills": {
  "S1":     {"prompt": "A cinematic film still: ... {subject} ... {look:coat} ... {world}",
             "images": ["../../../07-sheets/out/sets/lobby.png", "../../../07-sheets/out/cast/C01.png"], "aspect": "16:9", "quality": "high"},
  "S1-end": {"from": "S1", "prompt": "The same photograph from the same camera, a moment later: ..."}
 }
}
```

| Key | Meaning |
|---|---|
| `prompt` | The text sent. `{subject}`, `{world}` and `{look:NAME}` are replaced by the book's own words, as they are. A name the book lacks stops the run. |
| `images` | Uploaded in this order. Name them in the prompt as "the first image", "the second image". |
| `from` | A still's id or an image path. It goes up **first**, before `images`: this is how a last frame is an edit of its first frame. |
| `aspect` | A ratio (`16:9`, `9:16`, `3:2`, `2:3`, `4:3`, `3:4`, `1:1`, `auto`) or a size (`1536x1024`, `1024x1536`, `2048x1152`, `3840x2160` and others the model lists). Default: the book's `defaults.aspect_ratio`, else `16:9`. |
| `quality` | `low`, `medium`, `high` (default), `xhigh`, `max`; the kit also accepts `auto`, which it prices as `xhigh`. |

Output: `frames/<id>.png`, and `frames/<id>.json` beside it with what was sent (without the uploads), the prediction
id and its numbers.

The kit's prompt templates for takes fix the pronouns she/her; the `stills` prompts are your own text, so they carry
whatever pronouns the character has.

## 3. Commands

```bash
python3 -m claudia_kit frames make BOOK.json [IDS] --max-usd N [--quality Q] [--again] [--dry-run] [--timeout 600]
python3 -m claudia_kit frames edit BOOK.json ID --from SRC --max-usd N [--dry-run]
python3 -m claudia_kit frames list BOOK.json [IDS]
```

- `make` with no ids makes every still of the block, in order. One image per call.
- `edit` makes ID as an edit of SRC (a still's id, or an image path, uploaded first). The still must be in the block
  with its prompt; `--from` overrides its `from`.
- `list` shows each still as made, in flight, failed or not made, with its size and quality, and the stills' share of
  the ledger.
- `--quality` overrides the book for this run ("low or medium for drafts").
- `--max-usd` is required by `make` and `edit`, **also with `--dry-run`**.

What a dry run prints (run for this note on a two-still test book; nothing was sent):

```text
S1: frames/S1.png exists: left as it is (--again makes a new one and keeps this one)
--- S1-end: replicate openai/gpt-image-2.6-sunburst, quality high, 16:9, 1 image(s) in, $0.13 list (ledger and this run $0.00 -> $0.13, cap $1.00)
{ "prompt": "The same photograph from the same camera, a moment later: the door is open.", "aspect_ratio": "16:9",
  "quality": "high", "output_format": "png", "background": "opaque", "number_of_images": 1,
  "input_images": ["<upload frames/S1.png>"] }
dry run: 1 still(s) within the cap, $0.13 at list price; nothing was sent
```

## 4. Money and safety

- **Dry run, then a cap.** Show the director the dry run's total, get a yes, then run with `--max-usd` set to the
  agreed figure. The cap is on the whole ledger (`build/ledger.jsonl`), which stills share with paid takes.
- List prices in the code (Replicate, November 2026; re-check): low $0.05, medium $0.09, high $0.128, xhigh $0.25, max
  $0.50 an image. The ledger holds estimates at list price, not invoices.
- **A still that exists is left alone.** `--again` makes a new one and keeps the old as `frames/<id>.<n>.png` with its
  record; `n` is never reused.
- **A paid submit is never retried by the kit.** A still in flight is collected by the next `make`, never sent twice.
  If a submit did not come back cleanly the kit says the image may or may not have been made and marks it uncertain:
  check the provider's dashboard before sending it again.
- A missing attachment stops the run at that still; stills earlier in the same run have already been sent.

## 5. How it fits the data file of this skill

The kit keys stills by id and fixes the path (`frames/<id>.png`, beside its book, with `build/ledger.jsonl` there
too); the data file of this skill names a `file` per still. In a film under the folder standard
(`film-project`, `references/layout.md`) the kit's book folder is `08-frames/out/kit/`, so its `frames/` and `build/` stay inside a
git-ignored `out/` and no new top-level folder appears. The `book.json` there is git-ignored as well: build it with a
tool in `tools/` from the tracked prompts (`08-frames/prompts/`) and shot rows (`06-production/shot-inputs.json`),
never keep its only copy there, and record each pick in `08-frames/picks.json`. Use one or the other for a project:

- A new project that will also run its takes through the kit: keep the stills in `book.json`'s `stills` block, and
  keep checks and notes in a sibling file keyed by the same ids.
- A project with its own shot data file and a stills agent: stay with that file.

`scripts/stills_status.py` reads both (`stills_status.py 08-frames/out/kit/book.json`; `--frames-dir` names the
kit's folder, relative to the book), and
`scripts/contact_sheet.py 08-frames/out/kit/contact-01.jpg 08-frames/out/kit/frames` makes the sheet. The kit's `shotbook`, `run`, `sync` and `cut` stages belong to `film-seedance`, `film-takes` and
`film-conform`.
