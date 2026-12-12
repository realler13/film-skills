# The data file: fields, states, rounds

`templates/card.schema.json` is the formal shape and `templates/example-book.json` a small worked example with
invented content. This file explains the fields that need explaining. The shape is the regeneration data file of
film 2 made generic; that film's own file builds unchanged (its `veo`, `seedance` and `lyric` keys are read as
aliases).

## Ground rules

- **One file is the source.** Prompts, checks, file names and reasons live here. The page and the text twin are
  outputs. A correction made on the page is lost at the next build, so nobody edits the page.
- **Paths are relative to the data file's folder**, never absolute. The page links to the same files by relative
  path, so the folder can move, be served, or be zipped.
- **Frames are zero-based and out points are exclusive**: `"film": [120, 216]` is 96 frames, 120 to 215.
- **Ids are strings and never reused.** A director's note comes back as "12: the door is wrong"; if 12 meant another
  shot last week, the note lands on the wrong shot. An inserted shot gets a new id (`12a`), not a renumbering.
- **Unknown keys are kept and ignored**, so a project can store what it needs beside a card: the answer of a prompt
  checker, the name of the tool call that produced a prompt, per-round summaries.
- **Whoever assembles the file writes `book.json.part`, checks that it parses, then renames it.** With several
  agents writing prompts, one agent assembles; the others return their cards as results.

## Top level

| Key | Meaning |
|---|---|
| `title`, `label`, `lead` | heading, the small line above it, one or two sentences on what this round is |
| `question` | the one numbered question the page exists to answer, with its default |
| `howto` | numbered steps for working through the page |
| `fps` | the film clock; needed for timecodes, seconds and the review page |
| `takesDir` | where takes are saved; shown before each save name and searched for takes |
| `budget` | `{total, unit, label}`: an allowance the ticked cards are summed against |
| `film` | review page: the film file, or `{file, captions}` with a separate `.vtt` |
| `sheets`, `looks`, `places`, `props`, `references` | reference cards, grouped |
| `shots` | the cards, in film order |

## A shot

| Key | Meaning |
|---|---|
| `id`, `title` | required |
| `film` (or `startFrame` and `endFrame`) | the shot's range on the film clock |
| `round` | which round this card belongs to (default 1) |
| `action` | the project's own word: keep, regenerate, new, edit only |
| `line` | the sung or spoken line, or what the sound does here |
| `why` | the fault found, with its evidence; the reason the card exists |
| `sung` | lips must match the sound |
| `provenance`, `label` | where the picture comes from, and the label it carries on screen or in credits |
| `frame`, `now`, `plate` | a picked frame; the shot as cut now; or the current video to take a middle frame from |
| `still`, `lastFrame` | a still to make: `file`, `images` (attachments in order), `prompt`, `check` |
| `video` | the take to run: `tool`, `mode`, `model`, `aspect`, `seconds`, `first`, `last`, `prompt`, `saveAs`, `useFrom` |
| `alternatives` | other routes, folded on the card; `"route": true` means the shot is going that way |
| `uploads` | files to upload by hand, in order: `label`, `file`, `note` |
| `audio` | a sound file to hear on the card |
| `checks` | what to look for before the take goes in |
| `edit`, `note` | what the edit does with it; anything else |
| `cost` | the card's cost in the budget's unit, when it is not `video.seconds` |
| `framing`, `moves`, `graphic`, `faceCheck` | board fields |
| `status` | a hand-set state, only when files cannot tell |

The content of these fields is not this skill's: still prompts and attachment order come from `film-stills`, video
prompts from `film-flow` and `film-seedance`, checks and verdicts from `film-takes`, provenance and labels from
`film-director`.

## States, and how the builder decides

The first rule that applies wins:

1. `status` is set by hand: that state, with its label.
2. `still.file` is named and not on disk: **still** ("still to make").
3. `lastFrame.file` is named and not on disk: **still** ("last frame to make").
4. An alternative has `"route": true`: **elsewhere** (the alternative's name). If one of the card's `uploads` is
   missing, **still** ("an upload is not made yet") instead.
5. The take is on disk (`take`, else `video.saveAs`, looked for in the takes folder): **take** ("take in").
6. There is a `video` block: **ready** ("ready to run"), or **still** if an upload is missing.
7. Otherwise: **edit** ("edit only").

Consequences worth knowing:

- **Put the round in `saveAs`** (`R3-12-door.mp4`). The take of an earlier round, still on disk, would otherwise
  mark the new round's card "take in".
- **Takes downloaded under the site's own names are not found by name.** On film 2 the director saved takes under
  whatever name the site gave and they were matched to shots by first frame afterwards (the `film-takes` skill);
  write the matched file name into the card's `take` and build again.
- **A state is a fact about files, not a verdict.** "Take in" means a file arrived. Whether it is good is the
  review's answer (`film-takes`), recorded in the review's own files.
- A reference card is "made" when its `file` is on disk.

## Rounds and history

A round is one pass of make, review, decide. A shot that fails review gets a new card for the next round:

- raise `round`, rewrite `why` with what the last round showed, change the still or the prompt, and change `saveAs`;
- move the old card's fields under a key named for the old round (`"r3": {...}`), so the file still says what was
  tried. The builder ignores those keys; the next writer reads them.

Done ticks are keyed `<id>-r<round>`, so the new card starts unticked. The page opens on the latest round when the
file has more than one.

## The browser's side

Ticks and notes are stored in the browser's local storage under a name made from the title (`--storage-key` sets
it). They are the person's own record on that browser at that address: `file://` and `http://127.0.0.1:PORT` are
different stores, and so are two ports. Keep the address and the storage key the same between builds, and never
treat a tick as project data: the project's record is the files on disk and the decisions log.

## Checks the builder makes

Errors (nothing is written): no `shots` list, a shot without an id, an id used twice, an empty or backwards range,
an unknown `status`, a URL or payload where a file path belongs, a `budget.total` that is not a number.

Notes (the page is written): a shot without a title, a `video` block without a prompt, a range that starts before
the previous one ends, a first or last frame that a `video` block names but that is not on disk, links that leave
the page's folder, and private details: a path under a home folder, an email address, an image as a base64 payload,
any word given with `--forbid`. With `--public` the private details are errors.

`build_book.py DATA.json --check` runs all of this and writes nothing.
