# Templates: designer and judge briefs (pattern B)

For a graphics spec use `film-graphics` section 2. For treatment content use `film-ideation/references/design-panel.md` sections 1 to 3.

## Inventory writer (first, alone, if no inventory exists)

```text
Your job: the inventory every designer will work from. Go through <the song line by line | the script scene by
scene | the interview by topic>. For each beat give: film frames [in, out), the moment, the shots on screen, what
the viewer must understand there, every <idea | joke | fact> from <the brief files> that belongs there (be
exhaustive), and <any constraint: must sit on a surface in the picture, or can be an overlay>.
Write it to <scratch>/design/inventory.md and return the whole file as your final text.
```

## Designer (two or three, in parallel, each with a different angle)

```text
The inventory (from <scratch>/design/inventory.md):
<inventory text>

You are one of <three> designers working independently. Your angle: <ANGLE NAME. Two or three sentences that make
it a complete position, not a slice.>

Write a complete <treatment and build spec> from your angle, at the level of precision of the reference
<path to a spec that sets the bar>: <the required outline, section by section>.
Every inventory item must be placed, or dropped with a reason.
Say what you need from other stages (<clean screens, space, eyelines in shots still to be made>).
Keep it buildable with <the tools named above>.
Write it to <scratch>/design/treatment-<angle>.md and return the whole file as your final text.
```

## Judge (also the proposal author)

```text
<n> designers wrote independent treatments from different angles. Here they are in full:
=== TREATMENT "<angle>" ===
<text, or "(missing: this designer failed)">
...

You are the judge. Write one proposal for the director.
1. Score each treatment from 1 to 10 on: <criterion 1>, <criterion 2>, <criterion 3>, <feasibility with our tools
   and footage>, <consistency with the character's canon and the brief>. One line of reason per score.
2. Pick the strongest as the base. Graft the best specific ideas of the others where they make the film better.
   Cut anything that adds clutter or says the same thing twice.
3. List conflicts in a table with each position, your recommendation and the reason. Hold hard calls for the director.
4. Check <facts against primary sources | legibility at delivery size | every item of the inventory placed or
   dropped>.
5. Write the final <spec> to <scratch>/design/<SPEC>.md in the reference's form and precision: <outline>.
   Lead with the recommendation, then the scorecard and what came from each treatment. End it with what is out of scope and the
   choices left for the director.
Return the whole file as your final text. (After the director approves, the lead moves it to its stage folder,
for a motion-pass spec <project>/11-cut/motion/SPEC.md.)
```

Notes:
- The judge returns a document, so no schema; check in the script that the text is not empty.
- Criteria used on film 2's graphics design: story clarity, how the jokes land without clutter, legibility at
  16:9 and in a 9:16 crop, tightness to the music, feasibility, consistency with canon and brief.
- A real person in the film: add the criterion "labels and provenance are clear on screen" and name the rules
  file (`film-director` section 6).
