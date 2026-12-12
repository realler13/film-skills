# The scenario pass: from the WAV to a shortlist, a pick and a shot list

Step 3 of the director's process (30 Nov 2026): the WAV goes to Claude, which works through the scenario with a
shortlist built from the treatment, suggests additional things, researches the subject, and ends with a shot list
that feeds the pre-production package (film-project). Detail behind SKILL.md section 3.

## Contents

1. Who does it, with which model
2. Inputs, and what to read first
3. Start with the recording
4. The shortlist
5. Claude's suggestions
6. The director's pick
7. The shot list, then C3
8. Handoff to the package (gate G3)
9. Worked example: film 7

## 1. Who does it, with which model

Claude on Fable: the scenario, the gags and the shot list are creative design and plans. For the research, Opus
finds and reads the sources, Opus skeptics try to disprove each fact, and Fable decides which references stay.
Models: see film-workflows references/model-split.md (dated 30 Nov 2026, to be re-checked). For a scenario with several good answers, run the design panel (`references/design-panel.md`) instead
of one writer.

## 2. Inputs, and what to read first

- `02-treatment/treatment.md` (the approved pass from C1), `01-song/SONG.md` (the lyric as sent and the style
  field), `05-research/RESEARCH.md`.
- The master WAV in `01-song/media/` and its intake block (`references/sound-stage.md`, section 10),
  `03-review/analysis/CUES.md`, and the song service's timing export if there is one, kept in `03-review/analysis/`
  (word and beat times: estimates, tagged [S]).
- `DECISIONS.md` (root): every answer so far.

The scenario's own passes of the treatment go in `03-review/treatment-vNN.md`, each beside the last with
`treatment-vNN-changes.md`; `02-treatment/treatment.md` is never edited after C1.

If Claude cannot listen to audio in this session, it works from the measured cues and writes every judgement
that needs an ear into "Listening checks I could not make". Film 7's brief said exactly that: "If your interface
cannot audition audio, use the supplied timings and flag listening checks you could not make."

## 3. Start with the recording

Rules from film 7's shot-list brief, general enough for any film:

- **The WAV is immutable and the picture starts on sample zero.** Plan on its frames, exclusive OUTs.
- **The treatment's times were guesses** written before the master. Keep its story; reshape its durations to the
  performance. Record every move in "Timing departures from the treatment".
- **Read the measured vocal landmarks first.** Choruses come back at different lengths; each entrance is its own.
- **A repeated line needs a fresh picture beat each time.**
- **Account for the opening before the first word and the whole tail after the last.**
- **Mark guesses about rests and accents as listening checks**, not as facts.
- **Tell the story on mute**: if the film has no lip sync, every story beat must read in the picture alone.

## 4. The shortlist

`templates/shortlist.md`, saved as `03-review/shortlist.md`. One row per idea, built from the treatment: every
scene, gag, reference and set piece the treatment names, plus the beats the song itself offers (a stop, a scream, a
held note, a spelled hook).

| Field | What goes in it |
|---|---|
| id | `I01`, `I02` ... (suggestions: `S01` ...) |
| idea | one sentence: what we see |
| from | the treatment line or lyric it comes from, quoted |
| bars / time | the range on the master, from `03-review/analysis/CUES.md`, with its tag: `bars 33-36 [W]` or `54.155-58.969 s [S]` |
| serves the device | how it carries or turns the film's one device; "decorates" is an honest answer and usually a cut |
| tier | still, parallax, motion, sung, graphic, footage, code (the tiers of `references/storyboard.md`; `code` is film-code) |
| cost | free, paid seconds at today's dated price, or rights; "on the subscription" for Codex stills |
| research | the `05-research/RESEARCH.md` ids it depends on; a gag without a kept entry is not ready |
| risk | what could make it fail, and how we would know early |

Keep the list short enough to read in one sitting: every treatment item placed or dropped with a reason, and the
song's own landmarks covered. Order it by time on the master.

## 5. Claude's suggestions

The director asked for them: Claude "suggests additional things". They go in their own table, marked
**SUGGESTION**, never mixed into the treatment's items, each with the same fields plus "why this is worth adding".
Good suggestions come from three places: a landmark in the song the treatment did not use (a rest, a stop, a hit);
a research finding that makes a gag specific; a payoff that needs a plant earlier. A suggestion that changes the
story is a question for the director, not a row.

## 6. The director's pick

One message: the shortlist, the suggestions, the research status (counts from `check_research.py`, and what was
dropped), and one question with a default ("Keep all treatment items and suggestions S02, S05? Default: yes").
His answers go into `DECISIONS.md` (root) verbatim and dated; a later answer supersedes, never edits, an earlier one.

## 7. The shot list, then C3

After the pick, Claude writes `06-production/SHOT-LIST.md` in film-project's format
(`film-project/templates/SHOT-LIST.md.tmpl`, with its brief template, `06-production/SHOT-LIST-BRIEF.md`) and runs
film-project's `check_shot_list.py` until it passes. The shortlist's picked rows become shots; every shot carries
its source (`[S]` or `[W]`) for the cut it sits on. Film 7's shot list header is the model: master, hash, format,
counts ("90 shots, 24 setups, 13 marked repeats ... 69 cuts on a measured landmark, 21 editorial"), a sequence map
with the frame at which the audience understands each story beat, measured landmarks, listening checks, timing
departures, then the shot table, the setups and the verification.

The board rules of `references/storyboard.md` (hook, rhythm, holds, tiers) still apply to the shots. A lighter
film may keep the earlier board format (`templates/board.json.tmpl` as `06-production/board.json`,
`scripts/check_board.py`); either way the
cost of every paid shot is on the plan before anything is generated.

Then **C3** (film-director): the shortlist with the pick, the research status and the checked shot list, in one
message, asked as "Notes by shot id? Default: approve." It passes when approved or every note is applied.

## 8. Handoff to the package (gate G3)

Step 3 is done when these exist and pass: `02-treatment/treatment.md` (the approved pass) and any later
`03-review/treatment-vNN.md`, `01-song/SONG.md` with the master block, `03-review/analysis/CUES.md` with tagged
times, `05-research/RESEARCH.md` (`check_research.py` exits 0), `03-review/shortlist.md` with the director's pick
recorded, and `06-production/SHOT-LIST.md` (`check_shot_list.py` exits 0), all approved at C3, and film-project's
`check_layout.py` exits 0. Gate G3 is film-project's; its checker
(`check_gates.py`) reads these files. From here the full-depth package starts: bibles, model book, pages.

## 9. Worked example: film 7

- The concept came from a scored shortlist the director brought from a session with Claude on 29 Nov 2026:
  five concepts scored out of 100, the chosen one at 86, not the top score (94); the reason for each is kept in
  `RESEARCH.md`, "preserved as the original shortlist rather than assigning them new precision".
- The casting question was settled the same way: three options scored on stated weights (emotional clarity,
  visual continuity, production scope), with what earns or costs each its points.
- The treatment went through six passes before the shot list; its target times were replaced by the shot list's.
- The shot-list brief was written as its own file, and a self-contained copy of brief, master, song, treatment,
  research and timing was kept (git-ignored) so the brief could go to another model alone.
