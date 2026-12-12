# A package of pieces for an editor's cut

The full rules behind SKILL.md section 17, as the package left them. Real 3D now goes to `film-code`.

When the graphics are not one pass over a finished picture but a kit an editor will drop into a cut (titles, name
tags, quote cards, sets for archive, infographics), a documentary's package of eighteen pieces left these rules
(the pieces' version tables: `film-motion`, `references/designed-pieces.md`):

- **"Settled" means built for every slot, not an approved look.** Make a slot inventory from the editor's timeline
  (one row per placeholder: kind, start, length, state `built-for-slot`, `look-only`, `not-started`,
  `needs-the-director`) and report by slot. When the looks of one package were "settled", 24 of 403 slots were
  built and 238 had a look but no render at the slot's length on its real picture. A cross-check downgraded five
  "built" claims: a 239-frame bench is not a 910-frame slot.
- **Every piece in every delivery aspect from the first version** (16:9 and 9:16), so the promos are not a second
  project.
- **One folder per piece** with its status, the director's notes verbatim and a folder per version; a new version
  is new constants and a new composition id, and the old numbers never change.
- **A visual beside a quote is about what the quote says.** A generic decorative graphic beside every quote was
  answered "Neither". The approach that replaced it: one creative approval on one quote, in two or three
  directions, each move keyed to the frame where the narrator says the word; then one visual per quote. An
  example the director gave is a reference, not a motif for every card. No real person is drawn: an object stands
  for the idea.
- **Nothing generic, and not the default type stack.** First cards were rejected as looking "like anything else
  done by" the model; the fix was a researched type system of the film's own, chosen by the directors before any
  piece was rebuilt in it. Never show work in a look that has not been picked.
- **Make a layout rule true by construction, then prove it.** "The visual stays 48 px from every word" failed by
  glow: 195 of 255 levels inside a margin. Clip the visual to its box, then render each frame with and without it
  and subtract inside the margins: worst 1.
- **Colours keep a set distance from the placeholder matte colours** (40 RGB units there; a check refused an
  accent at 37.96 and it was nudged).
- **Real 3D (glass, light, reflections, a 3D camera) is rendered in a path tracer on a machine that is not the
  desktop**, after idea and timing are agreed in code; flat type and compositing stay in Remotion. Export the
  timing as data so the approved motion is unchanged, check every frame for black, and measure on the renderer's
  frames, not on the 4:2:0 encode.
