# HyperFrames trial

The November 2026 film notes recorded no production test. Obtain the director's approval for one short,
offline comparison before planning further pieces. Mark a trial engine as untested in the render line.

## Scope and credit

HeyGen's [official documentation](https://hyperframes.heygen.com/) describes an Apache-2.0 engine
and a local CLI that renders HTML animation to MP4, requires Node.js 22.19 or newer and FFmpeg,
and also offers cloud and AWS Lambda rendering (checked 12 Dec 2026).
Use the official repository at https://github.com/heygen-com/hyperframes. A copy claimed a different licence.
Use original text. The 30 Nov 2026 licence note recorded “Copyright 2026 HeyGen, Inc.”
If adapting upstream material, check the source licence and keep its copyright, licence text, notices
and change markings with that part, and use the HeyGen and HyperFrames names only to describe the source.
Read any third-party agent skill in full before installing it (a registry can lag the repository). Credit the tool in the film, recipe and journal (`film-text` section 6a).

## Before the trial

Use a compatible project-local Node version, pin dependencies exactly in the trial project's lockfile and
bundle fonts and libraries. Example compositions fetched a library from a CDN.
Keep the installation outside the skills repository. Leave sign-in, sharing, hosted models and cloud rendering
off. Any online use needs a separate decision on what leaves the project and what it costs.

The following are **unverified observations from 8 Dec 2026** for `@hyperframes/cli` 0.10.25.
Check the pinned version before using these switches.

- Telemetry was on by default. Set `DO_NOT_TRACK=1` and `HYPERFRAMES_NO_TELEMETRY=1` and verify offline
  operation. The nine bundled skills requested `npx hyperframes events`. Read them only as reference.
  Do not install their plugin or run usage reporting.
- The browser override was `HYPERFRAMES_BROWSER_PATH`. Set `--workers 1` under the shared lock.
  The default count ignored the lock. On Linux arm64 the recorded screenshot fallback had no repeatability
  proof. Only the lead runs the browser (`film-code` section 1).
- The “4k” option used supersampling. Author at 3840x2160 and verify the actual canvas and output dimensions.

## One-piece test

1. Choose a 3 to 6 second title or chart with a Remotion fallback. Write size, fps, frame range,
   master in-point and animation cues in `10-code/<piece>/SPEC.md`.
2. Run offline twice into separate trial folders. Watch for outbound connections and record any attempt.
   Ask for numbered PNGs. If only MP4 is available, decode with FFmpeg using `-start_number 0 -fps_mode passthrough`.
   A decoded comparison tests the encode as well as the renderer.
3. Compare the runs (`film-code` section 3) and check size, rate, exact frame count, BT.709 tags and
   native 4K. A mismatch goes to [The gate](determinism.md#the-gate).
4. Record version, commands, seconds per frame, repeatability, network observations and differences from
   Remotion in `DECISIONS.md`. Carry the result into the next brief before proposing a second piece.
