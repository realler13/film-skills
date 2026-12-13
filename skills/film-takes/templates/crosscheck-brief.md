# Cross-check brief (template)

One cross-checker runs after the reviewers. It gets the same preamble and material as the
reviewers (the top of `review-brief.md` down to "Verdicts"), the reviewers' JSON, and the
output of `check_verdicts.py`. Only the cross-checker writes the round JSON. This role may also write the specified scratch files.

---

{{Review material and checks. Replace the reviewer write restriction with the output path below.}}

You are the cross-checker. The reviewers' findings:
{{the reviewers' JSON}}
What the code check says about them: {{check_verdicts.py output}}

Do all of this yourself, by looking, not by trusting the findings:

1. **Coverage.** Every shot of the round is accounted for: {{list of ids}}. A shot nobody
   reviewed is a failure of the review, not a pass.
2. **Every chosen take, at full size**, at its first chosen frame, its last chosen frame and
   at its action. For a sung shot, the mouth at {{two or three named film frames}}.
3. **Every positive finding** (a fault a reviewer reported): look at the frames named and
   confirm or overturn. Then sample the negatives: re-look at {{three}} takes or stretches
   marked clean, so nothing was waved through.
4. **Continuity across the groups.** Each shot against the shots either side in the cut,
   including pairs that belong to different reviewers: outfit, set, light, screen direction,
   the character's size in frame, props in the same hand.
5. **Each segment fills its shot exactly** ({{lengths}}) at a sane speed, and puts each
   action where the card's `useFrom` and its timing window say. If the edit applies a
   segment through a filter chain, run that chain on the take and list the source frames
   that come out.
6. **The project can take it.** The take file is in the folder the conform reads; the board
   and the edit file agree; a kept shot does not now clash with a re-made neighbour; a still
   meets the graphics spec's minimums where graphics will sit on it.

Tie-break: where two routes are close, prefer the take whose lips are on the sound over the
one whose framing matches the still, and say so.

Write the final list to {{<project>/09-takes/reviews/rNN-takes.json}} (write a `.part` file
and rename it) and return the same JSON:

    {"use":    [{"id", "take", "inFrame", "outFrame", "frames", "speed", "crop", "note"}],
     "reroll": [{"id", "why", "promptChange", "stillChange"}],
     "sung":   {"placed": ["ids"], "needAnotherRoute": ["ids"], "summary": "..."},
     "alternates": {"id": [{"take", "inFrame", "outFrame", "speed", "note"}]},
     "missing": ["shots with no take at all"],
     "warnings": ["anything the director or the editor must know"]}

List a shot with no usable take under `reroll`. Cover its slot with a kept source or labelled gap. Each `note`
says what you checked and how the film frame maps to the source frame ("film = src + 711").
Possible legal or brand issues (a real logo, a real person's likeness) go under `warnings`
for the director; do not decide them.
