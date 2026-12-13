# X: the film's thread

The studio uses YouTube and X for films and X for making-of material. Recheck the account on the day.

## What gets a post

- **Every film**: a thread of its own, with the whole film uploaded natively. X plays a video from the post itself;
  a link to the video platform is not the same thing. A 30 s cut is a fallback for a later post, not the film's post.
- Give each eligible Short a thread per `film-shorts` sections 6 and 7.
- **One pinned post** for the series, in the director's approved wording, character for character, with a reply per
  film.

## The film natively on X, in 4K

The file is film-finish's 4K upload file, the same one the video platform gets, unless X refuses it.

- Non-subscribers can upload up to 140 seconds and 512 MB (checked 12 Dec 2026). Check the actual
  subscription and delivery route. Record applicable limits and date on the release page.
  Buffer accepted a full 4K X film on 7 Dec 2026. This does not establish the served resolution.
- **If X refuses the file** (size, length or format), ask `film-finish` for a separate X encode from the same
  master, record it in `13-final/FINAL.md`, and attach that file. Do not trim the film to fit; a shorter cut is a different
  post.
- Run `scripts/check_upload.py` on whichever file is attached, with `--max-bytes` and `--max-seconds` set to the
  limits read that day.
- Take the X film slot from [the release calendar](buffer-film.md), section 5.

## The shape of a thread

The thread is kept in `13-final/launch/x.md`; the text as sent goes to `15-buffer/texts/`.

1. **The main post**: the hook in one or two lines, "made with AI, directed by a person" in the director's words,
   and the video attached. **No link in the main post**: the studio keeps links with the credits in reply 1. A November 2026 concern about reach was not measured.
2. **Reply 1**: the link to the full film on the video platform, the tools in the credit's own wording
   (`film-text`), and on its own line `Made with our open film skills: https://github.com/realler13/film-skills`
   (55 weighted characters, a link counts as 23; every new film from 12 Dec 2026 on). Count reply 1 after adding it.
3. **Reply 2**: one making-of line or a pointer to the rest of the series.

For Claudia films, put `@claudia_popstar` in the **main post of the film and every Short**, in place
of her name or alone on the last line. Also keep `Claudia (@claudia_popstar) by @anabology` in reply 1.
Recount after tagging. An earlier 277-character draft had to be shortened.

Keep replies in order. For Buffer use `film-shorts`, `references/delivery.md`, section 4.

## Counting the way X counts

- For standard posts use 280 weighted characters (checked 12 Dec 2026). Normalise to NFC. Recognised
  links count 23 each, typed mentions count in full and an emoji sequence counts two. Other characters
  weigh one or two according to X's ranges. The local estimate can miss bare domains and complex emoji.
  Check the final text in the composer. Show the verified count beside each copy button.
- Film 5's builder also failed on more than 4 images per post, and on more than 3 mentions or 2 hashtags in one X
  text, with every @handle checked against a hand-kept table of verified handles. Those are the director's rules,
  not X's.
- Tag only who is in the picture, with the handles at the end of the post. The exceptions are the Claudia
  tag above (it may replace her name) and the creator credit in reply 1.

## Submitting a film elsewhere

Some curated chart and channel sites for AI films take only an X post link (the clip plays from the post), others an
X or video-platform link. Submit the film's main post, never the pinned post; fill the "made with" fields with the
same tool names as the credits; a curator may approve before anything airs. Write each site's steps into the release
page (`film-publish`); film 4 planned its two submissions 20 and 25 minutes after its X post.

## The page

The film's X posts are shown on its release page (`film-publish`), with a copy block and a weighted count per post.
A batch of Shorts' threads is `film-shorts`.
