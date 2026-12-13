# A round of director notes

## 1. Anchor the note

Use the version the director watched for `12-notes/NOTES-v04.md`, `12-notes/clicks-v04.json` and
`12-notes/out/v04-img185.png` in this example. Follow film-director section 5 for permission and the
verbatim record. Preserve order, wording, screenshots and labels. Append later messages by date.

Lead the diagnosis in `12-notes/` with what is wrong, the proposed fix and whether any files changed.
Keep evidence frames in scratch. A diagnosis alone must leave the cut untouched.

- For a click, read the specified clean or labelled frame first. Crop 2 to 3× around the reported
  `x,y` fractions of the picture. Identify the layer and source under the point. The cause can start
  earlier or elsewhere.
- Use film-conform section 7 for numbered film frames. Extract the underlying take with its own zero.
  Inspect every frame around the note at full size. Tabulate film frame, take frame, observation,
  cause, smallest durable fix and whether a new generation is necessary.

## 2. Repair and rebuild

Read “The rungs” in film-motion `references/edit-ladder.md` before requesting new material. Apply [repair keys](data-files.md)
only where the project renderer understands them. Regenerate the shot map, base film and a fresh
base-frame directory. Remeasure tracks on changed shots and rerun the data checks. A rename alone
does not change a file's hash. Update dependent paths and verify the recorded hashes.

## 3. Independent review

Have an independent reviewer compare before, at and after each moment on the new base. Record verdicts,
blockers, director choices and motion still to check in `12-notes/CHECK-v05.md`. Append the builder's
fixes. Two earlier reviews passed visible faults. The lead watches the changed moments in motion.

## 4. Verify the export by what changed

Use film-conform section 5 for the export comparison, sound and black-region scan. Map changed ranges
to notes. Investigate unexpected changes and promised fixes that produced no difference.

## 5. Answer each line

Write [the response](../templates/response.json.tmpl) for the answering version. Here
`12-notes/response-v05.json` has `version: "v05"` and `answersNotesOn: "v04"`. Preserve the note id,
words, label, time, frame, screenshot and any click. Include `kind`, `routedTo`, `status`, `changed`
and `checked`. Record evidence such as source frames 5 to 22 and all 20 output frames checked at
384 px. List unreported problems in `notClean` and unseen work in `notChecked`.

| Kind | Route |
|---|---|
| edit | Edit data in film-conform section 2 |
| still | Director's card in film-stills, “Run the stills stages” |
| take | Regeneration item citing the note id in film-takes section 4 |
| code | Versioned piece in film-code section 1 |
| graphics | Motion pass in film-graphics section 0 |
| text | Timed or sourced copy in film-text section 1 |

Use FIXED, PARTLY FIXED, SEEN (decision pending, unchanged) or OPEN (name the route).
Append corrections with the same id, `corrects` and date. Never rewrite a shown answer.

## 6. Show the result

Use film-books section 3 for the review page. Keep failed takes in logs. Put the decision next to
the relevant picture, with a recommended option preselected. Ask the director on hard calls under
film-director section 3. Record accepted exceptions with the final version.
