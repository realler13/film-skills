# The task file for a stills agent

A pattern reduced from the three stills task files of film 2 ("Please Approve"): one full task for 35 images, then two
short repair rounds of 5 and 4. The agent was Codex with OpenAI's image tool; the pattern does not depend on that.
A fill-in version is `templates/stills-task.md`.

## Contents

1. Why a file and not a message
2. The first round, section by section
3. Repair rounds
4. What the agent may change, and what it may not
5. What went well and what to watch

## 1. Why a file and not a message

- The agent starts with none of the conversation. Everything it needs has to be on the page or one click from it.
- The file is the record of what was asked. When a still is wrong, the first question is whether the task asked for
  it.
- A second session, or a different agent, can pick the round up from the file and the log.

Name the file for the round and put it in the `tasks/` folder of its stage: `07-sheets/tasks/CODEX-TASK-rNN.md` for
a sheet round, `08-frames/tasks/CODEX-TASK-bNN.md` for a batch of first frames (film 2 used `STILLS-TASK.md` and
`STILLS-TASK-R3.md`, before the folder standard). Keep earlier ones: a task is frozen once handed over.

## 2. The first round, section by section

**Heading and one line of context.** Who wrote it and when, and "read the project's `CLAUDE.md` first".

**What this is.** Three sentences from the review: what is wrong with the current picture, how many shots are remade,
what the agent's job is ("every still, in one go: the reference sheets first, then the first frame and, where a move
must land, the last frame of every shot"), and what happens to the stills next (who animates them, with which tool).
State that the prompts are already written and checked: the agent makes the images and checks them.

**Where everything is.** Three things and nothing else, each at its home in the folder standard
(`film-project`, `references/layout.md`):

- the data file, `06-production/shot-inputs.json` (looks, places, props and every shot, each with its still prompt,
  the images to attach in order, the file to save, the video prompt and the checks), with one prompt file per still
  in `08-frames/prompts/` (sheets: `07-sheets/prompts/`);
- the HTML book in a `pages/` folder (`06-production/pages/`, `08-frames/pages/`) and the one command that rebuilds it;
- the rules: the bibles in `06-production/` (`cast/`, `locations/`, `continuity/BIBLE.md`, `never-together.json`):
  who is on screen, the looks word for word, fixed props, places, blank screens, the never-list. "Read them before
  the first image."

**Make them in this order.**

1. The look sheets, one per look, full length on plain grey.
2. The props and the new places.
3. The shot stills and last frames, in film order. Say which shots keep their current first frame, so nothing is made
   for those.

Then the sentence that saves the most money: "Show the director the look sheets before step 3 if you can: every other
image inherits them."

**How to make each image.**

- The newest image model available, as an **image edit with the listed images attached in the listed order**: the
  place first, the face sheet second, the look sheet third, then any prop. Say what paths are relative to.
- **Paste each prompt as written.** Say where the prompts came from and that they passed a lint. "If an image fails,
  fix the cause in the prompt (a clause, not a rewrite), make it again, and note the change in the log."
- **Format.** 16:9, at least 1536x864. "If the model only offers 1536x1024, compose with room above and below and crop
  to 16:9 without cutting the head, the hands or anything the prompt names."
- **A last frame is an edit of that shot's own first still** (attach the still, keep the camera), never a new picture.
- Save PNGs at exactly the path given, always inside the stage's `out/` (`07-sheets/out/`, `08-frames/out/`); name the
  folders to create there, and never a new top-level folder.

**Check every image before you keep it.** "Reject and remake anything that fails one of these; keep bold poses and
natural mistakes nobody will see. Up to three tries per image, then leave the best one and say what is wrong in the
log." Then the list, written for this film's character and props:

- the face matches the sheet and reads as an adult;
- each identity mark on its side, stated in viewer terms, and "in profile, the side the prompt names";
- the look's clothes exactly; a microphone only where the look has one; five fingers on every hand (name any shot
  that is an exception on purpose);
- the recurring hand and the recurring prop the same in every still, each described in one line;
- **every screen blank**: plain light, no text, numbers, icons or interface, because that is drawn in code later; no
  lettering, logos or brand marks anywhere; no border or rounded corners;
- the shot's own checks in the data file.

**Optional tools.** If a prompt-writing or lint tool exists (film 2 named the Claudia MCP and the character's canon
files), say where it is and that the task can be done without it.

**Do not.**

- Write anywhere except the stage's `out/` and its `log.md` (and "Repair rNN" sections appended to prompt files). If
  the project's media is hard-linked, say why this matters: writing into an existing file rewrites every name of it,
  the checkpoints included.
- Touch `06-production/` (beyond the still fields the task names), `09-takes/`, `11-cut/` or the films in
  `11-cut/out/` and `13-final/`, or run the conform and render scripts.
- Paint or patch an image by hand. Fix the prompt or the input image and make it again.

**When you are done.**

