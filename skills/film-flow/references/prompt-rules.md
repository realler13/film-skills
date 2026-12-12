# Flow prompt rules, with reasons and worked prompts

Source: film 2's rules file and its shot data (41 Veo prompts over five rounds), the standing lessons from the
earlier films of the same open character, and the prompt shapes of films 4, 6 and 7 (sections 8 to 10). The worked
prompts describe fictional characters; they are examples of shape, not text to reuse.

Contents: 1 the card · 2 the rules · 3 a silent walk · 4 a static insert · 5 a short sung hook ·
6 `useFrom` · 7 linting · 8 film 7's shape: finish early and hold · 9 film 4's shape: one action, what does not
move · 10 film 6: sung lines in Flow

## 1. The card

A Flow prompt is never a loose string. Since film 7 it lives in the `take` object of the shot's row in the
project's `06-production/shot-inputs.json` (the schema is film-motion's; the fields this skill reads are listed in
`scripts/make_flow_cards.py --help` and shown in `templates/flow-card.md.tmpl`). The card on the take book and the
generate-now list are built from it; nobody edits the book by hand.

What each field is for:

- `start`, `end` on the row: the shot's range in film frames, out point exclusive. The edit length follows.
- `approach`: `start-frame` (the default), `start-end`, `continue`, `elements`; zero-credit rows are
  `local-edit`, `still-code-move`, `code` and `reuse` (film-motion's names; the builder also reads the older
  `start-only` and `local`).
- `inputs.still`, and `stillSha256`: the start frame and its hash when Claude wrote the prompt. A new still with
  the same name changes the hash and makes the prompt stale until Claude has looked at it again.
- `inputs.endStill`: only for the start-end approach (SKILL.md section 5). `inputs.references`: only for
  elements. `inputs.fromTake`: the earlier take, for continue.
- `promptFile`: the prompt as it will be pasted, one file per row, in `09-takes/flow/prompts/<ID>.md`.
- `secondsPerOutput`, `handleSeconds`: the generated length is at least the edit length plus the handle.
- `outputs`, `retries`, `rate` (`amount`, `per`, `unit`, `read`), `ceiling`: the budget line.
- `useFrom` says which seconds the cut will use and why, so a reviewer knows what must be right and what can
  be ignored. It may name a lip or action event ("start one frame after her lips part on the P") and the
  allowed speed-up.
- `post`: what code adds later (the screen insert, a label, a cursor). It tells the reviewer what the take may
  leave blank.
- `continuity`: the bible ids the take must respect (film 4 printed what the bible says at the second the start
  frame shows).
- `checks` are observable facts, not hopes: which side a mark is on in viewer terms, what stays plain, who
  is not in frame, when the action happens.
- Take names are `<ID>-tNN.mp4`, numbered on from the takes already in `09-takes/flow/out/`. The director saves
  downloads into `09-takes/flow/out/raw/` under Flow's own names, never renamed; film-takes' ingest makes the
  `<ID>-tNN.mp4` link and records the mapping in `09-takes/takes.json`, after matching each take to its still by
  first frame. (Films 4, 6 and 7 renamed takes to `<shot>-take<N>.mp4` on save; the builder still counts those.)
- A card keeps its history. When a round replaces the prompt, the old prompt moves under a key for its round
  (`r3`, `r4`) in the row and the new one takes its place, with `round` set. Earlier films (1 and 2) kept a `veo`
  object on each shot instead; `scripts/veo_prompt_check.py --json FILE --key veo.prompt` still reads that shape.

## 2. The rules

