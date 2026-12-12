# Untested approaches: elements and a last frame

Contents: [What is untested](#what-is-untested) · [When a trial is worth it](#when-a-trial-is-worth-it) ·
[The one-clip trial](#the-one-clip-trial) · [What to record](#what-to-record) · [After the trial](#after-the-trial)

Recorded November 2026. Every fact about the provider here is "not recorded" until a trial writes it down.

## What is untested

| Approach | What it would do | What is recorded |
|---|---|---|
| **Elements**: several reference images in one generation (a prop sheet, a second character sheet, a place plate) beside the first frame and the face sheet | Put components into the take that the first frame does not hold | Film 2 and the Claudia films sent at most a first frame, one face sheet and one audio window. How many reference images the provider takes, and in what order it reads them: not recorded |
| **Start plus end frame** on Seedance | Land a move on a planned final picture | Not recorded in any project. The parked take of film 2 was a Flow take made to a forced last frame |

The take plan's `approach` field calls them `seedance-elements` and `seedance-start-end` (film-motion's values);
`build_web_pack.py --plan` refuses such rows, and a `seedance-reference` row with more than one reference, until a
trial has passed, so the trial job is written by hand.

## When a trial is worth it

- A shot where something must appear that one first frame cannot hold: a prop that enters, a second character, the
  place behind a turn.
- A move that must land on a known picture, where a join (film-motion) or a cut would not do.

If a better first frame (film-stills) or a join solves it, do that instead: both are tested.

## The one-clip trial

1. **One shot, one job, one take.** Pick the shot where the result is easiest to judge. Never a batch.
2. **The director's yes for that clip's seconds**, with a number, before it runs (film-director, C7; free seconds
   count too).
3. **Inputs.** Each extra image is a whole sheet or plate, at no more than the output resolution, made and passed by
   film-stills and film-characters. A last frame is an edit of the first (film-stills), never a separate picture.
4. **The job by hand.** Copy `templates/settings.json.tmpl` to `09-takes/seedance/jobs/<id>.json` and list every image in
   upload order in `images`, with one name per image in `image_roles`, for example
   `["first frame", "face sheet", "prop sheet"]`. The builder names the files in that order
   (`1-first-frame.png`, `2-face-sheet.png`, `3-prop-sheet.png`).
5. **The prompt names every input and its role** in the `【Reference Asset Roles】` block: what each image defines,
   and for every sheet "It is never shown as a shot; its layout, its plain background and its several views are not
   used." For a last frame: "Use @Image3 as the last frame." followed by what it defines.
6. **Build and run.** `python3 scripts/build_web_pack.py 09-takes/seedance/jobs --root <film> --out 09-takes/seedance/out/web-trial1 --round trial1`.
   The director runs it on the website. If the site names the uploads differently, keep the order and use the site's
   names in the prompt.
7. **Review it like any take** (film-takes): sync cost, the lips closed on every b, m and p, the face against the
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

A passed trial is a format the director liked: write it into this file as tested, with the date and the film
(the format-capture rule is film-workflows'), and only then let film-motion's take plan use the approach for more
rows. A failed trial is recorded too, so the next film does not pay for it again.
