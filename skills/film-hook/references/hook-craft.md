# Hook craft: what hooks, what kills a hook, and the line-by-line read

The detail behind SKILL.md sections 4 and 5. The rules come from the study of 4 Dec 2026: the Claudia canon
songs (adapted from the Claudia kit, MIT, claudia.gallery), the director's own films 1 to 6, and film 8's three
flat rounds. Read the canon songs in the installed `claudia` skill (`references/song.md`, `references/canon.md`),
each film's `prompts-suno.md` there too. Each rule names the case that taught it. They are a checklist for writers
and judges, not a formula: a song can break one and still hook, and the director's ear decides.

## Contents

1. Seven rules
2. What killed film 8's hook
3. The line-by-line read
4. Words in a request that measured flat
5. Style fields that worked

## 1. Seven rules

1. **The hook is sung in the first 10 seconds.** WHITEPILL opens on its chorus, AIRPLANE MODE on "Bing-bong!",
   FABLE on "Mirror, mirror". AIRPLANE MODE's first song was sent back by the character's author: "The first 9
   secs I don't like in the vid - like the opening is not catchy at all." Film 2 reaches its chorus at 0:35.7 and
   film 3 at 0:30.5; film 8's round 3 takes reached the title at 0:48 [S], after a spoken intro, eight verse lines
   and a pre-chorus (78 words). The directions of 4 Dec put the title inside the first 5 seconds.
2. **The hook is short, and in people's mouths already.** Canon hooks are 4 to 8 syllables of things people say
   ("It's so over / We're so back", "Go touch the grass": "a phrase the audience already says", BLISS's notes).
   The director's are 2 to 4 syllables with air after them: "Please approve" (film 2), "Five percent. Still
   mine." (film 3), "Omarchy!" (film 1). Film 8's title is an eight-syllable sentence, "We need to get post-quantum
   now", whose first four syllables are filler; when the title must stay long, give it room (a half-time vocal
   over fast drums) and add a short shout tag after it ("Post! Quantum! Now!").
3. **Something answers inside the chorus.** Film 2 answers with "(Approved.)", film 1 with a question and its
   answer; films 5 and 6 trade shouts; ESCAPE VELOCITY and CLODYSSEY have crowd answers, FABLE a group that asks,
   DOWNFORCE "down, force". Film 8 left two empty bars after the chorus and its exclude list banned "backing
   singers, crowd singing, gang shouts, chant, second singer": everything that could have answered.
4. **Low verse, high chorus.** Film 2's verse sits around MIDI 60 and its chorus around 68.7 (+8.7 semitones).
   Film 8's chorus sat in the verse's band in all three measured takes. The canon adds minor verse to major chorus
   and a key change for the last chorus. Pass mark: `references/measure.md` section 7.
5. **The chorus words barely change; the pre-chorus repeats verbatim.** Film 3 uses the same two chorus lines
   every time and repeats its pre-chorus three times; the canon flips one word in the last chorus. Film 8's third
   chorus line changed every time and argued ("Not 'soon.' Not 'sure.'"), and its pre-chorus appeared once.
6. **One signature sound that is not the voice.** A chime (AIRPLANE MODE), a music box on the hook (FABLE), a
   singing-monk synth voice (THE CAKE IS NOT A LIE); the 4 Dec directions chose an alarm-clock beep, a rave piano
   riff and a talkbox. It doubles as the joke or the device when it can.
7. **The genre is new each film and named concretely; the voice is free.** The canon lists ten different voices
   (`canon.md`, "Voice and manner"); AIRPLANE MODE's author asked "don't condition it on the Claudia voice ... I
   don't love the deadpan". The director said on 4 Dec: "I don't need the same voice, we can experiment here." Keep
   a clean lead for lip sync (`film-takes`), no artist names in the style, and no device reused from an earlier film
   of the same character.

## 2. What killed film 8's hook

From the diagnosis of 4 Dec 2026, each with its evidence:

