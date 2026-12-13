# The cut review page (step 10)

One page per cut version, in `12-notes/pages/`, for the director to watch the cut, see where every frame came from,
and read what happened to his last notes. Film 6 generated one for every version (14 pages, v3 to v4d);
film 4 wrote eleven by hand, cut v2 to cut v3k. This skill's builder generates the page
from the files the other skills write; a new version gets a new page and the old ones stay.

```bash
# Run from the film root. Only the lead runs --render, outside the Codex sandbox.
python3 "$BOOKS/scripts/cut_sheets.py" 11-cut/out/film-rough-v4b.mp4 11-cut/edit-decisions.json 11-cut/out/v4b
python3 "$BOOKS/scripts/take_strip.py" 09-takes/flow/out/S040-t02.mp4 11-cut/out/pool/S040-t02.jpg --frames 6     # one per pool clip
python3 "$BOOKS/scripts/build_cut_review.py" 11-cut/edit-decisions.json --film 11-cut/out/film-rough-v4b.mp4 \
        --takes 09-takes/takes.json --verdicts 09-takes/verdicts.json \
        --lip 12-notes/lip-table-v4b.json \
        --response 12-notes/response-v4b.json --iterations 12-notes/iterations.json --reuse 12-notes/reuse-v4b.json \
        --strips 11-cut/out/pool --sheets 11-cut/out/v4b --out 12-notes/pages/review-v4b.html
python3 "$BOOKS/scripts/check_pages.py" 12-notes/pages/review-v4b.html --render 12-notes/out/page-shots-v4b
```

## 1. Where each part comes from

| Part of the page | File | Written by |
|---|---|---|
| segments, sections, acts, open slots, archive | the edit (`11-cut/edit-decisions.json`) | film-conform |
| the clean and the labelled cut | the cuts (`11-cut/out/NAME.mp4`, `NAME-labelled.mp4`) | film-conform |
| take verdicts and windows | `09-takes/verdicts.json` | film-takes |
| kept takes with verdicts (the pool) | `09-takes/takes.json` | film-takes |
| lip check rows | the lip table (`12-notes/lip-table-<ver>.json`) | film-takes |
| "You said / Answer" rows | `12-notes/response-<ver>.json` | film-conform |
| history per shot | `12-notes/iterations.json` | film-conform (appended at every version build) |
| reuse counts | the reuse table (`12-notes/reuse-<ver>.json`, from `check_edit.py --reuse-json`) | film-conform |
| pool strips, contact sheets, one frame per second | `11-cut/out/pool/<id>.jpg`, `11-cut/out/<ver>/contact-NN.jpg`, `persec-NN.jpg` | this skill (`take_strip.py`, `cut_sheets.py`) |

Supply `--verdicts`. The pool excludes unjudged takes and rejected entries. An active take without a usable
verdict stops the build. Check the source ids against `film-takes` section 3 before generating history,
strips or contact sheets. Do not pass old rejection notes, clips or thumbnails into director data.

The page reads production facts from the source files. If a number on it is wrong, the file it came from is wrong: fix that file and build
again. A part whose file is not given is shown as one line saying which file and which skill would supply it.

## 2. What the page holds, top to bottom

1. **The player, opened paused.** One `<video preload="metadata">`, never autoplay. A **Clean / Labelled**
   switch above it keeps the playhead and the paused state (the labelled cut has segment, clip and timecode
   burned in). A readout shows the time and the segment under the playhead, and the matching row in the
   segments table is outlined. The player is sticky on wide screens and scrolls away at phone width.
2. **Section and act jump buttons** under the player, one per section in film order with its start time; an
   act table when the edit carries `acts`. A jump pauses and seeks; it never plays.
3. **Your notes, and what happened**, from the response file: note id, where (a jump button, the segment, the
   label, a screenshot link), "You said" (his words, verbatim), the answer (what changed, and how it was
   checked), the status (FIXED green, PARTLY FIXED or SEEN yellow, OPEN red), the kind (edit, still, take,
   code, graphics, text) and where an open note is routed. Corrections are their own rows, marked. Then
   "Not clean yet" and "Not checked yet": what is still wrong that he did not mention, and what nobody has
   looked at. This section is first after the player because it is what he opens the page for.
4. **All segments**, click a row to jump: number, time, source (take or clip id, code piece and version,
   archive id, slate), layer, lyric, the reason, the take's verdict. Slates and black are red.
5. **History per shot**, folded per shot: each version that used it, with date, segment, source, code version,
   and the first 12 characters of the still's and the file's SHA-256. A new still hash is a still regeneration;
   a new code version is a code change. This answers "did anything change in that shot since v3".
