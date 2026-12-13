# The cut, and pickups that re-encode only what changed

## The cut from plates (`scripts/render_cut.py`)

Adapted from film 2's picture-cut script, with film 1's exact join.

1. **Validate first.** Shot ids are unique; the first shot starts at 0; starts rise; any `endFrame` agrees with
   the next start; every plate decodes to its shot's length at the film's size and rate; the sound is within one
   frame of the picture's length. Any fault stops the run with the whole list. `--check` ends here.
2. **Encode each shot on its own**: x264 preset fast, CRF 15, no B-frames, BT.709 tags, a fixed time scale.
   Shots encode in parallel (`--jobs`, default 3) and each one's frame count is checked.
3. **Fade on the film's clock.** For a shot that reaches into the fade, the shot's timestamps are moved to its
   place in the film, the fade is applied in film time, and the timestamps are moved back. A fade that spans
   three shots is then one continuous fade. `--fade-out A:B` in film frames; `--fade-color` for a fade to
   something other than black (film 1 faded to a very dark blue, `#090a10`).
4. **Join without re-encoding** through the concat demuxer, then stamp frame N at exactly N/fps (the demuxer
   rounds each boundary to microseconds; `references/clocks.md`).
5. **Add the sound in a second pass**: picture copied, sound encoded to AAC (320k by default), an optional caption file
   attached as a track that is off by default. The claudia.gallery method records the reason for the second
   pass: muxing the song during the picture encode once lost the last two seconds.
6. **Check the result**: one picture stream of the right size and format, the right time base, every packet
   timestamp on the clock, one sound stream, any requested caption track present and off.
7. **Publish by rename** and write the cut record (`--record 11-cut/cut-vNN.json` in the folder standard, otherwise
   `NAME-cut.json` beside the film). An existing name is refused.

Film 2's script also did three project-specific things that are deliberately left out: it wrote a clean review
copy under a fixed name, hard-linked plates into the graphics renderer's folder, and rewrote a still-to-plate
map for that renderer. If your project needs them, do them in a separate step that also writes beside and
renames; and remember that a fixed name is a trap (`references/safe-writes.md`).

### The still fallback

Early in a film most shots have a still and no take. Film 2's cut played a shot's still with a slow push
(zoom 1 to 1.025 over the shot) so the director could watch the whole film in time with the sound from day one.

- The push is oversampled: the still is scaled to three times the film size, cropped, converted to 4:4:4, and
  `zoompan` renders at film size. Without that, a very slow move steps in whole pixels.
- `render_cut.py` only does this with `--stills DIR`. The still is the row's `still` field or
  `--still-name '{id}.png'`; the push is the row's `zoomStart` and `zoomEnd` or `--still-zoom 1:1.025`.
- Every fallback is listed in the run's output and marked `still-move` in the cut record. A cut with fallbacks
  is a working cut. Before a final export, each one is either a deliberate choice (a photograph moved in code,
  a short insert with no living person) or replaced by a plate.
- A deliberate code move is better made as its own clip and conformed like a take, so the selects file records
  it (film-motion section 3). Film 2 replaced a shot the video model failed three times with an 18-frame push made
  that way.

### Opener, closing clip, sound that is longer than the song

Film 1 was opener + 53 plates + closing clip, with a soundtrack on the film clock (song from frame 57) and a
song file on the song clock. The simplest way to get the same result with these tools: make the opener and
the closing clip rows of the shots file with their own plates, and build one soundtrack file as long as the
film. Then there is one clock.

## Pickups: replace ranges, copy the rest (film 1)

When a long film is approved and three shots change, re-encoding everything changes every frame slightly and
makes "the unchanged shots are identical" false. Film 1's R4 was made from R3 by a pickups script that
re-encoded only the listed film-frame intervals.

How it worked (described from that script; it is specific to that film and is not shipped here):

1. **The master must be built for it.** Every section encoded with no B-frames (`-bf 0`), so decode order is
   display order; a closed GOP starting at every shot; one packet per frame on an exact clock (time base
   1/90000, packet N at N*3000 for 30 fps). The script refused any master that was not: a wrong time base,
   B-frames, a packet count other than the film's, or a packet off the clock.
2. **Read the keyframes** of the master from its packet flags.
3. **Widen each requested interval to the next keyframe.** A decoder can only restart at a keyframe, so a
   change that ends mid-GOP is extended to where the master next has one; overlapping intervals merge.
4. **Build batches**: `original` ranges are copied packet for packet from the master (`-c:v copy`, an exact
   number of frames); `pickup` ranges are conformed again from the current plates with the same per-shot recipe
   as the full render (the fade and, in that film, the guide captions included).
5. **Join** the batches with the concat demuxer and re-stamp the packet clock.
6. **Mux the master's sound** by copying its packets: the approved sound is not encoded again.
7. **Validate, then rename into place** under a new name.

What to take from it:

- Decide early whether you will want pickups, because the first full render must already be encoded that way.
  `render_cut.py` encodes every shot with no B-frames and a keyframe at its first frame, and stamps an exact
  clock, so its output has the shape a pickups step needs.
- Reject B-frames for this method. One native Remotion render had them, so decode order differed from display order.
- Intervals are film frames, half-open. Film 1 kept them in a small JSON list next to the revision, which is
  also the record of what changed between R3 and R4.
- After a pickup, prove it: the video packets outside the widened intervals are byte-identical to the
  master's, and the sound packets are identical everywhere.

### A simpler pickup for short films

For a film of a few minutes, re-render the whole cut with `render_cut.py` under a new name. Its per-shot
encodes are deterministic for the same inputs and ffmpeg build (in a test here, two renders of the same plates
decoded to identical frames in every unchanged shot), so the "unchanged shots are identical" check still holds.
Pickups by packet copy earn their complexity on long films, slow renders, or when sound packets must not change.

### Changing the ending without touching the body (film 1)

Film 1's later cuts end on a different closing clip. The body was not rebuilt: a script wrote a new base film
whose frames before the closing clip were copied packet for packet (the base was ProRes, which is intra-only,
so any frame is a legal cut point), then appended the new clip, with the soundtrack rebuilt by the approved
film's own recipe so its sound packets matched up to the change. A JSON record says which seconds of which
source, black lead and tail frames, gain and fade, and keeps the evidence (word times, loudness of the old and
new line, which audio track of the source is the original language). The pattern: a small data record, a
script that copies what did not change, a new file name.
