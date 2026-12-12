# The sound stage: words with Codex, the song in Suno, the ear pick, the intake

Steps 1 and 2 of the director's process (30 Nov 2026): Codex drafts the lyrics and the first treatment with the
director; Suno makes the song; Claude checks the results; the director picks by ear and downloads the WAV himself.
This file is the detail behind SKILL.md sections 1 and 2.

Worked example throughout: film 7 (29 Nov 2026). Its song stage ran from the first commit at 15:23 to the
pick at 16:42: three Suno rounds, five lyric drafts, six treatment passes, about 80 minutes.

## Contents

1. Who writes what
2. The Codex task for the words
3. Claude's review of the draft (before C1)
4. The Suno yes (after C1, before any generation)
5. The style and structure prompt
6. Generating in Suno through its MCP
7. Checking each candidate (Claude)
8. The listening page
9. The ear pick (C2)
10. Intake: the master WAV
11. What is not recorded

## 1. Who writes what

| Item | Writer | Reviewer | Decides |
|---|---|---|---|
| Codex task for lyrics and treatment, `02-treatment/tasks/CODEX-TASK-words-rNN.md` | Claude | the director reads it before it goes | the director |
| Lyric drafts, `01-song/SONG.md` and `02-treatment/words/lyrics-vNN.md` | Codex with the director | Claude (lyric score, facts) | the director at C1 |
| First treatment, `02-treatment/treatment.md` | Codex with the director | Claude (treatment review) | the director at C1 |
| Facts behind the lyric, `05-research/RESEARCH.md` entries | Claude (Codex may draft) | `check_research.py` | kept or dropped by the rules |
| Suno style and structure prompt, `01-song/tasks/suno-brief-rNN.md` | Claude | the director | the director, with the Suno yes |
| Candidates | Suno | Claude (checks in section 7) | the director by ear at C2 |
| Master WAV, `01-song/media/` | Suno, downloaded by the director | `song_intake.py` | |

This is the director's order. In Claire Vo's changelog video (How I AI, "5 AI video workflows I actually use",
30 Nov 2026) Claude writes the lyrics and the agent downloads the pick. Here Codex drafts the words with the
director and the director downloads the WAV. What this skill takes from her video is the idea of writing lyrics
from a list of facts (checking them like screen copy is this skill's own rule), and the warning in the episode's written workflow page
that generic lyrics come back when the prompt names categories instead of specific things. None of her text is
copied.

## 2. The Codex task for the words

`templates/codex-lyrics-task.md`, saved as `02-treatment/tasks/CODEX-TASK-words-rNN.md` and frozen once handed
to Codex. It carries:

- **The subject and why now**: one paragraph, with the dated hook if there is one (film 7: a dictionary's word of
  the year, announced 17 Nov 2026, released into a December window).
- **The chosen pitch and its device** (SKILL.md sections 6 and 7), so the lyric and the picture share one idea.
- **The facts list**: every real thing the lyric may name, each with its `RESEARCH.md` id. Codex may use only
  these as facts. A line that needs a new fact asks for it; it does not invent one.
- **Structure**: sections in order with the arrangement note in the bracketed tag (`[Pre · stop-time]`,
  `[Post · five short band hits]`), the target length, tempo and metre, where the band drops out.
- **Singability rules** from film-text (the lyric score): numbers in words, no acronyms the singer must spell
  unless the spelling is the hook, a breath at least every line, stresses on strong beats, no rare words that will
  be misheard. English only for the score; a line in another language is checked by ear.
- **Specific, not generic**: each verse names a thing the audience will recognise (film 7's first verse: an image
  classifier, next-word prediction, a face out of noise). A category ("AI is everywhere") is not a lyric.
- **Deliverables**: `01-song/SONG.md` as draft NN (title line, a paragraph on the idea, `## Lyrics` as one fenced
  block, `## Suno style field` as one paragraph), with the lyric of each draft also kept as
  `02-treatment/words/lyrics-vNN.md`, and `02-treatment/treatment.md` first pass (an earlier pass moves to
  `02-treatment/history/treatment-vNN.md`) (opening paragraph; the world; the one
  repeated set piece; the rules of the film against the song; a `Target | On the record | On screen` table whose
  times are guesses until the master exists).
- **The director's decisions block** at the end, dated and numbered, stated to override anything above it.
- **Cost line**: "Runs on the director's subscription, no cost limit." No dollar estimate, cap or stop line.

## 3. Claude's review of the draft (before C1)

Run on every draft the director wants to take to Suno:

1. **Lyric score** (`film-text/scripts/lyric_score.py score`): scansion and assonance, the flagged lines. Compare
   with the last draft; there is no pass mark. Rewrite candidates for the worst lines go back to Codex as
   suggestions, never as edits to `01-song/SONG.md`.
2. **Facts**: every factual line has a kept, verified or partly verified `05-research/RESEARCH.md` entry
   (`scripts/check_research.py`). A lyric is sung once at speed, so the test is the screen-copy test: true as
   sung, with no figure the line does not need. Write lines that stay true for the life of the film.
3. **Whose references**: each reference passes the audience test in `references/research.md`.
4. **The treatment review** (`references/treatment-review.md`) on the first treatment: the strongest objection
   first.
5. One message to the director: the score table, the facts status, the objection, the open questions. He
   approves the words and the treatment at **C1**, recorded verbatim and dated in `DECISIONS.md`.

## 4. The Suno yes (after C1, before any generation)

A yes comes before the spend. Ask right after C1, in one line with a default:

> "Suno round 1: 2 generations of draft 05 with this style prompt, 4 candidates. Billing: [credits stated by the
> account, or 'on the plan']. Go? Default: yes, round 1 only."

