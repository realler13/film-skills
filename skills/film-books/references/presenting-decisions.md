# Presenting a decision

Use `film-director` sections 3 and 4 for checkpoints, recording the answer and spending. Work through the
producer where the studio has one. One page per reviewer and one link keep decisions together. Earlier questions scattered over an
afternoon produced scattered replies.

## Show the choice

1. Lead with the decision and a recommendation. For example, “Which opening reads better on a phone?
   I recommend the wide shot because the door opens fully.” Place the actual alternatives on the page.
2. Give every image, shot and take its id. State the cut, size, range and clock so “frames 595 to 643”
   identifies the right file. Use real paused clips for moving options, full-size pictures for still ones.
   Describe differences a person can check on the picture ("three frames earlier", "the hat is missing"), never
   "a warmer feel".
3. Fix defects such as a frozen tail or an extra finger without asking for a taste decision. Keep failures
   in review logs. Show only viable choices in the approved look. Keep already approved pieces grouped
   by type so another reviewer can see what was settled.
4. Show a 20 to 40 second excerpt before making a whole film. One film's look was rejected only after
   the entire film was built.
5. Use [pagekit](pagekit.md) to show the question and two to four concrete choices on the media, with
   a marked recommendation and note box. On a long review add a sticky section list with the current
   position and answered ticks. On phones keep the picture above the choices, one item at a time.
6. Offer the director a single numbered message for any remaining calls. Separate spend with scope,
   rate date, supplier and maximum including retries. Default to waiting. Never count silence, opening a page
   or an unreturned preselection as approval. A director once had to correct a list of relayed defaults.

## Get the record back

The director copies or saves the page's JSON. Check project, version, decision ids and notes. The returned
choices supersede earlier relayed assumptions. Record his answer verbatim with its date and preserve the
earlier entry. Reopen only the changed scope after a revision. The board and simple review also export
notes as `id: note` lines.

For long notes use `film-conform` section 0. Preserve the original above the shot mapping and get an
independent check before, at and after each affected moment (`film-workflows` section 4).
While the director is away follow `film-workflows` section 8.

## Browser checks

In the November 2026 workflow local clipboard and download behaviour varied. Use the main skill's section 8
if file access fails. Supply a separate `.vtt` in the review template and test selecting it. An embedded
caption track was unreliable in one player. Check an actual phone frame when phone viewing matters.

## Approved external review

Only prepare an external copy for an authorised reviewer. Use the same selected items in a separate build,
with `scripts/build_book.py` flags `--public --forbid NAME`. Repeat `--forbid` for each identity or machine
identifier to exclude. The public copy prints the build stamp and keeps it in its metadata too (director, 13 Dec 2026), and refuses private matches. Inspect the
result, including embedded data, reasons, notes, paths and all media. Include only files approved for that reviewer (recorded consent or a stated basis of use) in the
same relative locations. Apply `film-director` section 6 to consent and reconstruction labels. A public
build flag does not grant permission to distribute anything.
