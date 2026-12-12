# Design by competition: designers, a judge, addenda

When a design question has more than one good answer (the look of the graphics, the board itself, where the
lyrics go, what a screen in the picture shows), do not ask one agent for one answer. Ask several designers to
commit to different angles, then give everything to a judge who measures, decides and writes the final file.
The competition is cheap (reading and writing, no generation), and it produces the reasons along with the
decision.

This file is the method and one worked example: the graphics of film 2 ("Please Approve", a music video with
an open, fictional character), designed in three runs in November 2026. The briefs are in `templates/`. The
script patterns for running agents in parallel are in film-workflows.

## Contents

1. The shape
2. The inventory
3. Angles
4. What a designer must deliver
5. The judge
6. Addenda for later layers
7. Worked example: three runs on film 2
8. The same shape for a board
9. What goes wrong

## 1. The shape

```
inventory (1 agent)  ->  designers (2 or 3, in parallel, independent)  ->  judge = final author (1 agent)
```

- Every agent gets the same context block, word for word: what the film is, which files to read first, the
  exact material with paths and frame ranges, the facts already measured, the rules, where it may write.
- Designers write only in their own scratch folder. The judge writes the one file that enters the project.
- The judge's file states that it wins over every treatment. The treatments stay as scratch.

## 2. The inventory

One agent goes through the sound line by line and section by section before anyone designs. For each beat:

- film frames `[in, out)`;
- the line, or the instrumental moment;
- the shots on screen;
- what the viewer must understand there;
- every joke, fact or callback of the brief that belongs there (list them exhaustively in the brief, by name,
  so none is forgotten);
- whether a graphic must sit on a surface in the picture (so it must be tracked) or can be an overlay;
- the hits a graphic should land on.

It ends with the list of jokes and where each lands. All designers work from this one file, so their
treatments can be compared beat for beat.

## 3. Angles

An angle is a commitment, not a mood: two to four sentences that say what carries the film and what follows
for every beat. Angles must differ in kind, or the judge gets three versions of one design.

Ways to find three:

| Split by | For example |
|---|---|
| where the design lives | the interface is the world; type is a second voice beside the picture; everything sits on surfaces in the picture |
| who it is for | the audience in a feed; the director's taste; a producer counting cost and sources |
| the genre it borrows | a fashion film; joke density; narrative |
| the concern (for an addendum) | the system and its placement; the jokes |

Ask each designer to push its angle all the way. A hedged treatment gives the judge nothing to graft.

## 4. What a designer must deliver

A treatment at build precision, not a mood board (`templates/designer-brief.md`):

- zones in plate pixels; at most three type voices, each a freely licensed font that can be shipped as a file;
  colour tokens;
- components with states and motion in frames;
- a beat-by-beat list on film frames;
- data shapes, layers and owners;
- what must be tracked, and **what a re-made take must leave clean** (blank screens, room for a label, where
  the face must sit);
- every inventory item placed, or dropped with a reason;
- legible at phone size and in a 9:16 crop.

Two instructions that changed the results: "Look at the frames before proposing anything", and mock-ups drawn
onto the real frames at named key frames (Pillow or ImageMagick is enough), so the judge compares pictures.

## 5. The judge

The judge is the final author (`templates/judge-brief.md`). In order:

1. **Look** at the mock-ups and the frames.
2. **Score** each treatment 1 to 10 on six criteria: story clarity (the escalation reads without the words);
   the jokes land without clutter; legibility at delivery size and in a 9:16 crop; tightness to the sound;
   feasibility with the tools at hand, on a picture that is partly being re-made; consistency with the
   character's canon and the brief.
3. **Pick a base, graft, cut.** Graft specific ideas, not styles. Cut anything that adds clutter or explains a
   joke twice.
4. **Measure** where designs disagree: a number decides, not a preference.
5. **Verify** every real-world statement against a primary source, or drop the figure (`screen-copy.md`).
6. **Write the conflict table**: Question | Design A | Design B | Decision | Why.
7. **Write the spec**, starting with the scorecard and a "taken from / cut, and why" list, then render the key
   frames once more and look.

The scorecard is not decoration: it tells the director, in ten lines, what was considered and why the film
looks the way it does.

## 6. Addenda for later layers

A request that arrives after the spec is approved (lyrics on screen, a new joke, a screen that needs content)
does not reopen the spec. Run a smaller panel (two designers and the judge) and write an addendum
(`templates/addendum-outline.md`):

