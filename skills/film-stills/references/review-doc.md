# Review the downloads

## Evidence and verdicts

Use `templates/review-round.md.tmpl`. Save `07-sheets/reviews/SHEETS-rNN.md` or
`08-frames/reviews/FRAMES-bNN.md`. The prefixes matter to gates G5 and G6. Start with what can
advance, counts and the director's open decision. Keep detailed findings in this internal record.

| Verdict | Required action |
|---|---|
| PASS | Usable for the named purpose, subject to the director's checkpoint. Earlier logs called this APPROVE for sheets or GO for batches. |
| FIX | Hold for a targeted correction to a plate, resolution, wording or book decision. Identify what blocks use. |
| REDO | Remake the faulty element or frame. Every hand, prop or camera mismatch blocks use even if the rest passes. |

Review the pixels before reading a previous judgement. Give an independent reviewer the shot row, input
files, prompt, relevant book entries and dated decisions. Have another reader challenge both passes and
redos where possible. A first review missed a mirrored profile. For large groups see
`film-workflows/references/patterns.md`, pattern A. The lead confirms each rejection against the picture.

## Make the report reproducible

1. Run `references/checks.md`, “File checks”. Record the command, output and any expected reuse.
   Name missing and changed files. Put one image path in backticks and one SHA-256 on each evidence
   line, separate from crop names. This lets `scripts/check_round.py --review` read the record back.
2. Report exactly which files were opened, any limitations and whether originals changed. Include the
   checks from `references/hands-and-props.md` and state how the relevant side was established.
   Reconcile the previous hold list, job order, attachment roles, dimensions and borders.
3. Keep crops in `07-sheets/out/crops-rNN/` or `08-frames/out/crops-bNN/`, named
   `<group>_<item>_<detail>.jpg`. Use 1.5 to 2 times source size for detail. Excessive zoom can invent
   a fault. Measure colour, dimensions and the area of any change when useful.
4. Name the visible fault, its location and the repair. Follow `references/edits.md` for a single
   correction, or give a full replacement prompt. Reread the wording against the bible. One reviewer
   moved windows to the wrong wall and rotated the room.
5. List released items, conditional holds and blocked IDs with dependencies. Distinguish readiness
   for planning from permission to spend. End with `templates/fix-round.md.tmpl`. Only the approved,
   ready fixes become new Flow cards.

## What the stops caught

In film 7 the sequence was shot-list verification, bible comparison, first-frame review, page check,
fix plan, action pass, written-book check, corrected-sheet review, approval check, follow-up, rename
and batch review. The text check still found stale wording in the shot list after all 22 book issues
were resolved. Run the relevant checks after every handoff.

| Finding | Verdict and reason |
|---|---|
| Phone lacks the earpiece slot and gained four buttons | REDO. The single-prop sheet had the slot and no buttons. |
| Correct framing cut from a 656 by 369 area | FIX. Enlarging it 2.93 times to delivery size lost detail. |
| Repaired hand, rectangular seam in the wall tiles | FIX. Compare surrounding texture at raised contrast. |
| Two files identical, second shot requests reuse of this image | PASS for that documented reuse only. A copied alternative is no choice. |
