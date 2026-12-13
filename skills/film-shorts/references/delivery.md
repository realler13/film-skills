# Delivery: the social folder, hosted media, drafts

Use the project's calendar and delivery scripts, if present. These are interfaces from the November 2026
workflow, not scripts shipped here. Confirm the supported flags in the project before writing any drafts.
Obtain permission for hosting and drafting. Never schedule or publish in this workflow.

| Script | Lives in | Does |
|---|---|---|
| the calendar builder | the calendar's own folder | the one calendar: data in, a page and a resolved list of posts out; fails on a broken rule (caps: [schedule.md](schedule.md)) |
| the social-folder builder | the social folder | hard-links every file still to be posted into the social folder, writes the map |
| the media host script | the social folder's `buffer/` | stages approved media and records ids or URLs, hashes and retention |
| the sync script | the social folder's `buffer/` | dry run (a table and a plan file, no network), `--check` (read-only), `--push` (drafts), `--move` (a draft whose calendar time changed gets the new time; drafts only), `--fill` (updates eligible draft links once available), `--selftest` (time zone and X count, no network); `--move` and `--fill` are dry runs without `--yes` |

The project sync handled X, LinkedIn and YouTube video rows on 30 Nov 2026. Skip YouTube community posts.
For the full film follow `film-launch`, `references/buffer-film.md`. A Short succeeding says little about a long upload.

## 1. The order

1. Rebuild the calendar. It writes the resolved list every later step reads.
2. Rebuild the social folder.
3. Run the link audit (the skill, section 6).
4. Dry run of the sync: a table of what would be drafted, no network.
5. `--check`: read the tool's channels and every post already in it; read the collision report.
6. Host the media of one row, push that one row, open the draft in the tool: text, thread, video, time.
7. Only then the rest, a few at a time.

## 2. The social folder

One folder outside the repositories (named under `external` in each film's `project.json`), one subfolder per project: `film/`, `thumbnails/`, `shorts/`, `x/`,
`linkedin/`, `captions/`, `texts/`.

- **Media are hard links, never copies**: no extra disk, and the original is not moved or renamed, so pages and
  scripts that name it keep working. Small text files may be real copies or links; if they are links, edit them in
  place (the skill, section 6).
- **Names carry the order**: `NN-YYYY-MM-DD-Day-slug.mp4` for a Short; X files by post date, time and id.
- **A map file** (original path to social path; each film's `15-buffer/links.json`) lets the calendar and the release
  pages show the social path.
- **An exceptions file** lists what is not linked on purpose (masters, overlays, Shorts already public), with the
  reason, so a missing file is a decision and not a gap.
- The builder removes only the links and copies it made, and is re-run after any calendar change.

## 3. Which rows are synced

Only rows that are all of: on a synced channel; not scheduled or posted by the director himself; with a date and a
time; in the future; free of placeholders; with every attachment on disk and ready in Buffer. Everything else is skipped
and listed with its reason, so nothing disappears silently. A row whose text changed after its draft was made is
marked `CHANGED` and is not pushed again. The script never deletes a draft; it edits one only through `--move`
(its time) or `--fill` (a newly live link), each a dry run until `--yes`.

## 4. Buffer draft interface

Buffer GraphQL fields (checked 12 Dec 2026). Authenticate privately. A saved draft can still fail channel
limits at scheduling time, so inspect the actual result.

- Use `createPost` with `saveToDraft: true`, `mode: customScheduled`, a supported `schedulingType` and
  `dueAt` in UTC ISO 8601. Convert the local time with a time-zone library and test daylight-saving boundaries.
- Put the whole X thread, including the first post and its media, in `metadata.twitter.thread`.
  Top-level `text` equals the first post. Use LinkedIn's first comment for its first reply.
- YouTube metadata needs `title` and `categoryId`. Set `type` (`short` or `regularVideo`), `privacy`,
  `madeForKids`, `isAiGenerated` and `notifySubscribers` from the approved pack. The input has no video tags field.
- `VideoAssetInput` rejects `thumbnailUrl`. Thumbnail offset does not apply to YouTube or X.
- Page through all `posts` cursors. A partial list misses collisions.

## 5. Stage the media

Buffer supports direct uploads and importing public HTTPS URLs (checked 12 Dec 2026). Use a ready video
asset from the same organisation via `video.id` or use `video.url`, never both. Allow for processing, poll
asset status and verify account permissions. The upload service accepts up to 1 GB for a video and 100 MB
for a PDF. Use resumable tus uploads above 100 MB. Channel limits also apply.

For a project client that requires public URLs, use this older procedure only with approval for public hosting.

- Anyone with the URL can read the object. Keep unreleased material private unless the director approves its release.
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

The 30 Nov 2026 exception for a draft placeholder is retired. Use [texts.md](texts.md), section 5.
When the film goes live, update the canonical link, plan, text files, calendar and future draft replies.
Re-run the link audit before and after. Preview `--fill` if available. Older clients may only replace tokens,
so verify they can insert an omitted line. Reconcile each id in the ledger. Never edit a live post.

## 8. The key

One file, mode 600, outside every git repository; read by the scripts, never printed, logged or put on a command
line; never copied into a checkpoint. Without it the read-only and push modes stop with a message and send
nothing.
