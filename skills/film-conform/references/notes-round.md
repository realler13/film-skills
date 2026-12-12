# A round of director's notes on a cut

The loop that film 3 ran eight times between its first graphics preview and its final. It keeps a note from
becoming a regeneration by reflex, and keeps a fix from moving anything it did not mean to.

## 1. The diagnosis file (changes nothing else)

It goes in `12-notes/` beside the notes it answers; frames unpacked for it go to scratch outside the project.

- Unpack the delivered film whole, one image per film frame, **file number = film frame**
  (`scripts/base_frames.sh`).
- Unpack the takes behind each note, **file number = take frame**.
- For each note, read every frame around it at full size. Write a table per note: take frames and what is there.
- A note clicked on the frame (film-books' cut review page, `12-notes/clicks-vNN.json`) names the frame and a point.
  Read that film frame, then a crop centred on the point at 2 to 3x, before anything else; name what is under the
  point (which layer, which source) in the table. If the cause sits elsewhere in the frame or in another frame,
  say so: he clicked where he saw it, not always where it starts.
- End each note with the cause and "the smallest fix that will hold", and a summary table with a "needs a new
  generation?" column (**film-director**, `references/fix-in-the-edit.md`).
- The file's first lines say: "Nothing was changed but this file."

## 2. The fix

Edit data only where possible (repair keys: `references/data-files.md`). Then rebuild in this order, every time:

1. the shot map (generated from the edit);
2. the base film;
3. the base frames (a new folder per edit hash);
4. the tracks measured on those frames, for every shot that changed;
5. the data checks.

A renamed edit has a new hash and needs all five again.

## 3. The independent review

Someone who did not make the fix renders stills of each note's moment (before, at, after) over the new base and
writes a review (`12-notes/CHECK-vNN.md`): a verdict per note, blockers, "for the director" (choices, not faults) and "still to be seen in
motion" (what stills cannot show). The builder or a finisher appends a "Fixes" section answering each blocker.

## 4. Verify the export by what changed

| Claim | How to show it |
|---|---|
| only the intended frames differ | `scripts/diff_exports.py OLD.mp4 NEW.mp4` lists the differing frame ranges |
| the sound is untouched | the same script compares a hash of the decoded audio |
| no half-black or dropped-layer frames | `scripts/black_region_scan.py`; the graphics pass's rendered-frames check (**film-graphics**) |
| unchanged shots are identical | the differing ranges fall inside the shots that were edited |

Film 3's v5.3 note reads: "against v5.3's overlay only film 4530 to 4598 differ"; "the sound decodes to the same
samples (same SHA-256)".

## 5. The answer as data

The answer to the round is `12-notes/response-vNN.json` (`templates/response.json.tmpl`): per note line its kind,
status, route, what changed and how it was checked, read by the cut review page (**film-books**). The notes file
itself stays verbatim. Corrections are new rows, never edits. `references/rough-cut.md` section 7.

## 6. The lead looks, then the director

The lead watches the changed moments in motion before the director is told (twice a checker's PASS was wrong:
**film-workflows**). The preview goes out under a new name. What the director then accepts as it is goes into the
final record.
