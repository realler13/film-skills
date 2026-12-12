# Two checks on sung words: the lyric score and the lyric gate

Two different checks, at opposite ends of a film. Notes from the films sometimes call both "the lyric gate"; here
they have separate names.

| | The lyric score | The lyric gate |
|---|---|---|
| Question | Can these words be sung on a grid, and do the line ends ring? | Is every sung word on screen at the time it is sung? |
| When | Before a song is made, on every lyric draft | Before every render and every export |
| Input | the lyric text | the word clock and what the layers draw |
| Output | two numbers, 0 to 100, and a list of problems per line | `lyrics N/N`, and every miss |
| Tool here | `scripts/lyric_score.py` | `scripts/lyric_gate.mjs` |
| Proves | nothing about how it sounds: make a take | presence and timing, not legibility: look at stills |

## Part 1. The lyric score (before the song)

Source: the Claudia kit's lyric module (adapted from the Claudia kit, MIT, claudia.gallery), shipped unchanged
beside the wrapper. English only: stresses come from CMUdict.

### Why

A song service sets words to a grid whether they fit or not. A stress on a weak slot, a run of twelve syllables
without a breath, a number written in digits or a rare word all come back as a take that sounds wrong, and each
take costs time or credits. The score finds those on paper. The Claudia films' songs were written, scored, rewritten
and then picked by ear; the score never chose a song.

### Commands

```bash
python3 scripts/lyric_score.py fetch-dict                 # once: CMUdict into ~/.cache/claudia-kit/ (needs the network)
python3 scripts/lyric_score.py score 02-treatment/words/lyrics-vNN.md            # every line, per section, and the song
python3 scripts/lyric_score.py score 02-treatment/words/lyrics-vNN.md --section chorus --grid
python3 scripts/lyric_score.py line "Hold the line till the morning comes" --mode sung
python3 scripts/lyric_score.py rewrite-loop 02-treatment/words/lyrics-vNN.md --line 7 --candidates /path/to/scratch/cand.txt --rhyme "the partner line"
```

Without the dictionary every stress is guessed from spelling, the tool says so, and the numbers mean little.

### The lyric file

The song service's lyrics field, every line as sung, repeats written out. `[Section - description]` headers set the
delivery: the words chant, shout, sung, spoken, rap, whisper, chorus and hook are recognised. Words in
`(parentheses)` are backing voices. `#` lines are comments. A `pron.json` beside the file adds pronunciations in
ARPAbet for names and coinages: `{"word": "W ER1 D"}`.

### The model of a line

1. **Pronunciation**: CMUdict, then `pron.json`; spaced capitals are letter names ("A I"); digits are read as
   words; anything else is guessed from spelling and flagged.
2. **Prominence** per syllable: lexical stress, function words demoted, the last content word of each phrase
   accented.
3. **Text-setting**: every syllable is put on the 16th-note grid of one to four bars (plus a one-beat pickup),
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
- Rare words (misheard when sung), and long-note vowels that do not sustain.

### The rewrite loop

`rewrite-loop` ranks rewrites of one line. Lines are counted through the whole file.

1. Give it candidates in a file, one per line, or a command with `--llm-cmd` that reads the prompt on stdin and
   prints candidates.
2. It ranks each: half the setting score and half the groove; minus 4 for each lint warning; minus points for
   every syllable over the delivery's long-line limit and every weak syllable in too long a run; minus for a sung
   line whose long notes fall on vowels that do not sustain; plus a bonus for how the end rings with `--rhyme`'s
   partner line. A spoken line of 7 to 9 syllables is marked down, 10 to 13 fills its two-bar slot.
3. It prints a table of the best twelve and the prompt for the next round, which shows the current best three and
   what the scorer says is wrong with each. `--rounds 3`, `--n 6` and `--keep 3` are the defaults with
   `--llm-cmd`.

The rules its prompt gives the rewriter are worth following by hand: original words only; common words and open
vowels on long notes for sung lines; spoken lines as natural sentences of about 10 to 13 syllables ending on a
stressed word; numbers as words; subtract rather than add.

### What scores to expect (worked examples)

Finished songs from the Claudia films scored between 75 and 84 for scansion and between 39 and 66 for assonance.
One lyric went from 72 / 53 as a test draft to 80 / 66 as recorded; another's pre-chorus went from 88 / 15 to
91 / 71 when the director named that section as weak. Use the numbers to compare drafts of one lyric, not as a pass
mark. "Every sung couplet should ring. Spoken, deadpan lines can stay unrhymed. Scores don't replace hearing it:
make a take."

Other rules from the same notes: every reference lands in one listen (obscure facts go into the graphics, not the
lyric); hook the listener in the first ten seconds; rewrite the sections the director names, not the whole lyric.

A documentary narration is not sung, but `line --mode spoken` is still a fast check for a sentence that will be
read aloud: it flags digits, acronyms and tongue-twisting runs.

## Part 2. The lyric gate (before every render)