| Rule | Why |
|---|---|
| 60 to 140 words, plain sentences | Short enough that every clause is obeyed; long enough to pin the action. Drafts that ran over were trimmed, not split. |
| Order: in frame, the action with its second, the camera, the light, what must not happen | The first frame already shows the scene; the words exist to say what changes. |
| Name the person by looks and clothes, never by a name | The model does not know the character; a name adds nothing and may pull in someone else. |
| One action, timed in seconds from the start | "At about 1 second … at about 1.5 seconds …". Two timed beats are the practical ceiling for 8 s. |
| Movement, not posture | One clause of what the person does. Standing posture rules in every take froze the character; viewers read stiffness. |
| One dominant camera move, with a reason | A track that keeps her the same size; a push that lands on a face. Random moves were the director's complaint in the earlier films. "Locked-off camera" is a valid answer. |
| At most one mood word | Mood words are obeyed and they stack: several takes of "dry", "knowing", "smirk" read as cold. |
| Each thing once | Repetition gives a detail more weight than intended, and uses the word budget. Exception: a repair may repeat the one state that earlier takes lost (templates/veo-repair.md). |
| Name the face when it must hold | "pale freckled skin, calm blue-grey eyes and a strong jaw" plus "Her face stays the face of the first frame." |
| Say which side faces the camera | In profile, write which identity mark shows: "her star clip toward the camera". |
| Silent shot with a face: "She does not speak or sing; her lips stay closed." | Otherwise the model may mouth words. |
| Hand-only shot: leave the lips sentence out | Naming lips invites the face into frame. Write "Only her hand and sleeve are in frame." |
| Screens: "The screen stays plain, with no text or icons." | All text and interface is drawn in code later. Ask in the still too. |
| "No other people." "One microphone only." | State counts that have gone wrong once. |
| Last sentence: "No text, captions or subtitles." | Always. |
| Never: a look to the lens from a non-facing character, "teeth", "young", brand-sounding colour names, interface or text | SKILL.md section 3 and failures.md. |

## 3. Worked prompt: a silent walk in profile (139 words)

The fourth version of this prompt, after four takes failed on a glance at the lens (failures.md, row 1).
It held for every frame the cut used.

> A woman in her late twenties with pale freckled skin, calm blue-grey eyes and a strong jaw, a black
> jaw-length bob with one clay-orange streak in her bangs, a clay-orange star clip above her left ear and a
> thin headset microphone, in a graphite zip-front jacket with clay-orange cuffs and graphite trousers, walks
> toward frame left between server racks glowing amber and green, under warm pendant lamps. The camera tracks
> alongside on her left, framing her from head to knees. Her head stays as in the first frame, her star clip
> toward the camera, and her eyes stay ahead; she never looks into the lens. Her face stays the face of the
> first frame. She does not speak or sing; her lips stay closed. The cabinet panels stay plain, with no text
> or icons. No text, captions or subtitles.

What to copy: the face named, the side named, where the eyes stay, one camera move, each prohibition once.

## 4. Worked prompt: a static insert in which nothing moves (128 words)

Written after a "drifting warm reflection" in the first version became a moon sliding across the screen.
The still was re-made without anything that could drift, and the prompt forbids motion outright.

> A close view of a wooden kitchen table at night, locked-off camera. In the foreground a black smartphone in
> a matte black case, its glass cracked from the top-right corner, lies face up, its screen glowing plain
> mint green; behind it, a crackle-glaze bowl holds the keys. For all eight seconds nothing in the picture
> moves: the phone, the bowl, the keys and the faint warm sheen along the left edge of the glass stay exactly
> where they are. No light, reflection or object crosses the screen. The screen stays plain, with no text or
> icons. Nothing falls or lands on the phone: no drops, no water, no hands. Warm lamp light from the left, a
> dark blue window behind, with no moon. No text, captions or subtitles.

Ask first whether such a shot needs a video model at all: a still with a code move is free and exact
(film-motion).

## 5. Worked prompt: one short sung hook (139 words)

Only for a single short hook or a single spoken word. Longer and faster lines go to film-seedance.

> In a dark industrial hall, the woman with the black bob and one clay-orange streak, in a graphite zip
> jacket with clay-orange cuffs, a short pleated skirt and a thin headset mic, stands on a chrome platform
> with one arm stretched out to the side. At about 1 second she presses her lips shut and sings "Please
> approve" to the camera at the song's quick pop tempo, about 126 BPM: a short "Please", her lips shut for
> the P of "approve", then one open "prove" held a full second, lips apart, before they close. As she sings,
> her outstretched arm sweeps down to her side. After the last word her lips close, with a smile in her
> eyes. Her face stays the first frame's freckled face. The camera glides slowly sideways, with no cuts. No
> text, captions or subtitles.

