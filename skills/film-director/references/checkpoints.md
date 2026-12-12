# The checkpoints: rules, the first conversation, the notes file

The twelve checkpoints follow the director's thirteen-step process of 30 November 2026. Several rules here are
adapted from the Claudia kit, MIT, claudia.gallery (its recipe and start guide, written from ten music videos);
the documentary additions are this skill set's own.

## Two roles

The **director** is a person: they own the taste, the money and the twelve checkpoints, and they say it in few
words. The **production** is the agent or agents: research, the shot list, the books, every prompt, every script,
the edit, every frame of graphics. Codex drafts words with the director and makes images; Claude writes the
scenario, the books, every prompt, the checks and the reviews (model roles: `film-workflows`).

## Gates and checkpoints

A gate Gn is files on disk that pass a check (`film-project`, its `check_gates.py`). A checkpoint Cn is the
director's answer, verbatim and dated in `DECISIONS.md`. G1 to G12 cannot pass without the matching Cn answer.
G0 (the brief) and G13 (posting) have no checkpoint. Step 8 (code-made pieces) has no gate of its own: a code piece
enters the rough cut only after `film-code`'s determinism and frame-hash check passes, as a condition of G8.

## The twelve checkpoints in full

| # | Show | Ask | Passes when | Before showing, check |
|---|---|---|---|---|
| C1 Words and treatment | the lyric draft and first treatment, drafted with the director in Codex | "Go to Suno with these words? Default: yes." Then the Suno yes: how many generations, credits or "on the subscription" | a yes to both | lyrics scored for singability and facts (`film-text`); the treatment reviewed by someone told to break it |
| C2 Song, by ear | every candidate on a listening page with its prompt, and Claude's check of each (words against the lyrics, duration, sections, ending, clipping, "listening checks I could not make") | "Which take? Default: none, another round." | the director names a take and downloads the WAV himself | nothing ranked by description; the check is a measurement, not a verdict |
| C3 Scenario and research | the shortlist from the treatment, suggestions, the research with sources, the shot list on the WAV's clock | "Notes by shot id? Default: approve." | approved, or every note applied | `film-project`'s shot-list check passes; every factual gag and reference sourced; every real clip logged |
| C4 Package | the pre-production pages, bibles and books, the model book, Claude's review of the written book | "Faces, casting, look: these decisions? Sheet round 1: these N items?" | decisions recorded; the round's scope approved | G4 passes; the book review lists contradictions and missing entries, all resolved or put to the director |
| C5 Sheets, props, locations, cameras | the sheets at full size with Claude's verdicts (PASS / FIX / REDO), crops of faults; the locations page (`film-blockout`) | "Approve on the page? Right or wrong for each camera, then Export? First frames for these N shots?" | approved sheets; the scope's cameras approved and applied; the first-frame scope approved | every sheet at full size; hands and props strict; the book updated where the director chose the picture |
| C6 First frames (board) | one card per shot with its first frame and its row | "Notes by shot id? Default: approve." | approved, or every note applied | GO / FIX / REDO per frame; no two shots in a row from the same setup; shots tile with no gap; provenance set |
| C7 Take plan and cost | every prompt beside its still, the approach per shot (start frame only, start and end, elements, reuse, code), generations and seconds, sums per supplier | "These N takes, S seconds, about X credits on <supplier>. Go?" | an explicit yes with the number | every prompt read by one writer in one context and linted; the cap is in the runner |
| C8 Rough cut | a 20 to 40 second excerpt first, then the 720p cut with the approved sound | "Accept, or what is wrong?" | "accept" | provenance check passes; fresh-eyes review done; code pieces passed their determinism check |
| C9 Cut review rounds | the review page: each shot with its frame, take and iterations, the cut with the motion pass | "Notes on this version?" | no open notes | the answer file covers every line of the last notes |
| C10 Final cut and upscale | the final cut, the free Topaz estimate, the native 4K render plan | "Final? Upscale for about N credits, cap N?" | "final", and a yes with the cap | `13-final/FINAL.md` drafted; the estimate is from the provider |
| C11 4K package | the 4K master, the upload file, the texts, thumbnails, recipe and production journal | "Approve the package? Release slot?" | approved; the slot set | frame count equals the approved cut; the slot keeps one release a week (`film-publish`) |
| C12 Shorts plan | the Shorts list, the branch of each (from the film, real footage, generated), prompts and texts | "Approve the plan? Default: approve." | approved | Shorts are cut from the 4K master; formats recorded |

Notes on single checkpoints:

- **C2 is a listen** even when the pick was handed over: a song locked from a written description cost one of the
  Claudia films a complete second shoot (about $59, then about $144, at list).
- **C4 comes before any sheet.** Film 7's first review found 22 contradictions inside its written book and a table
  of missing sheets; the books had been partly written after a first image pass, and those faults passed into
  later images.
- **The cameras are approved on the interactive page, never on a PNG.** Film 7's director, 30 Nov 2026: "it needs
  to be interactive, not a png, that needs to be code, and I should be able to choose the angle". Save his export
  unedited in `06-production/reviews/`, apply it with `apply_review.py`, record a `DECISIONS.md` row (the script
  writes one), and run the camera gate before each first-frame batch.
- **C6 may be one review** of every first frame once all are done, instead of batch by batch. The director chose
  that on film 7 on 30 November; record the choice in `DECISIONS.md`.
- **C8 starts with an excerpt** because one film was rejected for its look ("way too.. gray") only after the whole
  film had been built. The motion pass starts only after C8.
- **C10 to C12 come in that order**: nothing is upscaled before "final"; Shorts are cut after the 4K master.

