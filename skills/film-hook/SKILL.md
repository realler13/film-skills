---
name: film-hook
description: "Rescues a song that does not hook, and compares takes by how they lift, for an AI music film. Diagnoses by measurement (a Demucs vocal stem, scripts/vocal_profile.py against a reference hit: verse and chorus medians, the chorus lift, band spread, holds, voice entry) and by a line-by-line read of the lyric and the Suno request (scripts/hook_lint.py: words that measured flat, banned answers, a late title, long tags); studies the character's canon songs and the director's own hits; runs a panel (five writers, two judges and a critic each) into three directions, each with a full lyric and a paste-ready style; then a cheap test (one request per direction, the first 45 seconds by ear, four questions, a lift of 7 semitones) that spends only on the director's yes. Writes 01-song/reviews/HOOK-*.md. Use when asked 'the song is boring', 'it doesn't hook', 'make the chorus catchier', 'why is the song flat', 'which take is catchier', 'compare these takes', 'rethink the song', 'measure the vocal'."
---

# Film hook: rescue a song that does not hook

`film-ideation` writes a song from nothing: the Codex lyric task, the Suno brief, the candidate checks, the
listening page, the ear pick and the intake. This skill starts later, when a song exists and the director says it
does not hook, or when takes must be compared on more than length, loudness and words. It finds why by measurement
and by reading, studies what hooked before, writes three new directions with a panel, and tests them cheaply.
The new request, the listening page and the ear pick then go back to `film-ideation`. It generates nothing itself;
each Suno request and each paid download is the director's yes.

Folders: work inside the project layout of film-project (references/layout.md); this skill reads `01-song/`,
`02-treatment/words/` and `05-research/RESEARCH.md`, and writes `01-song/reviews/HOOK-*.md`, request files in
`01-song/tasks/`, stems in `01-song/out/stems/`, profiles in `01-song/out/vocal-profile-*/` and, with the
director's yes, downloads in `01-song/auditions/media/`; never create new top-level folders; run check_layout.py
before reporting done.

A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at. This skill
builds no page (the listening page is `film-ideation`'s); its charts are quoted only after they have been looked at.

It works for any character and any film. The examples come from the films this set was written after: film 1
"Arch, by the Way", film 2 "Please Approve", film 3 "Five Percent (Still Mine)", film 4, film 5
"A Pint or Two", film 6, film 7, and above all film 8 "Post-Quantum Now" (in production),
whose song was rescued on 4 Dec 2026; and from the Claudia films' published method (adapted from the Claudia kit,
MIT, claudia.gallery). They are examples, never assumptions.

Terms: **the director** decides, by ear. **The title** is the hook line. **The lift** is the chorus's median sung
pitch minus the verse's, in semitones (st). **An answer** is anything that replies to the title inside the chorus:
a group, a shout, a second voice, a device. **The reference** is a hit of the director's (or the character's) to
measure against. **A direction** is one new song: genre, voice, full lyric, style and exclude list. **[S]** marks a
number from the song service, **[W]** one measured on the file.

## Where this sits

| Need | Skill |
|---|---|
| the first song: Codex lyric task, Suno style, candidate checks, listening page, ear pick, intake | `film-ideation` |
| the lyric score (scansion, assonance), the credits wording for the song | `film-text` |
| vocal stems and the silence check, word times | `film-takes` |
| panels as agents, which model runs each role | `film-workflows` |
| checkpoints C1 and C2, the spending rules | `film-director` |
| the character's canon songs, for a Claudia film | the installed `claudia` skill |

## Order of work

| Step | What | Who | Spend | Where it ends |
|---|---|---|---|---|
| 0 | The director's words, verbatim and dated, into `DECISIONS.md` | Claude | none | |
| 1 | Get the audio | the director, or Claude on a yes | about 1 credit per MCP download | `01-song/auditions/media/` |
| 2 | Measure the takes against the reference | Claude, scripts | none | `01-song/out/vocal-profile-*/` |
| 3 | Read the lyric and the request line by line | Claude, `hook_lint.py` | none | `HOOK-DIAGNOSIS-rNN.md` |
| 4 | Study the canon songs and the director's hits | Claude or the panel's study agents | none | the panel's study |
| 5 | The rethink panel: five writers, judges, critics, synthesis | agents, opt-in | none | `HOOK-DIRECTIONS-rNN.md` |
| 6 | The new words checked: lyric score, facts | Claude | none | the director's yes (C1 for the new words) |
| 7 | The cheap test: one request per direction | Suno, on a yes | one request each | `HOOK-TEST-rNN.md` |
| 8 | The ear pick and intake | the director, then `film-ideation` | | C2 |

