---
name: film-launch
description: "Prepare a finished film's release after picture lock. Verify the 4K upload, build the YouTube pack, chapters, captions and thumbnails, write X or LinkedIn copy, prepare a PDF carousel, check a video batch page and hand off Buffer drafts. Use for launch copy, upload checks, thumbnails, a release package or draft delivery. Never schedule or post."
---

# Film launch

Prepare one release package for the director's C11 decision. Start after C10 with the approved upload in
`13-final/FINAL.md` (`film-finish`). The director uploads YouTube by hand unless he chooses another route.
Prepare only authorised drafts. Never schedule, publish, open an account or start playback for him.

## 1. Check the file first

Read `film-project`, `references/layout.md`. Run commands from the film root with `LAUNCH` set to this skill
directory. [Check the actual upload](references/youtube-pack.md) before writing. Two files of equal size
had different colour tags. A re-encode also changes which claims about upscaling are true: a failed check sends the file back to
`film-finish`; this skill never re-encodes.

Keep source copy under `13-final/launch/` in `youtube/`, `x.md` and `linkedin.md`. Keep derived thumbnails,
X encodes and carousel files in `13-final/launch/out/`. Always edit source copy and rebuild the delivery set.

## 2. Assemble the YouTube pack

Use [the YouTube pack](references/youtube-pack.md) and `templates/TITLE.txt`, `templates/DESCRIPTION.txt`,
`templates/TAGS.txt`, `templates/UPLOAD.txt` and `templates/PINNED-COMMENT.txt`: every long film is a Premiere with a
pinned comment, set up a week before release, Shorts neither ([Premiere and the pinned comment](references/youtube-pack.md#premiere-and-the-pinned-comment-director-12-dec-2026)).
Titles name the character series or the film alone, never the channel; a teaser only for a film the director
approved one for ([Titles](references/youtube-pack.md#titles), [Teasers](references/youtube-pack.md#teasers-per-film-only-with-approval)). Take captions from `film-text`, section 7. The description
records the film. Put the maker's personal voice in the posts. Check identities and tool credits against the
final record in every file, including Shorts and upload notes. A copied credit can misidentify the maker.

The [credits block](references/youtube-pack.md) gives the exact standalone skills line required in
every new film's description, Shorts included (older films keep their posted wording). Apply the disclosure rules in section 10.

## 3. Upload notes

Fill the checklist in `templates/UPLOAD.txt`. Where the release builder owns this file, use `film-publish`,
section 3, to derive it from the same data as the page. Preserve the caption language and cue types, recommended
thumbnail, audience, category, notification choice, release time zone and where end-screen elements clear the crawl.

Two 24 fps films with unusual colour tags appeared in the top-left quarter on one television. Both played
normally on a laptop, as did a 30 fps film on the television. Check BT.709 first. If it recurs, test the
box with frame-rate matching off before replacing the upload. The cause is unconfirmed.

## 4. Long-film thumbnails

Start with about eight sharp clean 4K frame candidates. Show them on a sheet with choices beside the frames.
Avoid blinks, blur, mid-word mouths and identity drift. Ask the director for the face frame before setting type.
Use a **large lead face, title in the film's display type and a small channel logo** clear of both on every
standard option, and nothing else: no small type, badges or arrows. A location alone lost the lead. A real person's face can imply endorsement, so use one only
when clearly the subject and specifically approved.

Propose three distinct ideas, for example a close portrait, the lead in the setting and the lead reacting.
Recommend one with a reason. If asked, explore six variants including text-free or localised alternatives before
choosing three. Keep festival art separate and check its logo rules. Agree any reusable series layout with the
director first (series template idea from Claire Vo, How I AI, 30 Nov 2026).

Use the upload or its clean 4K base as `FILM` and a local display font as `FONT`. Example for selected seconds,
with FFmpeg and Pillow installed. Use new output names for each revision.

```bash
out=13-final/launch/out/thumbnails
args=(--film "$FILM" --font "$FONT" --out "$out" --require-source 3840x2160
  --cover "A-face:74.5:THE TITLE:left" --cover "B-place:12.0:THE TITLE:bottom"
  --cover "C-reaction:42.0:THE TITLE:right")
python3 "$LAUNCH/scripts/make_covers.py" "${args[@]}" --size 3840x2160 --format png --max-bytes 0 --prefix master-
python3 "$LAUNCH/scripts/make_covers.py" "${args[@]}" --size 1280x720 --format jpg
```

The script extracts frames and sets type only. Composite the approved channel SVG into both sizes as separate
final files, then recheck size, lettering and logo. Use the [pack's thumbnail settings](references/youtube-pack.md).
For any requested new generated image, follow `film-stills`, “Run the stills stages”. For Shorts see `film-shorts`,
section 2. A separate thumbnail belongs only to the long film.

## 5. X thread

Prepare [the X thread](references/x-posts.md) with the whole film attached.
Check the channel limits for the actual file. Use `film-shorts` section 6 for links once the post is live.

## 6. Long post and carousel

For an occasional post in the director's voice, use [the LinkedIn and carousel guide](references/linkedin.md). Source every claim. Keep
the PDF and its pictures with the post so a later version cannot change the quoted counts unnoticed.

## 7. Prepare the handoff

Use [the delivery guide](references/buffer-film.md) to plan the channel routes, caption and thumbnail
steps and social folder. Wait for C11 before staging any remote media or creating drafts.

## 8. Release slot and pages

Check the proposed date against festival premiere requirements with `film-festivals` section 5 before
publishing a slot. An earlier public screening can close an entry. Ask the director about any conflict.

- For the film use `film-publish`, sections 2 and 3. Its calendar check owns the weekly slot.
- For a batch, fill `templates/launch.json.tmpl` beside the intended page, for example
  `14-shorts/pages/launch.json`. Paths resolve from that file. Use `platform: Shorts` for a Short.
  Keep old versions in the data for audit. Only current, kept players appear. Rebuild after each delivery.

```bash
python3 "$LAUNCH/scripts/make_launch_page.py" 14-shorts/pages/launch.json --check
python3 "$LAUNCH/scripts/make_launch_page.py" 14-shorts/pages/launch.json
```

Keep `film-books` beside this skill or put its installed pagekit on `PYTHONPATH`. Use its page checks after
building. The lead checks every copy button, count, player, file and schedule row.

## 9. Check and hand off

1. Run upload, pack, layout and page checks. Scan the upload with `film-conform` section 5, and inspect a
   frame strip. Open every thumbnail and carousel PNG full size and at phone width.
2. Read the story without the film. Check URLs at the stated second and refresh dates, figures and timely claims
   on release day (`film-ideation/scripts/check_facts.py` with the facts file and `--max-age 1 --fail-stale`; 0 turns the age check off).
3. Lead with what is ready and what needs a decision. Show the page and ask the director to confirm the package
   and slot at C11 (`film-director`, section 3). A preselection is only a recommendation.
4. Only after approval, [prepare the authorised drafts and social folder](references/buffer-film.md).
   Hand off the live links to `film-shorts`, section 6, for the link audit. Report any skipped or changed rows.

## 10. Real people, credits and disclosure

Apply [the real people rules](references/real-people.md) throughout. Exclude private names. Record the
director's stated rights basis without claiming clearance. Never promote a real person's clip on its own.
State what is generated and what is real. Use the altered-content setting for these generated films.