For a documentary (this skill set's additions): C2 also covers which interview passages carry the story (the
director hears them, not only reads the transcript); C4 also covers the plan for every real person (real material
only, consented likeness, or silhouette) and the label wording; C6's cards show each shot's provenance in colour so
the share of generated material is visible at a glance.

## Rules around the checkpoints

- **Silence never approves spending.** A waiting window ("go ahead after N minutes") approves only a board, and
  only if the director set one in the first conversation.
- **A yes comes before the spend**, never at the review of what was made (`references/spending.md`).
- **One artefact and one question with a default** per checkpoint.
- **Record the answer verbatim and dated** in `DECISIONS.md`. A later decision is a new entry that supersedes the
  old one; never edit the old one. Decisions also go into the data inline with their date ("kept as built
  (director's decision, 30 Nov)") and into the next task prompt as a numbered "the director's decisions" block.
- **The book wins by default.** When the director decides a picture is better than the book, the book changes
  first, then the prompts and images follow by rebuild (film 7 kept one set as built and changed the book).
- **Send pictures, not descriptions**: contact sheets, numbered stills, a five-second proof (`film-books`).
- **Put every pick the director owes in one message**, numbered, with the images.
- **A note belongs to the film it was about** unless the director says it is a standing rule. The newest note wins.
- **After the rough cut, change only what was flagged.**
- **A change after an approval makes that approval stale.** Ask again.
- **Show every render as it lands**, not only finals. But open nothing that plays unless asked, and never autoplay:
  list the path and let the director open it. (Learned on film 2, where a cut opened unasked drew "do not play
  automatically please".)
- **Ask before every generation that is not approved**, cheap or not.
- **Claude posts nothing.** Posts go to Buffer as drafts; the director schedules. One release a week.

## Between checkpoints

Ping the director only when a paid service fails, a step needs a person (a captcha, a sign-in, a two-factor prompt,
a download, pressing Create on a service that forbids bots), or a decision is theirs: taste, money, a real person's
likeness, a possible brand or legal issue. Keys live in the environment or an ignored file, never in a chat, a
prompt, a log or a commit; a key pasted into a chat is burned and must be replaced.

Looks that are not approvals but that quality rests on (each belongs to the skill named):

- every still that feeds a take, at full size (800 px or more: a 230 px thumbnail once hid a third arm):
  `film-stills`, `film-characters`;
- every generated take for its usable window, hidden cuts and held frames: `film-takes`, `film-motion`;
- a five-second sync proof with the real audio before committing to a lip-sync method: `film-seedance`,
  `film-takes`;
- every code piece for determinism before it enters the cut: `film-code`;
- contact sheets of rendered frames for every round ("a sheet nobody opened is not a review"): `film-books`;
- two fresh-eyes reviewers who have not seen the film or the prompts, before each delivery: `film-workflows`;
- a safety and canon scan of every generated take before release: `film-characters`.

## While the director is away

Work may continue if they said so. Spend nothing. Open nothing that plays. Post nothing. Render, check, and leave
a list of paths and one message holding every question, each with a default. Keep the machine awake for the job and
restore the setting afterwards (`film-workflows`). Update the handoff file before stopping.

## The first conversation

Ask everything in one message, each question with a default: `templates/first-conversation.md`; record the
answers in `00-brief/FIRST-CONVERSATION.md` and `DECISIONS.md`. It covers the kind
of film and how the picture is made, the words (Codex with the director), the Suno account, the idea, the look,
accent and type, density, taboos, suppliers available and the budget per supplier, board approval, credit, real
footage and real people, labels, where it will be shown (including the 4K file for X), real footage of the director
for Shorts and what it is recorded with, the release slot, and working while away. Record the answers verbatim.

## The notes file

A long note becomes a parse (`templates/notes.md.tmpl`), saved as `12-notes/parse-vNN.md` beside the director's
`12-notes/NOTES-vNN.md`, which is never edited:

1. Paste the note verbatim at the top, typos included, with the director's screenshots named beside the line they
   belong to (`imgNN`). A later correction is appended below as "Correction, the director (date)", never edited
   into the earlier line; the lead's own answers are marked as such.
2. Map each point to the shots it means, one row per point, quoting the director's words.
3. Give each row its **kind** and route it: edit (`film-conform`), still (`film-stills`, a new or repaired still),
   take (`film-takes`, the regeneration list, citing the note id), code (`film-code`), graphics (`film-graphics`)
   or text (`film-text`), or a question back. Say whether it costs paid seconds. The kind and the route are
   fields in `film-conform`'s response file (`12-notes/response-vNN.json`), which the cut review page
   (`12-notes/pages/review-vNN.html`) reads (`film-books`).
4. Send questions back in one message, each with a default.
5. After the changes, someone who did not make them renders each note's moment (before, at, after) and reports each
   note done or not done, with what they saw, in `12-notes/CHECK-vNN.md`. The checker never edits files.
6. The builder's answer file for the new cut answers every line: FIXED, PARTLY FIXED or SEEN, with how it was
   checked, and ends in "Not clean" and "Not checked". The director gets it on the review page beside the cut, his
   words and the answer per line, a jump button per moment (`film-books`).

**Show him the thing he must judge in the version he watches.** A sound shipped only in a separate file was not
heard ("I haven't heard any"); it belongs in the main preview's mix. A graphics preview is labelled like a cut
(segment and time burned in), because he names moments by them ("needs the graphics preview LABELLED to review
it"). Agents measure sound; only the director listens.

Calibrate reviewers on the director's verdicts, not the other way round: reviewers once scored 6 to 7.5 a cut the
director called "perfect. change nothing."