| Cause | Evidence |
|---|---|
| The prompts asked for a flat song | round 1 and 2 styles: "a real three-note melody", "on one low note, flat and deadpan", "clipped two-bar phrases"; round 3 still asked "NOW settles lower". No round asked for the chorus to sit above the verse. |
| A long title with nothing answering it | eight syllables, sung three times in four lines, no reply, no rest, no second tune |
| A held note that never came | "hold NOW a full bar" (about 1.9 s) asked in rounds 1 to 3; the first "now" came back at 0.24 to 0.37 s in all four full takes [S] |
| The hook came late | 0:45.6 to 0:51.8 in the four full takes [S] |
| A hole where the second hook should be | "Now. Now.", two empty bars and a reply all four full takes spoke instead of sang |
| Verses that explain | "Your bank. Your doctor. A text to your ex." stops every two words; verse 2 paraphrases the news ("That's the review", "That's a quote"); 293 words |
| A style that opens on adjectives | "Driving dark synth-pop single", where canon styles name a concrete, odd pairing |

Tempo was not the fault: Suno measured the round 3 takes at 128.6 and 129.1 BPM [S], inside the range of the
director's hits.

## 3. The line-by-line read

Read the lyric and the request together, one line at a time, and write what each line does for the hook. Run
`scripts/hook_lint.py` first; it finds the mechanical faults, then read for the rest:

- **The title**: syllables and stresses; filler before the first strong word; how many times it is sung; the time
  of the first title line [S]; whether the singer can hold its last vowel.
- **The answer**: which line answers the title inside the chorus, and who sings it. Lines in parentheses usually
  come back as backing vocals in the lead's own voice (4 Dec 2026); write so that still works.
- **The second tune**: does the chorus have a line with its own shape, or only the title again?
- **The post-chorus**: a shout tag, a wordless hook over the riff, a trade; or a hole.
- **The verses**: does each line show a thing (an action, an object), or explain? Is it on a tune or stopped every
  two words? Four lines are usually enough.
- **The pre-chorus**: the same lines every time? A stop before the chorus halts the song (film 8's "Install ...
  now?" was cut for that, and BLISS and AERO had already used the device).
- **Facts sung**: only from the verified list (`film-ideation`, `05-research/RESEARCH.md`); no counts that may
  change; no names a listener must know.
- **The style**: genre and the signature sound first, concrete; the voice and how the verse and chorus differ; the
  answer; when the vocal starts; the ending. Under 1000 characters (626 to 666 on 4 Dec; the cap the panel was
  given, Suno's own limit not recorded). No artist names. No syllable-by-syllable directions or durations: rounds
  1 to 3 spelled out "POST" and "QUAN-tum", asked for a full bar on "now" and got 0.24 to 0.37 s. The 4 Dec
  directions also left out quoted lyric words; that is untested, and film 7's picked style named lyric words
  (`film-ideation` `references/sound-stage.md` section 5).
- **The exclude list**: does it ban the answer, the harmonies or the crowd the hook needs?
- **The tags**: short. A long bracketed tag risks being sung; the round 1 to 3 chorus tags ran 15 to 19 words.
- **Words Suno may split**: "Post! Quan! Tum! Now!" was respelled "Post! Quantum! Now!" so the word stays whole.

## 4. Words in a request that measured flat

In the style or a tag of a request whose takes measured flat on 4 Dec 2026: "deadpan", "flat", "one low note",
"three-note", "clipped", "dry", "spoken", "whispered", "chant" (round 3's "not a three-note chant" still carried
the words). In the exclude list: "backing singers", "crowd singing", "gang shouts", "choir", "chant", "second
singer", "melismatic runs". Round 3 removed "melismatic runs" and "backing singers" and asked for "a singable
melody with a wide range"; its takes still measured flat (+0.5 semitones), with the lyric, the late title and
most of the banned answers unchanged. Tuning the words in the style and tags did not move the lift; the conclusion
that night was to rewrite the song, which had not been tested when this was written.

The 4 Dec directions moved "deadpan" and "monotone" into the exclude list and asked plainly for what was wanted:
"verses sung lower on a bouncing tune, chorus belted an octave higher", "fully sung, every word easy to hear",
"vocals start within five seconds".

## 5. Style fields that worked

The three directions of 4 Dec 2026 share one shape (each 626 to 666 characters):

1. Era and genre with tempo, then the drums and bass (one line).
2. Minor-key verses, major-key chorus.
3. The signature sound, where it is heard.
4. The lead: kind of voice, "fully sung, every word easy to hear", verses lower, chorus an octave higher, the
   last word held.
5. Who answers, in the gaps of the chorus, and what (a taunt, one word, a talkbox).
6. "Vocals start within five seconds."
7. The bridge and the last chorus (half-time, then a whole step up).
8. The ending ("Ends on a dead stop.").

Whether these directions hook is for the cheap test and the director's ear; when this was written, none had been
generated.
