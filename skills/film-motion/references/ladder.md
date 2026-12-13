# The motion ladder

Choose the first method that can show what the shot needs. For a real person or a
record first apply [the four rules](real-people.md#the-four-rules). For interviews and
found footage go straight to [documentary motion](documentary-motion.md).

| Rung | Method | What changes and why it matters |
|---|---|---|
| 1 | [Code move](code-moves.md) | A repeatable push, pull or pan samples one photograph, document or map. It costs render time. A temporary move can keep a cut playable while a take is missing. Label the stand-in. |
| 2 | Parallax | A depth map separates layers. They travel at different rates, exposing areas that the picture never showed. See below. |
| 3 | Graphics | Draw text, interfaces, dates, names, maps and highlights separately. Check the underlying facts against a primary source. See `film-graphics` sections 1 and 5. |
| 4 | [Join or dissolve](joins.md) | A match cut or blend orders existing pictures. A generated continuation costs an extra take. |
| 5 | Generated video | For invented places, weather or a staged action, use [the Flow routes](suppliers.md#flow-video). Ingredients generate the whole scene. A start frame anchors the opening only. |
| 6 | Start and end | Specify the landing when it must be exact, such as an open gate or a hand on a prop. See `start-end` in [suppliers.md](suppliers.md). |
| 7 | Lip sync | Match visible words to an actual voice window. See [performance](suppliers.md#performance). |

Rungs 5 to 7 invent events. For labels see `film-graphics` section 14. For costs before
shot rows exist use `film-director/references/spending.md`, “Quote before the run”.

## Parallax

Reserve it for a picture that carries a scene. Vary the treatment between shots.
Per-frame mattes can put type behind a subject. A plain zoom has no depth separation.
On a photograph used as record, keep the displacement to a few percent and use only
existing pixels. If hidden detail would have to be invented or a person would move, use rung 1.

November 2026 notes mentioned Depth Anything V2, BiRefNet and SAM 2 for depth or masks and
DepthFlow (PyPI, AGPL-3.0 in those notes) as an untried option. Verify the tool and licence
on the target machine before use. Keep it separate from the project's own code.
