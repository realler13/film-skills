# The adapted kit

This folder is a copy of the Claudia kit (`claudia_kit` 0.2.0), adapted from the Claudia kit, MIT, claudia.gallery.
The licence is `LICENSE` in this folder and stays with every copy. `README-UPSTREAM.md` is the kit's own README,
unchanged: it describes the original, so where it and this file differ, this file is right for this copy.

The package keeps its name, `claudia_kit`, so every command in the upstream documentation still runs:

```sh
cd <this folder>
uv run --no-project --python 3.13 --with numpy --with pillow python -m claudia_kit <stage> --help
```

Stages: `lyric`, `songmap`, `frames`, `shotbook`, `run`, `sync`, `cut`.

## What was changed (November 2026)

| File | Change | Why |
|---|---|---|
| `claudia_kit/shotbook.py` | The book's `character` is required (upstream falls back to its own character's name) | A generic kit must not put another character's name in a prompt |
| `claudia_kit/shotbook.py` | New book key `pronouns`: `"she"` (default), `"he"`, `"they"`, or a dict `{"subj", "obj", "poss", "own", "plural"}`. Every fixed sentence of both prompt forms uses it, with verb agreement for `they` | Upstream writes she and her into every prompt |
| `claudia_kit/shotbook.py` | New key `delivery` on the book or on a shot: `"sung"` (default) or `"spoken"`. Spoken writes `says "<words>"`, `@Image1 speaks @Audio1`, `do not re-voice` and a default manner of "calm and natural" | A spoken line run as a sung line. The wording is untested on a paid take |
| `claudia_kit/shotbook.py` | The default manner follows the pronoun; lint patterns accept her, his and their; lint messages name no pronoun | The same |
| `claudia_kit/shotbook.py` | A group line reads "`<name>`'s mouth stays closed while the group sings" | The upstream sentence used "they" for the group, which collides with `pronouns: "they"` |
| `claudia_kit/run.py` | Upload content types come from a fixed table (`.wav` is `audio/x-wav`) | Python 3.14 guesses `audio/vnd.wave` for a WAV where 3.13 guessed `audio/x-wav`; a film's notes record WAV uploads labelled wrongly under 3.14 |
| `claudia_kit/cut.py` | `cut sheets` passes `-fps_mode passthrough` instead of `-vsync 0` | ffmpeg n9.1 stops with "Unrecognized option 'vsync'" |
| `claudia_kit/sync.py`, `claudia_kit/run.py` | Printed messages and comments say "the lips", "the mouth" | No behaviour change |
| `claudia_kit/common.py`, `claudia_kit/run.py`, `examples/demo.py` | New book keys `takes` (the folder the takes go in, default `takes`, as upstream) and `ledger` (the spend ledger, default `<build>/ledger.jsonl`, as upstream). The template sets `takes` to `out/takes`, `build` to `out/build` and `ledger` to `ledger.jsonl` beside the book | A film keeps every media file in an `out/` folder (film-project's layout, 30 November 2026); upstream fixed takes at `takes/` beside the book; the ledger is the spend record, so the layout keeps it tracked as `09-takes/<supplier>/ledger.jsonl` |
| `examples/book.json` | The example performer is an invented character with `pronouns` and `delivery` written out | The example must not assume a character |

Nothing else differs from upstream: the window, the gate, the timeline, the lint checks, the ledger's contents, the cap, the
providers and the sync are the kit's own.

## What was checked, and what was not

Checked on ffmpeg n9.1 with Python 3.13 (through `uv`), spending nothing: the demo end to end (`examples/demo.py audio`,
`songmap all`, `shotbook build`, `lint`, `show`, `board`, `run --dry-run`, `demo.py takes`, `sync align`, `sync check`,
`cut render --draft`, `cut sheets`), `shotbook show` with each pronoun set and with `delivery: "spoken"`, and a book
with only a voice file (`songmap phrases`, `songmap lines`, `shotbook build`).

Not checked: any paid submit from this copy. The content-type table is the label Python 3.13 sent when uploads worked;
no upload was made with the patched code. The spoken wording has never been sent to a model.

## Limits that remain

- English in practice: the lyric model's dictionary, the b, m and p consonant check and the lint patterns.
- One performer per shot. The actions you write in a timeline are sent as you wrote them: use the performer's own
  pronouns there yourself.
- Three HTTP providers for takes and one image model for stills; web-only tools are outside it (see
  `../build_web_pack.py`).
