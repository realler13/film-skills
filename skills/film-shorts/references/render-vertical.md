# Rendering the vertical (and horizontal) picture

Reframe the picture and reset words, hooks and titles for a phone. Sections 1 to 7 cover Remotion,
8 to 10 cover crops from the approved master, 11 covers real footage and 12 checks the export.
Recheck platform observations from November 2026 before delivery.

## Which route

| Route | Used on | Choose it when |
|---|---|---|
| Remotion compositions, one per Short | film 1 (promo packs 1 and 2, then pack 3 with tips from screen recordings and pack 4) | the film's graphics are Remotion layers that should be redrawn for the tall frame, not cropped |
| ffmpeg windows of the approved 4K master, cards drawn as images | film 4 (32 Shorts), film 5 second pack (22 Shorts) | the delivered picture already carries its graphics; a 9:16 window of 3840x2160 is 1215x2160, more than 1080x1920 |
| The film's own code, rendered tall | film 5 first pack (15 Shorts, a code-made film) | the film is code: render the Short at 1080x1920 from the same scene code |
| `scripts/punch_in.py` (ffmpeg) | Branch C, the director's own recording ([real-footage.md](real-footage.md)) | there is no film picture: ranges of a recording with punch-ins |

## 1. The data

Keep `14-shorts/shorts.json` as the single editable source. If `src/shorts/` uses a different shape,
derive it in the film's `tools/`. Example fragment at 24 fps, with a 78-frame sting and bars every 48 frames.

```json
{"id": "chorus", "bed": [4, 676], "end": "sting", "cover": 0, "frame0": "Singer at the microphone",
 "segments": [
   {"in": 4, "out": 196, "layout": "crop", "keys": [[4, 300], [100, 760], [195, 510]]},
   {"in": 196, "out": 676, "layout": "stack"}
 ]}
```

Map `bed` to the composition's `filmIn` and `filmOut` and `sting.frames` to `endFrames`.
Let sound fade over the final 20 frames and end on a downbeat. Keep any call to action neutral
across channels and about 24 characters.

## 2. Two layouts (Remotion route)

| Layout | What | Use for |
|---|---|---|
| `crop` | a full-height 9:16 window of the plate (405 plate pixels wide of a 1280x720 plate), scaled to fill | people, action, anything that survives losing its sides |
| `stack` | crop each source to fill 1080x960 and stack the two panels | a comparison or two separated faces |

If the opening needs graphics alone, use a full-height code scene (`boot`) under the film’s sound.

Crop keys are `[film frame, window centre x in plate pixels]`. Between two keys the window eases (smoothstep);
before the first and after the last it holds; the centre is clamped so the window never leaves the plate. One key
is a still crop; a key is a point where the window comes to rest.

## 3. Reusing the film's graphics

- Reuse the film's layer components at each panel's scale so later corrections propagate.
- In a **crop**, opaque replacement screens are always drawn (the base film still has the old picture under them).
  Tracked marks are drawn only when the segment asks for them, and then only those whose tracked box is on average
  at least 70% inside the window, each starting on the first frame its box is inside and fading if it leaves.
  Per-segment edits replace a mark's fields for the tall frame (moving a tag that would collide).
- The picture is the base film, reached through a hard link in the public folder (`public/shorts/base.mov`, a link
  to the delivered base in `11-cut/out/` or `13-final/master/out/`). Never write to that path: it rewrites the film.
  To swap the base: `ln NEW public/shorts/base.new.mov && mv public/shorts/base.new.mov public/shorts/base.mov`.

## 4. Words on a tall frame

The same face as the film, re-broken: about 96 px at 1080x1920, at most 14 characters a row and three rows,
centred in the safe area rather than in the frame. Phrase boundaries and accent words come from the film's own
data. A per-segment baseline lifts the words off hands that are playing or sets them under the picture in a
window. `film-text` owns the rules for words.

**Measure every display row** with the face's own metrics before rendering, and refuse a row wider than the safe
width (film 1: 876 px; a 22-character row was 905). After the first look at a pack, display type went up (film 2:
96 to 128 and 160 px) and karaoke that covered lips went back to its normal size. **Look at the still for faces**: a
card set at the top can lie across eyes; move it (to a jacket, a wall) and ship the Short as a new version. A crop
that holds one of two heads is reframed to keep both whole (a wider full-height crop or a stacked pair), never a
letterboxed window (the skill, section 2).

Use the main skill's section 4 for sung lines. Film 5 dropped fragments under 36 frames to avoid a flash.

**Sound off.** Feeds autoplay muted, so the words are burned in and the first frame is the hook. No caption file
is needed for a Short cut from a music film; a talking-head Short decides captions per format (`14-shorts/FORMATS.md`).

## 5. Safe area and length

