# Turn the recording into shots

Read the latest approved treatment, `01-song/SONG.md`, master and `03-review/analysis/CUES.md`,
`05-research/RESEARCH.md` and the dated decisions. Keep the service timing export in `03-review/analysis/`.
Never overwrite `02-treatment/treatment.md` after C1. See `references/treatment-review.md` for revisions.

## Start with the recording

Follow `film-project/templates/shot-list-brief.md.tmpl`, “Start with the recording” and “Tell the story on mute”.
Choruses came back at different lengths. Map each entrance separately, cover the opening and whole tail,
and give each repeated line a fresh picture beat. If you cannot audition the master, use measured cues
and list every question that needs an ear.

## The shortlist

Fill `templates/shortlist.md` as `03-review/shortlist.md`. In master order, account for every scene, gag,
reference, set piece and musical landmark. Record a keep or drop reason, even for an unused rest.
A beat that only decorates the device is an early cut candidate.

- Link every factual gag to kept research (`references/research.md`). Show the viewer impact and how to
  test the riskiest assumption early. Use `references/storyboard.md` section 7 for tiers and estimates.
- Keep additions in the SUGGESTION table. A missed stop, an unexpected research detail or a payoff without
  a plant can justify one. Ask about story changes before adding them.
- Summarise kept, dropped and failing research with the proposed picks. Ask one question with a default.
  Save the answer with the shortlist. Several plausible ways to tell the story warrant a panel
  (`references/design-panel.md`). For casting scores, show the weights and what gained or lost each point.

## The shot list and C3

1. From the picks, fill `06-production/SHOT-LIST-BRIEF.md` and `06-production/SHOT-LIST.md` using
   `film-project/templates/shot-list-brief.md.tmpl` and `film-project/templates/SHOT-LIST.md.tmpl`.
   For an independent handoff include the brief, master, words, treatment, research and timing together.
2. Show where each story beat becomes clear. Mark measured cuts [W], service estimates [S] and editorial
   choices separately. Film 7 had 69 cuts on landmarks and 21 editorial. Do not assign false precision.
3. Run the checks below on a generated or code-only film, then show the picked shortlist, research
   status and checked shots. Ask for approval or notes by shot ID. Apply notes, recheck and confirm
   any changes. For documentary gate files see `film-project/references/gates.md`, “Variants”.

```bash
python3 "$SKILLS/film-ideation/scripts/check_research.py" 05-research/RESEARCH.md
python3 "$SKILLS/film-project/scripts/check_shot_list.py" .
```

## G3 handoff

Keep the answered treatment review and shortlist with the project. The gate does not judge research quality
or the shortlist. Run `python3 "$SKILLS/film-project/scripts/check_layout.py" .` and, after recording C3,
`python3 "$SKILLS/film-project/scripts/check_gates.py" . --require G3`. Resolve failures before the package.
