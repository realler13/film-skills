# X: the film's thread

The director's channels after the first launches (November 2026): **the video platform and X are the two main
channels**; the long professional post (`references/linkedin.md`) is occasional, for the director's own musings and
articles. Making-of material goes to X as well. Platform behaviour below is as observed in November 2026: re-check
it on the day.

## What gets a post

- **Every film**: a thread of its own, with the whole film uploaded natively. X plays a video from the post itself;
  a link to the video platform is not the same thing. A 30 s cut is a fallback for a later post, not the film's post.
- **Every Short on the calendar** gets a thread too: its shape, its links and its day are `film-shorts`.
- **One pinned post** for the series, in the director's approved wording, character for character, with a reply per
  film.

## The film natively on X, in 4K

The file is film-finish's 4K upload file, the same one the video platform gets, unless X refuses it.

- **Limits on the day: not recorded.** X's size, length and resolution limits for the director's account were not
  written down from X's own help pages in November 2026. What is recorded: the free tier was capped at about 2:20
  for a video; film 4's 4K upload file (3840x2160, 24 fps, 3:18.8, 536 MB) was planned for the director's Premium
  account, whose length allowed the full 3:19; whether X kept the 4K resolution or re-encoded it lower is not
  recorded. Read the current limits on X's help pages before the post is written, and date them in the page.
- **If X refuses the file** (size, length or format), ask `film-finish` for a separate X encode from the same
  master, record it in `13-final/FINAL.md`, and attach that file. Do not trim the film to fit; a shorter cut is a different
  post.
- Run `scripts/check_upload.py` on whichever file is attached, with `--max-bytes` and `--max-seconds` set to the
  limits read that day.
- The X film post goes after the YouTube release, the same day or the next; its slot is on the posts calendar
  (`references/buffer-film.md`, section 5).

## The shape of a thread

The thread is kept in `13-final/launch/x.md`; the text as sent goes to `15-buffer/texts/`.

1. **The main post**: the hook in one or two lines, "made with AI, directed by a person" in the director's words,
   and the video attached. **No link in the main post**: X shows posts with links to fewer people.
2. **Reply 1**: the link to the full film on the video platform, and the tools in the credit's own wording
   (`film-text`).
3. **Reply 2**: one making-of line or a pointer to the rest of the series.

**Claudia films: tag @claudia_popstar in the main post** (the director, 7 Dec 2026: "and don't forget to tag
claudia_popstar"). Put the handle where her name stands ("@claudia_popstar's Eurodance single"), not in a reply only,
and recount: a handle counts in full. Post-Quantum Now's main post was reworded from 277 to 265 to fit it.

Replies are posted as replies to one's own post, in order. Through Buffer, every post of the thread, the first
included, is one entry of the draft's thread, with the video on the first entry (`references/buffer-film.md`).

## Counting the way X counts

- A post is at most 280 **weighted** characters: a link counts 23 whatever its length (a bare domain too, and a
  link placeholder); an @handle counts in full; characters outside the Latin and punctuation ranges count 2.
- The builder counts every post that way and fails on one over the limit. Show the count beside each copy button.
- Film 5's builder also failed on more than 4 images per post, and on more than 3 mentions or 2 hashtags in one X
  text, with every @handle checked against a hand-kept table of verified handles. Those are the director's rules,
  not X's.

## Submitting a film elsewhere

Some curated chart and channel sites for AI films take only an X post link (the clip plays from the post), others an
X or video-platform link. Submit the film's main post, never the pinned post; fill the "made with" fields with the
same tool names as the credits; a curator may approve before anything airs. Write each site's steps into the release
page (`film-publish`); film 4 planned its two submissions 20 and 25 minutes after its X post.

## The page

The film's X posts are shown on its release page (`film-publish`), with a copy block and a weighted count per post.
A batch of Shorts' threads is `film-shorts`.
