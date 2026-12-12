# Evidence rules

The standard that review, audit, verify and fix agents were held to on both films. Each rule is followed by why it
exists. Put the rules into the preamble; the quoted wording is what the scripts used.

## The rules

**1. "Frame numbers, not adjectives."** A finding names the item, the frames (film frames for the cut, source
frames for a take, and which is which), and what is seen there. Why: the next agent, and the director, can open
those frames. "Feels off" cannot be confirmed, overturned or fixed.

**2. "Look at it with your image-reading tool."** Extract frames at full size, or build a strip or a sheet labelled
with frame numbers, and open it. Why: agents will otherwise reason from file names, prompts and numbers. The
Claudia method says it as "a sheet nobody opened is not a review". For builders the same rule reads "do not report
something as done that you have not looked at". (`film-books` has the sheet tools.)

**3. "A disagreement is a lead, not a verdict."** When a measurement and the eye disagree, or two reviewers do,
neither wins by default: look again, at full size, at the frames in question. Why: on film 2 word-onset timing
from speech recognition failed on short hooks, and lip closures measured against the vocal stem decided instead
(`film-takes`). The reverse also happened: a whole-frame motion scan passed shots a person could see were wrong.

**4. "Compare honestly; if the new take is worse, say so."** A new round is judged against the plate it would
replace. Why: every round costs the director time or credits, so there is pressure to call it better. Keeping the
current plate is a valid result.

**5. Fixes only for verified issues.** "Confirm each blocker and major issue yourself (a verifier can be wrong: say
why and leave it), fix the real ones within the scope above." Why: verifiers produce plausible issues; a fix for an
issue that was not real is a new fault. Rejected issues are reported by name ("rejected: ...") so nobody raises
them again.

**6. Report what passed, and everything covered.** Verifiers "list what you checked and found right under
passed"; reviewers "list every shot you checked, including the ones with no finding". Why: silence is ambiguous.
The cross-checker computes coverage from these lists and audits the gaps itself.

**7. An empty result is a failure.** Check in the script that results are present and non-empty before calling a
round passed. Why: runs that hit a usage limit have reported success with nothing in them (recorded in the Claudia
method). The verdict of a round is computed from the fields, not read from a summary sentence.

**8. Report only issues you have evidence for,** each with where, what, the evidence and a concrete fix. Why: a
verifier told to "try to find what is wrong" without this produces a list of maybes.

**9. Judge against the story and the board, not the prompt.** A take can do exactly what its prompt says and still
be wrong for the film. Why: the prompt was a means; the board is what was approved (`film-ideation`).

**10. Proposals are tested.** A proposed retrim or retime comes with the measurement that shows the new range
works ("measure the take's own motion beyond the current points to prove the new range moves"); a proposed new
take comes with its first frame saved and its prompt written. Why: "try a different in-point" is not a fix.

**11. Least costly fix first.** Film 2's audit ranked routes: a different in-point or out-point, or a speed within
0.9 to 1.1×, inside the same take; another take already on disk; for shots with no person, a slow push made in
code; last, a new generated take. Why: the first three cost nothing and can be applied tonight.

**12. Known and intentional things are named in the preamble,** and stale data is declared stale. Why: agents treat
every oddity as a finding unless told ("that is expected: they are re-tracked next, not by you, and are not
issues").

**13. A checker must be able to fail.** A gate whose answers file can match everything is not a gate. Answers name
the item and the frames they cover and say what was seen; a wildcard is an error; an answer that no longer matches a
flag is listed as stale; and a strict run on fresh output must be able to exit 1. Why: film 4's screens report
closed every run with `"seg": "*"` answers, so each new flag was "answered" unseen, and two independent reviewers
found a blocker under each half's wildcard (`film-graphics`, `references/screens.md`, 4).

**14. A claim of FIXED is checked on the delivered file.** Why: a builder's check file said a wall showed one
character; the export still showed two. The reviewer opened the export's frames, not the builder's.

## Severity words

Use one small fixed set per job and put it in the schema as an enum, so the script can count:

- verifiers on film 2: `blocker`, `major`, `minor`;
- the motion audit: `obvious`, `noticeable`, `minor`, `none`;
- take verdicts: `usable`, `flawed`, `fails`.

## Calibration

Reviewers find faults in everything. Where the director has already judged some of the material, put those
verdicts in the preamble as anchors (in the form "the director approved shot N as it is"). Ask reviewers to separate **faults**
(fix) from **choices** (list for the director). The Claudia method caps it at two review-and-fix rounds on one piece of
work; after that the question goes to the director.

## Independence

A checker did not build what it checks, and a verifier never edits the project. After a director's notes are
applied, a fresh checker renders each note's moment (before, at, after) and reports each note done or not done,
with what it saw.

## Safety and likeness

A review pass also scans for what must not ship: a face that reads as a real person, a real logo or channel name,
anything on the project's never-list. These are reported in their own field for the director, not fixed or waved
through by the agent (see SKILL.md section 11; rules in `film-director` and `film-characters`).
