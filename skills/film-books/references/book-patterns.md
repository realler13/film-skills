# Book patterns: six pages that worked, and what each one taught

Worked examples from two AI music videos and from the Claudia kit. They are examples, not assumptions: the films
used a designed, fictional character, Veo in Google Flow and Seedance, and a 24 or 30 fps clock. A documentary keeps
the patterns and changes the fields (provenance, labels, sources).

Contents: 1 the regeneration book · 2 the upload-pack page · 3 the shot book · 4 the review page · 5 the shot board
and its two traps · 6 the kit's board sheet and cut sheets · 7 what carries over to any project.

## 1. The regeneration book (film 2, "Please Approve")

**What it was for.** A finished cut had been reviewed and 30-odd shots needed a new still, a new take or both. The
director ran every take by hand in a browser. The book was the page they worked from, from the second round of the film to the fifth.

**How it was built.** One data file (`regen.json`) and one generator (standard library plus ffmpeg) that wrote
`index.html` and a text twin (`REGEN-LIST.md`) into the same folder. The page was opened from disk.

**A card held**, top to bottom:

- the shot id, title, the round, a status pill and a "done" tick;
- the action, the film range in frames and as timecode, the length in seconds, a "sung" flag;
- the line being sung or spoken there;
- **why** the shot is on the page: the fault found, with its evidence ("the take sings the line too slowly, so the
  edit runs it at 1.7x and 2x");
- pictures side by side: **now in the cut** (the middle frame of the current plate, extracted once), the **new
  first frame** and the **new last frame**, each linked at full size, with a "not made yet" box until the file
  exists;
- the settings line (mode, model, aspect ratio, seconds) and links to the frames to upload;
- the video prompt in a box with a **Copy** button;
- the file name to save the take under, with a copy button, and which part of the take the cut wants;
- folded away: the still prompt with its attachments in order, the alternative route with its cost, and the checks
  to run before the take goes in.

**Status came from files on disk**: still to make, last frame to make, ready to run, take in, made by another
route, edit only. Nobody set a status by hand; the page was built again after stills or takes arrived.

**Filters** by status, by round, "not done yet" and "sung". The page opened on the latest round, and the lead said
which filter to press ("Filter Round 5").

**Done ticks** were kept in the browser, keyed `<id>-r<round>`, so a tick from round 3 did not mark the round 4
remake of the same shot as done.

**The data file kept history.** The current card sat at the top level of a shot; earlier rounds were kept under
`r3`, `r4`. Per-round summaries (`round3`, `round4`, `round5`: which ids need stills, which need takes, notes) sat
beside the shots. Reference cards (`looks[]`, `places[]`) carried the picture, what it is used for, what to attach,
what to take from a reference picture and what to ignore, the fixed wardrobe or place text, and the prompt.

**The assembling agent wrote `regen.json.part`, checked that it parsed, then renamed it.** Several agents had
written the prompts; one assembled the file.

`scripts/build_book.py` with `templates/book.html` is this page, generalised. It was run on the film's own data file
(55 shots, 9 reference cards) to check it.

## 2. The upload-pack page (film 2)

**What it was for.** Ten sung takes had to be run by hand on a video site, each from two images and a clip of the
vocal. Uploading the wrong file, or in the wrong order, wastes a paid take.

**The pack.** One folder per job with files **named in upload order**: `1-first-frame.png`, `2-face-sheet.png`,
`audio-<id>.wav` and a 320 kbit/s `.mp3` in case WAV is refused, plus `prompt.txt` and `settings.txt` (model, mode,
duration, resolution, aspect ratio, sound on, which upload is which name in the prompt, where to save the result).
The `film-seedance` skill owns what goes into a pack; its `scripts/build_web_pack.py` writes the folders and a
standalone page for them.

**The page.** A card per job: both images, an audio player, the prompt with a copy button, the settings line, a
status note, and a done tick. The ticks also **summed the seconds used against the site's free allowance**, because
free seconds were a real budget line, and the line said what it left out ("first passes only; add your retries").
Allowances change: read the current one from the site before writing it into `budget`.

**Page instructions that carry over**: choose the mode that takes reference images and audio; upload in the order
given; "if the site names the uploads differently, keep the order and use its names in the prompt"; paste the whole
prompt; generate one take; check that lips move on the words and nowhere else; tick done; download under any name.

**Details that mattered**:

- cards for jobs already done or no longer needed stayed on the page, greyed, with the reason, so nobody wondered
  where a shot went;
- the builder never wrote outside its own output folder and wrote each file beside its final name before renaming;
- that page showed the pack's absolute folder path with a copy button. Useful on one machine, but it puts a home
  folder path in the page: use a path relative to the project (`build_book.py` reports absolute home paths).

In the data file this is a shot with `uploads` (label, file, note, in order), a `video` or an alternative with the
prompt, a `cost`, and a top-level `budget`.

## 3. The shot book (film 2, first production round)

A page for the first pass through every shot: a timeline, per-shot timecodes, the seed image to download, the prompt
with a copy button, a player for the take once it existed, and the full cut. It was generated with a text twin
(`SHOT-LIST.md`). The text twin matters more than it looks: agents read and search the Markdown, the director reads
the HTML, and both come from the same data.

## 4. The review page (film 1, "Arch, by the Way")

**What it was for.** One page to watch a cut and get to any moment in it.

- The film in a `<video controls playsinline preload="metadata">`: nothing loads or plays until asked.
- A row of buttons, one per cut worth looking at, each jumping to a film frame (`currentTime = frame / fps`).
- A list of all shots with "play from this shot".
- For the graphics hand-off: a list of cues, the prompt for the chosen cue, a copy button, and "play this cue".
- Links to everything a reviewer needs next: the clean film, the numbered per-shot clips, seed images, the take
  choices and review notes, the prompts as Markdown.

It was a template file with markers (`<!--PROMPTS-->`, `<!--SONGSHOTS-->`) that the builder replaced with JSON inside
`<script type="application/json">` blocks. `templates/review.html` uses the same idea (`<!--BOOK:DATA-->`) and adds a
frame readout, single-frame steps, "play this shot" that stops at the shot's end, and a note box per shot whose
notes copy out as one message by shot id.

It was served by `python3 -m http.server 3104 --bind 127.0.0.1 --directory <the film's folder>`.

## 5. The shot board (film 1), and its two traps

A generation board: every shot with its seed image, prompt and downloads, built by one script from the shot data.

**Trap 1: images as base64 payloads.** The board was opened as `file://`, where a browser refuses same-origin
downloads, so the builder wrote every image again as a base64 string inside a `.js` file: 118 payloads, 105 MB,
beside the page. They then appeared in every text search of the project and had to be excluded by name. The cure is
the server, not the payload: serve the folder on 127.0.0.1 and link the image files.

**Trap 2: a symlink farm for the server root.** The page linked to folders above its own, which a server rooted at
the page's folder cannot reach, so the builder made a set of symlinks (`src`, `public`, `exports` ...) inside the
served folder. Searches then returned every file twice. The cure is to serve a common parent and open the page by
its path under it (`build_book.py` says how many links leave the page's folder).

## 6. The Claudia kit's board sheet and cut sheets (MIT, claudia.gallery)

- `shotbook board BOOK OUT.jpg` draws a contact sheet of the shot book, four columns: the first frame, the audio
  window, the span shown, the lines, the goal. It goes to the director with one message: "N shots, on screen X%,
  M clips (S s, about $E). Please flag anything by shot id." `templates/board.html` is the page form of that sheet,
  with a note box per card.
- `cut sheets BOOK FILM.mp4 OUTDIR` writes one review sheet per shot: eight frames as the cut shows them, 4 by 2.
  **A defect found by running it** (kit as installed, November 2026): it passes `-vsync 0` to ffmpeg, which newer
  builds refuse ("Unrecognized option 'vsync'" on ffmpeg n9.1). The replacement is `-fps_mode passthrough`, which
  every script in this skill uses. `take_strip.py --frames 8 --cols 4 --width 640` gives the same sheet for one shot.

## 7. What carries over to any project

1. One data file, one generator, one page; a text twin for agents.
2. A card answers, in order: which shot, why is it here, what does it look like now, what do I upload, what do I
   paste, what do I set, where do I save, what do I check.
3. Status is read from disk; ticks are the person's own record and live in the browser, per round.
4. The page says how to work through it, in numbered steps, at the top.
5. A card that needs nothing stays on the page with its reason.
6. Images are files; links are relative; the page works from a local server and loads nothing from the network.
7. Nothing on any page plays by itself.
8. For a documentary, a card also shows the shot's provenance and the label it will carry on screen, so the share
   of generated and reconstructed material is visible when the board is approved (the `film-director` skill has the
   rules for real people).