1. Rebuild the book; every shot with a still should now show as ready for the video step.
2. Make a contact sheet of all the new images, labelled with each file name.
3. Write the stills log: per image, the model, the number of tries, what changed in the prompt and why, anything still
   wrong.
4. Tell the director the book is ready.

**What happens next** (for the director, in the same file): which page to open, which filter, the settings of the
video tool, how many takes, where to save them. Anything that costs money is marked as needing an explicit yes and a
cap.

**Cost.** For a Codex round on the director's subscription, one line: "The stills run on the director's
subscription, no cost limit." No dollar estimate, cap or stop line (the director's rule since 29 Nov 2026); what he
approves is the round's scope. For a route billed per image, one dated line: price per still at the chosen quality,
the estimate for the set with retries, and the yes with that number.

**Tables.** (a) Sheets, places and props: file, what it is, which stills attach it. (b) Shots to make: shot, film
range, what is wrong now, the new still, the last frame if any. (c) Shots fixed in the edit with no new footage, so the
agent knows they are not forgotten.

## 3. Repair rounds

After the takes are reviewed, some stills turn out to be the cause. A repair task is one page:

- One sentence: "Same method, rules and checks as the first task (read it again if this is a new session)", then the
  five rules repeated in a line: edits with the listed images in the listed order, the prompt pasted as written, the
  format, a **new** PNG at exactly the given path, nothing written outside the stills folder, never over an existing
  file.
- A table: order, shot, new file, why. The "why" quotes the review with numbers ("framed hair to boots her face is
  only about 65 px tall, and both takes lost it half a second in").
- Per shot: **Save as**, **Attach, in this order**, the prompt in a code block, a **Check** line.
- When done: rebuild the book, a new contact sheet for the round, append to the log, tell the director.

Order the table by what unblocks the director first (film 2 put the two stills that opened sung shots at the top,
because the lip-synced takes were waiting on them).

Two kinds of repair appear, and the task should say which each one is:

- **A new first frame** (new framing, larger face, different camera height): the full still prompt, with the previous
  still or the old frame attached first as the place.
- **A one-change edit** of the shot's own frame: the short edit prompt with the frame as the only attachment
  (`references/edits.md`).

## 4. What the agent may change, and what it may not

May: add an output-format line; add or sharpen one clause after a failed try; choose the best of its tries; crop to
the stated ratio when the model returns a taller frame, without cutting anything the prompt names.

May not: rewrite a prompt; drop or paraphrase the identity or wardrobe text; change the attachment order; retouch
pixels by hand; overwrite an earlier still; decide that a still with a known fault is good enough without writing the
fault in the log.

One grey area from film 2, worth deciding in advance: for a repair of a real frame, the agent blended only the
generated region back into the original frame, to keep the original face and grain. That is a sound result but it is
compositing. Say in the task whether it is allowed, and require it to be logged.

## 5. What went well and what to watch

- In the first round 22 of the 35 images passed on the first try from prompts pasted as written (with an output-format
  line added); none needed more than three tries.
- All five look sheets failed their first try the same way, because the reference sheet itself was wrong. A reference
  that every image inherits deserves a check of its own before the round starts.
- The agent's added clauses were more specific than the original prompts (counts, picture-left-to-right orders, "the
  instant before"). Copy those clauses back into the data file so the next round starts from them.
- The model returned portrait or 3:2 frames several times when 16:9 was asked. An explicit output line fixed it.
- The agent's own check descriptions are evidence, not proof. Look at the contact sheet and at the flagged stills at
  full size before the director is told the set is ready.

## Stops, tries and round pastes (films 3 and 4)

Added to the nine points after two larger films (141 and about 170 stills):

- **Numbered stops in the order of work.** "STOP 1. Show the director the looks, the cast, the props and the
  plates. Every later image inherits these pictures. Wait for his word." "STOP 2. Show the director the frames of
  the first five clips. He runs them as his first video batch. Wait." Then a stop per batch. The task says "wait"
  in words at each one.
- **An independent reviewer at every stop** opens each pick at full size; the maker's log is read afterwards and is
  not evidence (`references/hands-and-props.md`).
- **Tries and picks**: `08-frames/out/bNN/tries/<ID>-start-rNN.png` (sheets: `07-sheets/out/tries/<id>-rNN.png`) for
  every try, the pick recorded in the stage's `picks.json` with its hard link at `08-frames/out/current/<ID>-start.png`
  (sheets: `07-sheets/out/<group>/<id>.png`), three tries, FAILED logged with the old pick left in place. Never a try saved as the pick because it is better than the old one.
- **The agent's own check is part of the task**, numbered, with "write each answer in the log".
- **End frames are ordered after their starts**: each is an edit of its own clip's start frame, and of nothing else;
  after a start is redone its end is made again.
- **Later rounds are one paste block each** (`templates/round-paste.txt`), opening with why the round exists.
- **One prompt file per still** (`08-frames/prompts/<ID>-start.md`, `07-sheets/prompts/<id>.md`), with a "Repair rNN"
  section for any wording changed, so the prompt on disk is always the prompt that made the pick.
