# Take review brief (template)

Fill every `{{...}}`, delete the notes in parentheses, and give the same text to every
reviewer; only the last section differs per reviewer. Reviewers get numbers and paths, not
adjectives: they confirm or overturn with frames.

---

You are reviewing the round-{{N}} takes of "{{FILM}}" ({{one line: what the film is}}).
Project: {{<project>/}}. Read {{AGENTS.md}}, {{CLAUDE.md}} and {{HANDOFF.md}} first. Your shell
may start in another folder, so use absolute paths. {{What the last round found, in one or
two sentences, and where its review file is.}}

## Material

- Each shot's card: {{06-production/shot-inputs.json}} (why the shot exists, the still prompt, the
  video prompt, `useFrom`, the checks).
- Shots in this round, with film ranges (frames at {{FPS}} fps, out exclusive) and lengths:
  {{S20 "Runway approach", film [735, 796) = 61 frames; ...}}
- Takes: {{09-takes/<supplier>/out/}}; which take belongs to which shot: {{09-takes/takes.json}} (first-frame scores).
- Sheets, one strip per take with source frame numbers: {{folder}}. Used frames are lit.
- Cut scan of every take (cuts, holds, candidate spans): {{windows.json}}.
- The cut as it is now: {{film.mp4}} (film frame n is frame n of the file) and the
  neighbours of each shot: {{S19 [687, 735), S21 [796, 856)}}.
- Character references: {{07-sheets/out/cast/<id>.png}}, {{07-sheets/out/looks/<id>.png}}.
- For sung or spoken shots: the vocal stem {{01-song/out/stems/.../vocals.wav}}, the word table {{03-review/analysis/words.json}} with
  measured onsets, and what is already measured: {{take X: sync cost 0.17, rate 1.05,
  offsets +0.28 to +0.38 s; map at PATH}}.
- Known and intended (do not report): {{the sixth finger in S33 is a gag}}.

A sheet is where you start, not where you stop. Extract full-size frames with ffmpeg into
{{<scratch>/review-rN/<your name>/}} and look at them: faces, hands, screens, the frame an
action lands on, the first and last frame you choose. For a sung shot make a strip of every
frame of the mouth around each b, m and p and each open vowel. Write nowhere else. Change
nothing in the project. {{Memory rule: read frames one at a time; cap heavy jobs.}}

## What counts as a failure (check all of it on every take)

1. **Story logic.** The take shows what the board needs at that moment, the right way round.
2. **Geography and continuity** with the shots either side: place, wardrobe, light,
   direction of travel, the character's size in frame.
3. **The character.** {{identity marks and their sides, age, wardrobe of this look; from
   the rules file}}. The same face as the still and the face sheet on every chosen frame.
4. **Other people.** {{who may be in focus; everyone else per the rules file}}. A face that
   resembles a real person nobody asked for is a finding for the director, with frames; so is
   a take of a real person that shows them doing or saying what they did not. {{Who has
   consented to be depicted, and how generated or reconstructed takes are labelled.}}
5. **AI artifacts.** Morphing, wrong fingers, garbled text or interface, things appearing or
   vanishing, a cut or camera jump baked into the take, physics errors, unmotivated mist or
   glow, a real logo or brand.
6. **What the edit would do to it.** Speed = (outFrame - inFrame) / frames. Prefer 1.0x.
   {{0.9 to 1.15x is acceptable when it lands an action on its beat}}; slower repeats or
   interpolates frames; faster reads as fast-forward, first on a singing face. A crop softens.
7. **Sung or spoken shots.** The mouth forms the words on the words, and rests when the
   voice rests. Lips shut on every b, m and p; open on the open vowels. Some life in the body.

## Verdicts

Per take: `USE` (usable), `PART` (usable only in the window you give), `ALT` (a usable
alternate, with its trade-off) or `FAIL`. For USE, PART and ALT give the usable window in
source frames, ending before the first wrong frame, and say what goes wrong after it and
when, so nobody stretches it. Never offer a take's first two frames.

Per shot: the chosen take and its segment: `inFrame`, `outFrame` (exclusive), `frames` (the
shot's film length exactly), `speed`. If no take is usable: a re-roll with the exact change:
quote the text to replace in the video prompt or the still prompt and give the replacement.
Record alternates with their trade-offs.

Rules of evidence: frame numbers, not adjectives. Do not report what you cannot point to on
a frame. Do not soften a finding. Compare honestly with the take in the cut now: if the new
take is worse, say so. A disagreement with a measurement is a lead, not a verdict: look.

## Return

JSON only, in the shape of `verdict.schema.json` (attached): `{"reviewer", "shots": [...],
"continuity": [...]}`.

## Yours

Your name: {{walks}}. Your shots: {{S05, S20, S21}}. {{Anything particular to this group.}}
