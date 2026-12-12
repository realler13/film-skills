# Brief for a second editor: {{SHORT ID}}, cut from the director's recording

<!-- Written by Claude for the director, who pastes it into Gemini in his own account (for example in Antigravity,
     Google's agent editor). Claude does not run Gemini and installs nothing. (untested, Nov 2026): no project has
     compared two editors yet. Run it on one recording first, then compare both cuts with the director and write
     the result into 14-shorts/FORMATS.md. Idea credit: Claire Vo's How I AI episode of 30 Nov 2026 (a long recording cut into
     a punch-in Short by Gemini in Antigravity); none of her text is used.
     Saved, filled, as 14-shorts/tasks/gemini-cut-brief-NN.md. Fill every {{...}}. Attach or point to: the recording
     (14-shorts/media/), the transcript with word times (14-shorts/<id>.words.tsv), the edit file template,
     14-shorts/FORMATS.md. -->

## The job

Cut one vertical Short (1080x1920) and one horizontal version (1920x1080) of the same edit from the recording
`{{recording file}}` (SHA-256 `{{hash}}`, {{width}}x{{height}}, {{fps}} fps). The director recorded it himself for
this use.

The hook he picked: "{{the exact words}}" ({{in}} to {{out}} s). Build the Short around it.

## Rules

1. **Do not change the recording.** Write every output to a new file under `{{output folder, 14-shorts/out/gemini/}}`. Never overwrite a
   file.
2. **Cut on pauses found in the audio waveform**, not on the transcript's word times. Keep about {{0.12}} s after
   the last word before a cut and about {{0.08}} s before the first word after it. Add a {{10}} ms audio fade at each
   join. Never cut inside a word.
3. **Whole thoughts.** Length between {{20}} and {{60}} s. Never shorten a thought just to hit a runtime; say so if
   the best cut runs over.
4. **Punch-ins are cuts to a tighter crop**, on a key word or a laugh line, never slow zooms. The tightest crop
   allowed is zoom {{1.12}} of the widest crop of each aspect ({{"no tighter than the shoulders"}}).
5. **Choose the view by what the viewer needs**: the speaker full frame for the hook, a punch line or a reaction.
   Never put the 16:9 picture shrunk inside the 9:16 frame.
6. **Captions**: {{none | speech-timed, kept off the face}}.
7. **Nothing else**: no music, no titles, no stickers, no effects, unless listed here: {{none}}.
8. **Do not upload or post anything.**

## What to hand back

- The two video files.
- The edit as data, in the shape of the attached `real-short.json` template: every range in play order with `in` and
  `out` in seconds of the recording, every zoom key with its time, zoom and centre, and one line on why each range
  is there. This file is the record of the source ranges.
- A list of the joins you were least sure of, with their times.

## What happens to the result (for the director)

Claude runs the same checks on this cut as on its own: the edit file through `check_shorts_plan.py` and
`punch_in.py` (ranges, punch-in limit, length range), loudness, the dark-region scan, and a listen to every join.
Then both cuts go side by side on one page, and the director picks. Whatever he prefers in either cut is written
into `14-shorts/FORMATS.md` as numbers.