- State the number of generations and what each costs. Whether the director's Suno account bills credits per
  generation or runs on a plan is **not recorded**; read it from the account or ask.
- Each further round is its own yes. Silence never approves a generation.

## 5. The style and structure prompt

`templates/suno-brief.md`. Film 7's style field, as a shape (round 3, the one picked):

- genre and the lead instrument; tempo and metre; length ("Guitar-led studio kawaii metal, 148 BPM in 4/4, about
  three minutes");
- the voice (one adult female lead) and how the first entry lands;
- per section, what changes, naming the lyric words it happens on ("cut the band for an eighth note on 'skips'",
  "one short female scream on MISS ONE BEAT", "leave one whole beat empty before the band returns");
- the ending, and what must stay audible ("End in near silence ... Keep the last question dry and audible").

The bracketed tags in the lyric carry the same notes locally. Every round's prompt and lyric are kept with its
candidates on the listening page, so a later round can be compared with the one before.

Suno does not always follow numbers: film 7 asked for 148 BPM and Suno's own estimate of the pick was 152 BPM [S].
Measure; do not assume the prompt's tempo.

## 6. Generating in Suno through its MCP

- Each Suno request returned two takes in Claire Vo's video and in every film 7 round (round 1 sent two vocal
  directions, A and B, and got four takes; rounds 2 and 3 two each).
- Through the MCP: the tool names, their parameters and what each returns (audio URL, aligned lyrics, beat grid)
  are **not recorded; check the MCP's own tool list** before the first call, and write what you find into the
  project's handoff file. Do not guess a tool name.
- Whether film 7's rounds went through the MCP or the website is not recorded.
- Keep for each candidate: round, take, the song id the service gives, duration, the prompt and lyric used.
  Never put a song id in a skill file; it belongs in the project.

## 7. Checking each candidate (Claude)

Step 2 says "generate and check results". Before the listening page goes to the director, Claude checks every
candidate it can reach, and says plainly which checks it could not make.

