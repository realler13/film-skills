# The rules file

One page, `06-production/continuity/RULES.md`, kept beside the shot data, that every still and every take follows. Its job is to make the
film read as one place and one cast, and to give a stills agent, a reviewer and the person running takes by hand the
same contract. Film 2's file is the model for this outline; `templates/RULES.md.tmpl` is the blank.

Write it after the canon and the sheets exist and before the first shot still. Keep it short enough to read whole.

## Sections

### Who is on screen

- Who is the only person in focus, and in which places.
- Each second person, defined by **one quoted description reused word for word**, limited to what shows. Film 2:
  the listener "is never seen except as one pair of hands, the same in every shot", then the quoted hand.
- Everyone else: "an anonymous, defocused silhouette with no face and no action of their own."
- If the camera stands for someone (a point of view), say so once, here.

### Props

One line per recurring prop: a tag in capitals, the quoted description, the path of its prop still, and "attach it
to every still that shows it".

### Looks

A table: look, where (shot ids and places), wardrobe text to paste word for word. Accessories that only some looks
have are in the look's text. If two looks differ by one thing, say which thing, in the row.

### What never changes about the head

- Where the identity text comes from (the canon file), and which form goes with which framing.
- The face sheet's path.
- Each mark with its side in character terms and in viewer terms.
- "When the character walks in profile, write which side faces the camera and which mark shows on it."
- The age line.
- Any accent colour and the only places it may appear in this film.

### The never-list

The canon's list, plus what this film has already had to reject, each with the shot that taught it. A rule with its
reason attached gets followed; a bare rule gets argued with.

### Places

- Reuse an existing good frame as the place plate (the first attached image) so a new still keeps the set and light.
- Describe each new place once, here, and list the shots that share it.

### Screens are blank

Every phone, monitor and panel shows plain light, asked for in the still prompt and again in the video prompt. All
text is drawn in code. Vehicles carry no lettering or brand.

### Stills and takes

Three or four lines each, pointing at the owning skills: attachment order, face size at the start of a walk, how a
last frame is made, size and file naming (`film-stills`); model, mode, length, prompt length, where takes are saved
(`film-flow`, `film-seedance`).

### One of each

Rules of the form "one microphone per shot", "one phone in the film", "one streak". They are easy to check and they
catch the commonest failure of image models, which is doubling.

## Keeping it true

- **A fault seen twice becomes a rule.** Put it in the rules file and in the data (the look's text, the shot's
  checks), not only in the prompt that failed.
- **Date each change and name the round**, in the line itself ("changed in round 4").
- **The rules file quotes; it does not paraphrase.** Wardrobe, hand and prop descriptions in it are the same strings
  the data file holds. If they can be generated from the data, generate them.
- **Roles, not names.** Write "the director runs takes in the browser", not a person's name: the file gets pasted
  into task briefs and review prompts.
- **For a documentary, add a section "Real people"**: who appears, on what basis (archive, interview, consented
  likeness, no likeness), where each consent record is, and the label each kind of shot carries. See
  `real-people.md`.
