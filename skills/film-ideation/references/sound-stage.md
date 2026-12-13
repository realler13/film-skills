# From the first words to the master WAV

## 1. Set the brief

Give the writer the director's choice of pitch, the device, the dated reason to make the film now and
the kept facts with their research IDs. A category produced interchangeable lyrics. Ask for one
recognisable thing per verse. Credit for writing from a list of facts goes to Claire Vo's changelog song
(How I AI, 30 Nov 2026). No text from it is used.

## 2. Draft with the director

Fill `templates/lyrics-task.md`, show the director and freeze it as `02-treatment/tasks/words-rNN.md` at handoff.
Use a new version for changes. The task lists the exact deliverables. Follow `film-text` section 2 for
singability. A line needing another fact goes back to research before it enters the lyric.
Keep the dated director decisions last so an old draft cannot reverse one.

## 3. Check each draft before C1

- Score the versioned words using `film-text/scripts/lyric_score.py`, “score”. Compare scansion and
  assonance with the previous draft. Suggest rewrites for flagged lines, as suggestions to the
  writer, never as edits to `01-song/SONG.md`. Check other languages by ear.
- Check each claim as sung and each reference for the audience (`references/research.md`). If a line
  also appears on screen, make its facts row under `references/screen-copy.md`, section 4.
- Run the first treatment review now. Revisit timing claims once the master exists. See `SKILL.md` step 1 for C1.

## 4. Approve one round at a time

After C1, fill `templates/suno-brief.md` as `01-song/tasks/suno-brief-rNN.md` for Suno. Adapt the
supplier fields for another approved route. Use `film-director/references/spending.md`, “Where each
yes is asked” and “Quote before the run”. A pick and its download may be separate spends.

For a sung project run `python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G1`.
If a different supplier was approved, set `song.supplier` in `project.json` to its name (G1 looks for
that name in `DECISIONS.md`). Never record a fictitious approval.

## 5. Write the style field

Describe the sound in words, including the lead instrument, tempo, metre, voice, first entry and ending.
Put each arrangement change in the bracketed lyric tag where it happens (e.g. `[band drops out]`) and
describe it in plain words in the style; no syllable-by-syllable stresses or durations there, and avoid
quoting lyric words (`film-hook/references/hook-craft.md` section 3, “The style”; `hook_lint.py` warns on quoted
lyric words and capitalised syllables). Check the style against the pitch. One round drifted into
the wrong genre despite keeping the approved words. For A/B tests label the one change.

Use natural length. Aim for 2:30 to 3:30 for a typical song or about 4:00 for a ballad. Keep every song
under 5:00. Leave duration unset and strict length off. One round forced every performance to exactly 3:00.
These are the director's targets, not supplier limits. Measure the result. A 148 BPM brief came back at 152 [S].

## 6. Make only the approved takes

**Studio music routes, checked 12 Dec 2026.** Start every new Suno take from lyrics and style text alone.
A reference song brought its tune along. Never attach audio, supply a reference song ID or start a cover
to get a new tune. Audition with the Suno embed iframe. Download only the director's pick.
Suno can change words on the same take without regenerating the song (section 9).
Udio has no downloads: do not plan on one. For a separately approved ElevenLabs Music round, use its API and record the balance before and after.
Keep its audition files in `01-song/out/auditions/` (media outside `out/` or `media/` fails the layout check).

Read the connected tool's current operations, arguments and results before a call. Record what worked in
`HANDOFF.md`. If manual Suno entry is needed, give the director the two text fields. Do not guess tool
names, output counts or charges. Each request returned two takes in every recorded round (Nov 2026).
That observation is historical. Log actual results in `01-song/auditions/auditions.json` with round,
take, supplier ID, lyric version, exact text sent, duration and playback source. Keep IDs in the project.

## 7. Check each candidate

Check what the embed and available metadata or transcript allow. Flag missing checks explicitly. Reserve
file-based measurements for a received file, such as the picked WAV. Never download Suno candidates to
run a checker.

