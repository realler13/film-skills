# Join plan: <shot id> <shot title>

Fill this in before generating take B. Frames are zero-based and out points exclusive.
These film-frame sums assume matching source and cut rates at 1x. Otherwise map the
joined source times to the film clock before comparing the lengths.

## Why

- What was seen: <e.g. the subject stands frozen for the last second before the cut>
- What was measured: <take A moves until source frame ___, then parks; scan output or strip of frames: path>
- Cheaper fixes tried: <another in/out point: ___; another take on disk: ___; code push (no person only): ___>

## The shot

| | |
|---|---|
| Film range | [<start>, <end>) = <L> frames at <fps> fps |
| Size and rate of the takes | <W>x<H>, <fps> fps (both takes must match) |
| Sung or spoken? | <no / yes: the join falls between lines at ___> |

## Take A (the earlier take)

| | |
|---|---|
| File | <09-takes/<supplier>/out/<ID>-tNN.mp4> |
| Used frames | [<IN_A>, <OUT_A>) = <LA> frames |
| Frame extracted for take B | source frame <N> -> <08-frames/out/joins/<ID>-hold-f<N>.png> |
| Command | `bash scripts/extract_frame.sh <take A> <N> <png>` |

## Take B (the continuation)

| | |
|---|---|
| Model and mode | <e.g. image-to-video from a first frame; check today's models> |
| First frame | the extracted PNG, unchanged |
| Prompt | <path or card id>. It must say: the subject moves from the very first moment (name each small action and its second); locked-off camera, as in the first frame; the face stays the face of the first frame; no text |
| Checks | <moves from the first second, never a held pose> / <camera locked: fixed things stay where they are> / <face and fixed marks hold; no other people; no text> |
| File when it arrives | <09-takes/<supplier>/out/<ID>-tNN.mp4> (download in out/raw/, copied or linked by the ingest tool) |
| Used frames | [<IN_B>, <OUT_B>) = <LB> frames |
| Cost | <credits or price, quoted by the provider, approved by the director on <date>> |

## The join

| | |
|---|---|
| Dissolve | <N_d> frames (default 6) |
| Length | LA + LB - N_d = <___> (must equal L) |
| Dissolve starts at | joined frame LA - N_d = <___>, film frame <start + LA - N_d> |
| Output | <09-takes/<supplier>/out/<ID>-joined-r<NN>.mp4> (a new name) |
| Command | `python3 scripts/join_takes.py <out> --a <take A> <IN_A> <OUT_A> --b <take B> <IN_B> <OUT_B> --dissolve <N_d>` |

## Placing it

- [ ] Checkpoint of the edit data made: <checkpoint path>
- [ ] The cut someone has watched kept under its own name: <file>
- [ ] Shot segment in 11-cut/edit-decisions.json points at the joined clip, in seconds:
      `"source": {"kind": "take", "file": "<joined>", "in": 0, "out": <L / fps>, "speed": 1.0}`
- [ ] Shot note names both takes, their ranges and the rebuild command
- [ ] Seam watched at speed and frame by frame
- [ ] Unchanged shots identical to the previous cut