The recipe: the exact words in quotes; when they start (about 1 s in); the tempo in words and BPM; the lip
closures spelled out (lips shut on every P, B and M; which vowel is held and for how long); one action while
singing; what the face does after the last word; one camera move. The still for a sung shot has an unblocked
mouth, lips closed or just parted.

In film 2 the take from this prompt was placed at 1.136x and sat within about 2 frames of the song on every
lip event. The same recipe failed for an eight-word line ("all eight words in under two seconds" came out
about twice too slow, twice) and for two hooks back to back.

## 6. Writing `useFrom`

Examples from film 2, by kind:

- A silent walk: "Any 61 frames after the first second at 1.0x (e.g. source 24-85)."
- A timed action: "About 1.0-2.9 s (source frames 24-70, 46 frames at 1.0): the walk is under way and the
  red light crosses her jacket mid-shot; the first second only eases out of the still."
- A sung hook: "start one frame after her lips part on the P … and run 44 frames at 1.0x … If her 'prove'
  runs past about 1.2 s, play it up to 1.2x. Never the take's first two frames."
- A continuation: "From its first frame at 1.0x: the old take fills film 1183-1275, this one fills
  1275-1298 (23 frames). The review picks the exact join." (The only case that uses frame 0: it is the
  earlier take's own frame, so there is no sharper still to hide.)
- A condition for making it again: "if she sings before about 2.0 s the take cannot fill the silent lift
  without its first frames, so make it again."

## 7. Linting

- `scripts/veo_prompt_check.py` checks length, the never-words, the closing line, plain screens, several
  camera moves, stacked mood words and repeated sentences. A WARN for a look to the camera can be silenced
  with `--allow lens` for a close-up that already faces the camera in its first frame.
- Film 2 also ran every prompt through its character's own prompt-check tool, under the rules for a
  first-frame-only prose model (the nearest it had to Veo). Read any lint against the model actually used:
  findings written for another model (a missing reference sheet, a whole-second timeline, a length limit)
  were ignored, and the card's `check` field records the verdict and the word count.
- One lint finding that did apply: "No movement is written for her." A sentence such as "palm still out"
  drew it; the fix was a movement ("she raises her chin").
- A lint passes words. It cannot see that the face in the still is too small, which cost more takes than any
  wording.

## 8. Film 7's shape: finish early, hold, keep the set locked

Film 7 (30 November 2026, planned and priced, not yet run) wrote every Flow prompt from the shot row in a
fixed order. The parts worth keeping:

1. "Start exactly from the supplied first frame."
2. The camera, then the action, from the row.
3. **"Complete the action within the first N seconds; settle and hold the final pose for the remaining handle."**
   N is the shot's edit length (1.40 for a shot that sits 1.4 s in the edit, generated at 4 s). The cut gets a
   finished action early and a quiet tail it can trim; the model does not spread the action over the whole take.
4. **The locked-set clause**, on any take in a built set: "Keep the set locked to the supplied frame. Ceiling
   strips, mullions, wall lines, door and window marks do not drift or morph." Name the fixed lines of that set.
5. **The blank-screen clause**, wherever a display is in frame: "Any visible screen stays completely blank edge to
   edge for the entire take. Preserve its bezel, trackable corners, subtle glass reflection and light spill for
   the post insert." Code fills the screen later, so the corners must stay trackable.
