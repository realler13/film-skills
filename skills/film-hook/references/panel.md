# The rethink panel: writers, judges, a critic, three directions

The detail behind SKILL.md section 6. Two panels ran on 4 Dec 2026 for film 8: a **concept rethink** in the
afternoon (the song had no premise) and a **hook rethink** that night (the new song had a premise and no hook). Both
are pattern B of `film-workflows` (designers, then a judge who is the final author) with an adversarial critic per
design added. The script structure is `templates/hook-panel.workflow.js`; the workflow script API belongs to the
`workflow-authoring` skill and the model for each role to `film-workflows` `references/model-split.md`.

Several agents are opt-in: suggest the panel, start it when the director agrees. On 4 Dec he asked for it in his
own words: "check claudia canon and songs, and I don't need the same voice, we can experiment here."

## Contents

1. Which panel
2. The shared context
3. Study (three agents)
4. Writers (five)
5. Judges and the critic
6. Synthesis
7. What came out on 4 Dec 2026
8. Rules every direction met

## 1. Which panel

| Symptom | Panel | Writers' angles | Judges score (1 to 10 each) |
|---|---|---|---|
| The song has no premise, the chorus is a riddle, the director "genuinely doesn't like it" | concept rethink | five angles that differ in kind (on 4 Dec: a love song as metaphor, a countdown anthem, topical satire with a running gag, an identity angle, a wildcard) | hook, topical, legible without references, story, character fit, filmable, fun (three judges, total of 70) |
| The premise holds, the song is "boring, not catchy" | hook rethink | five genre and voice experiments (on 4 Dec: 1999 Eurodance, hyperpop, drum and bass anthem, an electroclash duet, a wildcard) | hook, first 30 s, sing-along, fresh, character fit, feasible in Suno (two judges, total of 60) |

The concept panel also grounds the song first: a hard-nosed critique of the current song, the verified news, and
the parallels a general audience gets without names. Its facts go through `film-ideation`'s research rules.

## 2. The shared context

Every agent gets the same block: the film and its credit line; the project path marked READ ONLY and the one
scratch folder each may write in (outside the project); the current lyric, the requests sent so far and the
measured profile in one paragraph; **the director's words, verbatim and dated**; what he kept (on 4 Dec: the
catchphrase as the chorus, the current moment as the subject) and what he lifted (the old "no crowd singing" rule,
"we can experiment here"). Keep it fixed so finished agents stay cached on a resume (`film-workflows`).

## 3. Study (three agents, in parallel)

1. **The character's canon songs**: what they sound like (genres, tempos, voices), how hooks are built, recurring
   devices, what is canon about the voice and what is free, the catchiest songs and why. Under 500 words, files
   cited. For Claudia: the installed `claudia` skill.
2. **The director's own hits against this song**: for each film that worked (most viewed first), the hook in exact
   lines, the structure, the style prompt if recorded, what makes the chorus land; then what this lyric and its
   requests do differently, line by line. Under 600 words.
3. **Hook craft for this title**: its syllables and stresses, three rhythmic settings with stress marks,
   post-chorus devices (a wordless hook, a chant, a chop, call and response, a riff), a cold open on the hook,
   repetition counts, verse economy, and which genres make a mouthful phrase catchy, with widely known reference
   tracks named only as genres to study, never to copy. Under 500 words.

The three answers become one STUDY block given to every writer and to the synthesis.

## 4. Writers (five)

Each writes ONE complete direction to a brief naming a genre and a voice, and one writer gets "your own most
catchy idea". The brief carries the goal (catchy, hooks in the first 30 s, the title impossible to forget), the
facts rule (only the verified list; no invented numbers; no company or real-person names in the lyric), the
lyric rule (fewer, punchier verse lines; a post-chorus hook; repetition) and Suno's limits.

Result shape (structured): `title`, `oneLine`, `whyCatchy`, `hookIn30s` (what the listener hears in the first
30 s), `structure`, `lyric` (full, section labels and performance notes), `sunoStyle` (at most about 1000
characters, the cap the panel was given; paste-ready), `sunoExclude`, `voices`, `filmFit` (2 or 3 lines), `risks`.

## 5. Judges and the critic

Per direction, in parallel:

- **Two judges**: score each axis of section 1 from 1 to 10, total, one-line note. "Be tough: the director found
  the last three versions boring."
- **One adversarial critic**: "Why would this still bore the director by 0:30? Which lines kill the hook? What
  would Suno likely get wrong with this prompt?" Under 200 words.

The script averages the judges, sorts the directions, and logs the averages. A failed agent comes back empty:
filter it and say so in the report.

## 6. Synthesis

One agent writes the director's report (`templates/directions.md`), returned as text and saved by the lead as
`01-song/reviews/HOOK-DIRECTIONS-rNN.md`:

1. Why the current song does not hook, in 5 bullets, each with a line, a prompt word or a measurement.
2. What the canon songs and the director's hits teach, in 5 bullets.
3. Three directions: refine the top scorers, graft the best ideas of the others, fix every critic's point. For
   each: title, one line, why it hooks, the first 30 s with times on paper, the full revised lyric, a paste-ready
   style (at most 1000 characters) with its exclude list, the voices, the main risks.
4. Which one first, and the cheap test plan (`templates/cheap-test.md`).

Plain, direct English; no flattery. The lead reads the report against the files before the director sees it:
every count in it is recounted by script (`scripts/hook_lint.py` prints words, lines and title counts).

## 7. What came out on 4 Dec 2026

- Concept panel: five concepts, two of them the same countdown idea, merged; three refined concepts; judges'
  averages for the first drafts 52 and 49 of 70 for the top two. The director's lyric draft 05 came from the top
  concept and was the song rounds 2 and 3 sang.
- Hook panel: averages of 44 (Eurodance), 41.5 (drum and bass), 41 (a second Eurodance draft) and 40 (the robot
  duet) of 60. The report merged the two Eurodance drafts into Direction 1, refined drum and bass into
  Direction 2, and moved the duet from electroclash to 1983 boogie funk with a talkbox (Direction 3), away from
  ESCAPE VELOCITY's genre.
- The order recommended: Direction 1 first (highest score, and its answer relies on what Suno does with
  parentheses anyway), then 3 (slower, inside the tempo range of the director's hits, a different answer), then 2
  (the widest voice, the most ways to fail in Suno: 174 BPM may come back at 87).

## 8. Rules every direction met

Taken from the critics' points and applied to all three:

- The full title is sung inside the first 5 seconds; no spoken intro.
- Verses are four lines, sung on a tune; "deadpan", "dry", "talk-sung" and "two notes" are gone from the prompts.
- The chorus has two tunes: the title and a second line with its own shape.
- The pre-chorus is the same two lines every time; no stop before the chorus.
- Verse 2 is things the singer does and things the listener answers, with at most one news line.
- Styles of 626 to 666 characters, no quoted lyric words (an untested choice: SKILL.md section 6), no syllable
  directions, short section tags.
- Every line in parentheses still works if Suno sings it in the lead's own voice.
- A word Suno splits is respelled.
- Facts sung are from the verified list only; a possibility is not sung as a reported act; no names, no counts.
- The sections with no lead vocal (riff, tag, breakdown) are named as places the film can show something else
  with no lip sync.
