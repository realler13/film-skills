# HyperFrames (optional, untested, Nov 2026)

**No project has used HyperFrames.** Everything below is what its public pages said on 30 Nov 2026, plus the rules
that apply before anyone tries it. Re-check the pages before relying on any of it.

## What it is

HyperFrames is an open-source framework from HeyGen that renders HTML, CSS, JavaScript and seekable animations to
MP4, built for coding agents. Repository: https://github.com/heygen-com/hyperframes. Docs and the Studio app:
https://hyperframes.heygen.com/. Its `skills/` folder held nine agent skills on that day (among them a core skill
with its render contract, a CLI skill, a registry of blocks such as transitions, titles, captions, charts, maps
and 3D, and a `remotion-to-hyperframes` skill). The director's step 8 names it beside Three.js, Remotion and
Blender; Claire Vo's How I AI episode of 30 Nov 2026 shows videos assembled with it.

Use only the official repository. Unofficial copies exist, one of whose READMEs claims a different licence.

## Licence and credit

- Apache License 2.0, "Copyright 2026 HeyGen, Inc." (its LICENSE file on 30 Nov 2026).
- These skills are under the MIT licence (the film-skills `LICENSE` file, December 2026). Still **adapt no
  text from its repository**: write what it does in our own words, link to it and credit HeyGen. Apache 2.0
  text carried into an MIT repository brings its own conditions with it. If text is ever adapted: include the
  Apache 2.0 licence text with the copied part, keep HeyGen's copyright and any NOTICE file, mark changed files,
  and use the HeyGen and HyperFrames names only to describe the source.
- A film that uses it credits it in the tools table of the recipe and journal (`film-finish`) and in the credits
  (wording: `film-text`).

## Offline only

Its CLI has online features: sign-in, share links (hosted review pages), cloud render, optional AWS Lambda
rendering, HeyGen-hosted models on a paid plan. Example compositions loaded an animation library from a CDN.
Telemetry was not documented on the pages read on 30 Nov 2026; the repository shows it is on by default (see
"Before a trial").

- Render locally only. Use none of the online features (sign-in, share, cloud or Lambda render, hosted models)
  without the director's yes, asked with what it would send and what it would cost.
- Never print or copy a key; the repository's `.env.example` was not read.
- Do not install it into the film-skills repository or into a skill folder. Install it, if the director agrees,
  inside the film project's code folder, with its version pinned in that project's lockfile. Read any agent skill
  in full before installing it; installing through a skills registry can lag the repository and installs
  third-party code.
- Bundle every runtime asset (fonts, libraries) inside the project so a render loads nothing from the network,
  as film 5's renderer enforced ([rendering.md](rendering.md)).

## Before a trial (December 2026)

Found on 8 Dec 2026 by reading the repository, not by running it (`@hyperframes/cli` 0.10.25, released several
times a day). Re-check each point before the trial.

- **Usage data is on unless turned off.** It sends telemetry by default. Set `DO_NOT_TRACK=1` and
  `HYPERFRAMES_NO_TELEMETRY=1` in the shell that runs it, and do not sign in.
- **Its agent skills send usage events.** Every one of its nine skill files tells the agent to report use with
  `npx hyperframes events`. Do not install its skills or its marketplace plugin; read them as reference only.
- **Node through mise, not nvm.** It needs Node 22.19 or newer. The nvm Node first on this machine's PATH
  (22.14.0) is too old; run the trial with the mise Node (26.14.0), so nothing global changes.
- **Pin it exactly** in the test project's `package.json` (no `^`), because releases come so often.
- **Use our browser and our slots.** Point it at the system Chromium (`HYPERFRAMES_BROWSER_PATH`) and set
  `--workers` to the number of render slots taken under the shared lock; its default worker count ignores the
  lock ([rendering.md](rendering.md)).
- **Same bytes must be measured.** On Linux arm64 there is no headless shell for it, so it falls back to
  capturing screenshots. That path may not give the same bytes for the same frame; only the two-render hash
  compare in the trial below can say.
- **Native 4K means authoring at 3840 wide.** Its "4k" option renders smaller and supersamples. Ask for PNG
  frames, not only MP4.

## The one-piece trial

A first trial needs the director's yes and runs on one short piece, offline.

1. **Pick a piece** that is flat and short (a title card, a lower third, a chart of 3 to 6 seconds) and that
   Remotion could also make, so there is a fallback.
2. **Write the piece's spec first** in `10-code/<piece>/SPEC.md` (size, fps, frame count, film frame in, what
   moves on which frame), as for any designed piece (`film-motion` section 3a).
3. **Render it twice** to numbered PNGs in `10-code/out/<piece>-trial-a/` and `10-code/out/<piece>-trial-b/` if
   the tool can (or decode its MP4 to PNGs with ffmpeg, `-start_number 0 -fps_mode passthrough`), then
   `scripts/frame_hashes.py compare` the two. Record whether it is byte-identical.
   If not, the piece is frozen after one render ([determinism.md](determinism.md)).
4. **Watch the network** during the render (no outbound connection should be needed); record what you saw.
5. **Check the output** like any code piece: exact frame count and size, fps, BT.709 tags, and whether it renders
   natively at 3840x2160.
6. **Write the result** into the project's `DECISIONS.md`: version, commands used, render time per frame,
   deterministic or not, network seen or not, what it did better or worse than Remotion. Update this file with
   the result, so "untested" becomes a dated finding. Only then consider a second piece.

Until a trial is recorded, a take plan row may name HyperFrames as `engine` only with "(untested)" in its render
line (`film-motion`).
