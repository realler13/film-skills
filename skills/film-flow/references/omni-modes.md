# Modes and the edit

Use `film-motion/references/suppliers.md`, “Flow video”, for the choice of approach and
[Flow facts](flow-facts.md) for dated availability. The following are production settings.

## Plan the run

- Choose the board's aspect. Use 16:9 for a landscape film. Leave the crop safe for a 4:3 insert.
  For a Short plan a true vertical shot or a stacked pair (`film-shorts` section 2).
- Start with 4 s for an early action: a short take has less time to invent things. Use 6 or 8 s for a late
  action, held beat or dance cover as needed.
  Request at least the edit plus its handle. A 1.40 s action with a 2 s handle fits 4 s.
- Plan two outputs per ingredient shot, including faces, and state the count explicitly: the director approves
  that count with the take plan at C7 (`film-director/references/spending.md`). Frame cards use one unless the
  stakes are high (a large face, a key beat, an end frame, a caution on the card). Every output needs budget.
  A November 2026 sung test selected x4. Its four choices cost four outputs. Record `perGeneration`
  only for a multiple the picker supports and choose an output count divisible by it.
- Turn sound off where offered. Discard all take audio in the cut. Generated music can compete with
  the master. `film-takes` section 6 places mouths by visible events.

## Inputs

| Plan approach | Attach in Flow | Check in the return |
|---|---|---|
| `elements` | `inputs.references` in [card order](card-guide.md), no frame | Check the roster, room lines, prop counts, sides and action. Frame zero is generated |
| `start-frame` | `inputs.still` only | Watch the transition from the sharper input to the first moving frames |
| `start-end` | The same start and `inputs.endStill` | Check for doubles, unrelated morphs and a parked tail. See `templates/frames-first-last.md` |
| `continue` | The join PNG as `inputs.still`. Record the take and source frame in `inputs.fromTake` | Check the seam at speed. See `templates/frames-continue-from-frame.md` |

For a repeated shot reuse a reviewed window. Regenerating from the same still once changed the picture.
Write `useFrom` in source frames or seconds and give the intended speed. See [frame prompts](prompt-rules.md).

## Test an uncertain choice

Compare one shot in two approved versions if a new viewpoint or arrangement puts identity at risk.
Use the same action, duration and one output each. For A attach the reviewed start. For B describe its
framing and attach the minimum ingredients. Record the picker options, accepted order, lengths, actual
charge and result in `09-takes/README.md`. Compare usable frames for identity, geometry, hand contact,
lettering and extra people. Record which version suits this kind of shot and why before ordering more.
