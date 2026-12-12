# The long film through Buffer, and the social folder

Step 13 of the director's process: "Buffer plans and posts everything: Shorts go in as drafts; full videos via
Buffer too if possible. One release a week." This file is the long film's part. The method (hosting, ledger,
collision check, the key, the order of a push) is the same one the Shorts use and is written once, in
`film-shorts/references/delivery.md`. Read that first; nothing here repeats it.

**Status, November 2026.** The sync tool of film 4's series already builds YouTube posts of type `regularVideo`
for a film row, and X and LinkedIn rows. No full-length film has been pushed through it: its ledger held 208 rows
on 30 Nov 2026 and none was a full video. Pushing the film is therefore **(untested, Nov 2026)**: the first time
is a trial on one row, and its result is written into this file.

## 1. What goes to Buffer, and what does not

| Post | Through Buffer | By hand |
|---|---|---|
| The film on YouTube | a draft of type `regularVideo`, when Buffer accepts the file | the custom thumbnail (always), the captions file, the end screen, the test-and-compare thumbnails; the whole upload when Buffer refuses the file |
| The film's X post and its replies | a draft thread, the 4K film on the first post | nothing, unless the director posts it himself |
| The LinkedIn post | a draft, with its first reply as the first comment | the PDF carousel: the sync tool sends only one video or up to four images, so a document is attached by hand |
| Shorts | `film-shorts` | |

The tool's YouTube defaults in the worked example (its config, read 30 Nov 2026): privacy public, category 10
(Music) unless the row names another, not made for kids, AI-generated disclosed, notify subscribers. Change the
row, not the defaults, for a film that differs (a documentary is not Music).

## 2. Rules

1. **Drafts only.** Every post is created as a draft. The director schedules or posts it; Claude posts nothing
   and schedules nothing.
2. **The thumbnail is set on YouTube by hand.** Buffer refused a custom video thumbnail ("Video thumbnailUrl is
   not supported", recorded in `film-shorts/references/delivery.md`). For a Short the own frame is the cover; a
   long film needs its custom thumbnail, so the upload notes carry a line: set thumbnail A (and B, C for test and
   compare) in YouTube Studio once the video has posted.
3. **Captions and the end screen are YouTube Studio steps.** The sync tool sends no caption file; upload the
   `.vtt` in Studio and add the end-screen elements after processing.
4. **No tags field.** The tool had no field for YouTube tags; the hashtags go at the end of the description, as
   the pack already has them. Paste `TAGS.txt` in Studio if the director wants tags.
5. **The film file must be hosted.** Buffer fetches media from a public HTTPS URL. A 4K film is large (film 4's
   upload file was 536 MB); the bucket, its lifecycle rule and the header check are as in the delivery reference.
   No file-size or length limit for Buffer video was documented when the tool was written (its largest file was
   97 MB), so the trial answers it.
6. **When Buffer refuses**, the director uploads by hand from the social folder, with `UPLOAD.txt` beside him.
   Write the refusal's text into this file and into the project's handoff file.

## 3. The trial (first full film through Buffer)

1. The film's row is on the posts calendar with a date and time (its release slot, section 5), a title, the
   description, and the upload file as its one video attachment: the file `check_upload.py` passed, by path. (Film
   4's calendar row named an earlier 4K file of the same byte size whose primaries and transfer were untagged; it
   fails the colour check.) A row the director marked as scheduled or posted himself is skipped by the tool, so
   film 4's YouTube row, scheduled by hand, was never a Buffer candidate.
2. Dry run: the row appears as `regularVideo` with the right title; no placeholder is left.
3. Host the file; compare the URL's length header with the file size.
4. Read-only check for collisions.
5. Push that one row. Open the draft in Buffer: title, description, video, time, privacy, category.
6. Record the result here: accepted or refused, the message, the file size, the date.
7. The director schedules it. After it posts: thumbnail, captions and end screen in Studio.

## 4. The social folder

Everything to be posted is **hard-linked** into the project's subfolder of the social folder, so the director
uploads from one place and no file is copied or moved: the 4K upload file (`film/`), the thumbnails and their
masters (`thumbnails/`), the caption file (`captions/`), the texts (`texts/`: title, description, tags, upload
notes, the X thread, the LinkedIn post), the carousel PDF (`linkedin/`), and the recipe and production journal
PDFs when they are posted. The social folder is the one `project.json` names; the list of files linked into it
is `15-buffer/links.json`, and the texts as sent are kept in `15-buffer/texts/`. The folder's builder, its map file and its exceptions file are described in
`film-shorts/references/delivery.md`, section 2. The ProRes master is not linked; list it in the exceptions file
with the reason.

## 5. The release slot

One film release a week. The film's date and time come from the posts calendar, not from this skill; the X film
post comes after the YouTube release, the same day or the next. In the calendar's re-plan of 30 Nov 2026 (one film
release a week, on Thursdays) each film has a YouTube row at 08:30 Pacific and its X film post at 09:00 the same day;
film 4 had been scheduled by the director for Thu 3 Dec and moved to Thu 17 Dec in that re-plan, which he does
himself in YouTube Studio and on X. Dates move: read the slot from the calendar on the day, never from this file.
`film-publish` reads the calendar, shows the slot on the release page, and owns the check that no two film
releases fall in the same week. This skill only writes the slot it was
given into `UPLOAD.txt` and the page.
