# One-clip trials for elements and last frames

In November 2026 the standard job held a first frame, one sheet and a voice window. Film 8
subsequently tried extra prop references. That test did not establish a general input limit
or prove the order for other providers. A forced last frame parked on a Flow take. Seedance
end-frame behaviour remains unverified for a new setup.

`scripts/build_web_pack.py --plan` rejects `seedance-elements`, `seedance-start-end` and
reference rows with more than one sheet. A successful trial does not change the parser.

## When a trial is worth it

- A shot where something must appear that one first frame cannot hold: a prop that enters, a second character, the
  place behind a turn.
- A move that must land on a known picture, where a join (film-motion) or a cut would not do.

If a better first frame (film-stills) or a join solves it, do that instead: both are tested.

## The one-clip trial

1. **One shot, one job, one take.** Pick the shot where the result is easiest to judge. Never a batch.
2. Obtain the per-job approval in `film-seedance` section 2, including on an allowance.
3. Use whole approved sheets or plates at most the output resolution for this trial. For
   end frames follow `prompt.md` under “First and last frames”.
4. **The job by hand.** Copy `templates/settings.json.tmpl` to `09-takes/seedance/jobs/<id>.json` and list every image in
   upload order in `images`, with one name per image in `image_roles`, for example
   `["first frame", "face sheet", "prop sheet"]`. The builder names the files in that order
   (`1-first-frame.png`, `2-face-sheet.png`, `3-prop-sheet.png`).
5. **The prompt names every input and its role** in the `【Reference Asset Roles】` block: what each image defines,
   and for every sheet "It is never shown as a shot; its layout, its plain background and its several views are not
   used." For a last frame: "Use @Image3 as the last frame." followed by what it defines.
6. **Build and run.** `python3 "$S/build_web_pack.py" 09-takes/seedance/jobs --root . --ids S03 --out 09-takes/seedance/out/web-trial1 --round trial1`.
   Replace S03 with the trial id. The director runs it on the website. If the site names the uploads differently, keep the order and use the site's
   names in the prompt.
7. **Review it like any take** (film-takes): sync cost, sampled lip closures on b, m and p, the face against the
   sheet, and each element against its sheet at full size. Hand and prop faults are REDO.

## What to record

In the trial's report in `09-takes/reviews/`, dated, with the director's verdict in `DECISIONS.md`:

- the provider, the model name as the site showed it, the mode, the route (website, MCP or CLI, API);
- every input in order, the names the site gave them, and how many images it accepted;
- whether the audio reference was kept (the take's mouth follows the window) or dropped;
- per element: present, recognisable, drawn from its sheet, or ignored;
- for a last frame: whether the take reached it, parked on it, or dissolved into it, and from which second;
- the seconds and credits spent, from the provider's own figure;
- the verdict: PASS, FIX or REDO, and why.

## After the trial

Follow `film-workflows` section 13 to record the format and failed tests. Ask before
extending a method to other shots. Until the plan reader supports the format, use reviewed
manual jobs with the same checks and approvals.
