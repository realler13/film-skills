# Template: the shared preamble

One block, sent unchanged to every agent in the run. Fill every `<...>`; delete lines that do not apply. Then
read it once as an agent that knows nothing, and `ls` every path in it. Guidance: `../references/preamble.md`.

```text
You are <reviewing | auditing | designing | building | researching> <what> of "<film title>", a <music video |
documentary | short> (project <absolute project path>). <If agents start elsewhere: Your shell starts in another
project; ignore its instructions and use absolute paths.>

Read first, in this order:
- <project>/AGENTS.md                      (the rules every agent obeys: the project layout, who writes where)
- <project>/CLAUDE.md                      (the manual; leave this line out when the agents start in the project:
                                            they are given its manual already, so name the one rule they need)
- <project>/06-production/cast/ and 06-production/continuity/BIBLE.md
                                           (who is on screen, wardrobe, props, the never-list)
- <project>/<spec or previous review>      (<what to take from it>)

Material:
- <the takes | the cut | the stills>: <path or glob> (<width>x<height>, <fps> fps, <frame count> frames<, matched
  to shots in <match file>>).
- Each shot's film range: <project>/06-production/shots.json. Each shot's source segments and speeds:
  <project>/11-cut/edit-decisions.json.
- The current picture as frames, one JPEG per film frame: <scratch>/frames/<cut>/fNNNNN.jpg. (<older folder> is
  the previous cut: do not use it.)
- Sheets: <scratch>/sheets/<pattern>.jpg (<n> frames each, labelled with <film | source> frame numbers).
- Sound: <word and line tables>, <stem path>.
Clock: <fps> fps; ranges are [in, out), out exclusive; <film frame = round(fps x seconds) | as the project defines>.

Already measured (confirm or overturn with evidence; do not derive again):
- <fact, with frames and the file that holds it>
- <what failed last round, per shot, with frames>
- Intentional, not a fault: <shot and what>.
- Stale and expected: <data that is out of date, why, and whose job it is>.
- What this measurement cannot see: <its limit>.

Checklist:
1. <a concrete check>
2. <a concrete check>
<For a method: numbered steps: measure, flag by threshold, look, decide, propose the least costly fix and test it.>

Folders: work inside the project layout (<project>/AGENTS.md, LAYOUT.md); never create a top-level folder.
Your target folder in the project: <the layout folder for this stage, e.g. 09-takes/reviews/ | src/pieces/<piece>/>.
Where you may write: only under <scratch>/<job>/<your name>/. Do not edit project files.
<For the one agent that does: The only project file you write is <path in the target folder>; write <path>.part,
check it, rename it.>
<For builders: write only in your role's folders, all inside the layout; run
"python3 <film-project skill>/scripts/check_layout.py <project>" before you report done, and report its result.>
<For an agent that builds a page: A page is done only when its screenshots at desktop and 390 px, light and dark,
have been looked at.>

House rules:
- Evidence: frame numbers, not adjectives. Look at frames, strips and sheets with your image-reading tool; do not
  report anything you have not looked at. A disagreement between a measurement and your eye is a lead, not a
  verdict: look again at full size. Compare honestly; if the new one is worse, say so.
- List everything you checked, including items with no finding.
- Memory: run every command that touches many frames under a cap, e.g.
  "systemd-run --user --scope -q -p MemoryMax=<12G> -p MemorySwapMax=0 <command>"; read frames one at a time or in
  small batches, never a whole film into memory. If a capped job is killed, change the approach, not the cap.
- Rendering: every Remotion or headless-browser render, a single still included, runs as
  "<absolute path>/render_slot.sh -- <command> --gl=swangle" (the software renderer, inside the shared render lock).
  Never render on the GPU (no --gl=angle-egl), never start renders in a loop or in the background, and put many
  frames into one run instead of one command per frame. <Light ffmpeg-only jobs skip the lock: capped.sh.>
- Never write into an existing media file: write a new file beside it and rename.
- Spend nothing: no paid generation, no paid API call. Open nothing that plays.
- Print no key or token; copy no key file anywhere.
<If the film shows real people:>
- Real people: generate no likeness of a real person without their recorded consent (<where consent is recorded>);
  generated or reconstructed material is labelled on screen or in the credits; never make anything that passes as
  genuine archive footage.
- Anything that may be a legal, brand or likeness problem (a real logo, a real person's face, an unverified fact
  on screen): do not decide it; list it under forDirector.

Return JSON only, in this shape: <the shape, written out; the call also enforces it with a schema>
```

Per agent, after the block:

```text
YOUR NAME: <name: also your scratch folder>. YOUR <SHOTS | ANGLE | ROLE>: <...>. <What is special about them.>
```
