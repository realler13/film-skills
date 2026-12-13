# The twelve director checkpoints

Use one review item and one short question per decision. Group outstanding decisions in one message.
For defaults, pages and escalation see `film-director` section 3. Use [the spending table](spending.md#where-each-yes-is-asked)
for scope and numbers. Record each checkpoint before expecting its gate to pass.

## What to show and ask

| Checkpoint | Evidence to show and check first | Ask and record |
|---|---|---|
| C1 Words and treatment | Draft with singability and facts checked, strongest objection to the treatment addressed | Approve these words and treatment? Separately confirm the proposed song round |
| C2 Sound | Playable candidates with prompt, lyric differences, duration, sections, ending, clipping and anything unchecked. Use the same listening page, newest round first | Which take did you hear and pick? Default to holding the decision. For interviews agree the passages by ear |
| C3 Scenario | Shortlist, suggestions, sourced research, logged clips, cues and checked shot list on the sound clock | Approve or give notes by shot ID? Resolve all notes |
| C4 Package | Pages, bibles, model book, the storyboard (a drawn panel per shot he can follow: people, place, action and framing at a glance; no stick figures or grey boxes, director 12 Dec 2026), contradictions, missing entries, skills map and gaps. Include treatment of real people and labels | Decide faces, casting and look. Approve the package and scope of the first sheet round? Record answers before checking G4 |
| C5 Sheets and cameras | Full-size picks with verdicts, strict hands and props checks and the interactive location review | Approve the sheets and each camera? Export the choices. Confirm the first-frame scope |
| C6 Board | One card per shot with approved inputs, shot row and provenance (in colour on a documentary, so the share of generated material shows). Check tiling, accidental setup repeats and framing | Approve or give notes by shot ID? Record batch review or one review of the full board |
| C7 Take plan | Each linted prompt, all read by one writer in one context, with actual attachments and approach. Show outputs, seconds and totals per supplier including retries | Run these outputs under the stated caps? Require an explicit yes with numbers |
| C8 Rough cut | Show a 20 to 40 second excerpt first, then the 720p cut with its sound. Check provenance, code proofs and independent reviews | Accept the rough cut or list changes? Wait for acceptance before the motion pass |
| C9 Cut review | Versioned cut with motion, review page and answers to every previous note | What needs changing? Repeat until no notes are open |
| C10 Final | Final cut, proposed final record, provider estimate where needed and native 4K plan | Is this final? Separately approve any upscale cap before submission |
| C11 Package | Master matching the approved frame count, upload file, texts, thumbnails, pinned comment, recipe, journal, world book with its PROPOSED page, and weekly slot; the film scheduled as a Premiere (default, director 12 Dec 2026) | Approve the package and slot? |
| C12 Shorts | Branch, formats, prompts, opening frame and texts for each planned Short | Approve this plan? Record changes before the build |

For a code-only film replace C4 sheet scope with the build brief, C5 with build data, C6 with the first
sequence and C7 with the verified full build (`film-project/references/gates.md`, “Variants”).

## Why the order matters

- A song chosen from a description cost a second shoot. For Suno auditions, changes to the chosen
  take and ElevenLabs Music use `film-ideation/references/sound-stage.md` sections 4 to 10.
  At C2 distinguish what was heard from what can only be measured after download. Nothing is ranked by
  description: agents measure sound; only the director listens.
  Set `project.json` `song.supplier` to the approved service. G1 otherwise looks for a Suno decision.
- A camera PNG left the director unable to adjust the angle. Start camera review alongside C4 if ready.
  Keep the original export in `06-production/reviews/`, apply it and record the decision yourself.
  `film-blockout/scripts/apply_review.py` prepares the summary. Follow `film-blockout` sections 3 and 4.
- When the director preferred a built set, changing prompts alone would have left the next round reading
  the old bible. Follow `film-characters` section 4 for the order of changes.
- A whole film was rejected for its grey look. Use the excerpt at C8. A sound sent separately went unheard.
  Include it in the main mix. Show movement in a playing clip with sound when the director chooses Play.
  Burn segment and time into graphics previews so notes identify moments.
- A 230 px thumbnail hid a third arm. Check originals at full size (at least 800 px),
  every take for hidden cuts and holds, and a five-second proof with the real audio for sync. Inspect contact sheets each round. Get two fresh
  reviewers before delivery and a safety and continuity check before release (reviewers: `film-workflows` sections 2 and 4; the checks:
  `film-takes/references/review.md` and `film-characters` section 10).
  Reviewers once scored a cut 6 to 7.5 that the director wanted unchanged.

## Record the decision

Append the dated, verbatim answer, checkpoint or topic, evidence shown and any superseded decision
(`film-project` section 6). Carry it into the affected data and number it in the next brief.
Keep the original answer intact. A later correction supersedes it. If the approved work changes, ask again.
A note stays with its film unless the director extends its scope.

Only a board can pass on a waiting window the director explicitly set. Silence never approves spending.
Between checkpoints continue routine work. Stop for a paid-service failure, a sign-in, a step only a person
can perform (a captcha, a two-factor prompt, pressing Create on a service that forbids bots) or a decision
reserved to the director. Never autoplay. List paths as reviewed renders arrive.
An unrequested player interrupted the director on film 2.

While the director is away follow `film-workflows/references/away-mode.md`, “Continue” and “Hold”.
Continue only as authorised, with no spending, playback or posting. Update the handoff before stopping.

## The notes file

1. Keep `12-notes/NOTES-vNN.md` unchanged. Put a long note in `12-notes/parse-vNN.md` from
   `templates/notes.md.tmpl`. Keep typos and times. Attach each screenshot ID to its line, append dated
   corrections and distinguish production comments.
2. Map each point to shots. Confirm ambiguous mappings before changes. Route by the template's kind,
   record paid seconds and bundle unresolved questions. After the rough cut change only flagged items.
3. Diagnose first with [Fix in the edit first](fix-in-the-edit.md). Follow `film-conform/references/notes-round.md`
   sections 2 to 5 for independent checks, `12-notes/CHECK-vNN.md` and `12-notes/response-vNN.json`.
   Use the watched version for the notes and the answering version for both result files.
   Keep the jump to each moment beside the original words and answer on the cut page (`film-books` section 3).
