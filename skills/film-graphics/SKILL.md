---
name: film-graphics
description: "Plan, build and verify a motion graphics pass over an approved rough cut. Use for Remotion layers, screen replacements, tracked labels, mattes, CGI compositing, editor packages and native overlay exports."
---

# Motion graphics over an approved cut

## 0. Start with the register

Plan clean areas before generation (`film-project` §2, G4). Build after C8 acceptance
(`film-director` §2). Moving a shot later invalidates its tracks and timing. Match every
`graphics` entry in the film's `06-production/catalog.json` and each `post` note in
`06-production/shot-inputs.json` to a layer or a recorded decision to drop it. Register additions.
Ask the director to settle creative, story and brand choices before implementing them.

Keep the spec, reviews and preview `out/` in `11-cut/motion/`, layers and data in `src/vfx/`,
linked assets in `public/vfx/` and cuts in `11-cut/out/`. Set `SCRATCH` to the film’s disk
scratch folder outside the project. From the film root, set `SKILLS` to the skills directory and run
`export GRAPHICS="$SKILLS/film-graphics"`. In the references, `scripts/` means this skill's scripts
or the same tools copied together into the film. Python dependencies are listed in the headers.
Bash runs the shell tools. Node runs the two JavaScript tools via `scripts/graphics.sh`.

## 1. Separate picture and graphics

Take the approved base, sound and film clock from `film-conform` §§1, 4, 7. Keep a silent
transparent overlay of the same length. Decide which pass owns each pixel. A picture-only
verifier once passed a cut missing every React layer. Check the final composite too.
For director-generated art follow `film-director` §4. Code drawing, source extraction and
local matte computation stay in this pass.

## 2. Agree the spec

Fill `templates/SPEC.md.tmpl` as `11-cut/motion/SPEC.md` using `references/spec-outline.md`.
Start with the register, exclusions, paint order and protected faces and words. Fix sizes,
timings, beat or gesture anchors and what must remain readable. Mark interim rows waiting
on replacement plates. A layer built from “roughly here” has no placement test.

## 3. Set up the compositions

Follow `references/architecture.md` §§1-11 for copying the templates, film and local clocks,
plate space, switches, paint order and the optional light pass. Use zero-based film frames
and exclusive ends in data. Derive shot ranges from the live edit. An old snapshot moved
the picture without its graphics.

## 4. Build each layer

Use `references/layer-contract.md` for the clock prop, pure frame functions, font loading,
premeasured text and the isolated `Dev` composition. Integrate only through the shared mount.
Check glyph coverage. A missing triangle rendered as a fallback glyph on one film.

## 5. Track against the actual plate

For glass, start with `references/screens.md` §§2a, 5 and 10 and `references/screens-tools.md`.
Use the existing matte, fit, track, composite and witness checks before designing a replacement.
A dark remote disappeared under a whole-glass key. Escalate unresolved cases with a crop and clip.

For marks, props and mouth corners use `references/tracking.md` for keys, repeats, events,
quads and track validity. `scripts/track.py` and `scripts/retrim.py` require NumPy, OpenCV and
SciPy in the same Python environment. Check a key with `scripts/grid.sh` first. Recompute
after any picture change. Verify motion between keys as well as position at the keys.

## 6. Generate and check data

Follow `references/data-pipeline.md` for ownership, schema, ledger, clip anchors and a checker
independent of the writer. Example with project-generated picks, tracks and delivered frames.

```bash
bash "$GRAPHICS/scripts/graphics.sh" check-tracks src/vfx/data/picks.json \
  --tracks=src/vfx/data/tracks --frames="$BASE_FRAMES" --shots=06-production/shots.json --strict
```

## 7. Preview

Use `references/preview.md`. Have the lead render stills over the delivered frames and a short
clip with sound. Check light and dark backgrounds and phone-size text. A Studio plate can
hide a mismatch in the actual encode. For C9 use `film-books` §§3-6, 8-9. Keep failed attempts
in the log. Return notes by layer and repeat the affected checks.

## 8. Export

Use `references/export.md` for `scripts/export-cut.sh`, preview ranges, reuse, caption copies,
the alpha movie and the record. Rehearse at 720p. Require a passing project `CHECK` for a full
export and run §9 again on the result. Follow `film-conform` §6 for watched versions.
Record the new version as `11-cut/cut-vNN.json`. Never silently replace a reviewed cut.