Rules of order:

- **The ear decides; measurements explain.** The director listens and picks. On 4 Dec 2026 the take he liked
  best as a fallback measured among the flattest, and it stayed the fallback because he liked it.
- **A yes comes before the spend; silence never approves.** That covers each Suno request and each paid download.
  Every answer is recorded verbatim and dated in `DECISIONS.md`; a later answer supersedes, never edits, an earlier
  one.
- **Rewrite and generate from scratch.** Suno does not grow songs well (the director, 4 Dec 2026): no Extend and
  no Cover of a fragment. A direction is a full song from a plain-text request.
- **After a flat round, rewrite; do not retune.** Film 8's round 3 changed how the verses, the reply and the last
  chorus were to be sung and still measured flat (+0.5 st); its lyric, its late title and most of its banned
  answers were unchanged from round 2. Whether the rewrites hook had not been tested when this was written.

## 1. When to use it, and when not

Use it when:

- the director says the song is flat, boring or not catchy. Film 8, 4 Dec 2026: "I've listened to post-quantum.
  it's boring. it's not catchy, it does not hook you up. check claudia canon and songs, and I don't need the same
  voice, we can experiment here.";
- every take of a round fails the same way, so a new round of the same request would too;
- takes must be compared on where the voice sits and how the chorus lifts (`film-ideation`'s
  `song_intake.py` measures length, loudness, peaks and silences, and `lyric_diff.py` the words).

Do not use it for the first song of a film (`film-ideation`), for words sung wrong (`lyric_diff.py`), for a mix or
level problem, or to pick a take for the director.

Two kinds of rescue: a song **with no premise** (the idea does not hold; film 8's earlier song, whose chorus was
"a riddle", was retired on 4 Dec) gets the concept panel; a song **with a premise and no hook** gets the hook
panel. Both are in `references/panel.md`.

## 2. Get the audio

- The director's own downloads go to `01-song/media/`, as for any ear pick. Claude never writes there.
- **A private song is not on the public CDN.** On 4 Dec 2026 the CDN refused with 403, and the refused request
  left a 146-byte XML error saved as `.mp3`; `scripts/vocal_profile.py` now refuses such a file.
- **A download through the Suno MCP cost about 1 credit per file** (4 Dec 2026, re-check). Ask first: "Download N
  takes to measure them, about N credits? Default: no." Downloads go unchanged into `01-song/auditions/media/`.
- The reference is read from its own project (its vocal stem and mix), never copied into a skill. The MCP's tool
  names are not recorded here: `film-ideation`'s `references/sound-stage.md` section 6.

## 3. Measure against a reference hit

Detail, the chart's reading and the 4 Dec numbers: `references/measure.md`.

1. **Stems**: `film-takes/scripts/separate_stems.sh`, Demucs htdemucs, two stems, on the CPU under a memory cap
   (`MEM_MAX=8G`), into `01-song/out/stems/demucs-YYYYMMDD/`. On 4 Dec: about 1 min 40 s per three-minute take [W].
2. **Spans**: the first verse and the first chorus of every song, the reference included; the first title line's
   time from the service's aligned lyrics [S].
3. **Profile**: `uv run --script scripts/vocal_profile.py "Ref=ref/vocals.wav,ref/mix.wav" "R3 take 1=..." --spans
   "Ref=verse:11-34,chorus:35.7-52" --spans "R3 take 1=verse:10-40,chorus:48.3-60"`. The reference goes first.
4. **Look at `compare.png`**, then read the table: verse and chorus medians, the lift, the band spread, the voice's
   entry, the longest holds, the strongest pitch class early and late.
5. **The pass mark: a lift of 7 semitones or more.** Film 2, the reference, measured +8.7 (verse C4, chorus A4);
   film 8's three takes -3.4, +0.5 and +0.5, band spread 3.6 to 6.6 against film 2's 9.7 [W].

Numbers that mislead: the whole-song range (a flat take scored 19.3 st against film 2's 17.2, from stray dots);
librosa's tempo, which can only return 129.2, 123.0, 117.5 ... BPM (all four songs came back 129.2, film 2
included, whose project measured about 126). Trust a tempo the project measured.

## 4. Read the lyric and the request, line by line

