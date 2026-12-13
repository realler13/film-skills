---
name: film-stills
description: "Prepare Google Flow image cards for the director and review the downloaded stills in stages 5 and 6. Use for cast and look sheets, measuring sheets, props, set walls, clean plates, first and last frames, one-change edits, fix rounds or an action pass. Check camera approval, attachment order, full-size hands, props, identity, continuity, hashes, duplicate picks and enlargement before C5 and C6. The director runs the cards."
---

# Film stills

**Image route, checked 12 Dec 2026.** Prepare cards for the director to use with Nano Banana 3 in
Google Flow. Follow `film-director` section 4. Only the director generates images, including edits
and still upscales. No agent, MCP or connector makes them.

**Folders** follow `film-project` section 3. Read each stage's instructions before writing.
Use `07-sheets/` for references, `08-frames/` for shot stills and only the assigned sheet and still fields
in `06-production/catalog.json` and `06-production/shot-inputs.json`. Run commands at the film root
with `$SKILLS` set to the directory containing the skill folders.

## Before the first card

1. Apply `film-director` sections 3 and 6 to decisions, real material and consent. A reference can pass
   a likeness into every later shot. Resolve questions before attaching anything.
2. Check C4 and run `python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G4`.
   The written book comes first. One early sheet spread a reversed wrist mark into later images.
   For other project variants see `film-project/references/gates.md`, “Variants”.
3. Use `film-director/references/spending.md`, “Where each yes is asked”, including any active studio
   hold and round approvals. If the picker reports a limit, stop, review downloads and queue the remaining
   cards by priority. Never assume a daily quota.

## Run the stills stages

- Follow `references/rounds.md` for sheet order, fixes, follow-up, action changes, C5, first-frame
  batches and C6. Keep stage logs and picks according to “Register the files” there.
- Use `references/task-file.md` to turn the frozen round plan into runnable cards. Each card needs
  its order, original attachments in order, a copyable prompt and a unique save-as name.
- A first frame of a shot in a built set attaches its blockout guide render (`film-blockout`: the measured set and
  the approved camera), second after the place sheet (director, 13 Dec 2026: "check the perspective and scales").
  `check_gates.py . --before-frames <IDs>` fails a card that does not name it; only the director waives it.
- For a new composition use `references/prompt-shape.md`. For a last frame, an edit of a wide,
  a one-change repair or an exact continuation use `references/edits.md`.

## Review and file checks

1. Check every delivery before visual review and again before using a pick. Follow `references/checks.md`
   for the file commands and the full-size inspection. A contact sheet missed a third arm.
2. Log the eight tests in `references/hands-and-props.md` for each try. A hand or prop fault is REDO.
   Check the prop across shots before any video. A video take can animate the fault.
3. Use `references/review-doc.md` to record PASS, FIX or REDO, the release and hold lists and the
   next card. A technical pass is separate from director approval.
4. Give the lead the kept picks, page data and checks for `film-books/references/pagekit.md`,
   “Decisions sit next to their pictures” and “Checks”. Direct failed tries to internal logs only.
   Close the stage with `python3 "$SKILLS/film-project/scripts/check_layout.py" .`.

For an inherited keyed stills book, `references/kit-frames.md` explains how to check the local files.
No stills round authorises a video take. Hand the approved inputs to `film-motion` section 2.

## Dependencies

The checks run with `python3` and the standard library; `ffprobe` is used when present. Contact sheets need
Pillow 10.1 or later, or ImageMagick 7 (`magick`).
