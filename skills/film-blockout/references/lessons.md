# What the location review caught

Film 7's 30 Nov 2026 pass covered 30 active sets in 23 locations, with 97 cameras
including eight variants. Its geometry failures motivated the [location rules](rules.md).

## Recheck the old verdicts

The profile check had the wrong side. Re-read every verdict and prompt that relied on
it, especially swapped hands and badges. Use [the geometry check](rules.md#9-the-side-rule).
A computed answer still depends on correct facing and camera data.

## Renders go stale silently

Of 263 stored render files, 18 predated their scenes. A pole was 22.6 m away in the
saved words and 23.5 m in a fresh render. Compare `sceneHash` using
`bash scripts/blockout.sh render --check`. See [schema.md](schema.md) section 3.
Store regenerable renders in ignored `out/`. Committing them once added 31 MB.

## Inspect the result

- A full-frame insert of glass or a door seam can render as one colour. Explain its
  position in words. Labels can collide on PNG cards. Check the live view too.
- A misspelled facing can default to north and an unknown object to a box. Inspect
  the plan, card and view. About 20 used fields were missing from an early schema.
  Document new fields when adding them.
- One shot lacked a camera because no set listed it, a retired set still listed shots
  and 13 shots appeared on two sets. Reconcile coverage in both directions.
- The story file kept describing a rejected static page after the interactive rebuild.
  Update the record when the review tool changes. See [review-page.md](review-page.md) section 7.

The original pass did not measure how much approved guides improved stills.
Compare geometry REDOs per planned still before and after a guide round. Count video
ingredient returns separately because they have no fixed first frame.