- "0. The answer": the director's note quoted verbatim, then the decision in a few bullets;
- "0.1 The conflicts, decided": the table;
- "1. What this changes in the spec": section by section;
- the elements, the timing, the facts, the jokes kept and cut, data shapes, owners, checks, build order;
- one sentence near the top: "Where this file disagrees with the spec or either design, this file wins."

Give each item the director may want to remove its own switch in the data, on by default, so it can come out
without a redesign.

## 7. Worked example: three runs on film 2

**Run 1, the main spec.** Three angles: *interface as the world* (the permission prompt escalates from a
small dialog on a phone to a planetary console), *typography carries another joke* (footnotes and status lines
disagree with a lyric that says all is fine), *diegetic and tracked* (graphics live on the phone, the car
display, the monitors, tracked so they feel photographed). The context named a previous film's spec as "the
bar to beat" for precision and added "Do not copy that film's look". The judge scored all three (the
interface treatment 9 for story clarity and 5 for jokes without clutter; the footnote treatment 7 and 9; the
diegetic one 8 and 8; totals 42, 46 and 46 out of 60). Two treatments tied, and the judge broke the tie in
writing: the diegetic one became the base because it wins "on the criterion this film cannot fake", and its
stated weaknesses (cost, a lost joke, one instrument split in four) were repaired with named grafts from the
other two. A tie is decided by a reason the director can read, never by a coin. The spec's section on what a re-made
take must leave clean (minimum screen size in pixels, which corners must show, where fingers may touch, which
third of the frame must stay calm) then fed the stills and the take reviews.

**Run 2, addendum A: sung words and more jokes.** Two designers split by concern: a lyric placement map for
all 53 lines, and a jokes pass that first judged, from the frames of the current cut, whether each joke the
spec already had would land, and only then proposed more, each with "what it would crowd". The judge checked
both against the frames and each other. Decisions that only looking could make: a stamp specced where a thumb
covers it was moved; two proposals were cut; each kept joke lists what it adds and what it displaces.

**Run 3, addendum B: a news screen.** A street display had to become the evening news in a shot of 52 frames
(2.17 s). Angles: *the broadcast* (what a real news screen carries and how much fits) and *the jokes* (twelve
to twenty candidate headlines, each scored for how fast it reads, how well it lands and whether it is true).
The judge measured both through the display's track and decided thirteen conflicts in a table. Examples of
"why" cells:

- the crawl's size: at 30 units a character projects to 8.9 px on the worst frame, under the reading tier; at
  32 it is 9.5 px and both headlines are whole on all 52 frames; at 36 one of them is whole on only 29;
- the band's height: the taller band passes about 7 px under the singer's lower lip, the shorter one 16 to 19;
- a channel name: none, because "it invents a brand" and takes room the window does not have;
- the real headline: the form with no figure and no ticker symbol, because it is true on the film's own day
  and stays true, and a price "can be read as a quote" (see `screen-copy.md`).

What the three runs share: the judge decided by measurement, wrote down what was cut and why, and left the
director a short answer at the top.

## 8. The same shape for a board

Two of the Claudia films boarded whole songs this way. On one, three director agents each boarded the song
from an angle, three judges scored the boards (they came in between 70 and 81), and a head director merged the
best of the three and checked the merge: about 1.5 hours. On the other, a film cut from real footage, the
three judges scored as the audience, as the director's taste, and as a producer (does every named source time
exist, does every generated shot fit the budget; scores from 75 to 85), and the head director merged onto the
winner, wrote a checker and ran it until every gate passed: about two hours. For a board the "what to
write" list becomes the chapter map and the shot rows of `templates/board.json.tmpl`, and the judge's last
step is `scripts/check_board.py`.

## 9. What goes wrong

| What happens | The fix |
|---|---|
| Three treatments that are one design | angles that differ in kind; say what each must commit to |
| A treatment that promises what the frames cannot carry | mock-ups on the real frames; "look at the frames first" |
| The judge averages | "pick a base, graft specific ideas, cut"; the conflict table forces a decision per row |
| A joke explained twice (in the lyric and in a caption) | the judge's cut rule; film 2 turned down a chyron that restated the lyric |
| A designer missing (it failed or ran out) | put "(missing: this designer failed)" in its place; the judge scores what exists |
| A real-world claim slips in from a designer's draft | the judge verifies each against a primary source and records it; unverified figures go |
| Agents re-derive known numbers, differently | measured facts in the shared context |
| The spec and a treatment disagree later | "this file wins", stated in the file |
| The director's taste differs from the judges' | calibrate: once the director has ruled on a cut, give the judges that ruling as context |
