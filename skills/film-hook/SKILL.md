---
name: film-hook
description: "Diagnose a flat song, compare vocal lift with a reference, or rewrite a weak chorus. Check the lyric and Suno request, propose three directions and help the director test the first 45 seconds."
---

# Rescue a song

## 1. Start with the complaint

For a new song start at `film-ideation` §0. Here, quote the director's complaint and what must stay.
If the premise is unclear, test the concept first. If only one line fails, rewrite that line.
For a comparison alone, stop after diagnosis. A good fallback once measured among the flattest.
Keep it until the director prefers a new take.

Work from the film root. Set `SKILLS` to the directory containing the skills and
`HOOK="$SKILLS/film-hook"`. `hook_lint.py` and `hook_panel.py` need only python3. `vocal_profile.py` needs
Python 3.12 or 3.13 with NumPy, librosa and Matplotlib (`uv run` reads its header) and ffmpeg for MP3s; stems are
separated as in `film-takes` §5. Where there is no shell, read the scripts as reference and apply the rules by hand. Use `01-song/reviews/` for the records below. Start each with the
recommendation and the decision needed. Log dated answers in the film's `DECISIONS.md`.

## 2. Gather evidence

Read the lyrics, exact requests, service analysis and listening notes. Label service estimates [S],
local measurements [W] and listening judgments by listener. Never claim to hear a chart.
Use only audio already available locally for comparison. For new takes follow §7.

## 3. Measure if possible

Follow `references/measure.md` §§2-8 for stems, matched spans, the seven-semitone test and traps.
Inspect `compare.png` before drawing conclusions. With no usable stem, mark lift unknown and
continue with the words and listening notes. A whole-song range once made the flat take look better.

## 4. Check the exact request

Give each of `## Style`, `## Exclude styles` and `## Lyrics` its own fenced block.
For a brief with plain paragraphs use `--style`, `--exclude` and `--lyrics` with separate text files.

```bash
python3 "$HOOK/scripts/hook_lint.py" --request "$BRIEF" --title "$TITLE"
```

Repeat `--request` for several files. Use `--json` for a comparison and `--strict` to fail on warnings.
Fix failures and explain retained warnings. The default 1000-character style budget belongs to
the 4 Dec 2026 panel. Check the live form separately. Read each line using
`references/hook-craft.md` §§2-4. A prompt can request a flat delivery while its exclude list bans the answer.

## 5. Give the diagnosis first

Compare the title, answer, melody and entry with an earlier success and the character's songs
(`references/hook-craft.md` §1). Fill `templates/hook-diagnosis.md` as `HOOK-DIAGNOSIS-rNN.md`
with up to five evidenced causes. State what works and what the evidence cannot establish.

## 6. Rethink when the director agrees

Use `references/panel.md` for the two panels, including the single-agent route. Save the synthesis
from `templates/directions.md` as `HOOK-DIRECTIONS-rNN.md`. Verify each final request with §4,
check the lyric score in `film-text` §2 and follow `film-ideation` §§1-2 for facts, C1 approval and the brief (`templates/suno-brief.md`).
A panel score measures the draft. It cannot tell how the title will sound.

## 7. Test the first 45 seconds

Use `templates/cheap-test.md` as `HOOK-TEST-rNN.md` for the cost, approvals, four listening
questions and fallback. Follow `film-director` §4 and `film-director/references/spending.md`
(“Studio holds”) before any job. The 4 Dec 2026 plan assumed about
10 credits per request, 30 for three. These historical estimates cannot authorize a job.

Use `film-ideation` §2 for text-only Suno requests, iframe listening and C2. A direction is a full song
from a plain-text request: no Extend and no Cover of a fragment (the director, 4 Dec 2026). Download only
the picked WAV (studio route checked 12 Dec 2026).
Suno can change words on the same take. Compare the embeds before and after the edit.
Profile the approved pick if useful, then repeat timing checks on the final master after any change.
Check the film with `film-project/scripts/check_layout.py` before handoff.