- Every word, title and call to action stays inside **x 64 to 940, y 240 to 1420** of the 1080x1920 frame: one
  app puts its buttons down the right edge and its title, channel and audio line over the bottom fifth; another
  puts its controls along the bottom (not re-checked 12 Dec 2026: check the apps' overlays before delivery).
  Picture and boxes may run to the edges.
- Use the main skill's section 4 for duration, or the real footage format's `lengthRange`.

## 6. Render, encode, check (Remotion route)

Have the lead run the browser renderer outside any sandboxed worker (such as Codex). Use new names. Set `ID` to the Short id,
`ENTRY` to the composition entry in `src/shorts/`, `WORK` to a scratch folder and `OUT` to the extensionless
`14-shorts/out/<slug>-short-NN-<name>-9x16-vNN` (or `-16x9-vNN`).

```bash
npx --no-install remotion render $ENTRY Promo-$ID "$WORK/promo-$ID.mov" --codec=prores --prores-profile=hq --scale=1 --concurrency=4 --gl=swangle
test -e "$OUT.mp4" && echo "$OUT.mp4 exists: use a new name" || {
  ffmpeg -n -i "$WORK/promo-$ID.mov" -c:v libx264 -profile:v high -preset slow -crf 16 -pix_fmt yuv420p \
    -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
    -bsf:v h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1 \
    -c:a aac -b:a 192k -ar 48000 -ac 2 -movflags +faststart "$OUT.part.mp4" && mv "$OUT.part.mp4" "$OUT.mp4"
}
```

The bitstream filter writes the BT.709 tags even from an untagged source; the output options alone left them
"unknown" (`film-finish/references/master.md`). Check them with ffprobe after the encode.

Each composition is `filmOut - filmIn + endFrames` frames, and its frame 0 is `filmIn`.
Use the shared render lock and cap concurrency per `film-workflows` section 7.

Check stills first, at full size, from one bundle (`film-graphics` `scripts/stills.mjs` OUT 0 207 208 300
--entry=$ENTRY --id=Promo-$ID): the first and last frame of every segment, every cut, frames on the words, every
hook, a bright and a dark picture, the end card's first and last frames, the cover. Film 1's pack was reviewed by
one reader per Short, with a second reader checking each finding before anything was changed.

See [texts.md](texts.md) for the channel links and Related Video setting.

## 7. What stays out

- **A real person's clip on its own.** Film 1 ends on a real public figure's keynote line, shown with a source tag.
  It was kept out of the Shorts: on its own it reads as an endorsement that was never given
  ([real-people.md](real-people.md)).
- Unlabelled generated material: a Short of a documentary carries the same labels as the film (set again inside the
  tall frame's safe area, from the same provenance column).
- Real footage that the film credits keeps its credit in the Short: film 4 showed a guest tape's own lower third
  wherever the set was framed large, kept the news clips' source lines, added a credit chip (artist, title, year)
  where a Short showed a raw clip, and listed every real clip in the description.

## 8. Windows from the 4K master (ffmpeg route)

Films 4 and 5 cut their Shorts with ffmpeg from the approved 4K film (`film-finish`), picture and sound, so the
Short carries exactly the delivered grade and graphics. The builder is one script per pack, kept in `tools/` (never
inside `14-shorts/`), with `--check-only`
(the plan's rules, writes nothing), `--ids`, `--preview` (a 1 fps contact sheet into scratch) and a refusal to
render over a delivered file.

Use these source types in the builder. The plan's `layout` is the crop or stack, independent of the source.

| Type | What | Note |
|---|---|---|
| `film` | a 9:16 window of the 4K master from film frame `src` (default: the segment's own in, so picture and sound stay in sync), centred at x (and y), zoom z, optionally panning to x1 | zoom 1 is full height, 1215x2160. Film 4 stopped the window above its own karaoke band (4K y 1690 to 1790) unless told "full height" |
| `stack` | two crops as in section 2 | "first cut vs final", "generated vs in the film"; corner tags name each picture; no blurred band may show (the skill, section 2) |
| `clip` | any video file from a start second, cropped to fill | earlier cuts, raw takes, a guest tape |
| `still` | an image, cropped to fill with a slow push | stills, sheets, the making-of |
| `sting` | the shared end: the film's closing card with one line | the song keeps playing under it |

- **Cards are drawn as images** in the film's own faces (film 4: Pillow), written to `14-shorts/out/cards/`, and
  overlaid on film frames: a title, a
  label chip, a credit chip under it, a caption box. Every card is held to the floor and stays inside one shot; the
  small corner tags that name a picture across a synced stack are the one exception, and keep them separate from `cards` and time them by eye.
- **A montage piece** a frame or two shorter than its bars may play slightly slower, never under 0.75x (film 5).
- **Window positions are 4K pixels.** Views are estimates until confirmed on stills at full size.
- **Encode targets** (films 4 and 5): 1080x1920 at the film's rate, H.264 high, BT.709 tags, AAC stereo 48 kHz,
  loudness -14 LUFS within 0.75, true peak at or under -1 dBTP, frame count equal to the plan's. The builder measures
  them after the encode and fails the Short when one is off.
- Renders run niced, memory-capped and under the shared render lock.

## 9. Crops that follow the film's cuts

- **A crop that stays in sync with the film follows the film's own cuts**, found by frame difference on the base or
  master film (the shot map misses cuts inside a shot); each cut gets its own centre, two keys one frame apart.
- Film 4's builder counted the film's own cuts inside a synced segment as cuts for the card rule: a card may not
  cross them either.
- **Graphics-only panels stand on a checker**, not on the film's dark, and footage under type is dimmed with the
  ink colour, so no third of the frame reads empty and the dark-region check passes.
- **The published look**: to show the film with its graphics, trim the delivered export; to show the graphics alone,
  lay the alpha overlay on a grey checker.
- **Clips from another film** are copied into the project as received, in `14-shorts/media/` (a missing file fails
  the data check), not linked; the copy conformed to the Short's rate, by repeating frames and never blending, goes
  to `14-shorts/out/`.
- **A text panel quoting a file** is checked word for word against it ([texts.md](texts.md)).

## 10. Two aspects from one edit file

Follow the main skill's section 2. Trim the delivered film for a horizontal excerpt. Place cards in the
lower third clear of faces. For real footage use `h` on individual crop keys for horizontal overrides.

## 11. Real footage

The recording is only read. `scripts/punch_in.py` turns the edit file into two ffmpeg commands (9:16 and 16:9) with
`-n`, so nothing is overwritten; video is cut per zoom key and audio per range, with short fades at each range's
edges only. It refuses a zoom above `punchInMax` and warns when a crop would be upscaled: from 3840x2160 a 9:16
crop is 1215x2160, so a 1080x1920 Short has room for about 12% of punch-in before upscaling; from 1920x1080 the crop
is 607x1080, upscaled 1.78 times before any punch-in. Bleeps and bars for a teaser are a `film-graphics` layer
(`film-graphics/references/bleep-and-bar.md`) laid over the cut.

## 12. Checks on every delivered file

- Frames at full size with enlarged crops of hands, props, cards and the sting before the director sees
  the Short (the contact sheets below are too small for hands).
- `ffprobe`: size, rate, frame count as planned, length in its range; an AAC stereo track as long as the picture
  and audible (measure mean volume with FFmpeg `volumedetect`, above -40 dB in film 4). Check music levels per section 8 or agreed speech targets.
- The dark-region scan on every file (`film-conform` `scripts/black_region_scan.py`; ranges where the film itself is
  dark are named in the plan with a reason): one pack shipped with the picture in the top half and black below, on
  a checking agent's PASS.
- Contact sheets (`14-shorts/out/sheets/`) of the whole Short every second, and every frame around each cut, card and the end; one play with
  sound to hear the fade and every join.
- The lead looks at every sheet and every card before the director sees anything (`film-workflows`).

### Look at frames of the exported file

The sheets and the checks above are made from the encoded `.mp4`, never from the timeline, a Studio preview or the
builder's own stills. What the edit showed and what was encoded can differ (crop, overlay order, a first frame from
a take's start), and only the file is posted. From December 2026; ideas from OpenScreen and MengTo/Skills (MIT) and
onetake's legibility gate, in our own words.

For each Short, from its file `F` into `14-shorts/out/sheets/<id>/` (new names only):

```bash
S=14-shorts/out/sheets/$ID; mkdir -p "$S"   # ID the Short's id, F its file, N a frame number
ffmpeg -n -i "$F" -vf "select=eq(n\,0)" -frames:v 1 "$S/f0000.png"               # frame 0, the cover
ffmpeg -n -i "$F" -vf "select=eq(n\,$N)" -frames:v 1 "$S/f$N.png"                # one card or join frame N
ffmpeg -n -i "$S/f$N.png" -vf "drawbox=x=64:y=240:w=876:h=1180:color=red:t=3" "$S/f$N-safe.png"
ffmpeg -n -i "$S/f$N.png" -vf "scale=390:-1" "$S/f$N-phone.png"                  # phone width
```

Then look at each picture and write the result in `14-shorts/reviews/QC-NN.md`:

| Check | Pass when |
|---|---|
| frame 0 | the character or the card is already there; not black, not a fade, not a half-formed take start |
| safe zone | every word inside the red box on every card frame |
| no letterbox | full height or a stacked pair filling the frame; no blurred or black band (the skill, section 2) |
| legibility | every card can be read on the 390 px copy within its hold; this can fail a card that met the size floor |
| sound | loudness, true peak, not silent, no join over 6 dB (the skill, section 4), measured on this file |

A failure is fixed in the data and rendered as a new version; the file that failed is never edited.
