# Switchable captions

## 1. Inputs

Use the [film clock](clocks.md). Each row in [a card](../templates/cards.json.tmpl) becomes a line in
its caption. Use [dialogue](../templates/dialogue.json.tmpl) for speech and significant sounds.

```json
{"fps": 24, "filmFrames": 480, "cues": [
  {"in": 0, "out": 48, "speaker": null, "text": "[Rain on a window]", "note": "recording at film zero"},
  {"in": 240, "out": 330, "speaker": "Interviewer", "text": "When did you first see the house?", "note": "interview at 01:20"}]}
```

- Record evidence in `note`, such as the source timecode, measured level or correlation. Use a null
  speaker for sounds. Write `[Music]` when the instrument is uncertain.
- For each excerpt subtract its source in, divide by playback speed, then add its film start. Round
  onsets up to film frames. Keep speech verbatim, including awkward grammar. A transcript dropped a
  swear word. Check names, numbers and omissions against the final audio and the best source.
- Make one file per language, validating each against its own data. Translations keep the same spans.
  Keep [source labels](credits-and-labels.md) in the picture even with captions off.
- Rebuild after any change to the recording or film length. A 413-frame extension needed new caption
  bounds. End cues with their sound or source, before a silent end screen.

## 2. Build and validate

Run before rendering. Use the variables from film-text section 1. Omit `--cards` for speech alone.
Without dialogue supply `--fps` and `--frames`. Use matching options for both commands.

```bash
vtt="$data/film.en.vtt"
inputs=(--cards "$data/cards.json" --dialogue "$data/dialogue.json" --names text)
bash "$text/text.sh" make_vtt "${inputs[@]}" --out "$vtt"
bash "$text/text.sh" validate_vtt "$vtt" "${inputs[@]}"
```

- The writer splits at all boundaries, placing sounds above speech above sung words. It rejects
  overlapping lyric cards, blank cue lines and `-->` in text, and escapes markup characters.
- Default `--names voice` uses `<v Name>` tags. Names disappeared in a muxed test. Use `--names text` for
  an off-screen voice. Consecutive speakers sounded like one repeated line, so `--speaker-gap 2` shortens
  the earlier cue by two frames on a direct change. Check that short responses survive.
- Validation checks UTF-8 without BOM, LF, bare `WEBVTT` header, numbered blocks, final newline, markup,
  frame stamps, order, bounds and no overlaps. With inputs it compares text, coverage and speaker gaps.
  A one-millisecond change failed. Without inputs, give `--fps N` to check stamps.
- Inspect the reported shortest cue, longest row, line count and fastest reading. Two lines in 12 frames
  passed structural checks. Correct the source and rebuild. Repeat validation on the actual upload copy.

## 3. Overlapping sidecars

The standard writer already combines simultaneous material. Use this branch only for a separate
overlapping source, such as film 3's song, screen speech and `[Source: publisher, item, place, date]`
cue lasting the full real clip. A later cue cut off an earlier one in the MP4 track.

```bash
python3 "$text/flatten_vtt.py" "$vtt" "$scratch/flat.en.vtt"
python3 "$text/flatten_vtt.py" --check "$vtt" "$scratch/flat.en.vtt"
```

Check the source layers separately against their recordings and timecodes. The standard validator
rejects overlaps. The flattening check compares active text in start order at every boundary and
rejects overlap in the flat copy. Film 3's 58 cues became 84 intervals. Mux the flat file only.
Keep the original as the upload sidecar and preview it with the target player. When an exporter also
copies the mux input, record that copy as flat and supply the original separately for upload.

## 4. Mux and switch off

For a temporary MP4 with one picture and audio input file, set `picture` to the approved encode,
`track` to the selected VTT and `tmp` to a **new**, unlinked MP4 in the output directory.

```bash
ffmpeg -n -i "$picture" -i "$track" -map 0:v:0 -map 0:a:0 -map 1:0 -c copy -c:s mov_text \
  -metadata:s:s:0 language=eng -metadata:s:s:0 title=English -disposition:s:0 0 "$tmp"
bash "$text/text.sh" caption_track_off "$tmp"
bash "$text/text.sh" caption_track_off --check "$tmp"
ffprobe -v error -select_streams s -show_entries stream=index,codec_name:stream_tags=language "$tmp"
```

With separate picture, audio and VTT inputs, map `2:0` for captions. Map each additional language
explicitly and check its metadata. In November 2026 FFmpeg n9.1 left the first track enabled despite
the disposition flag. The patch clears bit 0 in each subtitle track header in place. Hard links would
change too. Check that FFprobe actually lists every expected language. The off check alone can pass
with no track. Play with captions off and on before film-conform's safe rename.

## 5. Sidecars and delivery

- Write then rename `11-cut/out/<slug>-cut-vNN-captions.en.vtt` and record its hash with the film.
  In a November 2026 review mpv auto-loaded a matching basename over styled words. The final layout uses
  `13-final/master/out/<slug>.en.vtt` beside a **versioned** film. Check names on delivery.
- For the matching `<slug>.en.srt` use the checked **sidecar** as input, even when the mux used a flat copy.
  Run `ffmpeg -n -i "$vtt" -c:s srt "$srt"`. Compare cue counts, text, names and edge times. Use
  film-finish, “The checks” in `references/master.md`. Test playback when WebVTT styling or overlaps matter.
- One review browser offered no embedded text. Supply the sidecar or a labelled burned-in preview.
  For a captions-only viewing copy disable the lyric and hook layers together (film-graphics section 3).

## 6. Placement

Check lower thirds, source tags and credits with captions on. To try top captions add `--line 8%` to
both writer and validator and `--top 8` to the MP4 patch. The latter sets the track size and top
justification. A player can ignore this, so inspect a frame with both text layers visible.
