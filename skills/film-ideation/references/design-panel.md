# Design by competition

Use when two or more answers are plausible. A single draft concealed trade-offs in where to place
lyrics, jokes and tracked graphics. Use `film-workflows/references/patterns.md`, pattern B, for
independent designers and one judge. Designers and the judge work in scratch; the lead files the
approved result (a scenario's briefs in `03-review/tasks/`, proposals in `03-review/reviews/`, media in
`03-review/out/`; a graphics spec in `11-cut/motion/`) after the director has seen it.

## 1. Give everyone one inventory

Write one row per beat with film frames [in, out), the line or instrumental moment, the shots, what
the viewer must understand, every relevant fact, joke and callback, and the accents to hit. Identify
surfaces needing tracking versus overlays. End with a list of jokes and where each lands.
Share the same measured facts and earlier director decisions verbatim. Separate calculations once
gave designers different clocks.

## 2. Make independent designs

Fill `templates/designer-brief.md` for two or three designers. Give each a different commitment in
two to four sentences. Three vague mood briefs produced one design three times. Split by surface,
audience or genre, e.g. the interface is the world, typography tells a second joke, or everything sits
on photographed surfaces. For a board try performance, comedy and narrative.

Use real frames for mock-ups when they exist. A thumb hid a stamp in a seemingly sound specification.
For a board before pictures, work from the chapter map and shot rows. Require each inventory item
placed or cut with a reason. Include what later stills and takes must leave clean for tracking.

## 3. Judge and recommend

Use `templates/judge-brief.md` for the six scores (1 to 10), measurements, conflict table and spec order.
The judge writes one proposed spec and explains what each design contributed. Do not average incompatible
designs. Mark a missing draft as missing. Settle measured conflicts with evidence. Send remaining
story, creative or brand choices to the director with a recommended default. Only an approved spec
supersedes the proposals.

For a board, check audience clarity, the director's brief, the budget and the actual source seconds.
Merge onto the best board, then run `scripts/check_board.py` on the merged version. Individually sound
designs can still leave gaps after a merge.

## 4. Later changes

For a new layer after approval, compare two approaches and write `templates/addendum-outline.md`.
State which sections change and which stay. Preserve earlier decisions outside that scope.
For a new joke, name what it displaces. For a removable item use the switch in `references/screen-copy.md`
section 1. Recheck the affected frames.

## 5. Three decisions from film 2

- Two designs tied at 46/60. The judge recommended the tracked version because the photographed surfaces
  had to look convincing. A cheaper component and a lost joke came from the other proposals. The spec
  then fixed minimum screen size, visible corners, finger clearance and the quiet third of the frame.
- For an addendum, one designer placed all 53 sung lines while another tested existing jokes against
  actual frames before proposing more. The hidden stamp moved and a caption that repeated a lyric went.
- A news display lasted 52 frames. At 30 units a character projected to 8.9 px on the worst frame.
  At 32 it reached 9.5 px and both headlines stayed whole. At 36 one survived only 29 frames. The shorter
  band left 16 to 19 px under the singer's lip instead of seven. These measurements explain the choice
  better than a vote. See `references/screen-copy.md` section 6 for the headline check.
