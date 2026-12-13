# Lyric score and word coverage

## Part 1. The lyric score before the song

Stress on a weak slot or twelve syllables without a breath can cost a wasted take.
This English scorer is adapted from the Claudia kit (MIT, claudia.gallery).
Use film-text section 1 for shell variables. Set `draft` to the current lyric file.

```bash
python3 "$text/lyric_score.py" fetch-dict  # once, if network access is allowed
python3 "$text/lyric_score.py" score "$draft"
python3 "$text/lyric_score.py" score "$draft" --section chorus --grid
python3 "$text/lyric_score.py" line "Hold the line till the morning comes" --mode sung
python3 "$text/lyric_score.py" rewrite-loop "$draft" --line 7 --candidates "$scratch/cand.txt" --rhyme "the partner line"
```

Use `--dict FILE` before the subcommand for an existing CMUdict. Without a dictionary,
the scorer warns and guesses stresses. Treat those scores as provisional.

### The lyric file

The song service's lyrics field, every line as sung, repeats written out. `[Section - description]` headers set the
delivery: the words chant, shout, sung, spoken, rap, whisper, chorus and hook are recognised. Words in
`(parentheses)` are backing voices. `#` lines are comments. A `pron.json` beside the file adds pronunciations in
ARPAbet for names and coinages: `{"word": "W ER1 D"}`.

### The model of a line

1. **Pronunciation**: `pron.json` overrides CMUdict; spaced capitals are letter names ("A I"); digits are read as
   words; anything else is guessed from spelling and flagged.
2. **Prominence** per syllable: lexical stress, function words demoted, the last content word of each phrase
   accented.
3. **Text-setting**: every syllable is put on the 16th-note grid around the estimated bar count (plus a one-beat pickup),
   minimising stress on weak slots, weak syllables on strong beats, and spans far from their natural length.
4. **Groove**: short phrases that end on a stress, no long runs of weak syllables, no long spoken numbers.
5. **Assonance**: each line end's best partner within four lines (rhyme, slant rhyme, shared vowel, consonance),
   and the stressed vowels that echo inside a line or the next.

**SCANSION** is the setting score averaged with groove. **ASSONANCE** is 60 % line ends and 40 % echo. Both are 0
to 100, per section and for the song.

The syllable rates in the model were measured on one take from one song service: about 3.3 syllables a second
spoken, 2.9 sung, 3.0 chanted. Treat the printed seconds and bars as estimates.

### What the lint flags

- Digits: write numbers as words. The tool prints the reading ("2077 = twenty seventy seven").
- An acronym: spell it with spaces ("A G I").
- A symbol in a sung line: write it as a word.
- Brackets inside a line: they may be read aloud.
- Parentheses: sung as backing vocals; one to three words work, a sentence gets sung.
- A homograph: check it is sung the way you mean.
- Generic AI-lyric words (neon, echoes, whispers, shadows, ignite, tapestry, symphony, velvet, electric): cut
  them unless the cliché is the point.
- Rare words (optional `wordfreq` dependency, misheard when sung), and long-note vowels that do not sustain.

### The rewrite loop

`rewrite-loop` ranks rewrites of one line. Lines are counted through the whole file.

1. Give it candidates in a file, one per line, or a command with `--llm-cmd` that reads the prompt on stdin and
   prints candidates.
2. It ranks each: half the setting score and half the groove; minus 4 for each lint warning; minus points for
   every syllable over the delivery's long-line limit and every weak syllable in too long a run; minus for a sung
   line whose long notes fall on vowels that do not sustain; plus a bonus for how the end rings with `--rhyme`'s
   partner line. A spoken line of 7 to 9 syllables is marked down, 10 to 13 fills its two-bar slot.
3. It prints the best twelve. The file route also prints a prompt with the leading three and their problems.
   With a command, use `--prompt` to see it. `--rounds 3`, `--n 6` and `--keep 3` are the defaults with
   `--llm-cmd`.

The rules its prompt gives the rewriter are worth following by hand: original words only; common words and open
vowels on long notes for sung lines; spoken lines as natural sentences of about 10 to 13 syllables ending on a
stressed word; numbers as words; subtract rather than add.

### Worked comparison

One draft went from 72 / 53 to 80 / 66. A weak pre-chorus went from 88 / 15 to 91 / 71.
Finished examples ranged from 75 to 84 and 39 to 66. Revise the named section. Let sung couplets
ring and spoken lines sound natural. Test narration with `line --mode spoken`. Aim for a hook in the
first ten seconds and move references that need a second listen into graphics.

## Part 2. The lyric gate before rendering

Run against the confirmed words and the current [phrases](hooks-and-cards.md). Pass `--fade` if the
layer differs from four frames. Pass `--fps` if cards lack a rate.

```bash
bash "$text/text.sh" lyric_gate --cards "$data/cards.json" --phrases "$data/phrases.json" \
  --hooks "$data/hookCards.json" --verbose
```

### What counts

Sample at `floor(in + clamp((out - in) / 2, 0.03 × fps, 0.12 × fps))` in film frames.
The lower clamp can put a very short word past its midpoint. Inspect those pickups.

1. Match by card and word index in the phrase rows. Verify the actual text at that time, allowing
   punctuation, case and quote differences. A repeated word elsewhere cannot cover this occurrence.
2. The word must have appeared and the phrase must be at least 35% opaque. The tool models the
   later of word and phrase start and the specified fade. It flags duplicate coverage and overlaps.
3. Check the safe area or the bounds of the tracked surface.
4. Check for later layers covering the word and mattes hiding more than 20% of its glyph box.
5. Check reading size in the delivered image.

The script models 1 and 2 from data. Verify 3 to 5 using actual layer geometry and
[check frames](lyric-design.md#9-check-frames). One project reported 338/338 in data and 334/338
on the built layers. Two words had caps below 9 px, one sat under a finger and one needed a data fix.
Check hooks separately. The tool counts them as claimed without inspecting the hook layer.

### Resolve a miss

- Target every intended word. Report coverage, claimed hooks, skipped words and waived misses separately.
  `--skip` omits whole card ids from the count. Use only for agreed exclusions such as an extra ad-lib.
  It does not hide anything in the layer or change the caption file.
- Repair the word clock or layout data. Five short pickups in film 1 finished before their phrases
  arrived, giving 306/311. Try a reviewed `span.in`. If a phrase starts after the sample while the word still
  sounds, this script samples the first phrase frame instead. Film 2 also limited that wait to 0.35 s.
- Use `--waivers "$data/lyric-waivers.json"` with [reviewed exceptions](../templates/lyric-waivers.json.tmpl).
  Record card, zero-based word index, matching text, why, sample frame and evidence in the decision.
  The tool checks the index, text and reason for a timing miss. Missing phrases still fail. An unused
  waiver fails too. Get a director decision on unresolved exceptions.

### Check the rendered words

For custom surfaces expose a function returning visible strings, opacity and rectangles for a frame.
Count type-on from the first character if it starts within one frame of the onset or on the lead.
Count a stamp from its first drawn frame. Check against the cut map, obstacles and duplicate settings.
Store input hashes to catch stale results.

Before export, log what each layer actually shows at the samples. Compare frame, revealed text,
opacity and box with the prediction. The [outline](../templates/LyricLayer.outline.tsx) logs only
phrase id, text, frame and opacity with `lyricLog`. Add per-word geometry for this comparison.
One log missed five of 280 words, including typed text and single letters. Inspect the frames before
calling any mismatch an error. A white word over a white wall can pass both logs.
