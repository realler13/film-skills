# Reviewing an inherited cut: finding what to regenerate

Use this when a cut already exists (another agent or editor assembled it, or it is last
month's version) and the question is "what needs regenerating?". Worked example: film 2
began from a cut of 70 shots from 91 takes that "used every take it had and missed obvious
failures"; the director found two by eye and asked for every other one to be found. The
review led to 30 shots re-made or added and 24 fixed in the edit with no new footage.

## 1. Prepare the material

1. **A shots table** (JSON): per shot the id, title, film range, whether it is sung, the
   lines under it, the prompt its take was made from, the editor's note, and each segment
   (`file` of the take, in, out, frames on the timeline, playback speed, crop, other shots that use the
   same take). `take_sheets.py shots` reads the same file (it needs only `id` and
   `segments`; `film`, `still`, `plate`, `title`, `sung` improve the sheet).
2. **A sheet per shot and per spare take**:
   `python3 scripts/take_sheets.py shots table.json "$SCRATCH/sheets/" --takes-dir 09-takes/flow/out/ --spares`
3. **A lineup of the character**: the largest face of each shot in one image, and the full
   figure for walking shots. This is the fastest identity check there is.
4. **A sync measurement of every sung shot** as cut (see `lip-sync.md`), so reviewers judge
   only what the frames show and read the numbers for the rest.
5. **The brief**: the story, the rules for the character, the words. Tell reviewers the
   cut's history honestly ("the director found two failures and wants every other one
   found; review like a demanding editor: a shot a viewer would notice as wrong is a
   failure even if it is short").

## 2. Run it

- Reviewers by natural group (film 2: five, by ranges of the film), one more agent to
  **catalogue the spare takes** (for each: which shot it could serve, its usable frames,
  whether it is better than the cut), and the sync measurement as its own job.
- The seven failure classes of `review.md` section 3, on every shot.
- Tell reviewers to **read the editor's note**: "the note often admits a compromise ('both
  takes truncate the line', 'cut before the baked-in jump'); check whether it shows".
- The result shape is `verdict-shapes.md` section 5. Evidence rules as always: frame
  numbers, not adjectives; nothing that cannot be pointed to on a frame; nothing softened.

## 3. Merge into one decisions file

One file, one entry per shot: `keep`, `fix-in-edit` (changed in the cut, no new footage: say the
take and source frames), `regenerate` (what the new take must show, in one or two
sentences, and whether the still changes), `new-footage` (a shot that does not exist yet). Group it
the way the regeneration will run (by place or look), and merge the director's own notes in.

Then, in this order:
1. **Edit-only fixes first**, behind a checkpoint, the old cut kept under another name
   (film-conform). They cost nothing and change what still needs regenerating.
2. **Decisions made once for the whole round** go into the rules file before any prompt is
   written (film-characters): film 2 fixed the camera's point of view, one description of
   the recurring hands and prop, named looks with wardrobe text, and "every screen blank in
   footage, all interface drawn in code".
3. Then write the regeneration list (`data-files.md` section 5).

## 4. What such a review finds (film 2)

- **Identity built from text per shot does not hold.** The walking shots were three
  different women. The fix was upstream: every first frame made as an edit from the
  reference sheet. No amount of take selection fixes this.
- **Sync bought with chopping.** Sung shots had been cut into 3 to 8 pieces at 0.64x to 3x
  to land words: the words were within about 50 to 270 ms, and the motion stuttered and
  fast-forwarded. Sync numbers alone would have passed them.
- **Spares are worth cataloguing**: two spares were better than the cut; and the catalogue
  proved that no spare could cover some shots (so: new footage) and that every sung spare
  sang the hook about 1.6 to 2x slower than the song (so: another route for sung shots).
- **Missing shots**: beats of the brief that had no shot at all.
- Unchanged shots must stay unchanged: after each round, compare the new cut with the old
  one on the shots nobody touched ("difference 0").

For frozen stretches and repeated frames across a whole cut, run the motion audit in
film-motion; it is a separate pass with its own brief.
