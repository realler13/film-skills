# Texts for the Shorts

## 1. Check the evidence

Write from the brief, challenge every claim and revise against the evidence. The lead reads every final text.

- **Every number, name and date comes from a source**: the film's facts file (`film-ideation` owns fact checks),
  the repository's files, or a page opened that day. The writer lists its sources per Short; a claim without one
  is cut.
- **Real-footage Shorts** (Branch C) are written from the edit file and the transcript: the words in the title or
  the post are words the director actually says in the Short, or plainly his summary of them.

## 2. The brief

Keep `14-shorts/tasks/brief.json`, one entry per Short. If the film has a composer with `--brief`,
derive it from the plan to avoid copying an earlier cut's lyrics.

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

Use a film-specific script in `tools/` to combine the variable copy with the fixed credits, links and replies.
Write `14-shorts/texts/<NN>-<name>.md` per Short and `14-shorts/texts/texts.json` for the calendar.
Keep the plan's text fields identical. Apply the title, description and disclosure checks in
`film-launch/references/youtube-pack.md`. For thread counts and character credit use `film-launch/references/x-posts.md`.

## 5. Channel copy

- Title the Short with its own hook and the film or series name once. Write different copy per channel.
- In a YouTube description put two or three lines first, then `Full film:` with this film's **YouTube** URL
  when live, footage sources, disclosure and short credits from `film-text`, the exact standalone skills line
  from the YouTube pack and three to five hashtags last.
- URLs in Shorts descriptions and comments are plain text. With advanced features set Related Video to
  the public or unlisted film on this channel (checked 12 Dec 2026). A pasted link alone cannot take viewers there.
- For X attach the video (one video per post, uploaded, never a link) and use a link-free hook. No hashtags in the thread. In reply 1 put `Full film:`
  with this film's **X** URL first, then `YouTube:` with its YouTube URL, then any character credit.
  Omit unavailable lines entirely. No self-link. When the X post exists, follow [delivery.md](delivery.md),
  section 7. A tag in a reply alone missed the character in the main post.
- Let an approved review quote carry a joke if accurate. Never joke at a real person's expense.
  Reserve long professional posts for one or two Shorts per release (`film-launch`, LinkedIn).

## 6. What a Short may show and quote

- **Quotes of real people, and of the director's own review notes, wait for his yes, quote by quote.** List each
  quote word for word with its file, line and date, and give the Short a fallback card for a no. Until he answers,
  hold the Short off the calendar and out of drafts. Show only the decision and an approved fallback.
  Film 4 held two Shorts for review comments and director notes this way.
- **Words quoted from a file are checked word for word** against it; an ellipsis marks a cut.
- Use approved, kept comparisons in making-of pieces. A failed take stays in the review log.
- **Real footage carries its source** in the picture and in the description. A real person's clip is not a Short on
  its own ([real-people.md](real-people.md)).
- A tip is checked against the manual and on the machine it shows (film 1's recording plan checked every key).

See the main skill, section 6 for the strict and link checks.