## 9. Checks inside the build loop

Combine type checking, each generator's stale-data check, §§6, 10, 12 and 14 as applicable
and the reading audit into one project command. Run it after changes and before previews.
Use generated strings and the classifications in `film-text` §§4-5. A two-frame screen can
pass a still review. Audit the encoded cut too.

```bash
python3 "$GRAPHICS/scripts/reading_audit.py" "$STRINGS" --strict --report "$REPORT"
python3 "$GRAPHICS/scripts/reading_audit.py" "$STRINGS" --strict --flashes "$CUT"
```

- Use `kind: "screen"` for required screen text, `kind: "card"` with BPM for beat cards.
  A card meant for reading uses the text floor. Report heard-only lines with `enforce: false`.
  A short hold needs a reason and the director’s dated approval in `waiverSigned`.
- `--flashes` uses NumPy and ffmpeg. Inspect flagged cuts before excluding an intentional
  flash with `--designed 0-4,599-601` (inclusive examples). Small alpha pops can evade a
  whole-frame comparison. Use `scripts/sheet.sh` around entrances, exits and every range seam.
  Compare adjacent layer and composite frames. A lone mismatch can indicate a stale worker.
- Investigate motionless intervals longer than the spec permits, initially about three seconds.
  Exempt intentional reading holds. Allow 30 to 45 frames to settle before an exit when the
  timing permits. Check every string on picture. Duration alone cannot prove legibility.

## 10. CGI layers from code

Use `film-code` §§3 and 10 for repeatability and the alpha handoff. Composite at the canvas
origin in the agreed order. Supply foreground mattes where a person crosses the effect.
For each range check frame count, alpha and a region that must stay visible. Both ranges below
use exclusive out points. Render failed frames again and repeat the check.

```bash
python3 "$GRAPHICS/scripts/check_layer_frames.py" "$LAYER" \
  --range 2400-2520 --present 2410-2500 --region 500,120,300,420
```

## 11. Versions and heavy renders

Use `references/architecture.md` §11 for matching package versions. Follow `film-workflows` §7
for the lead's browser, shared slot and memory cap. See `references/traps.md` under Rendering.
Only the lead with working Chromium runs browser jobs. Use one browser job and start with
one tab. At concurrency six, two of about 1,650 PNGs silently lost the HUD near range starts.
Check the first frames of every range with §10. Use disk scratch. One job held 25 GB of
frames while scratch consumed RAM too.

## 12. Hidden words

For footage the director owns or has written permission to use, follow `references/bleep-and-bar.md` and run `scripts/check_hidden_words.py`.
An audio bleep alone leaves the word readable on the lips. This technique was untested on a
film in November 2026.

## 13. Cameos

Use `references/cameos.md` and the paired `templates/cameo/` examples for poses, beat
responses and lighting. Check context with the director. An upbeat pose beside a sensitive
headline once appeared to celebrate it.

## 14. Labels and provenance

Follow `film-director` §6 and `references/real-people.md`. Drive `templates/provenance-label.tsx`
from the shot data. Run `python3 "$SKILLS/film-director/scripts/check_provenance.py"
06-production/shots.json --root .` before every export. Inspect each label on picture or in
its recorded credit position. A switch can hide a valid data row.

## 15. Master

Follow `film-finish` §§2-5 for the checked picture and any measured correction. Render graphics
natively at delivery size. Upscaling baked type softened it. Snap moving lines to whole output
pixels. A seven-pixel plate step became 10.5 pixels and adjacent lines advanced differently.
Before paying for the upscale or the full render, look at a few stills at delivery size over a plain
enlargement of the base: type that was fine at 720p sat a pixel off or crawled at 1080p.

## 16. Shorts

Follow `film-shorts` §§2-5 for the opening frame, crop, stacked layouts and checks.

## 17. Editor packages

Use `references/editor-package.md` for the slot inventory, aspects, versioned pieces and mask
proofs. An approved look once covered only 24 of 403 slots. Follow
`film-conform/references/cut-editors.md` for a working edit with handles and clean sources underneath.
Check the film with `film-project/scripts/check_layout.py` and report missing slots first.
See `references/worked-example-film1.md` and `references/worked-example-film2.md` for the
single-pass and two-pass cases.
