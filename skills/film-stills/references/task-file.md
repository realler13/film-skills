# From a round plan to Flow cards

## Freeze the request

A fresh session needs to know whether a fault came from the request or the result. Fill
`templates/stills-task.md` as `07-sheets/tasks/FLOW-TASK-rNN.md` or `08-frames/tasks/FLOW-TASK-bNN.md`.
Freeze it when issued. Keep earlier versions. Record the authorised ceiling and review stops.
For repairs use `templates/fix-round.md.tmpl` and carry forward the earlier task's limits.

## Resolve the inputs

Read the bibles, active catalog, ordered shot rows and latest decisions. For a batch run:

```bash
python3 "$SKILLS/film-project/scripts/attachments.py" . --check --require-files
python3 "$SKILLS/film-project/scripts/attachments.py" .
python3 "$SKILLS/film-blockout/scripts/codex_lines.py" . S070 --write
```

Use the last command for approved blockouts after the camera gate in `references/rounds.md` section 4.
The historical script name refers to a local text builder. It writes prompt lines for the card.

- For a new shot compose the list from the place (the right wall crop or whole set for a straight-down
  view), then the approved guide when applicable, cast, separate looks and props. Omit absent slots
  and renumber every ordinal. An absent face sheet once led to an invented face as the character turned.
- Use `film-blockout/references/codex-lines.md` section 2 to insert the guide, camera and position
  lines from `08-frames/prompts/<ID>-blockout.md`. Check each wall path against the catalog resolver.
  It lists sheets only. Confirm any review-only guide decision before omitting the guide and its sentence.
- Hold mismatches between the two lists. Exclude measuring sheets, superseded or duplicate references,
  post proofs, real badges or flags and competing versions of one object. Two different helmets once
  reached three shots together. Ask which is canonical, then correct the other source.
- For an edit, use `references/edits.md` section 1 instead of the new composition order. Capture
  the actual input sequence in the job record. Never attach a failed start to make an end.

## Build the page

Use `film-books/scripts/pagekit.py` and `film-books/references/pagekit.md`, “What the kit provides”.
Build `pages/generate-now.html` inside the appropriate stage. One card per ready job, in dependency order.

1. Use `header()` for the round, remaining approved allowance and next stop. Add `tick_bar()`.
2. Filter out failed, held, superseded and already completed work. Use `split_runnable()` to exclude
   missing inputs and pass the waiting cards to `later(...)`, the folded “Later (waiting for: X)” list. An
   existing but unapproved file also blocks the card. Keep failed tries in the task log.
3. Fill `card()` from `templates/round-paste.txt` with a stable job ID, settings, ordered `refs`,
   `prompt` and `save_as`. Each `src` must reach the original from the page's directory. Use a role
   sentence per reference. Tell the director which names to use for multiple outputs. The copy button
   copies only the exact prompt. Keep file names and directions for saving outside it.
4. Give the lead the page for the checks and delivery in `SKILL.md`, “Review and file checks”.
   The director runs the cards manually. A tick records progress. Stop at
   the planned review, limit or provider refusal. If a run is uncertain, reconcile downloads and history
   before proposing any retry.

## Return a decision

Follow `references/rounds.md`, “Register the files”. Run the file checks, then inspect the images.
For another try, change one failing clause and record why. Name one geometric thing (a gap, a distance, a
count, an order left to right): retries that only repeat the wish more loudly did not improve. If a clause fails twice, change the source
or plan. Allow at most three tries per item in the approved round, including the first delivery. After three
failures leave the old pick untouched, mark HELD with the reason and ask about reframing, a different
source or dropping the detail. A better failure is still a failure.

Use `review_card()` or `pick()` for kept alternatives with the decision beside the picture.
Include `decision_bar()` in `page()`. Follow `film-director` section 3 for director choices and page
delivery. Rebuild from the log when the director chooses. Send the next runnable cards only after
the required checks and approvals.