| Check | How | Tool |
|---|---|---|
| Duration, level, clipping, head and tail silence, the last two seconds | measured on the candidate file | `scripts/song_intake.py FILE --json` |
| Words sung against words sent: dropped, added, garbled | a transcript of the candidate (the service's aligned lyrics if the MCP returns them, or a recogniser) compared with `01-song/SONG.md` | `scripts/lyric_diff.py 01-song/SONG.md HEARD` |
| Word times | on a vocal stem, only if one exists | `film-takes/scripts/word_times.py` |
| Sections present and in order; the hook where the prompt put it | from the aligned lyrics or the transcript, by section tag | by reading |
| The ending: clean stop, fade, cut off, held note | head and tail silence, the last two seconds' level, and listening if possible | `song_intake.py`, then the ear |

- A recogniser mishears sung words and misses a line in another language entirely (film 7's Japanese hook would
  show as dropped). `lyric_diff.py` points to where to listen; it is not a verdict.
- Write a short **"Listening checks I could not make"** list for each candidate: a rest, a held syllable, the
  scream, the feel of the hook. Film 7's listening notes came from Suno's own audio review ("approximate chorus cues
  from Suno's audio review") and said so on the page.
- Stems: separate a vocal stem (`film-takes/scripts/separate_stems.sh`, into `01-song/out/stems/`) only when the
  film needs lip sync or vocal levels, and only for the pick.

## 8. The listening page

`templates/listening-room.html`, filled in as `01-song/auditions/auditions.html` (the round data in
`01-song/auditions/auditions.json`): one local page, every round newest first, every candidate with a player that
never autoplays (`preload="none"`, no `autoplay`), its length, first chorus time, the check results from section 7,
a one-line listening note, and the round's lyric and style prompt folded underneath. The director's pick is marked
once he has made it. Film 7's page linked each take to the song service's own page instead of local files; either
works, as long as nothing plays by itself. film-books owns the other pages; this one belongs here. A page is done
only when its screenshots at desktop and 390 px, light and dark, have been looked at.

## 9. The ear pick (C2)

The director listens and picks. Nobody picks a song from a description: one film was shot twice because its song
was locked from a written account. The pick, the round, the take, and the takes that lost go into `DECISIONS.md`
verbatim with the date. The director downloads the WAV himself and puts it in `01-song/media/` (git-ignored),
named `<slug>-<round>-<take>.wav`. Nothing in that folder is written after the pick.

## 10. Intake: the master WAV

```bash
python3 scripts/song_intake.py 01-song/media/<slug>-r3-take2.wav --fps 30 --title "R3 take 2"
```

- It reads the file and prints two blocks: the master table for `01-song/SONG.md` (template
  `film-project/templates/SONG.md.tmpl`; the same numbers go in `01-song/master.json`) and the header for
  `03-review/analysis/CUES.md` (template `film-project/templates/CUES.md.tmpl`): SHA-256, sample rate, channels,
  samples, duration, loudness, peaks, tags, and the frame math (frame 0 = sample 0; film 7: 48,000 Hz at 30 fps is
  1,600 samples per frame, 8,582,400 samples, 5,364 frames, exclusive OUT 5364).
- It never edits, converts or re-encodes the WAV. Nobody does: the master is the film's clock.
- Every time in `CUES.md` is tagged **[S]** (the song service's estimate: BPM, beat grid, word aligner) or **[W]**
  (measured on this WAV). Film 7's cues note an anomaly worth checking: Suno's final beat had a bar position of 5.
- `CUES.md` ends with "Listening checks I could not make" and the opening and ending notes (film 7: 8.082 s before
  the first word [S]; the last question ends with 11.146 s of tail left).
- If the tags hold the service's song id, copy it into `01-song/SONG.md`; it ties the file to its page.

## 11. What is not recorded

- The Suno MCP's tool names, parameters and return shapes.
- Whether Suno bills per generation for the director's account, and the price.
- Whether film 7's rounds went through the MCP.

Each is to be checked on the day and written into the project, not into this skill.
