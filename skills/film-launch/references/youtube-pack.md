# The video platform pack

Worked examples: film 3's pack for a long-form music video on YouTube, and film 4's for its 4K upload. Limits and
form fields are November 2026's; re-check them on the platform's help pages.

## The 4K upload file

The pack describes one file: the upload file `film-finish` made and named in `13-final/FINAL.md`, never the ProRes master
and never a 720p review cut. Film 4's: H.264, 3840x2160, 24 fps, 4,771 frames, 3:18.79, 536 MB, yuv420p, with
BT.709 primaries, transfer and matrix written into the stream.

```bash
python3 scripts/check_upload.py 13-final/master/out/<slug>-4k-upload-v01.mp4 --size 3840x2160 --fps 24 \
    --frames 4771 --seconds 198.79 --sha256 <the hash in FINAL.md> --json 13-final/launch/upload-check.json
```

- It fails on another size or frame rate, a frame count that is not the approved cut's, a duration off by more
  than half a frame, colour tags that are not all `bt709`, or a hash that is not the one in `FINAL.md`.
- `UPLOAD.txt` carries what it printed: size, frame rate, frames, duration, megabytes, the tags, and the first
  16 hex digits of the hash.
- Every claim true of one file only ("upscaled with Topaz") is checked against this file: film 4's was upscaled
  picture and graphics together, film 1's re-rendered the graphics natively over the upscaled picture
  (`film-finish`). Write what was done to this file.
- `--film-seconds` for the pack check is the duration this check printed.

## Thumbnails from the 4K file

- Frames are taken from the 4K upload file, or from its graphics-free base at 3840x2160 when the clean picture is
  wanted. Never from a 720p cut: `make_covers.py --require-source 3840x2160` refuses a smaller frame.
- Two sets: masters at 3840x2160 PNG (`--size 3840x2160 --format png --max-bytes 0 --prefix master-`), kept beside
  the pack and out of git, and the upload files at 1280x720 JPG under 2 MB (film 4) or under 1 MB (film 5's own
  limit).
- A frame from the uploaded film shows what the film shows; that is the only promise a thumbnail makes.

## Titles

Three options, numbered, each followed by its count and a reason:

```text
1. <Series or lead> | <The hook line.>
   35/100 · recommended: the shape of the earlier films' titles
2. <Series or lead> | <The song's title as its service has it>
   35/100 · the song's own title
3. <Series or lead> | <A line that says what the film is about>
   66/100 · says what happens
```

- Under 100 characters; the first 50 to 60 are what a phone shows.
- Keep one shape across a series, so the films read as a set.
- The recommendation is first; the director picks.

## The description, section by section

**1. The story paragraph.** Five or six sentences a stranger can follow: where, who, what is at stake, the one image
the film turns on. Film 3's opens "A six-room motel in the high desert, sold." No tools, no "AI", no credits here.

**2. The line.** The hook, alone on a line.

**3. Chapters.** One per section of the song, each named by the sung line that opens it:

```text
0:00 Run my AI here, on my home PC
0:16 Put it in the cloud, it could work all night
0:30 Five percent. Still mine.
```

- The first is `0:00`. At least three. Each at least 10 seconds; the last runs to the film's end.
- The time is the second in which that line's caption cue starts. The checker compares the text with the caption
  track, so a re-cut that moves a line is caught. Use the caption file that is uploaded with the film (film 4: the
  sung lyric only, from the karaoke timing), on the 4K file's clock.
- A repeated line gets a note in brackets ("(last chorus)"), which the checker ignores.

**4. The credits block.** The wording is `film-text`'s (`film-text/references/credits-and-labels.md`), copied
word for word and required by the checker (`--require-file`); "Omni 1.2", never "Veo" (`--forbid Veo`). One
sentence per craft, then what is real and what is generated.
Example of the last part: "The people in the news clips are real and appear only in their own footage, each with
its source on screen; nobody real is generated or imitated. The news cards are a plain fictional look with no real
channel, and the anchor's two short lines are generated voices, modelled on no one. Every other picture is
generated."

Then the skills credit, alone on its own line, on every new film (director, 12 Dec 2026), word for word and required
by the checker (`--require`):

```text
Made with our open film skills: https://github.com/realler13/film-skills
```

**5. The song's link.**

**6. Character and fan-work credits.** The open character's credit as its terms ask. Then the fan-work line. It
names every company, publisher, person and artist shown, heard or named: it is long, and it is meant to be.

**7. Reference links.** Three headed sections:

```text
Real footage, in order of appearance (short excerpts, each credited on screen)
<Publisher>, <item> · <place> · <date> → <url, at the second used>

The numbers on the screens
<Organisation>, <document>, <date> → <url>

Before this one
<Earlier film> → <url>
```

- One line per source, in the order the film shows them, built from the sources log and the facts file, not typed
  from memory. The checker takes a list of URLs and fails if one is missing.
- A link to a video goes to the second used (`&t=1769s`).
- Dates as the source states them, spelled the same way on screen and here.

**8. Hashtags.** Exactly five, last line, nothing after them.

**The budget.** 5,000 characters. With eleven source links film 3's was at 4,462, and one optional section of the
earlier films' descriptions ("the artists who got me into this") was left out to fit. Decide what is optional
before writing, and list what was dropped in the upload notes.

**No angle brackets**: the platform refuses them.

## Tags

One line, comma separated, 500 characters at most: the series, the lead, the title in its forms, the tools, the
film's subjects. No names of private individuals.

## The upload notes

See `templates/UPLOAD.txt`. The "check before posting" list is the valuable part: each line is something that was
true when the pack was written and might not be on the day (which file is uploaded, a rights basis, a person named,
a character count, a link).

## The checker

```bash
python3 scripts/check_youtube_pack.py 13-final/launch/youtube --vtt 13-final/master/out/<slug>.en.vtt \
    --film-seconds 198.79 --urls 04-archive/sources.csv --require-file 13-final/launch/wording.txt \
    --forbid "[YOUTUBE LINK]" --forbid Veo
```

- `--urls` takes a text file of URLs (one per line) or a CSV with a `url` column: every one must be in the
  description.
- `--require-file` is a text file of lines that must appear word for word: the director's credit sentences, the
  character credit, the earlier films' links.
- `--forbid` catches placeholders and names that must not appear (a model's old name; a private person's name).
- It reads the pack and writes nothing. Run it before the page is built; the page builder can be told to run it.

## The release slot and the route

`UPLOAD.txt` names the release slot (from the posts calendar, one film a week) and the route: a Buffer draft of
type `regularVideo` (untested for a full film, Nov 2026) or an upload by hand. Either way the custom thumbnail,
the captions and the end screen are set in YouTube Studio by hand. `references/buffer-film.md`.

## What a project adds on top

Film 3's own builder also checked every archive clip and number card of the cut against the facts file (URL, date
and publisher as checked there) and the song link against the master's record. Those checks are the film's own
data; write them once the generic check passes.
