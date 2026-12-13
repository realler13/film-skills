# Rethink the premise or the hook

Use one agent in separate passes or agree on a team following `film-workflows` §§1-3, 5-6.
Keep the same context so a resumed run can reuse finished work. The lead alone writes to the project.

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

## 3. Study (three briefs)

1. **The character's canon songs**: what they sound like (genres, tempos, voices), how hooks are built, recurring
   devices, what is canon about the voice and what is free, the catchiest songs and why. Under 500 words, files
   cited. Cite supplied recordings, lyrics and briefs.
2. **The director's own hits against this song**: for each film that worked (most viewed first), the hook in exact
   lines, the structure, the style prompt if recorded, what makes the chorus land; then what this lyric and its
   requests do differently, line by line. Under 600 words.
3. **Hook craft for this title**: its syllables and stresses, three rhythmic settings with stress marks,
   post-chorus devices (a wordless hook, a chant, a chop, call and response, a riff), a cold open on the hook,
   repetition counts, verse economy, and which genres make a mouthful phrase catchy, with widely known reference
   tracks named only as genres to study, never to copy. Under 500 words.

The three answers become one STUDY block given to every writer and to the synthesis.

## 4. Writers (five)

Each writes ONE complete direction to a brief naming a genre and a voice where free, and one writer gets "your own most
catchy idea". The brief carries the goal (catchy, hooks in the first 30 s, the title impossible to forget), the
facts rule (only the verified list; no invented numbers; no company or real-person names in the lyric), the
lyric rule (fewer, punchier verse lines; a post-chorus hook; repetition) and the style budget in SKILL.md §4.

Result shape (structured): `title`, `oneLine`, `whyCatchy`, `hookIn30s` (what the listener hears in the first
30 s), `structure`, `lyric` (full, section labels and performance notes), `sunoStyle` (ready to paste), `sunoExclude`, `voices`, `filmFit` (2 or 3 lines), `risks`.

## 5. Judges and the critic

Per direction, independently:

- **Three concept judges or two hook judges**: score each axis of section 1 from 1 to 10, total, one-line note. "Be tough: the director found
  the last three versions boring."
- **One adversarial critic**: "Why would this still bore the director by 0:30? Which lines kill the hook? What
  would Suno likely get wrong with this prompt?" Under 200 words.

Use this worksheet from the film root, kept in the scratch folder (`BALLOTS="$SCRATCH/hook-panel/ballots.json"`;
a loose file at the root fails the layout check). Replace the sample keys with five unique writer IDs.
It prints the fields for each role and blank ballots. Fill `dir`, scores, notes and critic for each.
Use `null` for a missing result. Keep the context, study and role briefs with the worksheet.

```bash
python3 "$HOOK/scripts/hook_panel.py" hook --writers dance pop drums duet wildcard > "$BALLOTS"
python3 "$HOOK/scripts/hook_panel.py" hook --rank "$BALLOTS"
```

Use `concept` for the other panel. Report missing roles. A missing writer or an empty set of
scores cannot earn a rank. Keep partial averages labelled with the number of judges.

## 6. Synthesis

Give the study and ranked drafts to one final writer. Merge overlaps, keep useful ideas from
lower scores and resolve the critic's objections. Follow `templates/directions.md`. The lead
checks the evidence and recounts the final drafts using SKILL.md §4. Merging two drafts changes
the count.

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

## 8. Apply the criticism

Use `references/hook-craft.md` §§1-5 for the title, answers, verse length, pre-chorus,
two tunes, pronunciation, exclusions and style. Aim for a title inside five seconds on paper, with no spoken
intro, to allow a slower entry in the recording. Verse 2 carries at most one news line. Label riffs and breakdowns where the film can cut
away from lip sync. Use only verified events. An option under discussion is still hypothetical.
