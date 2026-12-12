# Fix it in the edit first

A regeneration costs money, a round trip through the director's hands, and a new take that can fail in a new way.
An edit that is data costs a changed number and a rebuild. So a note on a cut is answered in this order, and a new
generation is the last line of the list, not the first.

Worked example, film 3: the director's note on a phone shot was "where are her thumbs?", followed by "any way to
use other screens? I'll regen if needed, but I'd rather not". Eight notes on that preview were traced and six needed
no new generation.

## 1. Trace the note before proposing anything

For each note, one row:

| Column | What goes in it |
|---|---|
| Note | the director's words, verbatim |
| Where | shot, take file, the take's own frame numbers (not only film frames) |
| What is there | what the frames show, read at full size, frame by frame around the moment |
| Cause | the still, the take, the edit, the graphics, or the sound |
| Smallest fix that will hold | one line |
| Needs a new generation? | yes or no; if yes, a new still or only a new take |

Write the table to a file, `12-notes/reviews/diagnosis-vNN.md`, and change nothing else in that pass (a
"diagnosis file"; the chain of diagnostician,
builder, independent reviewer and finisher is in `film-workflows`, the unpacking of frames in `film-conform`).

## 2. The ladder of fixes, cheapest first

1. **Trim** past the fault, or end before it.
2. **Slow the stillest seconds** of the take to cover the trimmed time (0.3x to 0.9x; only where no hand moves and
   the slow motion cannot be seen).
3. **Punch in** so the fault is outside the frame (1.5x to 1.9x from a 720p take is a little soft and was accepted).
4. **Freeze on a repaired still**, with a small change of size to hide the jump. The repaired still is a new file
   (`11-cut/out/stills/`), never written over the take's frame.
5. **Paint out** a small stray object (a patch of a few pixels on a locked shot).
6. **Cover a continuity break** with something that belongs to the film's world (a two to four frame screen
   glitch), or close a colour gap with a grade.
7. **Cut in a spare take** already reviewed as usable.
8. **A new take from the same still**, with one clause changed (`film-flow`).
9. **A new still, then a new take** (`film-stills`).

Rungs 1 to 7 are in `film-motion` ("the edit ladder") and their data keys in `film-conform`.

## 3. Say what was not fixed

Some faults stay, by decision. List each one in the final record (`13-final/FINAL.md`, from `templates/FINAL.md.tmpl`) under "What the
director accepted as it is", with the fix that was considered and not made. A later session then knows it is a
decision, not an oversight.

## 4. Verify the fix by what changed

After the rebuild, show that only the intended frames differ from the last export and that the sound is the same
(`film-conform`, "verify an export by what changed"). Then someone who did not make the fix looks at stills of each
note's moment over the delivered picture, and the lead looks too before the director is shown anything
(`film-workflows`).
