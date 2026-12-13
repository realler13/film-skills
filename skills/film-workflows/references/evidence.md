# What counts as evidence

## Inspect the work

- A checker did not make the work. A verifier writes only to scratch. Inspect the delivered file
  before reading the maker's log. Treat that log as claims. A wall corrected in an intermediate file
  was still wrong in the export.
- Use `film-books/references/sheets.md`, “The tools”, to extract labelled frames and strips.
  Open them. A sheet made but never opened proves nothing. Distinguish source from film frames
  and cite ranges. “The hand freezes at film frames 1274 to 1298” can be tested.
- Judge the approved story and board. A take can satisfy a poor prompt and still miss the scene.
  Compare the candidate to the current plate. Paying for a round creates pressure to prefer it.
- Where a measurement and the eye disagree, reopen those frames at full size. Short hooks fooled
  speech recognition. Check lip closures against the vocal stem (`film-takes` section 6).
- For cut reviews, use two fresh readers, one per half. Check each director note, then the whole
  half. Decode the export losslessly, compare with the plate at 1x to 5x and label unexported layers
  provisional. Re-run the builder's checks and add an independent test, such as checking a bezel
  against the source instead of reusing the builder's mask. This caught a sleeve replaced by a screen.
- Before delivery inspect every gag, cameo and chorus, a strip of each export, spikes and black
  regions (`film-conform/scripts/black_region_scan.py`). One false pass sent unreadable gags to a
  1080p render. Another delivered half-black promos. Wait for preview approval before a final render.

## Report and verify

- Put the verdict first. For each issue give the item, range, observation, evidence and tested fix.
  List clean items, missed items, what a still cannot prove and what remains to watch or hear.
  After a note inspect the moment before, at and after the change. Report any unconfirmed fix.
- Use the schema's severity terms. Builders get `blocker`, `major` or `minor`. For a motion audit
  use `obvious`, `noticeable`, `minor` or `none`. Take verdicts follow `film-takes` section 2.
  In a cut report label notes BLOCKER, SHOULD FIX, NIT or OK, and list unchecked items separately.
  A blocker can be visible for just three frames.
- Calibrate against decisions the director already made. Reviewers once scored an approved cut
  6 to 7.5. Separate defects from taste and flag potential real faces, brand marks, unverified claims
  and never-list hits under `forDirector`. Use `SKILL.md` section 11.
- Count IDs, required fields and verdicts in code. An empty reply after a usage limit once looked
  like success. Test that a strict check can fail on fresh output. Reject wildcard answers and flag
  stale ones. Wildcards hid a blocker in each half of film 4 (`film-graphics/references/screens.md` section 4).
- Test the cheapest repair first (`film-director/references/fix-in-the-edit.md`, “Choose and verify the repair”).
  Measure motion beyond a proposed trim, name an alternative take or supply the prompt and required
  start image for a new take. A suggested in-point alone can move the freeze.
- Confirm issues before changing anything. Explain rejected findings by name because a plausible
  false positive can cause a regression. Respect the pattern's stop. If a second review and repair
  round is authorised and still fails, take the unresolved choice to the director.