6. The film-wide states: "Keep skin, glass and pavement dry." (film 7's rain is motion code); "One uninterrupted
   take."; "No one sings or mouths the soundtrack."; "No subtitles or added audio."
7. The performance line for the leads: lips together, emotion through eyes, brows and closed-lip smiles.

Under the prompt the card carries an **"In post"** line naming what code adds ("Blink cursor at IN, insert I on
her keystroke"; "Track the drawn rose label to the flower after it stops"), or "Use the captured action."

A worked prompt (H020, a drawn close-up, 148 words in film 7's book):

> Start exactly from the supplied first frame. Drawn CU, flat apricot server room, racks as soft blocks. Locked.
> Suspend her in place. Hold her lashes shut for most of the shot, then lift both lids in one quiet blink. Let the
> fringe settle a fraction after the eyes open. Complete the action within the first 1.40 seconds; settle and hold
> the final pose for the remaining handle. Any visible screen stays completely blank edge to edge for the entire
> take. [...] No one sings or mouths the soundtrack. No subtitles or added audio. [...]

What not to copy: length. The fixed clauses stacked up: 43 of film 7's 91 prompts (90 shots and one alternative) are over 140 words, the longest
230. Its later action pass held new prompts to 60 to 140 words by script. Keep the clauses, shorten them to what
the shot needs (a shot with no screen has no screen clause), and keep "No text, captions or subtitles." last.

## 9. Film 4's shape: one action with a time, what does not move

Film 4 (24 November 2026, 107 clip cards) used a short form, 60 to 140 words, checked by its generator:

1. What is in frame, the person by looks (a short form of the identity text; the sides of her marks named when
   the face is large).
2. **One action with a time**: "At about 3 seconds the thumb comes down, presses that key firmly and stays down."
3. **What does not move**: "Nothing else moves and the remote does not shift."
4. The light: "Soft light from the upper left."
5. The camera: "Locked-off camera."
6. With an end frame: **"The move ends on the last frame and holds."**
7. Always: **"No dialogue, no singing. No text, captions or subtitles."**

A worked prompt (K001, 87 words, start and end frame):

> A macro close-up of a right hand in a violet satin cuff holding a slim black remote, a chunky red ring at the
> base of the thumb. The thumb hovers above the key marked with one triangle. At about 3 seconds the thumb comes
> down, presses that key firmly and stays down. Nothing else moves and the remote does not shift. Soft light from
> the upper left. Locked-off camera. The move ends on the last frame and holds. No dialogue, no singing. No text,
> captions or subtitles.

Film 4's generator also failed a prompt on quotation marks, on the word "young", and on a large-face prompt
without the sides of the marks.

## 10. Film 6: sung lines in Flow, placed by the lips

Film 6 kept its six sung close-ups in Flow, at no extra cost and with no second model. Flow cannot hear the song,
so the prompt does the work the audio would do:

- **one short line** per clip, quoted exactly;
- **the tempo** in words and BPM ("slowly and evenly at 95 BPM, never rushed");
- **the mouth shapes with their seconds on the take's own clock**, the line starting at 1.0 s: the jaw opening on
  a stressed vowel, the lower lip tucked for an F or V, the lips pressed shut for every M, B and P; then "her lips
  stay closed to the end";
- one gesture, timed after or on a named word; one camera sentence; "One microphone only."

A worked prompt (C1, 136 words):

> A medium close-up of a freckled woman in her late twenties, a black bob with one clay-orange streak on her right
> and a clay-orange star clip on her left, a black cap with a rhinestone front, a wired microphone, in a factory
> bay at night. She sings one short line, "I'm the shortcut! Everybody goes through me.", slowly and evenly at 95
> BPM, never rushed: lips shut for the M of "I'm" at 1.0 seconds, a wide "short" at 1.4, lips shut for the B of
> "Everybody" at 2.2, a rounded "through" at 3.2, lips shut for the M of "me" at 3.9, then her lips stay closed to
> the end. Plain black tee, no lettering. Her face stays the face of the first frame. One continuous handheld
> take, no cuts. No text, captions or subtitles.

The seconds were the shot list's line onsets laid on the beat, not word-by-word measurements: the placement
decides. Film 6 used x4 outputs on each sung clip and kept the one whose words read in order with crisp closures;
the take is then placed by its lip events with one in-point and one speed between 0.90x and 1.15x (film-takes).
Longer or faster lines, or a film that needs real lip sync throughout, go to film-seedance (the director's rule:
Seedance when a film needs lip sync).
