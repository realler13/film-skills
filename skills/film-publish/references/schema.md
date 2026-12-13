# publish.json, field by field

One file per film or project: `13-final/launch/publish.json` (the `publish` key of `project.json` `paths`, in
film-project's numbered-v1 layout), beside the launch texts it points to. The page it builds is generated and goes in
`13-final/pages/publish.html`. Paths are relative to the file or absolute. Any text field can be a string, a list of lines, or
`{"file": "youtube/DESCRIPTION.txt"}` (read at build time, so the pack's own text files stay the source).
`templates/publish.json.tmpl` uses illustrative paths.

| Key | Holds | Shown as |
|---|---|---|
| `schema` | `"film-publish/1"` | |
| `note` | who edits this file and what generates parts of it | |
| `socialDir` | the social folder (the folder of hard links the director uploads from), relative to this file or absolute; no default; `--social` overrides it. Its `social-map.json` maps an original path to its link | the header line "All files are in ..." and each file's path; absent: "Social folder: not configured" and each file's own path |
| `include` | other JSON files whose keys fill what this file leaves out (a project builder's generated part) | |
| `older_film` | `true` for a film released before 12 Dec 2026: its descriptions keep their posted wording, so the skills credit line is not required | |
| `film` | `title` (required), `short`, `key`, `subtitle`, `summary`, `status`, `release`, `links` | the header |
| `film.status` | `draft`, `scheduled`, `published` or `in production` | a coloured badge |
| `film.release` | `calendar` (the row id of the upload: its day and time are the release slot), `tz`, `label` (shown when there is no date, e.g. "planned: the week of 7 Dec"), `note`; `date` and `time` only for a project with no calendar (typed beside a calendar, they are a warning) | the release box, with a countdown |
| `film.links` | `[{label, url}]`: the public video, the song | pills under the title |
| `player` | `path`, `poster`, `label`: the film or the approved cut | a paused player, `preload=metadata` |
| `files` | `[{label, path, specs, note, expected}]`; `expected: "coming"` for a future file | file rows with size and a copy-path button; a missing file fails the build unless `coming` |
| `finish` | from `film-finish`: `final` (FINAL.md), `master`, `upload`, `xUpload` (each a path or `{path, specs, note, expected}`), `recipe` and `journal` (each `{pdf, html, md, expected}`), `note` | the Finish section: file rows; a recipe PDF of 7.5 MB or more, or a journal PDF of 7.9 MB or more (MB = 1,000,000 bytes), is a warning |
| `buffer` | `ledger` (the Buffer ledger JSON; default `<socialDir>/buffer/buffer-ledger.json`), `rows` (row ids; default the release row and the calendar rows of `x` and `linkedin`), `note` | the Buffer section: per row the channel, the state (draft, scheduled, missing, not in Buffer), due time (UTC) and the ledger's last check; read only |
| `upload.settings` | `[{key, value, note}]`: channel, file, title, description, tags, category, audience, language, licence, comments, frame rate, visibility and schedule | a key/value card |
| `upload.disclosure` | `{answer, reason}`: the altered or synthetic content question | a card |
| `upload.captions` | `[{path, language, note}]` | file rows |
| `upload.thumbnails` | `[{label, path, recommended, note}]`, plus `upload.thumbnailsNote` | an image grid, one available file preselected in the picture choice |
| `upload.endScreen` | `{from, to, text}` | a card |
| `youtube` | `titles` (a list of `{text, why, recommended}`, or a TITLE.txt file of `1. Title` lines with indented reasons), `description`, `tags`, `hashtags`, `link` | copy blocks with counts against 100, 5,000 and 500 (limits checked 12 Dec 2026, below) |
| `x` | threads: `[{label, date, time, calendar, account, attach, text, replies, notes, images, files}]` | cards; each text a copy block with an estimated X count |
| `linkedin` | `[{label, date, time, calendar, why, attach, text, firstComment, notes}]` | cards, count against 3,000 (checked 12 Dec 2026, below) |
| `posts` | any other posts (family posts, quotes, community posts): as `x`, plus `group`, `channel`, `mode` (STANDALONE, REPLY, QUOTE), `why`; `postsNotes` maps a group to its note | one section per group |
| `submissions` | `[{site, url, fields: [[name, value]]}]` | tables with copy buttons |
| `shorts` | `[{key, title, status, file, seconds, expected, youtube: {date, calendar, title, description, hashtags, link}, x: {date, time, calendar, text, replies}, linkedin, notes}]`, plus `shortsNote` | cards: a paused vertical player (metadata only, separate artwork fails the build), dates, the public link, texts folded |
| `checklist` | `[{id, text, done}]`; `id` must stay stable (it keys the saved tick) | real checkboxes; ticks kept in the browser's localStorage |
| `afterRelease` | `[{id, text}]`, done after the film is live | the After release list, also in `UPLOAD.txt`; a YouTube film always gets `pin` (post and pin PINNED-COMMENT.txt) |
| `upload.premiere`, `upload.pinnedComment` | `true` by default; the pinned comment's path (default `youtube/PINNED-COMMENT.txt`) | a pre-ticked Premiere choice, the comment with a Copy button; Shorts get neither (director, 12 Dec 2026) |
| `decisions` | `[{id, status: open or decided, text, options, default, media, who, date}]` | dated decisions or a choice with the recommended option ticked. Use a local `media` path for a picture or clip question. Legacy open text defaults to Revisit |
| `missing` | what does not exist yet (placeholders of a project in production) | "Not there yet" |
| `timeline` | `[{date, time, when, channel, what, calendar, done}]`: steps that are not posts (upload, a render, a check); `when` labels an undated step ("when the render lands") | merged with the calendar's rows of this film, in date order |
| `calendar` | `posts` (the posts calendar JSON), `shorts` (the Shorts calendar JSON, optional), `page`, `shortsPage`, `film` (the film key, or a list), `ids`, `idPrefixes`, `releaseKinds` (kind prefixes that mark a film release row; default `["film upload"]`) | the rows of this film in the timeline; links; the weekly release check |
| `links` | `[{label, url, note}]`: other pages, notes | the links list |

## How dates are resolved

1. An item with `calendar: "<row id>"` takes that row's date and time.
2. A Short takes its YouTube date from the posts calendar row `yts-<key>` or, failing that, from the Shorts
   calendar's entry `<key>`; its X date from the posts calendar row whose `shortKey` is its key.
3. If the item's own `date` differs, the page shows the calendar's date, marks the item and lists the difference in
   a box at the top. Fix publish.json, or, if the calendar is wrong, the calendar through its own builder.
4. A row id that is not in the calendar fails the build (a typo would otherwise hide a date).
5. Rows of the calendar that match `calendar.film`, `ids` or `idPrefixes` and are not already named by an item are
   added to the timeline, so the page always shows everything the calendar plans for this film.

6. The release slot is the row named by `film.release.calendar`. A date or time typed in `film.release` without that
   row, while a calendar is loaded, is a warning.

## One release a week

Every row of the whole calendar (all films) that has `"release": true`, or whose `kind` starts with one of
`calendar.releaseKinds` (case ignored), or that is this film's release row, counts as a film release. Two or more in
the same ISO week (Monday to Sunday) are a warning, listed in a box at the top of the page. The caps per day are the
calendar's own rules (`film-shorts` §7); the page checks only the weekly release.

## The Buffer ledger

The ledger is the social folder's record of drafts pushed to Buffer: `{"rows": {"<calendar row id>": {"status",
"channel", "dueAt", "checkedAt", ...}}}`, where `status` is `draft`, `scheduled` or `missing` as of the last check.
A row absent from the ledger is shown as "not in Buffer". The page reads the ledger and never calls Buffer.

The page never writes to the calendar, the ledger or the social folder.

The page filters failed, retired and superseded player, file, Short, thumbnail and decision
rows before resolving paths. Keep their evidence in the private review log.

## Checks and local state

Platform limits checked 12 Dec 2026. YouTube allows 100 characters in a title and 5,000
in a Studio description. The tighter title target in `film-launch/references/youtube-pack.md`
applies at release and triggers a warning at exactly 100. Both exclude angle brackets. Enter tags unquoted, comma separated.
The 500-character tag total counts separators and two quote characters per tag containing spaces.
Remove duplicates, tags over 100 characters and single ASCII or Latin-1 characters before upload.
The Data API can silently drop them after counting. The page checks the total only.
Follow `film-launch` §2 for the required skills line in every description, including Shorts.
Keep hashtags in the submitted description so the count includes them. Disclose realistic
synthetic or altered content using `film-launch` §10.

Standard X posts allow 280 weighted characters. A URL counts as 23. The estimator gives the
same weight to a link placeholder and can miscount compound emoji or punctuation. Verify the
final pasted text in the composer. LinkedIn posts allow 3,000 characters.

Scheduled and posted defaults come from the item and calendar. Browser overrides use
`slopticks:KIND:ROWID`. Export ticks separately from decisions. Checklist IDs persist per film.
A missing ledger row describes local evidence only. Recheck after any external change.
