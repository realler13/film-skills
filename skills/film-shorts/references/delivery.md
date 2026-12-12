# Delivery: the social folder, hosted media, drafts

How a finished Short gets from the project to the director's scheduling tool without a copy-paste and without a
post going out by itself. The tool here is Buffer, as its API stood in November 2026 (developers.buffer.com): re-read
the docs before relying on a field. Nothing below publishes: every post is a draft.

The four scripts of the worked example (November 2026), by what they do; read the ones in the director's projects
as patterns, do not copy them blind:

| Script | Lives in | Does |
|---|---|---|
| the calendar builder | the calendar's own folder | the one calendar: data in, a page and a resolved list of posts out; fails on a broken rule (caps: [schedule.md](schedule.md)) |
| the social-folder builder | the social folder | hard-links every file still to be posted into the social folder, writes the map |
| the media host script | the social folder's `buffer/` | uploads a row's files to a public bucket, records each URL in the media ledger, garbage-collects |
| the sync script | the social folder's `buffer/` | dry run (a table and a plan file, no network), `--check` (read-only), `--push` (drafts), `--move` (a draft whose calendar time changed gets the new time; drafts only), `--fill` (patches the drafts that carry an allowed placeholder once the link exists), `--selftest` (time zone and X count, no network); `--move` and `--fill` are dry runs without `--yes` |

The sync script handles X, LinkedIn and YouTube rows (checked 30 Nov 2026), so the film's own X and LinkedIn posts
can go in as drafts the same way as the Shorts (`film-launch`). Whether a full-length video was ever pushed as a
draft is not recorded: try it on one row and look at the draft before relying on it. A YouTube community post is
skipped: the tool's YouTube posts are videos.

## 1. The order

1. Rebuild the calendar. It writes the resolved list every later step reads.
2. Rebuild the social folder.
3. Run the link audit (the skill, section 14).
4. Dry run of the sync: a table of what would be drafted, no network.
5. `--check`: read the tool's channels and every post already in it; read the collision report.
6. Host the media of one row, push that one row, open the draft in the tool: text, thread, video, time.
7. Only then the rest, a few at a time.

## 2. The social folder

One folder outside the repositories (named under `external` in each film's `project.json`), one subfolder per project: `film/`, `thumbnails/`, `shorts/`, `x/`,
`linkedin/`, `captions/`, `texts/`.

- **Media are hard links, never copies**: no extra disk, and the original is not moved or renamed, so pages and
  scripts that name it keep working. Small text files may be real copies or links; if they are links, edit them in
  place (the skill, section 14).
- **Names carry the order**: `NN-YYYY-MM-DD-Day-slug.mp4` for a Short; X files by post date, time and id.
- **A map file** (original path to social path; each film's `15-buffer/links.json`) lets the calendar and the release
  pages show the social path.
- **An exceptions file** lists what is not linked on purpose (masters, overlays, Shorts already public), with the
  reason, so a missing file is a decision and not a gap.
- The builder removes only the links and copies it made, and is re-run after any calendar change.

## 3. Which rows are synced

Only rows that are all of: on a synced channel; not scheduled or posted by the director himself; with a date and a
time; in the future; free of placeholders; with every attachment on disk and hosted. Everything else is skipped
and listed with its reason, so nothing disappears silently. A row whose text changed after its draft was made is
marked `CHANGED` and is not pushed again. The script never deletes a draft; it edits one only through `--move`
(its time) or `--fill` (an allowed placeholder), each a dry run until `--yes`.

## 4. The API calls (Buffer, GraphQL, one endpoint, bearer key)

- `createPost(input)` with `saveToDraft: true`, `schedulingType: automatic`, `mode: customScheduled`, and `dueAt`
  as ISO 8601 in UTC. Convert from the calendar's local time with a time-zone library, and test the conversion
  across the daylight-saving change.
- **X thread**: every post of the thread, the first included, goes in `metadata.twitter.thread`; the top-level
  `text` equals the first entry; the media sit on the first entry.
- **Video platform**: metadata with the title, privacy, the type (`short` or a regular video), the AI-generated
  disclosure, the category and made-for-kids. There was no tags field: hashtags go at the end of the description.
- **No custom thumbnail for a video**: the API answered "Video thumbnailUrl is not supported". The Short's own
  frame is the cover (the skill, section 12).
- `posts(...)` is cursor-paged; read all pages before the collision check.
- A long professional post takes its first reply as the tool's first comment.

## 5. Media by public URL

The tool has no upload endpoint: it fetches each file from a public HTTPS URL.

- A public bucket, readable by anyone who has an object's name.
- **Object names that cannot be guessed**: the first 32 hex digits of the file's SHA-256, a dash, a safe form of the
  file name. The same file is stored once.
- **A lifecycle rule deletes every object** some weeks after upload (45 days in the worked example), and a
  garbage-collect step deletes earlier, once the post has been out a week.
- After each upload, fetch the URL's headers and compare the length with the file: a wrong bucket permission shows
  here, not as a failed post on release day.
- A media ledger maps file to URL, hash and the rows that use it; the push refuses a row whose media is not hosted.

## 6. The ledger and the collision check

- **The ledger** maps each calendar row to its draft's id and a hash of what was sent (per film, the draft ids and
  status are also kept in `15-buffer/posts.json`, with the texts as sent in `15-buffer/texts/`). It is saved after every
  draft, so an interrupted push resumes without doubles. To push a row again, delete its draft in the tool and its
  line in the ledger, on purpose.
- **Collisions** are checked against every post already in the tool, whoever made it: the same channel within 30
  minutes, or text at least 60 % alike. A flag to push anyway exists and is used only after reading the report.
- **False positives**: Shorts of one film share the credits, the disclosure and the link lines, so two different
  Shorts can score as alike. Compare the text with the shared block removed, or raise the threshold for that
  channel, and say which in the report.

## 7. The link that does not exist yet

A film's X post has no link until it is posted, yet every Short's thread needs it.

- Write a named placeholder (`[<Film> X post]`) that the count treats as a link (23). By default the push refuses
  any placeholder.
- **An allowed draft placeholder** (worked example, 30 Nov 2026): the director chose to have film 4's Shorts threads
  go in as drafts before the film's X post existed. The sync's config lists that one placeholder as allowed in
  drafts; every other placeholder still blocks a row.
- When the film is posted, record the link once in the calendar data, rebuild, and run the link audit; then the
  sync's `--fill` mode (dry run, then `--yes`) patches every draft that still carries the placeholder. List them
  from the ledger so none is missed.

## 8. The key

One file, mode 600, outside every git repository; read by the scripts, never printed, logged or put on a command
line; never copied into a checkpoint. Without it the read-only and push modes stop with a message and send
nothing.
