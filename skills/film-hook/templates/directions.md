# {{SONG_TITLE}}: three directions to try

<!-- Saved as 01-song/reviews/HOOK-DIRECTIONS-r{{NN}}.md, the synthesis of the panel (references/panel.md).
     Each direction's request is also written as 01-song/tasks/suno-brief-r{{R}}-<key>.md, in the shape of
     film-ideation's templates/suno-brief.md, but with the lyric, the style and the exclude list each in a fenced
     block under its own heading ("## Lyrics", "## Style", "## Exclude styles") so scripts/hook_lint.py --request
     can read it; it is run through hook_lint.py before the director sees it. -->

{{DATE}}. Nothing was generated or spent. The lyrics below have not been sung. Timings are bar-count estimates.

## 1. Why the current song does not hook

Five bullets from `HOOK-DIAGNOSIS-r{{NN}}.md`, each with its evidence.

## 2. What the canon songs and the director's hits teach

Five bullets, hooks quoted exactly.

## 3. Three directions

Changes made to all three (from the critics' points): {{list}}.

### Direction {{N}}: {{TITLE}} ({{subtitle}})

{{Merged from / refined from}} {{draft}} (scored {{X}} of {{MAX}}).

**One line.** {{genre, voice, the answer, the joke, in one sentence}}

**Why it hooks.**
- {{the answer to the title, and who sings it}}
- {{the chorus's second tune}}
- {{the signature sound}}
- {{why the genre is new for this character}}
- Counts by script (`hook_lint.py`): {{words sung}}, title {{N}} times, {{lines}} lines, distinct line share {{S}}.

**First 30 seconds** ({{BPM}} BPM, one bar is {{s}} s). {{0:00 ... 0:04 title ... 0:11 verse ... first chorus at
0:NN}}. Whole song about {{m:ss}} on paper.

**Lyric**

```text
[Intro | {{short}}]

[Hook | {{short}}]
{{title}}
({{answer}})
...
[End]
```

**Suno style** ({{N}} characters, at most 1000)

```text
{{era and genre, BPM, drums and bass. Minor-key verses, major-key chorus. The signature sound. The lead: voice,
fully sung, every word easy to hear, verses lower, chorus an octave higher, last word held. Who answers, in the
gaps. Vocals start within five seconds. Bridge, last chorus up. The ending.}}
```

**Exclude**

```text
{{genres to stay away from, flat words (spoken word, monotone, deadpan, whisper singing), long intro, fade out}}
```

**Voices.** {{the lead, the answer, what happens if Suno sings the answer in the lead's own voice}}

**Main risks.** {{tempo halved, a word swallowed, the answer louder than the title, too near an earlier film}}

## 4. Recommendation and cheap test

**Send Direction {{N}} first**, because {{reason}}. Then {{order}}.

The test, per `templates/cheap-test.md`: one request per direction, two takes, about {{credits}} each (rate from
`DECISIONS.md`, {{date}}); the first 45 seconds by ear with four questions; reject on the first no; measure the
survivors (pass mark 7 semitones of lift). {{The fallback take}} stays the fallback until one beats it by ear.

Credit: {{the character's credit line, where the character appears}}.
