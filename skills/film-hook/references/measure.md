# Measuring a song against a hit

The detail behind SKILL.md sections 2 and 3: getting the audio, the vocal stem, the profile, and how to read it.
Worked example throughout: the rescue of film 8's song on 4 Dec 2026, three flat takes measured against film 2
("Please Approve"), the director's most-viewed film that day.

## 1. What the measurement is for

Use it to explain the director's listening verdict on recordings already in the project.
It never picks a song. On 4 Dec 2026 the director heard the round 2 and round 3 takes and said "it's boring. it's
not catchy, it does not hook you up"; the measurement then showed why (the chorus sat in the verse's band) and
gave the new directions a target (a chorus at least 7 semitones above the verse). The take he liked best as a
fallback measured among the flattest. It stayed the fallback, because he liked it.

## 2. Audio already on hand

Use the approved master or existing local auditions. A reference hit is read from its own project, never copied
into a skill. A historical service download cost about
1 credit per file on 4 Dec 2026. The public link to a private take returned a 403 and a 146-byte
XML error named as audio. Keep private links out of reports. The profiler rejects files below
10 kB and responses starting with `<` or `{`. Check duration and playback too.

## 3. The vocal stem

Follow `film-takes` §5 for separation and the silence check. Use the same method for the
reference and the comparison. A stem separated from an MP3 is good enough for a pitch profile; lip sync
needs the stem of the approved master (`film-takes` §5).
Example with local input and an unused output directory, from the film root.

```bash
MEM_MAX=8G bash "$SKILLS/film-takes/scripts/separate_stems.sh" "$PICK_WAV" "$STEMS"
```

## 4. Matched spans

Use the first sung verse after any intro up to the pre-chorus and the first full chorus.
The aligned title [S] marked the chorus at 0:48.3 in one take. A cold open also sings the title,
so check the structure. Record whether spans came from alignment, listening or the chart.
Repeated labels pool frames. Call later spans `chorus2` to keep the first lift comparable.

## 5. Run the profile

Use the script’s Python 3.12 or 3.13 environment with NumPy, librosa and Matplotlib (`uv run "$HOOK/scripts/vocal_profile.py"`
reads the header; plain `python3` must already have them).
Set the vocal variables to the stem files
and the mix variables to the corresponding songs. Replace these example spans.

```bash
python3 "$HOOK/scripts/vocal_profile.py" \
  "Ref=$REF_VOCAL,$REF_MIX" "Pick=$PICK_VOCAL,$PICK_WAV" \
  --spans "Ref=verse:11-34,chorus:35.7-52" --spans "Pick=verse:10-40,chorus:48.3-60" --tempo
```

- The reference goes first; every chart shares one pitch scale so bands can be compared by eye.
- Output: a new folder `01-song/out/vocal-profile-YYYYMMDD-HHMM/` with `profiles.json`, `compare.png` and one
  PNG per song, plus a Markdown table on stdout for the diagnosis. It never writes into a folder that has files.
- About 20 s for four songs of about three minutes on a 10-core machine [W, 4 Dec 2026]. Run it under a memory cap.
- A low male lead needs `--fmin 70`.

## 6. Reading the chart

Look at `compare.png` before quoting any number. Each row is one song: red dots are sung pitch (MIDI; 60 is
middle C, 12 is an octave), blue is the verse span with its median line, orange the chorus span with its median,
yellow the five longest holds.

| Look for | A hook that lifts (film 2) | A flat take (film 8, rounds 2 and 3) |
|---|---|---|
| Verse band | dots around MIDI 57 to 62 | dots around 55 to 63 |
| Chorus band | dots around 67 to 72, clearly above the verse | the same band as the verse |
| Lift (orange median minus blue) | +8.7 st | -3.4, +0.5, +0.5 st |
| Band spread (5-s window medians) | 9.7 st | 3.6, 3.9, 6.6 st |
| Longest holds | 1.1 to 1.25 s, high (B4, F#4), above the verse band | as long or longer (1.4 to 3.2 s) but low (G3, A3), under the verse band; round 3 take 1's longest is in its outro |
| Voice in | 4.6 s | 6.4 s, 0.2 s (a spoken intro line), 6.8 s |

Also read: where the first voice comes in (`first_voice_s`: the hook should be sung by 0:10, and a spoken line at
0:00 counts as the voice, not as the hook); whether the last chorus climbs (film 8 round 3 take 2 climbed only in
its final chorus, at about 150 s); the strongest pitch class of the mix in the first and last third (a hint at the
key and at a key change; Suno's own key estimate is [S]).

## 7. The pass mark

**Chorus median at least 7 semitones above the verse median**, on first-verse and first-chorus spans. It came from
film 2: about 10 semitones by eye on the chart on 4 Dec 2026, +8.7 when measured on spans. A take under the mark is
not rejected by the number alone: the director's ear decides. A take over it that fails the four listening
questions (templates/cheap-test.md) is out.

## 8. Numbers that mislead

- **The whole-song range.** Stray dots (octave errors at MIDI 80 and above, synth bleed in the stem, a spoken line)
  inflate it. Film 8 round 3 take 2, a flat take, measured 19.3 semitones against film 2's 17.2.
- **The 20-second window ranges.** One stray dot in a window gives 26 to 30 semitones. Read the window medians.
- **librosa's tempo.** Its beat tracker at 22050 Hz and hop 512 can only return 60 x 22050 / 512 / n BPM: 129.2,
  123.0, 117.5, 112.3 and so on. On 4 Dec 2026 all four songs came back as 129.2, film 2 included, whose project
  measured about 126 BPM; Suno's analysis of the round 3 takes said 128.6 and 129.1 [S]. Use a tempo the project
  measured (`film-text/scripts/analyze_audio.py`, or the service's beat grid [S]) over this one.
- **Movement and distinct notes** barely differed between the hit and the flat takes (9.1 against 6.5 to 9.3
  semitones a second; 9 to 11 notes). They are printed, not judged.

## 9. The 4 Dec 2026 numbers

First verse and first chorus spans (film 2: verse 11 to 34 s, chorus 35.7 to 52 s; film 8 round 2 take 2: 8 to
38 and 45.6 to 58; round 3 takes: 10 to 40 and about 48.3 to 60), measured on Demucs vocal stems [W]:

| Song | Verse median | Chorus median | Lift | Band spread | Range | librosa tempo |
|---|---|---|---|---|---|---|
| Film 2 (reference) | C4 (60.0) | A4 (68.7) | +8.7 | 9.7 | 17.2 | 129.2 (project: about 126) |
| Film 8 round 2 take 2 (the fallback) | C4 (59.6) | G#3 (56.2) | -3.4 | 3.6 | 9.9 | 129.2 |
| Film 8 round 3 take 1 | C4 (59.9) | C4 (60.4) | +0.5 | 3.9 | 15.5 | 129.2 |
| Film 8 round 3 take 2 | D4 (62.0) | D4 (62.5) | +0.5 | 6.6 | 19.3 | 129.2 |

The spans were read from Suno's aligned first-chorus times [S] and the chart. The first measurement that night
used whole-song ranges and 20-second windows (an earlier version of the script); the lift and the band spread
were added when this skill was written, and the table above is the re-run.
