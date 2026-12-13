# Engines

First check whether a still with a code move would do (`film-motion` section 3). Prefer one engine
per film where possible. Two engines drawing the same set tend to disagree on light, scale and colour.

| Need | Engine and frame source | Example |
|---|---|---|
| Flat graphics, type, screens or overlays | Remotion, `useCurrentFrame()` | Film 1 used a full-frame graphic as an edit plate |
| Stylised geometry, rigs, crowd motion and cameras | Three.js, `renderFrame(f)` on software GL | Film 5 used flat polygons with antialiasing and shadow maps off |
| Bounced light, glass, volumes and reflections | Blender, procedural `apply_state(f)` | Film 6's first build and a neon title |
| HTML and CSS animation | [HyperFrames](hyperframes.md), trial only | No production proof in the November 2026 record |

## Three.js

Choose it for shared geometry or an interactive view. Film 6 reused the same car and circuit for a game and
the film. Pin the renderer and add [geometry audits](mixed-media.md#audits-that-fail-the-render).
Without those checks a character can pass through furniture.

## Blender

Once timing and look are agreed, compare stills at full size. Start with Eevee and pay the time for Cycles
where a shot shows the difference. November 2026 measurements on a second machine follow.
They are examples for sizing a test. Time the actual scene before booking the machine.

| Test | Size | Seconds per frame |
|---|---|---|
| Film 6 Workbench animatic | 960x540 | about 0.1 |
| Film 6 Eevee, 24 samples | 1080p | 3 to 10 |
| Film 6 Cycles | 1080p | about 75 |
| Neon title, Cycles on a second machine's GPU | 1080p | 7 to 36 |

Film 6 rendered all 5,443 frames in Blender. The director then needed a stylised operator with a specific
shirt, screens facing that operator and independent screen layers. Three.js made these choices easy to
check in code. Carry measurements, camera fixes and timing across an engine change. See [Blender](blender.md).

## Remotion

A full-frame picture follows the same proof, version and native render checks as other pieces.
For overlays follow `film-graphics` sections 1 to 4.

**Remotion, checked 12 Dec 2026.** The [release list](https://github.com/remotion-dev/remotion/releases)
marks [4.0.549](https://github.com/remotion-dev/remotion/releases/tag/v4.0.549) as latest. Use the
[same exact version](https://www.remotion.dev/docs/version-mismatch) for all Remotion packages.
`npx remotion versions` reports installed package versions.
`npx remotion upgrade` can also update auxiliary packages and recognised project skills. Use a controlled
package change so a renderer patch and unrelated work survive.

1. Wait for a clean break with no running or queued render. Keep a finished film on its locked versions.
2. Pin `remotion` and each `@remotion/*` dependency without ranges. Run `npm install`.
3. If the project patches the renderer, reapply its own patch immediately and check the match. Installation
   replaced patched files on an earlier build, losing the software backend, single page and shared lock.
4. Run `npx remotion versions`. Resolve differences. Have the lead render one piece twice and compare
   frames (`film-code` section 3). Record versions and hash results in `DECISIONS.md` before further renders.

## Historical project versions

- November 2026 builds used Three.js 0.187.0, Vite 8.4.0, puppeteer-core 25.19.0 (film 5),
  playwright-core 1.65.1 and Blender 5.3 (film 6).
- The 7 Dec 2026 Remotion note recorded 4.0.545 for finished films, 4.0.547 for another project
  and 4.0.549 for new films. Keep these project choices separate from the latest release.