| Check | Evidence |
|---|---|
| Duration, first chorus, sections in order, rests, hook, stop or fade | Listen where possible and compare with tags and any service timings. Reject overlength and broken takes. |
| Dropped, added or changed words | Compare the exact draft sent with a supplied transcript or aligned lyrics using the command below. |
| Clipping, loudness, peaks, head and tail silence and level of the last two seconds | Run intake in section 10 on available audio. Before download mark these as unmeasured. |

```bash
python3 "$SKILLS/film-ideation/scripts/lyric_diff.py" 02-treatment/words/lyrics-v03.md 01-song/auditions/r1-take1-heard.txt
```

Write “Listening checks I could not make” for each take. A recogniser missed an entire non-English line,
and a director heard the right words where a transcript suggested errors. Use the diff to locate doubts.

## 8. Rebuild the listening page in place

Build `01-song/pages/takes.html` with `film-books/scripts/pagekit.py`. Keep the same file and the same
`decision_bar(project=, page=)` (they key the saved picks), newest round first. The director reloads the open page. A new window per round hid the comparison.

1. Lead with the listening decision. Put the round's change above its playable takes, the lyric and style
   as sent in a fold below. Show prior kept takes as history. Keep failures and drops in the log.
2. Insert `templates/listening-room.html` per take inside a pagekit section. Use the actual Suno embed
   URL supplied for that take. For existing authorised local audio from another source use the audio variant.
3. Use stable unique round/take IDs for `choice()` under each player and pass `decision_bar()` to `page()`.
   Default to no pick yet. Check paused start, switching players, reload and exported answers with the lead
   under `film-books/references/pagekit.md`, “Checks”. Run the local link check with the Suno
   exception only for this page.

```bash
python3 "$SKILLS/film-books/scripts/check_pages.py" --suno 01-song/pages/takes.html
```

## 9. Confirm C2 by ear

Record the chosen round and take, backups, losses and director's words. Two ticks once pointed to different
masters. Ask which wins if the record is ambiguous. A stored default never selects the master.
After download approval, save only the selected WAV in `01-song/media/` as `<slug>-<round>-<take>.wav`.

If the director hears a word problem, propose the exact words and timestamps. On approval, use the same-take
word edit, compare before and after in embeds and confirm the revised pick and download. Keep both versions
under distinct names. Repeat intake and rebuild timing from the new hash. If the director hears the original
as correct, keep it. An editorial trim belongs in the cut. When one line fails but the performance works, edit the
words on the picked take first, then ask the director whether a new take would be preferable (director, 13 Dec 2026).

## 10. Measure and lock the master

Run at the film's frame rate. This example uses 30 fps.

```bash
python3 "$SKILLS/film-ideation/scripts/song_intake.py" 01-song/media/song-r3-take2.wav --fps 30 --title "R3 take 2"
python3 "$SKILLS/film-ideation/scripts/song_intake.py" 01-song/media/song-r3-take2.wav --fps 30 --json
```

- Keep the original untouched. The WAV is the film clock. Copy the master table to `01-song/SONG.md`
  and the cues header to `03-review/analysis/CUES.md`. Save the JSON measurements as `01-song/master.json`.
  Use `film-project/templates/SONG.md.tmpl` and `film-project/templates/CUES.md.tmpl` for the records.
  Match any service ID in the tags to the pick. Save the actual sung words in `01-song/lyrics.md`.
  Keep the draft sent and earlier auditions in `01-song/history/`. A replacement recording needs a fresh clock.
- Set `project.json` fields `song.file` (project-relative), `song.sha256`, `song.seconds`, `song.sampleRate`,
  `song.samples` and `frames` (exclusive OUT). At 48,000 Hz and 30 fps, 8,582,400 samples give 5,364 frames
  starting at sample zero. Run `python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G2`.
- Tag cue times [S] for service estimates and [W] for measurements on this recording. Check the opening,
  final beat and whole tail. One exported grid ended a four-beat bar on beat five. End the cues with
  “Listening checks I could not make”. For lip sync or vocal levels use `film-takes` section 5 on the pick only.