Sources: the Claudia toolkit's gate, and film 2 ("Please Approve"), which ran one over its 338 sung words (its
numbers are at the end of this page).

### The rule

For every sung word of the sheet, take its **sample frame**:

```
s = on + clamp((end − on) / 2, 0.03 s, 0.12 s)        frame = floor(s)
```

and check that the word is drawn on that frame. Print `N/N`. Anything less fails the build.

A word passes when all of these hold on its sample frame:

1. A drawn string carries the word. Match drawn words to sung words **by time, not text**, after normalising
   case, quotes and punctuation: a surface that drops a "?" still passes.
2. The string is at **35 % opacity or more**.
3. It is inside the safe area (or inside the tracked surface it is drawn on).
4. No later-painted layer covers it, and no matte (a finger, a hand) hides more than 20 % of its glyph box.
5. It is at reading size.

`scripts/lyric_gate.mjs` checks rules 1 and 2 from data, for the cards and phrases shape. Rules 3 to 5 need the
layers' geometry: film 2's gate modelled every surface from the same constants the layers use. Until a project has
that, rules 3 to 5 are checked by eye on stills, and the gate's report says so.

### Details that matter

- **The cut exception.** A line may wait for the picture's cut before it appears, so no word flashes on the tail
  of the outgoing shot. A first word that is still sounding at that cut is sampled at the cut. Film 2: a word
  whose onset is less than 0.35 s before the cut its line comes in on; nine words took the rule.
- **Typed and written words.** A word that types on counts from its first revealed character, provided its
  stream starts within a frame of its onset (or on its lead). A stamp or seal counts from the first frame of its
  write-on. A whole string counts while it is drawn.
- **The sheet decides.** An ad-lib repeated many times may show once. A held note that glides is not a word.
- **Fix timing in the data.** A mistimed word is fixed in the alignment or the hand-fix file, never in the
  component that draws it.
- **Waivers are reviewed and specific.** One word, one frame, the rule it clears, and the evidence. A waiver that
  clears nothing is an error, so the list cannot rot. `lyric_gate.mjs --waivers` follows this
  (`templates/lyric-waivers.json.tmpl`, kept as `src/vfx/data/lyric-waivers.json`).
- **Promos get their own gate**: in a vertical re-set a word must also lie inside the tall window.

### Two paths

1. **The data path** runs on every check. Each layer exposes a pure function "what strings are on screen at frame
   f, at what opacity, in what box", and the gate calls it. Fast (film 2's ran in about a second), and it names
   the miss: the word, the line, the frame, the nearest drawn string and its opacity.
2. **The render path** runs before export. Render the film at the sample frames with a logging switch on: every
   component that draws a sung string writes `{f, text, opacity, rect}` to the console, the renderer collects the
   lines, and the two lists must agree. "A disagreement is a lead, not a verdict": a log cannot see a word inside
   a picture, or one the camera has cut off. One Claudia film's log found 275 of 280 words; the five it could not
   see were typed as sung or were single letters.

`templates/LyricLayer.outline.tsx` shows the logging switch (`lyricLog`).

### Also checked with it (film 2)

No two lines on screen at once; every line's in and out still obey the timing rules against the current shot map;
each line's slot is still clear of faces and tracked marks on every frame; no string is set twice on the same
frames (once by a surface in the scene and once by the lyric line); the data file is not stale against its inputs
(a hash of every input is stored in the output, and `--check` compares).

### What it does not prove

Legibility. A word can pass the gate over a white wall in white type. That is the job of the check frames: one
still per line over the delivered picture, plus the frames around every word that lives on a surface. See
`lyric-design.md`.

### Worked example: this skill's gate on film 1's data

Film 1 never ran a gate. Run on its data in November 2026 (`--fps 30`, hook cards claimed), `lyric_gate.mjs`
prints `lyrics 306/311`. The five misses are short pickup words ("I", "the") sung a few frames before a cut: their
phrase waits for the cut, by design, and comes on after the word has ended. That is exactly the decision a waiver
records: either the director accepts five late pickups, with stills as evidence, or the phrase is given a hand-set
`span.in` and shows on the outgoing shot. The gate does not choose; it makes sure someone does.

Film 2's numbers, as recorded on 23 November 2026, before its export: 338 words on the sheet, 300 on the quiet
line and 38 on surfaces the story already draws. The gate written with the design, run on the design's data,
counted `lyrics 338/338`. The gate then built in the project applies all five rules to the built layers, and on
its first run printed `lyrics 334/338`: two words on a phone in the picture were under reading size (cap heights
of 8.6 and 8.9 px), one was under a finger's matte, and one waited for a data fix. With two pending fixes applied
it printed 336, the two small words left for the director as a limit of the picture. The two gates agreed on all
300 quiet words, and on six misses in a copy with two lines deliberately cut short. The lesson: a gate that
checks only presence and opacity (rules 1 and 2) passes words nobody can read; rules 3 to 5 need the layers'
geometry or a person looking at stills.
