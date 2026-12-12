# The edit ladder: repairs without a new take

The rule it serves: fix it in the edit first; a regeneration is the last resort (`film-director/references/fix-in-the-edit.md`). The director of film 3, on a note about missing thumbs in a phone shot: "any way
to use other screens? I'll regen if needed, but I'd rather not."

Every repair here is a key in the edit data and a rebuild, so it is reversible and recorded (`film-conform/references/data-files.md`). Before choosing a rung, trace the note to the take and read the take's own frames at
full size.

## The rungs, with the cases that taught them

**1. Trim.** A blade that morphs for the first second, a hand that grows a finger in the last half second: move the
in or out point. Then fill the slot: let the neighbour run longer, or use rung 2.

**2. Slow the stillest seconds.** Find the stretch of the take where nothing visibly moves (a wide of a building,
a monitor's glow on a wall) and run only that stretch at 0.3x to 0.9x. Never where a hand, cloth, hair, smoke or a
walk is in frame: slow motion that can be seen is a new fault. Check the result in motion, not on stills.

**3. Punch in.** Scale the take up and re-centre so the fault is outside the frame, or so a too-small subject
reads. From a 720p take, 1.5x to 1.9x is a little soft and was accepted on phone-screen inserts. Give the zoom a
centre in the data; check that tracked graphics on that shot are re-measured or transformed with it.

**4. Freeze on a repaired still.** Where the shot is almost static and one frame of it can be repaired as a still
(a one-change edit: `film-stills`), show the repaired still in place of the take from that frame on, with a slight
change of size at the switch so the eye reads a cut-in rather than a jump. The repaired still is saved as a new
file in `11-cut/out/stills/` (`<ID>-repair-rNN.png`) and named in `11-cut/edit-decisions.json`; the take's own frame is never overwritten, and the check fails if the plate file
is missing.

**5. Paint out a small stray object.** A locked shot and a patch of a few pixels (film 3: 15 x 23 px over a stray
chip) can be covered with a delogo-style fill for the frames it shows. Not for anything large, moving, or crossing
texture.

**6. An in-world glitch.** A two to four frame flicker of a screen or a light that already exists in the story can
cover a continuity break at a cut. It is a trick, so it is used once or twice and listed for the director.

**7. A grade.** Two takes of one view from two start frames differ a little in colour. Match them with a grade on
one, or separate them with a cutaway or a dissolve.

**8. A spare take.** The takes review lists usable alternates with their windows (`film-takes`). Cutting one in is
free.

## After a repair

- Rebuild in the fixed order: shot map, base film, base frames, tracks, checks (`film-conform`).
- Verify by what changed: only the intended frames differ from the last export, and the sound is the same.
- An independent reviewer looks at stills of each repaired moment over the delivered picture; the lead looks at the
  motion; then the director.
- Anything that stays wrong by decision goes into the final record as accepted.