Run `python3 scripts/hook_lint.py --request <request.md> --title "<title line>"` on every request sent so far,
then read the lyric and the style together, one line at a time (`references/hook-craft.md` section 3 has the
list). On film 8 the linter found, in each of rounds 1 to 3: the title after 78 sung words, nothing in
parentheses inside a chorus, an exclude list banning the answers (crowd, gang shouts, chant, second singer),
syllable directions ("POST", "QUAN-tum") and chorus tags of 15 to 19 words; and in the style of rounds 1 and 2,
"deadpan", "flat", "one low note", "three-note". On the three new directions it found one spoken outro tag each
in two of them, and nothing else.

Look for what the linter cannot: filler before the title's first strong word; a held note asked for and not
delivered (a full bar asked, 0.24 to 0.37 s sung in all four full takes [S]: Suno does not follow durations); a
hole where the second hook should be; verses that explain instead of show; a pre-chorus heard once; a style that
opens on adjectives.

Write `01-song/reviews/HOOK-DIAGNOSIS-rNN.md` (`templates/hook-diagnosis.md`): the director's words, the table,
the chart, five bullets each with its evidence, what is not the fault, what to keep, the next step with a default.

## 5. Study what hooked before

Read the character's canon songs (for Claudia, the installed `claudia` skill: its song and canon references and
each film's Suno prompts) and the director's own hits, most viewed first: the hook in exact lines, the structure,
the style, what makes the chorus land. `references/hook-craft.md` holds the seven rules this gave on 4 Dec 2026,
each with the case that taught it:

1. The hook is sung in the first 10 seconds.
2. The hook is short, and in people's mouths already ("Please approve", "Go touch the grass").
3. Something answers inside the chorus ("(Approved.)").
4. Low verse, high chorus: a lift of 7 st or more.
5. The chorus words barely change; the pre-chorus repeats verbatim.
6. One signature sound that is not the voice.
7. The genre is new each film and named concretely; the voice is free, with a clean lead for lip sync.

## 6. The rethink panel

Opt-in, as every multi-agent job (`film-workflows` section 1): suggest it, start it when the director agrees.
Detail, prompts and result shapes: `references/panel.md`; script structure: `templates/hook-panel.workflow.js`
(fill it with the `workflow-authoring` skill loaded); models for each role:
`film-workflows` `references/model-split.md`.

1. **Study**, three agents in parallel: the canon songs; the director's hits against this song, line by line; hook
   craft for this title (syllables, stresses, three rhythmic settings, post-chorus devices, genres).
2. **Five writers**, each a different genre and voice, one a wildcard; each returns a full direction (one line, why
   it hooks, the first 30 s, structure, lyric, style, exclude list, voices, film fit, risks).
3. **Per direction, two judges and one adversarial critic.** Judges score hook, first 30 s, sing-along, fresh,
   character fit and feasibility in Suno, 1 to 10 each. The critic answers "why would this still bore the
   director by 0:30?".
4. **Synthesis** into `01-song/reviews/HOOK-DIRECTIONS-rNN.md` (`templates/directions.md`): why it does not hook,
   what the canon and the hits teach, three directions (top scorers refined, the best ideas grafted, every critic's
   point fixed), which first, and the test plan.

