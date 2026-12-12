# Measuring a song against a hit

The detail behind SKILL.md sections 2 and 3: getting the audio, the vocal stem, the profile, and how to read it.
Worked example throughout: the rescue of film 8's song on 4 Dec 2026, three flat takes measured against film 2
("Please Approve"), the director's most-viewed film that day.

## Contents

1. What the measurement is for
2. Getting the audio
3. The vocal stem
4. Spans: where the verse and the chorus are
5. Running the profile
6. Reading the chart
7. The pass mark
8. Numbers that mislead
9. The 4 Dec 2026 numbers

## 1. What the measurement is for

It explains a verdict the director already gave by ear, and it screens takes before he spends an hour listening.
It never picks a song. On 4 Dec 2026 the director heard the round 2 and round 3 takes and said "it's boring. it's
not catchy, it does not hook you up"; the measurement then showed why (the chorus sat in the verse's band) and
gave the new directions a target (a chorus at least 7 semitones above the verse). The take he liked best as a
fallback measured among the flattest. It stayed the fallback, because he liked it.

## 2. Getting the audio

| Source | How | Cost |
|---|---|---|
| The director's download | he saves the take into `01-song/media/` as for the ear pick (`film-ideation`) | none |
| The song service's MCP | Claude downloads into `01-song/auditions/media/`, unchanged, named as delivered | about 1 credit per file on 4 Dec 2026 (re-check) |
| The public CDN link of a private song | does not work | refused with 403 on 4 Dec 2026 |
| A reference hit | the hit's own vocal stem in its project, read only; or its earlier `profiles.json` | none |

- **Ask before any credit**: "Download N takes through the MCP to measure them, about N credits? Default: no."
  Record the answer verbatim and dated in `DECISIONS.md`. Silence never approves.
- **Check that a download is audio.** On 4 Dec 2026 the refused CDN request left a 146-byte XML error saved as
  `.mp3`. `scripts/vocal_profile.py` refuses a file under 10 kB or one that starts with `<` or `{`.
- The MCP's tool names and parameters are not recorded here;
  `film-ideation`'s `references/sound-stage.md` section 6 says how to find them.
- Never write into `01-song/media/` (the director's folder) and never re-encode a file. Song ids stay in the
  project, never in a skill file.

## 3. The vocal stem

Use `film-takes/scripts/separate_stems.sh` (Demucs htdemucs, two stems, a torch pin, a silence check):

```bash
MEM_MAX=8G film-takes/scripts/separate_stems.sh 01-song/auditions/media/<take>.mp3 01-song/out/stems/demucs-YYYYMMDD
```

- On 4 Dec 2026 the stems were made on the CPU with `uv run --with demucs --with torch --with torchaudio python -m
  demucs --two-stems=vocals -n htdemucs`, under `systemd-run` with a `MemoryMax` cap; the log shows 1 min 40 s
  for a 181-second take and 1 min 54 s for a 187-second one [W]. The script does the same and adds the level check.
- A stem made from an MP3 is good enough for a pitch profile. Lip sync needs the master's stem (`film-takes`).
- The reference needs a stem made the same way. Film 2's came from its own project, made earlier with Demucs.

## 4. Spans: where the verse and the chorus are

The lift needs to know which seconds are verse and which are chorus.

- Take the first title line's time from the song service's aligned lyrics [S] (film 8 round 3: 0:48.2 and 0:48.3);
  the chorus span runs from there for about 12 s (four title lines).
- The verse span is the first verse, after any spoken intro, up to the pre-chorus.
- Use the first verse and the first chorus for every song in the comparison, the reference included, so the
  spans are alike. Later choruses can be added as more `chorus:` spans of the same song.
- Spans read from a chart or by ear are fine; say so in the diagnosis.

## 5. Running the profile

```bash
uv run --script scripts/vocal_profile.py \
  "Film 2=<ref>/vocals.wav,<ref>/mix.wav" \
  "R3 take 1=01-song/out/stems/demucs-YYYYMMDD/htdemucs/<take1>/vocals.wav,01-song/auditions/media/<take1>.mp3" \
  --spans "Film 2=verse:11-34,chorus:35.7-52" --spans "R3 take 1=verse:10-40,chorus:48.3-60" --tempo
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
questions (SKILL.md section 7) is out.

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
