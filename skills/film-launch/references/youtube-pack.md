# The video platform pack

YouTube settings and limits below were checked 12 Dec 2026. Keep studio choices distinct from
platform limits and verify channel eligibility on the day. Use the film root and set `LAUNCH` as in the main skill.

## The 4K upload file

The pack describes one file: the upload file `film-finish` made and named in `13-final/FINAL.md`, never the ProRes master
and never a 720p review cut. Film 4's: H.264, 3840x2160, 24 fps, 4,771 frames, 3:18.79, 536 MB, yuv420p, with
BT.709 primaries, transfer and matrix written into the stream. Set `FILM` and `SHA256` from the record and substitute the actual measurements below.

```bash
python3 "$LAUNCH/scripts/check_upload.py" "$FILM" --size 3840x2160 --fps 24 \
    --frames 4771 --seconds 198.79 --sha256 "$SHA256" --json 13-final/launch/upload-check.json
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

YouTube recommends 3840x2160, minimum width 640 pixels. Desktop uploads allow up to 50 MB.
Keep 4K PNG masters and compact 1280x720 JPG copies under 2 MB as a studio fallback. Use the main
skill's section 4 to make them. Eligible long videos can test up to three titles, thumbnails or pairs.
Shorts are excluded from that test. Keep the studio opening-frame rule even where custom upload is available.

## Titles

Three options, numbered, each followed by its count and a reason:

```text
1. <Character series> | <The hook line.>
   35/100 · recommended: the shape of the earlier films' titles
2. <Character series> | <The song's title as its service has it>
   35/100 · the song's own title
3. <Character series> | <A line that says what the film is about>
   66/100 · says what happens
```

- Name the series by its characters, never by the channel or label (director, 13 Dec 2026: "we will not be using
  Slop Tape in the name of videos ... Slop Tape is not a series or a character"). A title starts with the character
  series (`Claudia | ...`, or another character series) or is the film's name alone; never `Slop Tape | ...`. Post text that
  quotes a title quotes it in this form. `check_youtube_pack.py` fails a title that starts with `Slop Tape`.
- The platform allows 100 characters. Keep studio titles under 100 and put the hook in the first 50 to 60 for small screens.
- Keep one shape across a series, so the films read as a set.
- The recommendation is first; the director picks.

## The description, section by section

**1. The story paragraph.** Five or six sentences a stranger can follow: where, who, what is at stake, the one image
the film turns on. Film 3's opens "A six-room motel in the high desert, sold." No tools, no "AI", no credits here.

**2. The line.** The hook, alone on a line.

**3. Chapters.** One per section of the song, each named by the sung line that opens it:

```text
00:00 Run my AI here, on my home PC
00:16 Put it in the cloud, it could work all night
00:30 Five percent. Still mine.
```

- The first is `00:00`. Use at least three ordered chapters, each at least 10 seconds through the film’s end.
- After the first chapter use the second in which that line's caption cue starts. The checker compares the text with the caption
  track, so a re-cut that moves a line is caught. Use the caption file that is uploaded with the film (film 4: the
  sung lyric only, from the karaoke timing), on the 4K file's clock.
- A repeated line gets a note in brackets ("(last chorus)"), which the checker ignores.

**4. The credits block.** The wording is `film-text`'s (`film-text/references/credits-and-labels.md`), copied
word for word and checked with `--require-file`. Use the actual picker name from production. Current Flow
video uses Omni (Flash 1.2 or the model shown, checked 12 Dec 2026). State which pictures and voices
were generated and which appear only in source footage. Credit each craft once.

Every YouTube description of a new film (released from 12 Dec 2026 on), its Shorts included, carries this exact
standalone line, and the checkers require it. Older films keep the wording they were posted with (the Buffer
agent's); mark them with `--older-film` for `check_youtube_pack.py` and a top-level `"older_film": true` in
`launch.json`, the Shorts plan and the publish data.

```text
Made with our open film skills: https://github.com/realler13/film-skills
```

**5. The song's link.**

**6. Character and fan-work credits.** The open character's credit as its terms ask. Then the fan-work line. It
names the companies, publishers, public figures and artists shown, heard or named: it is long, and it is meant to be.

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

Angle brackets are forbidden in both titles and descriptions. Disclose realistic altered or synthetic material in Studio. End screens require a video of at least 25 seconds.

## Tags

One line, comma separated, 500 characters at most: the series, the lead, the title in its forms, the tools, the
film's subjects. Count one comma between tags and two extra quotation marks for each tag containing spaces. Avoid private names.

## Premiere and the pinned comment (director, 12 Dec 2026)

"yes, premiere and pinned comment for all": every long film is scheduled as a YouTube Premiere (`UPLOAD.txt` and
film-publish's upload page pre-tick it) and gets a pinned comment. Shorts get neither.

The Premiere is set up about a week ahead (director, 13 Dec 2026: "for premieres, we'll need to set them roughly a
week before the premiere moving on"): "Set the Premiere" goes on the director's list at release minus 7 days, with
the upload file, title, thumbnail and description final by then.

## Teasers: per film, only with approval

A teaser (a Short before the film is out, `film-shorts`) is planned only for a film the director has said yes to
(director, 13 Dec 2026: "for the teasers we'll do that on a basis of the video ... the others would only on my
approval basis"). Without that yes, plan no teaser and no teaser slot; ask at C11 if one would help. Record the
yes, with its date, in the film's `DECISIONS.md`.

`PINNED-COMMENT.txt` (from `templates/PINNED-COMMENT.txt`) holds only the words to post, about 600 to 1,000
characters: one or two lines on how the film was made that are not in the description (a fact from `FINAL.md` or
the production journal), then `Before this one:` and a line per earlier Slop Tape film with its link. No "pin
this", no instructions inside: the director pastes the file as it is. The after-release checklist carries
"The director posts and pins the comment on the watch page (⋮ → Pin)". `check_youtube_pack.py` fails a long film's pack
without it, outside 600 to 1,000 characters, without the earlier films' links, or with instructions inside.

## The upload notes

See `templates/UPLOAD.txt`. The "check before posting" list is the valuable part: each line is something that was
true when the pack was written and might not be on the day (which file is uploaded, a rights basis, a person named,
a character count, a link).

## The checker

Set `VTT` to the caption sidecar from the final record. Replace the example duration and use the sources for this cut.

```bash
python3 "$LAUNCH/scripts/check_youtube_pack.py" 13-final/launch/youtube --vtt "$VTT" \
    --film-seconds 198.79 --urls 04-archive/sources.csv --require-file 13-final/launch/wording.txt \
    --forbid "[YOUTUBE LINK]" --forbid "[LINK]"
```

- `--urls` takes a text file of URLs (one per line) or a CSV with a `url` column: every one must be in the
  description.
- `--require-file` is a text file of lines that must appear word for word: the director's credit sentences, the
  character credit, the earlier films' links.
- `--forbid` catches placeholders and names that must not appear (a model's old name; a private person's name).
- It reads the pack and writes nothing. Run it before the page is built.

## The release slot and the route

Use [the delivery route](buffer-film.md) in `UPLOAD.txt`. The director sets thumbnails, captions and the
end screen in YouTube Studio after processing.

## What a project adds on top

Film 3's own builder also checked every archive clip and number card of the cut against the facts file (URL, date
and publisher as checked there) and the song link against the master's record. Those checks are the film's own
data; write them once the generic check passes.
