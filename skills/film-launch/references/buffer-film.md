# Full film delivery

Read `film-shorts`, `references/delivery.md`, for the draft-only procedure, media staging, channel fields,
ledger, collision checks and link updates. Never duplicate an item the director already scheduled.

## 1. Routes after C11

The default is always the direct path: the director posts on the platform. Buffer is used only when the setup
answers (first conversation, question 10) say the director has it, and a Buffer draft only when the director
approves one (director, 13 Dec 2026: "buffer needs to be checked if user has it, the defaults are always the direct
paths"). The table's Buffer routes apply to such a project.

| Channel | Default | Check |
|---|---|---|
| YouTube | Director uploads in Studio | A full film via the project client was untested in Nov 2026. Trial only if requested. |
| X | Buffer draft thread with native film | See [X limits and the 4K trial](x-posts.md). |
| LinkedIn | Draft with optional first comment | Attach the PDF manually if the project client lacks document support. |
| Shorts | Follow `film-shorts`, section 7 | Respect per-channel aspect choices. |

## 2. Settings

The November 2026 client used public visibility, Music (10), “not made for kids”, AI disclosure and
subscriber notifications. Confirm each field with the director. A Music default can mislabel a documentary.
In YouTube Studio set the approved thumbnails, upload the caption sidecar, paste `TAGS.txt` if wanted and
place the end screen after processing. The Buffer video input cannot deliver the thumbnail (checked 12 Dec 2026, `film-shorts/references/delivery.md` section 4).

Buffer documents PDF uploads with a document asset id and title (checked 12 Dec 2026).
Verify the client, channel and actual draft before relying on that route. The November client handled video
or up to four images, so keep the PDF beside the upload notes.

## 3. Optional YouTube trial

1. Check that the release row names the approved file by path and hash. Film 4's calendar named an
   older file of identical byte size without the correct colour tags.
2. Dry-run one `regularVideo` row. Check the title, description, slot and absence of placeholders.
3. Follow the shared delivery procedure for collisions, media and one authorised draft. Inspect the video,
   privacy, audience, disclosure, category, notifications and time in the draft.
4. Log acceptance or refusal with the date, size and message in the project handoff. On refusal the
   director uploads from the social folder with `UPLOAD.txt`. Never trim a film to get past a limit.

## 4. The social folder

Follow `film-shorts/references/delivery.md`, section 2, for links, maps and exceptions.
Include the upload in `film/`, thumbnails and masters in `thumbnails/`, caption sidecar in `captions/`,
pack and posts in `texts/`, and carousel in `linkedin/`. Include the recipe and production journal PDFs
when posted. List the ProRes master as an exception so it cannot be uploaded by mistake.

## 5. The release slot

Read the calendar again on the day. One film moved two weeks after its pack was prepared.
Use `film-publish` for the weekly check and write the same slot in `UPLOAD.txt`. Place the X film
after the YouTube release, the same day or the next. The director moves any manually scheduled rows.
