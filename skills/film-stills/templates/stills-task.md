# Task for <the stills agent>: <round name>, the stills for "<film>"

Written <date> by <who>. Saved as `08-frames/tasks/CODEX-TASK-bNN.md` (a sheet round: `07-sheets/tasks/CODEX-TASK-rNN.md`)
and frozen once handed over. Everything you need is in this project; read `AGENTS.md` and `CLAUDE.md` first, and work
only inside the project layout (`LAYOUT.md`): never create a new top-level folder, and run `check_layout.py` before you
report.

## What this is

<Three sentences. What the review found. What is being remade and why.>

Your job is **every still, in one go**: the reference sheets first, then the first frame (and, where a move must
land, the last frame) of every shot. <Who> then takes each still with its video prompt to <the video tool>. The
prompts are written and checked; you make the images and check them.

Everything is in one data file and one page:

- `06-production/shot-inputs.json`: every shot, each with its still prompt, the images to attach in order, the file
  to save, the video prompt and the checks; `06-production/catalog.json` for the looks, places and props. Each
  prompt is also its own file in `08-frames/prompts/<ID>-start.md` (sheets: `07-sheets/prompts/<id>.md`).
- `08-frames/pages/<page>.html` (run `<command>` to rebuild it): the same as a page, with each shot as it is now
  beside its new still once you have made it, and copy buttons.
- The bibles in `06-production/` (`cast/`, `locations/`, `continuity/BIBLE.md`, `never-together.json`): the rules every
  still and take follows (who is on screen, the looks word for word, the fixed props, the places, blank screens, the
  never-list). Read them before the first image.

## Make them in this order

1. **The <N> look sheets**: the character at full length on plain grey, one per look. Every still of the character
   attaches one.
2. **The props and the new places**: <list>. The stills attach them.
3. **The <N> shot stills and last frames**, in film order. <Which shots keep their current first frame: nothing to make
   for those.>

Show the director the look sheets before step 3 if you can: every other image inherits them.

## How to make each image

- Use the newest image model you have, as an **image edit with the listed images attached in the listed order**: the
  place first, the face sheet second, the look sheet third, then any prop. Paths in the data file are relative to
  the film's root. The face sheet is `07-sheets/out/cast/<id>.png`.
- **Paste each prompt as written.** They came from <where> and passed <which lint>. If an image fails, fix the cause in
  the prompt (a clause, not a rewrite), make it again, and note the change in the log.
- **<16:9>, at least <1536x864>.** If the model only offers <1536x1024>, compose with room above and below and crop to
  <16:9> without cutting the head, the hands or anything the prompt names.
