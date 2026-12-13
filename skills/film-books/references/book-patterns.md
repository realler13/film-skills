# Lessons from six working pages

## Regeneration book

A finished cut needed more than thirty repairs. “Regenerate” alone started the same argument every round.
A useful card explained that the sung line took almost twice as long as the music, forcing the edit to run
at 1.7x or 2x. Include the id, round, action, film frame range, timecode, seconds, sung or spoken line,
what must change and the evidence. Put the current kept cut, approved first and last frames side by side.
Fold the still prompt, ordered attachments, alternatives with costs and checks. Name what to copy and
what to ignore on each wardrobe or location reference.

Filter by state, round, outstanding tasks and sung work. Say which filter opens the round.
Use [the schema](card-schema.md) to preserve old data without exposing failed attempts.

## Upload pack

Ten sung takes each needed two pictures and a vocal clip. Uploading them in the wrong order wasted a take.
Use `film-seedance` section 3 and its `scripts/build_web_pack.py` for the ordered folder, settings, audio
fallback and job labels (downloads keep the site's names). If the service renames an attachment, preserve the order and use the assigned
name in the prompt. Check that the mouth moves only on the words.

For an integrated book use ordered `uploads`, a video or alternate prompt, `cost` and a single-unit `budget`.
The November 2026 example counted first passes against free seconds and omitted retries. Label exclusions.
Confirm the current allowance and actual retry ceiling independently. Avoid copying machine-specific paths.

## First-round shot book

Generate a searchable Markdown twin with `--text` from the same records as the cards. Earlier separate
lists let the next editor work from yesterday's prompt. Keep one writer and publish both files together.

## Review player

For picture notes use `templates/review.html`. Jump to `frame / fps`, step through the problem and play
only that shot. Include cue ids, clean cut, numbered clips and links to approved choices or relevant
Markdown so graphics notes can identify the exact moment. Keep any additional links relative.

## Board and serving

A board worked from disk but downloads failed. Embedding 118 pictures and then mirroring directories
both made project searches worse. Use the local server in the main skill's section 8.

## Storyboard panels (director, 12 Dec 2026)

"I want to have a correct storyboard, a good one where I understand what's happening." Every panel of
`templates/board.html` is a drawn picture of the shot: a pencil sketch (agy draws them in this studio), then the
kept still or render once it exists. The people are recognisable, and the place, the action and the framing read at a
glance. Under each panel: the lyric or line, the camera (`framing`), the place and the status. No stick figures, grey
boxes or placeholder sketches: a blockout guide render is a camera check, not a panel.

`build_book.py` with `board.html` refuses a shot with no `panel`, a kind other than sketch, still or render, a file
named like a placeholder, guide or blockout, a panel without its camera or place, a panel drawn in fewer than 25 of
108 parts of the frame (a stick figure: 6), and a panel of three flat tones over large areas (grey boxes). The check
is a guard; look at every panel at full size before the director sees the board.

## Board and cut sheets

The Claudia kit (MIT, claudia.gallery) showed a first frame, audio window, span, lines and objective in
four columns. `templates/board.html` adds per-shot notes. For motion use eight frames in a four-by-two
grid with `scripts/take_strip.py --frames 8 --cols 4 --width 640`. See [sheets](sheets.md) for the
November 2026 FFmpeg compatibility failure and full commands.
