# Stills log: <film>, round <rNN | bNN>

<Kept as the stage's log.md: 07-sheets/log.md for sheet rounds, 08-frames/log.md for first frames. Each round is a new
heading in the same file.>

<One paragraph: how many images, the tool and model used, which references and prompts (link the book), where the
contact sheet is, which shots kept their existing first frame, and anything that applies to the whole round (for
example an output-format line added to every prompt).>

Contact sheet: `<08-frames/out/bNN/contact-bNN.jpg | 07-sheets/out/contact-rNN.jpg>`

| File | Tool and model | Tries | Prompt change and why | What the still shows | Still wrong |
|---|---|---:|---|---|---|
| `07-sheets/out/looks/<look>.png` | <tool> | 2 | Try 1 copied <fault> from the reference. Added: "<the exact clause>". | <Face, marks and their sides, every garment, background.> | none |
| `07-sheets/out/sets/<place>.png` | <tool> | 2 | Try 1 had three lanes. Added: "Count five separate cabinets ... four lanes ...". | <What is where; screens blank; no people.> | none |
| `08-frames/out/current/<ID>-start.png` | <tool> | 1 | Prompt as written, plus the output-format line. | <Framing as delivered, face size in px if measured, marks, hands (fingers counted), screens.> | <"At this distance the points of the clip are indistinct."> |
| `08-frames/out/current/<ID>-end.png` | <tool> | 1 | Prompt as written. Edited from the first still alone. | <Same camera and pose; the end state.> | none |

## Rules for the log

- One row per file kept. Tries that were discarded are counted, and the reason for each retry is given.
- Quote the clause that was added or changed, exactly. It will be copied back into the data file.
- "What the still shows" describes the picture as delivered, including the pixel size and any crop.
- "Still wrong" is never left blank: write "none" or the fault. A fault written here is a decision for the director,
  not a failure of the log.
- Say when a result was composited or cropped after generation, and how.
- New rounds are appended under a new heading; earlier rounds are not edited.

## Measurements (when the task asks for them)

| File | Size | Eye corners (px) | At 1280x720 (px) | Minimum |
|---|---|---:|---:|---:|
| `08-frames/out/bNN/tries/<ID>-start-r04.png` | 1664x936 | 102.3 | 78.7 | 75 |