- **A last frame is an edit of that shot's own first still** (attach the still, keep the camera), never a new picture.
- Save every try as a PNG under the stage's `out/`: sheets as `07-sheets/out/tries/<id>-rNN.png` (the pick's hard
  link in `07-sheets/out/<group>/`, groups `cast`, `looks`, `props`, `sets`, `walls`), first frames as
  `08-frames/out/bNN/tries/<ID>-start-rNN.png` (the pick's hard link `08-frames/out/current/<ID>-start.png`). Record
  each pick in the stage's `picks.json`. Never write over an existing file.

## Check every image before you keep it

Reject and remake anything that fails one of these; keep bold poses and natural mistakes nobody will see. Up to three
tries per image, then leave the best one and say what is wrong in the log. Look at full size.

- The face matches the sheet: <age and build in a few words>; reject anything that reads younger.
- <Identity mark 1> on <side> (the viewer's <side> when facing the camera), <identity mark 2> on <side>, no other
  <accent>. In profile, the side the prompt names.
- The look's clothes exactly, <the microphone> only where the look has one and only one, five fingers on every hand
  <(except shot X, which is different on purpose)>.
- <The recurring hand> is the same in every still: <its fixed text>. <The recurring prop> is the same in every still:
  <its fixed text>.
- **Every screen is blank**: phones, monitors, readers, displays and panels show plain light with no text, numbers,
  icons or interface. All of that is drawn in code later. No lettering, logos or brand marks anywhere, no border or
  rounded corners.
- The shot's own `checks` in the data file.

## Do not

- Write anywhere except `07-sheets/out/`, `08-frames/out/`, the stages' `log.md` and `picks.json`, and "Repair rNN"
  sections appended to prompt files. <If media is hard-linked: writing into an existing file rewrites every name of it,
  the checkpoints included.>
- Touch <`06-production/` beyond the still fields named above, `09-takes/`, `11-cut/` and the films in its `out/`,
  `13-final/`>, or run <the conform and render scripts>.
- Paint or patch an image by hand to fix it. Fix the prompt or the input image and make it again.
- Use a photograph of a real person as a reference, or a real person's name in a prompt, unless the task says their
  written consent is on file.

## When you are done

1. Run `<command>` to rebuild the book; every shot with a still should now say "<ready>".
2. Make a contact sheet of all the new images, `08-frames/out/bNN/contact-bNN.jpg` (sheets:
   `07-sheets/out/contact-rNN.jpg`), labelled with each file name (`uv run --script contact_sheet.py OUT.jpg FOLDER...`,
   or `magick montage`).
3. Write the round's section of `08-frames/log.md` (sheets: `07-sheets/log.md`): per image, the model, the number of
   tries, what you changed in the prompt and why, and anything still wrong.
4. Run `check_layout.py` on the film (`film-project`) and fix anything it reports in your folders.
5. Tell the director the book is ready.

## Cost

<For Codex on the director's subscription:> The stills run on the director's subscription, no cost limit.
<Only for a route billed per image, dated (<month and year>; list prices): about $<0.13> a still at <high> quality, so
the set with retries is roughly $<low> to $<high>; the director said yes to $<number> on <date>. Stop and ask before
going past it.>

## Then <the director>, in <the video tool>

<Which page, which filter, the settings, how many takes, where to save them. Anything that costs money needs an
explicit yes and a spending cap.>

## The looks, props and places

| File | What | Used in |
| --- | --- | --- |
| `07-sheets/out/looks/<look>.png` | <look> | Third image of the stills of shots <ids> |
| `07-sheets/out/sets/<place>.png` | <place> | First image (place plate) of the stills of shots <ids> |
| `07-sheets/out/props/<prop>.png` | <prop> | Every still that shows it: <ids> |

## The <N> shots to make

| Shot | Film | What is wrong now | New still | Last frame |
| --- | --- | --- | --- | --- |
| **<id>** <title> | <in>–<out> | <the review's finding, with the fix in one sentence> | `08-frames/out/current/<ID>-start.png` | `08-frames/out/current/<ID>-end.png` |
| **<id>** <title> | <in>–<out> | <...> | keep the existing first frame (`<file>`) | |

## The <N> shots fixed in the edit (no new footage)

| Shot | Film | Change |
| --- | --- | --- |
| <id> <title> | <in>–<out> | <what the edit does instead> |

---

# Repair round (a later, shorter task)

Same method, rules and checks as `<the first task>` (read it again if this is a new session): edits with the listed
images attached in the listed order, the prompt pasted as written, <16:9> at least <1536x864>, a **new** PNG at exactly
the given path, nothing written outside `08-frames/out/` and `08-frames/log.md`, and never over an existing file.

| Order | Shot | New file | Why |
| --- | --- | --- | --- |
| 1 | <id> <title> | `08-frames/out/bNN/tries/<ID>-start-rNN.png` | <What the takes showed, with numbers; what the new still changes.> |

## <id> · <title>

- **Save as** `08-frames/out/bNN/tries/<ID>-start-rNN.png` (the next number on disk)
- **Attach, in this order**: `<first>`, `<second>`, `<third>`

```text
<the prompt>
```

**Check:** <one line, with numbers where they exist>.

When done: rebuild the book, make `08-frames/out/bNN/contact-bNN.jpg`, append to `08-frames/log.md`, run
`check_layout.py`, tell the director.