6. **Sung shots: lip check**, from the lip table: segment, master time with a jump button, the line, the take,
   speed, residual, the verdict given by eye on the mouth strip, a link to the strip, the note. Film 6's strips:
   every second frame of the cut, cropped to the mouth, with master time, the word sung (Whisper word times,
   +-0.1 s), the mouth opening and the vocal stem's waveform. The residual is kept for reference; the verdict is
   by eye.
7. **Reuse count**, rule shown in the heading: a file at most 3 times, a moment at most twice; rows over it red.
8. **Placeholders and open slots**: every slate or black segment and every open slot of the edit, with what
   will fill it and why it is still open.
9. **The pool of kept options**, each with a six-frame strip, its verdict and why, and where it is in the
   cut; green rows are in use. The director can then say "swap segment 23 for S040-t02" with an id from the
   page. Film 6's pool listed 162 clips.
10. **Contact sheet, one frame per segment, and the film at one frame per second**, from `cut_sheets.py`: the
    whole cut readable in one scroll, each tile labelled with its time, segment and source.

## 3. Rules

- **Nothing plays by itself.** No autoplay, `preload="metadata"`, every jump pauses first.
- **Relative links, checked.** The film, the labelled film, strips and sheets are linked relative to the page;
  the build fails when a file it would link is missing. Serve the project folder (`scripts/serve.sh`) and open
  the page by its path.
- **One page per version, never overwritten.** `review-v4b.html` stays when `review-v4c.html` is built; the
  earlier page is how the director compares.
- **The labelled cut is the same edit with labels burned in**, made by film-conform from the same edit data. Check
  that the two files have the same length before building the page; the switch keeps the time only if they do.
- **Real footage that is research only is said to be so on the page.** Film 6's talks layer carried the line
  "All talk footage is research only, rights not cleared" above its table.
- **Check the page, then look at it**: `check_pages.py --render`, and inspect all four views and interactions per section 9 of the main skill.

## 4. What film 4's hand-written pages added

Film 4's pages were written by hand per cut. Kept from them, and built into the generated page:

- the toggle between cut and graphics versions that keeps the time;
- a "What this version changes" table first (here: the response file's FIXED rows);
- crops of the fixes at 2 to 3x from the export, with frame ranges: put them in the response row's `checked`
  text as file links, or in the sheets folder;
- "Not clean yet" at the end: what is still visibly wrong, and what was only measured, never watched or heard.

## 5. Notes back

The director answers on the page's terms: segment numbers, pool ids, times from the readout, or a screenshot. Section 6 describes a future control. His notes go into `12-notes/NOTES-<ver>.md` verbatim; film-conform routes each line by kind
(edit, still, take, code, graphics, text) and writes the next response file; film-director keeps the checkpoint
record. The next version's page shows the answers.

## 6. Notes by clicking on the frame (to build)

Not built yet: `build_cut_review.py` does not have it (December 2026). The idea comes from huashu-motion's studio
and inbox (MIT), written here in our own words. Today a note cites a label or a screenshot, and the agent has to
find the frame again. A click records where it is, so nobody guesses.

What the feature does:

- **The director pauses, then clicks on the picture.** The click opens a small text box at that point. His words
  go in as typed. A click while the film plays only pauses it and asks for a second click, because a moving frame
  gives the wrong frame. Clicking the picture never starts playback.
- **The click records**: the version name, the view (clean or labelled), the time (`m:ss.ss`, seconds with two
  decimals, the readout's format and the one the response file's `at.time` uses; not frames after the dot) and the
  film frame number, both read the same way as the readout so they always agree, the segment under the playhead and
  its source from the edit data the page already holds, and the point as x,y. The point is stored twice: as a fraction
  of the picture (0 to 1, measured inside the video's drawn rectangle, so letterbox bars and page width do not move
  it) and in master pixels. When the edit names layers (graphics, tags, code pieces) the layer under the playhead is
  recorded too.
- **Each click becomes a note row** in a "Notes on this version" list under the player: number, time with a
  jump button (pause, then seek), segment, his words. A dot marks the point on the frame while the playhead sits
  on that frame. Frame step buttons and keys (one frame back and forward) let him land on the exact frame first.
- **Nothing leaves the machine.** Use only local storage for notes. Rows are kept in the
  browser's local storage under the page's version name, so a reload keeps them. A **Copy notes** button copies
  the rows as Markdown lines and as JSON, the way the lip-sync pick page copies its picks. He pastes them to the
  agent; film-conform asks before saving them verbatim into `12-notes/NOTES-<ver>.md`, and the JSON goes beside
  it as `12-notes/clicks-<ver>.json`.
- **The page does not edit a note after it is copied.** A correction is a new click.

What the agent does with a clicked note is film-conform's notes loop: look at that frame and a crop around the
point before changing anything.

When it is built, check it like the rest of the page: `check_pages.py --render`, plus screenshots with two notes
placed, at 1440 and 390 px, light and dark, in the clean and the labelled view, and one click made while playing.
