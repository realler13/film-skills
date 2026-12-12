---
name: film-launch
description: "Builds the 4K publication package for a finished film, music video or documentary and posts nothing itself: starting from film-finish's 4K upload file and FINAL.md, a check of that file (size, frame rate, frame count, BT.709 tags, hash), the YouTube pack (three titles with counts, a description in a fixed order, chapters from the caption track, tags, upload notes, the caption file), three thumbnails from real 4K frames, the X thread with the full film native, an occasional LinkedIn post with a PDF carousel, and the long film, X and LinkedIn posts as Buffer drafts that the director schedules. Use when asked to 'prepare the 4K upload', 'write the YouTube description', 'make thumbnails', 'write the X post for the film', 'put the film in Buffer', 'write the LinkedIn post', 'make a carousel' or 'write the launch texts'."
---

# Film launch

Step 11's publication package and step 13's posting for the long film: everything the director needs to publish
it, prepared so that posting is checking a draft, or copy, paste and upload. This skill checks the upload file,
writes texts, makes thumbnails and cards, and prepares Buffer drafts. **It posts nothing, schedules nothing and
opens no account**: the director schedules and posts.

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`13-final/launch/` (the texts, `upload-check.json`, `youtube/`, `x.md`, `linkedin.md`), `13-final/launch/out/`
(thumbnails, the carousel PDF and its PNGs, the X cut), `13-final/pages/` (the carousel's HTML, a batch page) and
`15-buffer/texts/`; never create new top-level folders; run check_layout.py before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

What it does not hold:

- the final lock, the upscale, the 4K master and upload file, the recipe and the production journal (`film-finish`);
- the Shorts, which come after the 4K master (`film-shorts`);
- the release page and the one-release-a-week check (`film-publish`);
- the credits wording and the caption file (`film-text`);
- the end screen's picture (`film-conform`), the rules for real people and real material (`film-director`).

The method comes from the launch kits of the films published or prepared in November 2026 ("film 1" to "film 5"
in all the film- skills), each built with a checker. Their texts are worked examples; the director's own wording is
quoted where it is the lesson. Platform limits (title and description lengths, chapter rules, end-screen length,
thumbnail size, the altered-content question, X's video limits) were read in November 2026: re-check them on the
platform's own help pages on the day.

The scripts need a shell with Python 3 and ffprobe; the carousel needs a Chromium browser and `pdftoppm`; the
covers need `uv` and `ffmpeg`. Where there is no shell, as on claude.ai, the templates and rules still apply and the
checks are done by counting.

## 1. Order of work, and three rules

1. **The final record exists.** `film-finish` has written `13-final/FINAL.md` (director's template) after the C10
   checkpoint (the cut called final and the upscale approved), with the 4K upload file, its size, frame count and
   SHA-256. Launch texts are never written for a cut the director has not accepted, nor for a file `FINAL.md` does
   not name.
2. **The upload file is checked** (section 2): every later claim is about this one file.
3. The **YouTube pack** (section 2), checked, with its upload notes (section 3).
4. **Thumbnails** from real 4K frames (section 4).
5. The **X thread** with the full film native (section 5), and, when the director wants one, the **long post and
   its carousel** (sections 5b and 6).
6. **The release page** (`film-publish`), built from these texts and the posts calendar's slot (section 8).
7. The lead looks at every file, then the director answers C11 on the package and the slot (section 9).
8. **Through Buffer** (section 7): the film, its X thread and the LinkedIn post as drafts, or the director uploads
   by hand. Everything to be posted is hard-linked into the social folder.
9. **Then the Shorts** (`film-shorts`): they are cut after the 4K master. Their threads link to the film's X post
   and video, which carry a named placeholder until the film is out (`film-shorts/references/delivery.md`,
   section 7).

Three rules:

- **Texts live in the project, in a folder that is committed**: `13-final/launch/` (`youtube/`, `x.md`,
  `linkedin.md`). What is made from them (thumbnails, the carousel PDF, the X cut) goes to `13-final/launch/out/`,
  which is git-ignored. Edit the texts in `13-final/launch/`, never a copy in an `out/` folder or the social folder.
- **Every claim in a launch text is true of the file being uploaded.** "Upscaled with ..." is true only of the
  master that was upscaled; a count on a card is a count someone can reproduce.
- **The personal voice lives in the post, not in the video description.** The description is the film's record;
  the post is the maker talking.

## 2. The upload file, then the YouTube pack

### The upload file

The file is the one `13-final/FINAL.md` names (in `13-final/master/out/`), never the ProRes master and never a 720p review cut. Film 4's: H.264,
3840x2160, 24 fps, 4,771 frames, 3:18.79, 536 MB, with BT.709 primaries, transfer and matrix in the stream.

```bash
python3 scripts/check_upload.py 13-final/master/out/<slug>-4k-upload-vNN.mp4 --size 3840x2160 --fps 24 \
    --frames <approved count> --seconds <film seconds> --sha256 <hash in FINAL.md> \
    --json 13-final/launch/upload-check.json
```

It fails on another size or frame rate, a frame count that is not the approved cut's, a duration off by more than
half a frame, colour tags that are not all `bt709`, a hash that differs from `FINAL.md`, and, when given, a size or
length over a platform's limit. Its printout goes into `UPLOAD.txt`. If anything fails, the file goes back to
`film-finish`; this skill never re-encodes.

### The pack

Four text files (`templates/`), kept in `13-final/launch/youtube/`:

| File | Holds |
|---|---|
| `TITLE.txt` | three numbered options, each with its character count (under 100) and a one-line reason; the first is the recommendation |
| `DESCRIPTION.txt` | the description, at most 5,000 characters, in the order below |
| `TAGS.txt` | the tag field, comma separated, at most 500 characters |
| `UPLOAD.txt` | the upload settings and a "check before posting" list (section 3) |

**The description, in this order** (a director's own shape, used on every film so far):

1. **A story paragraph**: what the film is, as a reader who has not seen it would want it. No tool names.
2. **One line**: the film's tagline or hook, alone.
3. **Chapters**: `0:00 Text`, one per line. Each is the text of a sung or spoken line and starts where that line
   starts in the caption track uploaded with the film; the first is `0:00`; each lasts at least 10 seconds.
4. **The credits block**: `film-text`'s wording, word for word (`film-text/references/credits-and-labels.md`): each
   model as its tool's picker showed it, "Omni 1.2", never "Veo". Then one plain sentence on what is real and what
   is generated. Then, alone on its own line, the skills credit (director, 12 Dec 2026), on every new film:
   `Made with our open film skills: https://github.com/realler13/film-skills`
5. **The song's link**, if it has one.
6. **Character and fan-work credits**: an open character's credit line as its terms ask; "Fan work. Not affiliated
   with or endorsed by ..." naming every company, person and artist shown, heard or named.
7. **Reference links, in sections**: real footage in order of appearance (publisher, item, place, date, and a link
   at the right second); the documents behind the numbers on screen; "Before this one" (the maker's earlier films).
8. **Hashtags**: exactly five, alone on the last line.

Check it before anyone reads it:

```bash
python3 scripts/check_youtube_pack.py 13-final/launch/youtube --vtt 13-final/master/out/<slug>.en.vtt \
    --film-seconds <from check_upload> --urls 04-archive/sources.csv --require-file 13-final/launch/wording.txt \
    --require "Made with our open film skills: https://github.com/realler13/film-skills" --forbid Veo --forbid "[YOUTUBE LINK]"
```

It fails when: a title is 100 characters or more; the description is over 5,000 characters or contains an angle
bracket; the last line is not exactly five hashtags; chapters do not start at 0:00, are fewer than three, are out
of order or shorter than 10 s; with `--vtt`, a chapter's text is not a caption cue that starts in that second;
with `--urls`, a source URL is missing; a `--require` wording is missing word for word (put the credit sentences in
`13-final/launch/wording.txt`); a `--forbid` word appears; the tags are over 500 characters. Detail, the 4K specifics and the worked
example: `references/youtube-pack.md`.

## 3. Upload notes

`UPLOAD.txt` (`templates/UPLOAD.txt`) answers what the upload form asks, so nothing is decided at the form. When the
project uses `film-publish`, its builder writes `UPLOAD.txt` from the release data (`--upload-txt`), so the page and
the text cannot drift; the shape is the same.

- **File**: the 4K upload file, with what `check_upload.py` printed (size, fps, frames, duration, megabytes, BT.709,
  the hash's first 16 hex digits), and what is true only of it.
- **Captions**: the sidecar `.vtt` from the film's caption track (`film-text`) and its language; what its cues
  contain (film 4: the sung lyric only).
- **Thumbnails**: the three files, which is recommended, what each shows.
- **Category, audience, language, notify subscribers.**
- **Schedule and route**: the release slot from the posts calendar; Buffer draft or by hand (section 7).
- **Frame rate, an open question**: on one television with the platform's app on a streaming box, two 24 fps films
  showed the whole picture shrunk into the top-left quarter of the screen; the 30 fps film was fine, and all three
  were fine on a laptop. The two also carried unusual colour tags. Suspected, not confirmed: the box's frame-rate
  matching. The BT.709 check in section 2 rules out the tags; if a viewer reports it, ask them to try with
  frame-rate matching off before re-uploading anything.
- **Altered or synthetic content**: the answer and one line of why (what is AI-made, what is real footage).
- **End screen**: where the platform's elements go (left and right of a middle-third credits crawl; `film-text`),
  added once processing is done.
- **Check before posting**: a tick list of the claims that could be false on the day: the upscale credit if another
  file is uploaded; the rights basis in the director's words, never "cleared"; named individuals in the fan-work
  line; the description's count; chapters against the captions; credits word for word; "the personal voice is for
  the post only"; the thumbnail set by hand after a Buffer post.

## 4. Thumbnails

Three, for the platform's test-and-compare feature, each 1280x720 and under 2 MB (November 2026), with 3840x2160
masters beside them:

- **From real frames of the 4K film**: the upload file, or its graphics-free base at 3840x2160 when the clean
  picture is wanted, at seconds chosen by looking. Never from a 720p cut; `--require-source 3840x2160` refuses one.
- **The lead's face on every one** (director, 7 Dec 2026: "face sells, each needs to have her or her face"): the
  character's face, large, is the subject of all three; a place or a prop appears only beside the face, never alone.
- **The title in the film's own display face**, big, plus **the channel's logo** (the Slop Tape logo,
  the logo file (an SVG), rendered small and clean in a corner, off the face and the title;
  director, 7 Dec 2026: "it needs to have sloptape logo"). Nothing else: no small type, no badges, no arrows.
- **Pick the face frame from candidates**: pull about 8 sharp frames (eyes open, no mid-word mouth, no blink, no
  motion blur, canon right) from the clean 4K picture, show them as a sheet, and let the director pick before
  setting type.
- **Optional: one thumbnail template per series** (title position, where the face sits, the display face), filled
  per film, so a channel's films read as one set; still three ideas per film. Not adopted yet: the director
  decides (idea from Claire Vo's How I AI episode of 30 Nov 2026, credited; none of her text is used).
- **Three different ideas**, not three crops, each with the face: the face with the title beside it; the face in
  the film's place; the face in the film's one human moment. Say which you recommend and why.
- A real person's face is not used on a thumbnail unless that is plainly what the film is and the director
  decides it; a clip of someone, alone on a thumbnail, reads as their endorsement.

```bash
uv run --script scripts/make_covers.py --film 13-final/master/out/<slug>-4k-upload-vNN.mp4 \
    --font public/fonts/<display font>.ttf --out 13-final/launch/out/thumbnails \
    --require-source 3840x2160 --format jpg --cover "A-face:74.5:THE TITLE:left" --cover "B-place:12.0:THE TITLE:bottom"
uv run --script scripts/make_covers.py ... --size 3840x2160 --format png --max-bytes 0 --prefix master-   # the masters
```

Buffer cannot set a custom video thumbnail: after a Buffer post, the director sets them in YouTube Studio.

## 5. X, the second main channel

The video platform and X are the main channels; the long post below is occasional. The full rules, the thread shape
and the count are in `references/x-posts.md`; the thread is written in `13-final/launch/x.md`:

- **Every film uploaded natively on X**, whole, not linked: the 4K upload file. X's size, length and resolution
  limits on the day are **not recorded**; read them on X's help pages and date them (Nov 2026: the free tier capped
  video at about 2:20; film 4's 536 MB, 3:19 file was planned for the director's Premium account). If X refuses the
  file, `film-finish` makes a separate X encode and records it in `13-final/FINAL.md`; the film is never trimmed to fit.
- **The link goes in a reply**, never in the main post, which carries the video.
- **Claudia films tag @claudia_popstar in the main post** (where her name stands), and in every Short's X post
  (`film-shorts`). The director, 7 Dec 2026: "and don't forget to tag claudia_popstar".
- **Count as X counts**: 280 weighted characters, a link counts 23. The builder fails on a long post.
- Chart and channel sites that take only an X post link get the film's main post.
- The X film post goes after the YouTube release, the same day or the next, at its calendar slot.
- Threads for the Shorts, their schedule and their links are `film-shorts`.

## 5b. The long post (occasional)

`templates/POST.txt`, filled in as `13-final/launch/linkedin.md`. The shape that worked, in the maker's own voice:

1. **One or two lines that are his**, not a summary of the film.
2. **What the film is**, in two sentences.
3. **What was learned, numbered**, three to five points. Each is concrete and quotes one of the director's own
   notes from the production ("14 customers does not read as anything"). Film 3's four were: review the idea
   before the pixels; if it doesn't read, it isn't there; real people only as real footage; fix it in the edit
   first.
4. **The tool stack in one sentence**, in `film-text`'s credit wording.
5. **The fan-work line** in its short form, pointing to the full list in the video description.
6. **The link**, as a placeholder the checker refuses until it is replaced.
7. **Hashtags.**

Beside it: an optional **first comment** (the earlier films' links), and **alt text for the document** that
describes every card in a sentence.

**Talk shop, not politics.** A film may touch public figures and public arguments; the post and the cards are about
how it was made. One director's rule after a draft: no named public figure on the cards or in the post, and no
framing of the film as an "answer" to anyone. People tagged or thanked are the director's choice, written by him.

## 6. The carousel

A PDF document of **5 to 7 cards at 1080x1350**, attached to the post by hand (the sync tool sends only a video or
up to four images). `templates/carousel.html` is a working six-card file, copied to `13-final/pages/carousel.html`
with its pictures in `13-final/launch/out/carousel/img/` and the font from `public/fonts/`; `references/linkedin.md` has the
card-by-card pattern.

- **One typeface**: the film's own title face, in weights. No second font.
- **Plain big type.** Headlines about 72 to 132 px, body 32 to 44 px on the 1080 px card. A card is read on a
  phone in two seconds: one idea, a few words.
- **Real stills from the film**: start frames, character and prop sheets, film frames at master size. No stock, no
  generated decoration made for the cards.
- **Counts that are true**: treatment drafts, first frames, takes, cuts. Each from a file someone can open.
- **A stack card** (the tools, one line each) and **a last card** with the film's length, the credits and "watch
  the film".
- **Versions are kept** (`13-final/launch/out/carousel/carousel-v2.pdf`); the post names the one to attach.

```bash
scripts/build_carousel.sh 13-final/pages/carousel.html 13-final/launch/out/carousel --pages 6
```

It prints the HTML to PDF with a headless Chromium **with the network blocked** (so a card cannot depend on a web
font or a remote image), checks the page count and the page size, and splits the PDF into `card-N.png` for
review. Look at every PNG at full size before the director does.

## 7. Through Buffer, and the social folder

Step 13: "full videos via Buffer too if possible". The detail is `references/buffer-film.md`; hosting, the ledger,
the collision check, the key and the order of a push are `film-shorts/references/delivery.md` and are not repeated.

- **The long film goes to Buffer as a draft when Buffer accepts it.** The sync tool already builds YouTube posts
  of type `regularVideo` with the defaults public, a category (Music in the worked example), not made for kids,
  AI-generated disclosed, notify subscribers. No full video has been pushed this way yet, so the first time is a
  trial on that one row **(untested, Nov 2026)**; write its result into the reference.
- **The film's X thread and the LinkedIn post go as drafts too**: the same tool handles X, LinkedIn and YouTube
  rows. The texts as sent are kept in `15-buffer/texts/`, and the drafts are recorded in `15-buffer/posts.json`.
  The carousel PDF is attached by hand.
- **Drafts only.** The director schedules or posts. Claude posts nothing.
- **Buffer refuses custom video thumbnails**: the thumbnail is set on YouTube by hand after it posts, with the
  captions file and the end screen.
- **Otherwise the director uploads by hand**, from the social folder with `UPLOAD.txt`.
- **Everything to be posted is hard-linked into the social folder** (the film, thumbnails, captions, texts, the
  carousel, and the recipe and journal PDFs if they are posted), never copied: `film-shorts/references/delivery.md`,
  section 2. The social folder is the one named in `project.json`; which files are linked is
  `15-buffer/links.json`. Masters that are not posted go in its exceptions file.

## 8. The release slot and the pages

- **One film release a week.** The film's date and time come from the posts calendar. `film-publish` reads the
  calendar, shows the slot, and owns the check that no two film releases share a week; this skill does not repeat
  it, and writes the slot it is given into `UPLOAD.txt`.
- **The film's page is `film-publish`'s release page**: status, timeline, the upload settings as cards, every text
  in a copy block with its count, the checklist, the Buffer draft state. Films 4 and 5 built theirs with their own
  pack builder calling `film-publish` last.
- **What stays here**: `scripts/make_launch_page.py`, a page for a batch that is not one film's release (a set of
  Shorts, a campaign): a card per video with a player that never autoplays, copy buttons, superseded versions
  collapsed, `--check` against limits, placeholders and home-folder paths. Data shape: `templates/launch.json.tmpl`,
  kept in the stage's `pages/` folder (`14-shorts/pages/launch.json` for a set of Shorts, `13-final/pages/` for
  the film's own batch), so the page lands beside it as `index.html`. Rebuild it after every delivery.

## 9. Before the director sees any of it

- Run the upload check, the pack check and the page check.
- Scan the upload file for black regions; look at a frame strip of it.
- Open every thumbnail and every card PNG at full size.
- Read the description once as a stranger: does the story paragraph make sense without the film?
- Re-check each fact and each link on the day (a link at a timecode, a date, a figure): `film-ideation`'s facts
  check with `--max-age`.
- Then give the director the page's path for the C11 checkpoint ("Approve the package? Release slot?",
  `film-director`). Nothing goes to Buffer before that answer. Open nothing that plays unless asked.

## 10. Real people, credits, disclosure

- The four rules for real people hold in every launch text and image (`references/real-people.md`).
- Every real clip is credited in the description, in order of appearance, with a link; its basis of use is the
  director's stated basis and is never written as a clearance.
- Private individuals (commenters, people in the background of a source) are not named anywhere in the kit.
- Switch on the platform's altered-or-synthetic-content disclosure and name the tools.
- Promos do not use a real person's clip on its own.
- Credit wording is `film-text`'s; the kit repeats it word for word and the checker requires it.

## Files in this skill

| File | Read or use it when |
|---|---|
| `references/youtube-pack.md` | the 4K upload file, the title, description, chapters, tags, upload notes, thumbnails from 4K; the worked examples |
| `references/x-posts.md` | the X thread for the film, the film native on X, the weighted count, submissions |
| `references/buffer-film.md` | the long film, its X thread and the LinkedIn post as Buffer drafts; the trial; the social folder; the release slot |
| `references/linkedin.md` | writing the long post; building the carousel card by card |
| `references/real-people.md` | anyone real is shown, named or credited |
| `templates/TITLE.txt`, `DESCRIPTION.txt`, `TAGS.txt`, `UPLOAD.txt` | starting the YouTube pack |
| `templates/POST.txt`, `templates/carousel.html` | starting the post and its cards |
| `templates/launch.json.tmpl` | a batch page's data |
| `scripts/check_upload.py` | the upload file against `FINAL.md`: size, fps, frames, BT.709, hash, platform limits. Standard library, ffprobe |
| `scripts/check_youtube_pack.py` | the pack's checks (`--help` lists every one). Standard library |
| `scripts/make_covers.py` | thumbnails and their 4K masters from real frames, the title in one face. `uv` (Pillow), ffmpeg |
| `scripts/make_launch_page.py` | a batch page with players and copy buttons; `--check`. Standard library |
| `scripts/build_carousel.sh` | HTML to a PDF of cards and PNGs, network blocked. Chromium, `pdftoppm` |

## Related skills

`film-finish` (the final lock, the 4K master and upload file, `FINAL.md`, an X encode when X refuses the 4K file,
the recipe and journal), `film-publish` (the release page, the calendar slot, the one-release-a-week check, the
Buffer draft state), `film-shorts` (every Short, made after the 4K master; Buffer delivery, hosting, the ledger and
the social folder), `film-text` (the credits wording, the caption file, the end crawl), `film-director` (the
checkpoints; real material and its rules; nothing is spent or posted without the director), `film-conform` (the end
screen, the black-region scan), `film-books` (other pages; the sources wiki), `film-ideation` (the facts file every
number in a launch text comes from), `film-workflows` (the lead's own look).