Every direction: the full title inside the first 5 seconds; verses sung on a tune; a chorus with two tunes and an
answer; the same pre-chorus each time; facts only from the verified list (`film-ideation`'s research rules); a
style of at most 1000 characters with no artist names and no syllable or duration directions; short section tags;
lines in parentheses written so they still work if Suno sings them in the lead's own voice. The 1000-character cap
is the one the 4 Dec panel was given; Suno's own field limit is not recorded, check it in the form. The 4 Dec
styles also left out quoted lyric words, an untested choice: film 7's picked style named lyric words
(`film-ideation` `references/sound-stage.md` section 5), so `hook_lint.py` only warns on them. Then `hook_lint.py`
on each request, the lyric score (`film-text`) and the fact check before the director reads them. New words are
approved like any words (C1) together with the spend yes.

## 7. The cheap test

`templates/cheap-test.md`, saved as `01-song/reviews/HOOK-TEST-rNN.md`.

1. **The spend line**: "One request per direction, 2 takes each, about N credits each at the rate in
   DECISIONS.md. Go? Default: Direction 1 only." On 4 Dec the plan was about 10 credits per request, 30 for all
   three (re-check the rate on the day).
2. **Generate** each direction as its own full song from a plain-text request (`film-ideation`'s Suno route).
3. **The director listens to the first 45 seconds only** and answers four questions per take: Is the title sung by
   0:10? Is the chorus clearly higher than the verse? Does something answer the title? Can you hum it back after
   one listen? **Reject on the first no.** Verses after 0:45 and endings are not judged yet. Claude gives the [S]
   times so he knows where to listen; it answers none of the questions.
4. **Measure the survivors** (a second yes for downloads): a lift of 7 st or more on first-verse and first-chorus
   spans.
5. A direction that fails only on its answering voice (a talkbox, a bored spoken line) is fixed in the edit, not
   with another round. If no take passes, the next lever is the title itself (a shorter sung hook), which is the
   director's decision.
6. **The fallback take stays** until a new take beats it by ear. The pick goes to `film-ideation` for the listening
   page, C2, the WAV and the intake.

## 8. Lessons from 4 December 2026

- **The prompts asked for a flat song, and got one.** "A real three-note melody", "on one low note, flat and
  deadpan", "clipped two-bar phrases" (rounds 1 and 2); no round asked the chorus to sit above the verse. The
  director: "it's boring. it's not catchy, it does not hook you up."
- **The exclude list banned the hook's answer.** "Second singer, crowd singing, gang shouts, choir, chant" against
  five films of the director's that all have something answering inside the chorus.
- **Suno did not hold the note it was asked to hold.** A full bar asked three rounds running; 0.24 to 0.37 s sung.
  Ask for the shape in plain words (verses lower, chorus belted higher, a group in the gaps), not for durations
  and syllables. Whether Suno follows that shape had not been tested when this was written.
- **Suno does not grow fragments.** The round 1 chorus the director liked was written out as a full song for round
  2, never extended (his rule, 4 Dec 2026).
- **Private songs cost a credit to measure.** The public CDN refuses them (403); the MCP download cost about 1
  credit each; a refused download can arrive as a small XML file with an audio name.
- **librosa's tempo is a coarse grid.** 129.2, 123.0 or 117.5 BPM and nothing between; film 2 read 129.2 against
  about 126 measured in its project.
- **The whole-song range is the wrong number.** Read the lift and the chart.

## Files in this skill

| File | Read or use it when |
|---|---|
| `references/measure.md` | getting the audio, stems, spans, running and reading the profile, the pass mark, the 4 Dec numbers |
| `references/hook-craft.md` | the seven rules with their cases, what killed film 8's hook, the line-by-line read, flat words |
| `references/panel.md` | the concept or hook panel: context, study, writers, judges, critic, synthesis, 4 Dec results |
| `templates/hook-diagnosis.md` | step 3: the diagnosis the director reads first |
| `templates/directions.md` | step 5: the panel's report, three directions with lyric, style and exclude list |
| `templates/cheap-test.md` | step 7: the spend line, the four questions per take, the measurement, the decision |
| `templates/hook-panel.workflow.js` | step 5: the panel as a workflow script (structure only) |
| `scripts/vocal_profile.py` | measure takes against a reference: lift, bands, holds, charts (`--help`) |
| `scripts/hook_lint.py` | read a request for flat words, banned answers, a late title, long tags (`--help`) |

`hook_lint.py` needs Python 3 only. `vocal_profile.py` needs `uv` (it installs librosa, numpy and matplotlib) and
about 20 s for four three-minute songs [W, 4 Dec 2026]; stems need `film-takes`' script, Demucs and ffmpeg. Without
a shell (claude.ai) the scripts serve as reference code and the reads in sections 3 and 4 are made by hand.

## Done when

- The director's words and every yes are in `DECISIONS.md`, verbatim and dated.
- `HOOK-DIAGNOSIS-rNN.md` exists, its chart was looked at, and each of its five causes carries evidence.
- If a panel ran: `HOOK-DIRECTIONS-rNN.md` with three directions, each request passing `hook_lint.py` with no FAIL
  and every WARN read; the words scored and fact-checked.
- If a test ran: `HOOK-TEST-rNN.md` with the four answers per take, the lift of each survivor, and the director's
  pick or the decision to keep the fallback.
- `check_layout.py` (film-project) exits 0 on the film folder.

Then `film-ideation`: the listening page, the ear pick at C2, the WAV and the intake.

## Related skills

- `film-ideation`: writes the song from nothing; takes the rescued song back for the listening page, C2 and intake.
- `film-text`: the lyric score on every new draft; the credits wording for the song.
- `film-takes`: `separate_stems.sh` and `stem_level.py` for the stems this skill measures.
- `film-workflows`: panel plumbing, the model split, resuming a workflow.
- `film-director`: checkpoints C1 and C2 and the spending rules.
