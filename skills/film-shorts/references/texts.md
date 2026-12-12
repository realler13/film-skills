# Texts for the Shorts

Titles, descriptions and X threads for every Short, written from a brief by the strongest writing model, with every
claim researched, then composed with the fixed parts by a script. Platform rules are as observed in November 2026:
re-check them.

Contents: 1 who writes · 2 the brief · 3 the writer's result · 4 the composer · 5 the shape of each text · 6 what a
Short may show and quote · 7 checks.

## 1. Who writes

- **Fable writes the texts**, an Opus fact skeptic tries to disprove each claim, and Fable finalises (models:
  see film-workflows references/model-split.md). Claude writes the brief and
  runs the checks; the lead reads every text before the director sees it.
- **Every number, name and date comes from a source**: the film's facts file (`film-ideation` owns fact checks),
  the repository's files, or a page opened that day. The writer lists its sources per Short; a claim without one
  is cut.
- **Real-footage Shorts** (Branch C) are written from the edit file and the transcript: the words in the title or
  the post are words the director actually says in the Short, or plainly his summary of them.

## 2. The brief

One file for the pack (film 4: `brief.json`; in the layout `14-shorts/tasks/brief.json`, written by the text composer's `--brief` mode from the plan), one entry
per Short:

- id, number, kind, slug, length in seconds;
- the hook: what is on screen at frame 0 and in the first second;
- the cards on screen, word for word;
- the sung lines heard in the Short, and lines heard but not shown;
- the real footage seen, as the film credits it;
- whether real people's words are shown (`realComments`), whether the Short waits for the director's yes
  (`needsOK`), and the exact quotes concerned (`quotes`);
- for Branch C: the hook the director picked and the ranges' words.

## 3. The writer's result

Per Short: a title, two or three description lines, the X main post, three to five hashtags, and `factSources` (a
file and line, or a URL, per claim). Film 4's writer returned them as one JSON list.

## 4. The composer

A script in `tools/` adds everything that is fixed, so it is never retyped:

- the description in its order (section 5), with **this film's own link**;
- the real footage seen in the Short, by name, as the film credits it;
- the credits and the disclosure, word for word as the film's own description (`film-text` owns the wording);
- the X replies: `Full film:` with the film's X post (a named placeholder until it exists), then `YouTube:` with
  the film's link on the next line, then the character credit where the film has one;
- the best cover-frame time ("cover frame: 0:07"), since no cover image is made.

It writes one text file per Short into `14-shorts/texts/` (`<NN>-<name>.md`, tracked) and a `14-shorts/texts/texts.json`
for the calendar,
and fails on a title of 100 characters or more, a description over 5,000 characters, an X post over 280 weighted
characters, or a link or hashtag in a main X post.

## 5. The shape of each text

- **Title**: under 100 characters, the Short's own hook, the film or series name once.
- **Description, in this order**: two or three lines of its own; `Full film:` and this film's link; the real
  footage seen; the disclosure and the credits in their short form; three to five hashtags alone on the last line.
- **X thread**: the main post is the hook, the video attached, **no link and no hashtag**. The first reply is
  `Full film:` with the film's X post, then `YouTube:` with the film's link. No "This Short:" line: the Short is the
  post. A film-excerpt Short may also go as its 16:9 cut on X.
- **Each channel links the film on that channel**: an X Short's reply 1 leads with `Full film:` and the film's **X
  post** (x.com), then `YouTube:` with the film's video; a YouTube Short's description carries the **YouTube** film link
  only. The director, 7 Dec 2026, on Post-Quantum Now: "okay, so the posts on x will be updated with the x.com link for
  the full fiilm as well?" (yes). Until the film's X post exists the `Full film:` line is left out of anything sent to
  the scheduler, never sent as a placeholder; once it exists, fill it in every Short's text and in any draft not yet
  posted.
- **Claudia films: @claudia_popstar in every Short's X post**, where her name stands (or alone on the last line
  if she is not named), as well as in the credit line of reply 1 ("Claudia (@claudia_popstar) by @anabology").
  The director, 7 Dec 2026: "and don't forget to tag claudia_popstar". The handle is not a hashtag; count it in full.
- **Count as X counts**: 280 weighted characters; any link counts 23; an @handle counts in full; characters outside
  the Latin ranges count 2. A named placeholder counts as a link.
- **Hashtags and handles**: three to five on a YouTube Short; on X none on a Short's thread and at most two on any
  post; at most three @handles, at the end, verified, and only for who is in the picture.
- **A little humour where it fits, and it is true.** A making-of Short about a card the director could not read can
  carry his note as the joke, after his yes for that quote. Never at a real person's expense.
- **Channels differ**: never the same text on two channels.
- **A long professional post about a Short is rare**: one or two per release, in the director's own voice
  (`film-launch`).

## 6. What a Short may show and quote

- **Quotes of real people, and of the director's own review notes, wait for his yes, quote by quote.** List each
  quote word for word with its file, line and date, and give the Short a fallback card for a no. Until he answers,
  the Short is built and shown under "waiting for his yes", with no calendar row and no draft. Film 4 kept two such
  Shorts (real commenters' words, writers blurred; four of his notes) off the calendar this way.
- **Words quoted from a file are checked word for word** against it; an ellipsis marks a cut.
- **Rejected stills and crooked takes** may appear in making-of Shorts, each looked at full size against the
  never-list first.
- **Real footage carries its source** in the picture and in the description. A real person's clip is not a Short on
  its own ([real-people.md](real-people.md)).
- A tip is checked against the manual and on the machine it shows (film 1's recording plan checked every key).

## 7. Checks

- `scripts/check_shorts_plan.py --strict`: titles, descriptions and X posts present, counts, no placeholder left.
- The link audit (the skill, section 14) over every text file, the calendar and the drafts.
- The lead reads every text against its sources before the director sees the pack.
