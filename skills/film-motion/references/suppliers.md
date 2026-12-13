# Choose one approach per shot

Record `supplier` and `approach` in the [take plan](take-plan.md). Check the day's picker
and quote before using any named model. These are studio choices, not provider guarantees.

## The routing rule (director, 13 Dec 2026)

A bake-off on four silent shots: Flow Omni beat LTX-2.5 and Wan 2.2 on all four. The director: "only lipsync on
LTX for close ups".

| The shot | Supplier and approach |
|---|---|
| Silent picture (no visible line sung or spoken) | Flow Omni (`flow`, below) |
| A lip-sync close-up | LTX-2.5 on RunPod (`ltx-runpod`, `ltx-lipsync`, [Lip sync on LTX](#lip-sync-on-ltx-25-runpod)) |
| Seedance | only when the credits allow, with `budget.seedance` approved for that round |

Wan 2.2 is not a route. `check_take_plan.py` fails an LTX row on a shot marked `closeUp: false` and warns on every
Seedance row.

## Flow video

Google Flow video uses Omni, Flash 1.2 or the current picker version (checked 12 Dec 2026).
For card structure and attachment order see `film-flow/references/card-guide.md` sections 1 and 2.
For any generated still or repair use `film-director` section 4 and `film-stills`, “Run the stills stages”.

| `approach` | Choose it when | Supply and check |
|---|---|---|
| `elements` | Default when a person, place or story prop must stay recognisable | Use only the necessary `inputs.references`, no first frame. Describe the camera, left and right in words. Compare the return with the approved layout. In a built set attach the blockout guide render last (`film-flow` card guide, section 2). |
| `start-frame` | A count, expression or arrangement has to be exact | Use a reviewed `inputs.still` and describe the motion. A defect in the still repeats through the take. A small face can be redrawn immediately. |
| `start-end` | A small action keeps failing or the shot must reach a particular picture | Supply the start and `inputs.endStill`, a one-change edit from the same camera. Independent images produced a dissolve or double exposure. Ask for one continuous move. Cut before the settled tail. |
| `continue` | A good take stops early or the shot needs more time | Use the take's own extracted frame and `inputs.fromTake`. See [joins](joins.md) section 2 for the seam check. |

On film 4 a pull-back with two different framings risked a dissolve. Keep a start-only
alternative for that case. For a frozen drawn face or a missed sleeve movement see
`film-flow/references/card-guide.md` section 1.

## Lip sync on LTX-2.5 (RunPod)

For a close-up whose mouth must match the recording (`supplier: "ltx-runpod"`, `approach: "ltx-lipsync"`):

- **Locked camera, start and end frame.** `inputs.still` and `inputs.endStill` from the same camera, a one-change
  pair (`film-stills`, edits); `lockedCamera: true`. The camera does not move.
- **The gated vocal window** in `inputs.stem` (`film-seedance` section 2 cuts it the same way).
- **Background motion in the prompt.** The face carries the line; say what moves behind it (a fan, a crowd, light
  on a wall) so the shot does not read as a still.
- **A hard stop on the pod.** `pod.hardStopMinutes` (1 to 240) set before the pod starts, and the pod stopped when the
  batch ends: RunPod bills while a pod runs, idle or not. Quote the GPU's hourly price on the day and record it as
  the row's rate, with the director's budget yes (`film-director/references/spending.md`).

## Seedance (only when credits allow)

Use supplier `seedance`, `seedance-reference` for visible singing or speech by a fictional
character only when the credits allow and the director has approved the round; the close-up route is LTX above.
Silent (`silent: true`) suits a hard face another model keeps redrawing, though silent picture is Omni's. Supply the still, face
sheet and gated vocal window. Without the recording an
eight-word line took twice its time on film 2. Five of six sung close-ups on film 6 needed
temporary holds despite timed mouth prompts. Check whether the mouth is visible before
ordering a sync repair. A prop hiding it calls for another angle or an edit.
See `film-seedance` sections 1 to 4 and [the four rules](real-people.md#the-four-rules).

Seedance defaults to 720p, with 1080p only on cashback. For job approval see
[take-plan.md](take-plan.md#approval-and-retries).

Replicate lists Seedance 2.5 with fixed lengths of 4 to 30 s (checked 12 Dec 2026).
For route limits see `film-seedance/references/routes-and-costs.md`, “Provider documentation”.
November 2026 notes marked `seedance-elements` (sheets) and `seedance-start-end` (two frames)
untested. Verify availability before proposing a one-clip trial. Keep these modes out of
automatic packs. See `film-seedance/references/untested.md`.

## Local work

| `supplier` / `approach` | Use and reason |
|---|---|
| `code` / `code` | Interfaces, labels, graphics or a coded scene. A generator misspelled an entire permission dialog. Request blank, trackable screens and pages, then use `film-graphics` section 5. For the renderer see `film-code` section 2. |
| `code` / `still-code-move` | A motivated push, pull or pan. After two misses on an insert without a living person, try this before another take. |
| `local` / `local-edit` | Use a still, composite, black or an [edit repair](edit-ladder.md) with material on disk. Keep any contingency prompt outside the baseline cost. |
| `reuse` / `reuse` | For the same picture twice use a reviewed window of the downloaded clip. A second generation will drift. Keep an end frame with its own shot. |
