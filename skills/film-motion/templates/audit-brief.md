# Motion audit brief

A brief for auditors and one cross-checker. Replace everything in angle brackets. The shared part goes to every
agent unchanged; the last two sections differ per role. Adapted from the audit run on film 2 ("Please Approve").

## Shared part

You are auditing the motion of <cut name and revision> of <film>. Read <the project's instructions file>, <the
handoff file> and <the rules file> first. Use project-relative paths and a shared scratch root.

**Why.** <What was seen, by whom, in which shot and film range. What was measured. Which case is already known and
being fixed.> The director asked to make sure this does not happen anywhere else. A whole-frame motion scan only
catches a freeze when everything stops; a person who freezes while rain, lights or the camera keep moving does not
show up that way. Your job is to find those.

**Material.**
- The cut: <path> (<fps> fps; film frame n = frame n), and its frames as <FRAMES>/fNNNNN.jpg (<W>x<H>).
- Each shot's film range: <shots file>. Each shot's source segments, speeds and notes: <edit data file>
  (speed = source seconds / film seconds, <how the conform treats speeds below 1x>). The takes: <folder>.
- A whole-frame motion scan of the cut: <motion.json> (per-frame mean absolute difference at 192 px wide, and
  per-shot low-motion runs), made with `motion_scan.py`.
- Face or subject boxes per shot, if any: <path> (<which are stale>).
- Known intentional stillness, not to be reported: <shots and why>. Objects with no person may be still; a hand
  that should be acting may not.

**Method, for each of your shots.**
1. Measure motion inside the region that should move: the person's face and body (the face box grown to the body
   in wider shots), or the acting hand. `python3 scripts/motion_scan.py <FRAMES> --shots <shots file with a roi per shot>` does this. Read frames
   one at a time or in small batches; never hold every frame in memory; <the memory cap command for this machine>.
2. Flag: (a) runs of 10 or more frames (<seconds> s) where the person or the acting hand is visible and still
   while the shot goes on; (b) exact repeated frames from slow retimes or end padding, with their positions; (c) a
   shot that opens on a take still settling for 10 or more frames; (d) any move that reverses or jumps (a cut baked
   into the take, a morph).
3. Look at every flagged stretch yourself, as a strip of frames labelled with film frame numbers, and decide: a
   real defect the audience would feel, or natural stillness (listening, an acted held pose, a still object).
4. For each real defect propose the least costly fix that works, and test it:
   (i) a different in or out point, or a speed allowed by `film-takes/references/placement.md` section 1, inside the same take (measure the take's own
   motion beyond the current points to prove the new range moves);
   (ii) another take of the shot already in <takes folders>;
   (iii) only for shots with no person: a slow push made in code;
   (iv) a new take from the frozen frame, joined with a short dissolve (write its prompt by <the rules file>: the
   subject keeps moving from the first moment, the camera locked off unless the shot moves, no text).
   For (i) and (ii) keep each shot's film range and the sync its edit note describes; say so if a change would
   move the lips off the sound.

Keep scratch under <scratch>/motion-audit/<your name>/ outside the project. Auditors leave
project files untouched. The cross-checker may write only the report below. Propose new
takes without generating them.

**Return this shape.**

```json
{
  "shotsChecked": ["<every shot you checked, including those with no finding>"],
  "findings": [
    {
      "shot": "<id>",
      "film": [0, 0],
      "kind": "<frozen-person | repeated-frames | settling-open | reverse-or-jump | other>",
      "defect": true,
      "severity": "<obvious | noticeable | minor | none>",
      "what": "<one sentence>",
      "evidence": "<measurement and the path of the strip you looked at>",
      "fix": {
        "route": "<retrim | retime | other-take | code-push | new-take | none>",
        "detail": "<what exactly, and the test that shows it works>",
        "segments": [],
        "prompt": "<only for new-take>",
        "firstFrame": "<only for new-take: take and source frame>"
      }
    }
  ],
  "notes": "<anything the cross-checker should know>"
}
```

## Per auditor

YOUR NAME: <a | b | c>. YOUR SHOTS: every shot in film [<from>, <to>): <first id> to <last id>. <Special
instructions for a known case in this range.>

## For the cross-checker

You are the cross-checker. The auditors' reports: <reports>.

1. Check that together they covered every shot in <shots file> (except <shots being replaced>); audit any shot
   they missed yourself.
2. Re-check every finding marked a defect: look at its frames yourself, confirm or overturn it with evidence, and
   test its proposed fix again (for a retrim or retime, measure the new range; for a new take, check the prompt,
   pick its first frame and save it as a PNG under <scratch>/motion-audit/<your name>/frames/ with `bash scripts/extract_frame.sh`).
3. Look again at three stretches the auditors marked natural stillness, chosen where a person is on screen, to
   make sure nothing was waved through.
4. Write <report path, in 12-notes/reviews/, e.g. motion-audit-vNN.json>: `{"note", "method", "shots": [every shot with its verdict], "defects": [ranked, most
   visible first, each with its fix], "newTakes": [each with its first-frame path, prompt, join frame and the
   frames the cut will use], "editChanges": [retrims and retimes as the exact new segments for the edit data]}`.
   That file is the only project file you write. Return the same object.
