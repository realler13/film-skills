# Suppliers and approaches: the step 7 decision

For every shot that moves, one supplier and one approach, chosen before any prompt is written. The take plan
([take-plan.md](take-plan.md)) records the choice as the `approach` value of the row's `take` object. Prompt
wording, settings and run steps belong to the owner skill named in each row; this file says when an approach
fits, what goes in, how it fails and who owns it.

Everything here is dated November 2026. Models, modes, lengths and prices change monthly: read Flow's picker and
the provider's own quote on the day, and write what was read, with the date, into the plan.

## The table

| `approach` | Supplier | When it fits | What goes in | How it fails | Owner skill |
|---|---|---|---|---|---|
| `start-frame` | Google Flow, Frames to Video, Omni 1.2 | **The default** for every generated shot without sung or spoken words | one approved still (the first frame), a 60 to 140 word prompt | redraws a small face; resets to the first pose; settles before acting; draws text on screens unless told they stay blank | film-flow |
| `start-end` | Flow | only when the end still is a **one-change edit** of the start still (same camera, one named change) | start still, end still made as an edit of it (film-stills) | the take parks on the end frame, so its tail is unused; two separately made stills give a dissolve or a double exposure | film-flow |
| `continue` | Flow | a take is right until it parks, or a shot needs more length than one take | the earlier take's **own** frame at the cut point, unchanged | each link darkens and drifts; an edited frame makes the seam jump | film-flow, this skill section 5 |
| `elements` | Flow, Omni 1.2 ingredients or elements input | a shot that needs a prop or a sheet held exactly and a first frame cannot carry it | reference sheets as elements, with or without a still | **untested, Nov 2026**: no project used it. Try it on one clip, record the result in the take log, then decide | film-flow |
| `seedance-reference` | Seedance 2.5, reference mode | **sung or spoken lip sync** (the director's rule: Seedance when a film needs lip sync); a hard face another model keeps redrawing | the still as the first image, the face sheet, a gated window of the vocal stem | sings a line too slowly without the stem; the face drifts when the sheet is missing | film-seedance |
| `seedance-elements` | Seedance 2.5 | as `elements`, where Seedance's own elements input fits better | reference sheets | **untested, Nov 2026** (not recorded in any project) | film-seedance |
| `seedance-start-end` | Seedance 2.5 | as `start-end` | start and end stills | **untested, Nov 2026** (not recorded in any project) | film-seedance |
| `code` | Three.js, Blender, Remotion, HyperFrames | anything a model cannot do: interfaces, text, a desktop, a designed piece, real 3D light and glass, a whole coded film | edit data, assets, a render line (engine, frames, machine) | non-deterministic frames; a renderer that silently drops a layer or writes black frames | film-code |
| `still-code-move` | this skill (`scripts/photo_move.sh`, Remotion) | a still that only needs a push, pull or pan; a fallback when a take fails twice and no living person is in it | the approved still and an exact frame count | a long move on a person reads as a photograph | film-motion |
| `local-edit` | the edit itself | the still, a composite or black covers the shot; a trim, freeze or punch-in of material already held | what is already on disk | none paid; the prompt is kept only as a contingency outside the budget | film-conform, film-graphics |
| `reuse` | a clip already generated | the same picture is wanted twice | the downloaded take and a window of it | none paid. Never a second generation from one still | film-conform |

`HyperFrames` is in the code row as an option only: no project has used it (film-code holds the rule).

## Rules that decide between rows

- **Plates and sheets stay out of Flow.** "Plates, props and sheets were inputs for making the frames; they never
  go into Flow" (film 4's Flow task). They are inputs for stills (film-stills), not for takes. The exception is a
  deliberate choice of `elements` or `seedance-elements`, written into the row with the reason.
- **One still, one clip.** "No still is used by two clips ... If you want the same picture twice in the film,
  reuse the downloaded clip or part of it; do not generate a second clip from the same still" (film 4). An end
  frame is never another clip's start.
- **Lip sync is Seedance.** Film 2 learned that Veo cannot hear the song and sang an eight-word line about twice
  too slowly; Seedance with the vocal stem fixed it. Film 6 tried lip sync in Flow only, to spend nothing extra:
  each sung prompt carried the line, the tempo and the timed mouth shapes, each take was placed by its lips, and
  on 28 Nov 2026 five of its six sung close-ups were held on the approved still in the cut pending a reroll.
  A film whose lead never sings or speaks on camera (film 7: lips together in every prompt) needs neither.
- **What is on a screen, a page or a sign is post.** Every generated take asks for blank screens and blank paper
  with trackable corners; the text and pictures are drawn afterwards (film-graphics). Film 7 writes this into
  every prompt that shows a display.
- **Code first where it can do the job.** A still with a code move is free and invents nothing (rung 1 of the
  ladder). Film 2 replaced an insert the video model failed three times with an 18-frame code push.
- **Real 3D (light, glass, reflections, a 3D camera) goes to Blender** once idea, timing and look are agreed;
  flat type, graphics and compositing stay in code (film-code).
- **Never on record.** No generated approach on a real photograph or footage that the film presents as record
  ([real-people.md](real-people.md)).

## Worked examples

- **Film 4**: 107 clips, each from its own start frame; 21 also had their own end frame,
  each an edit of that clip's start with one change, except one declared pull-back (its end frame is the start
  seen from further back; "if Flow dissolves between the two instead, run it from its start frame alone").
  "End-frame clips park. A take with an end frame arrives and then stands still: note the second at which it
  stops. That tail is not used." A clip came back at about 8 s and the cut used a window of it.
- **Film 6**: Flow for the band takes (four outputs on each sung close-up, two or one on the
  rest), Blender and code for the rest of a mostly coded film.
- **Film 7**: 90 shots; 69 planned as Flow start-frame takes (Omni Flash 1.2, 720p, 4 or 6 s), 21 as
  "Local edit. Zero paid tries or generated seconds." Priced, not run (30 Nov 2026). The take plan is in
  [take-plan.md](take-plan.md).
