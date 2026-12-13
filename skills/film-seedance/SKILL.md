---
name: film-seedance
description: "Plan and check Seedance video takes that follow a sung or spoken line. Cut a dry vocal window, write a reference prompt, prepare a manual upload pack or inspect a kit job, and hand the returned take to review and conform. Use for lip sync, reference video, Seedance cost checks and retakes."
---

# Seedance takes

## 1. Decide at the board

Use `film-motion` sections 1 and 2 to choose the shot and record the take plan. Two existing
takes already landed within four frames of the song. Recheck usable material before a new job.

- Routing (director, 13 Dec 2026: "only lipsync on LTX for close ups"): silent picture is Flow Omni; a
  lip-sync close-up is LTX-2.5 on RunPod (locked camera and an end frame, background motion in the prompt, a
  hard stop on the pod; `film-motion/references/suppliers.md`); Seedance only when the credits allow.
- When Seedance is approved for a visible mouth, use reference mode with the real
  vocal window. Earlier generated hooks ran too slowly twice. A film may instead keep every
  mouth closed, or use cutaways and timed graphics. Ask the director before changing the design.
- For other generated video use `film-flow` section 1. Flow uses Omni (Flash 1.2 or the picker).
  Omni beat LTX-2.5 and Wan 2.2 on all four silent shots of a bake-off (13 Dec 2026).
- A difficult face may benefit from a matching sheet. A full-length face with a 38 px eye span
  drifted at 720p. Mid-thigh framing gave about 75 px and held. See `film-characters` section 9.
- For real material use `film-director` section 6. Generating motion can invent evidence.
  Speech needs the checks and one-clip trial in `references/spoken.md`.

## 2. Before a job

Pass G4 before generating pictures. Follow `film-director` section 4 for
images and spend. The director supplies Flow images. Review them full size before writing
a prompt. Two microphones in a still became two in the take. A corrected angle invalidated
a job made from the old still.

**Studio rule, checked 12 Dec 2026.** Use 720p by default, including close-ups. Use 1080p
only on confirmed cashback. Higgsfield is video only. Require the director's request and
approval for this specific job, model, length and cost. Repeat for each retry.

Use `references/routes-and-costs.md` for funding checks, historical rates, any active spending hold
and refusals. No page, tick, cap or successful dry run authorises a submission.

## 3. Build the job

Work from the film root. Set `SKILLS` to the directory containing the skills and
`S="$SKILLS/film-seedance/scripts"`. The take plan in `06-production/shot-inputs.json` owns
the shot id, supplier, inputs, length, rate, outputs and retries. Keep the approved mix intact.

1. For a sung shot, follow `references/windows.md` to cut the cleanest dry lead and record
   the exact stem, its offset to the mix, the line edges and the window start. Save the window
   in `09-takes/seedance/media/`. A wet vocal can start earlier than the voice actually sent.
2. Write `09-takes/seedance/prompts/<ID>.md` from `references/prompt.md` and the appropriate
   template. Use the approved look sheet alone when the face sheet conflicts (set `take.image_roles` to
   `["first frame", "look sheet"]` so the pack names it). A white top
   on a second sheet once replaced the intended costume. Send stills as PNG at no more than the output
   resolution; the first frame has nothing in front of the mouth, lips closed.
3. Use `references/web-pack.md` for a manual pack from the plan, kit or one hand-written job.
   For multiple references or start and end trials use `references/untested.md` first.
4. For repeatable local work use `references/kit.md`. The adapted MIT kit builds windows,
   prompts, lint reports and sync maps. Its historical USD adapter has a separate ledger.
5. Review the full board, lint and quote before C7. Unread prompts once consumed about 830 credits.
   Record the answer and pass G7 (`film-project` section 2) before requesting a take.

## 4. Return, measure and place

1. Keep originals in `09-takes/seedance/out/raw/`. Follow `film-takes` sections 1 to 4 for intake,
   verdicts and requests. Keep failed takes in logs. Check expression, wardrobe, hands, reframing
   and the silent tail. One take added words after the line. Cut before them.
2. Compare to the starting still: in reference mode it is a reference, not a guaranteed first frame. A
   head-to-knees take showed a stray disc. Cropping the
   1280x720 source to `[104, 0, 1072, 603]` restored the framing at 1.19x. Recheck detail.
   Never show a take's first two frames (the sharper input flashes there). End before a forced last frame freezes.
3. Use `film-takes` sections 5 and 6 and `references/windows.md` under “After the take comes back”.
   Trust the exact dry window for timing. Judge each phrase against the approved mix. Slowing a
   sung shot repeated frames. A second lip pass looked forced. Cut away or request a new take
   from the approved still and corrected source.
4. Use `film-conform/references/lipsync-timeline.md` for the director's placement and readback.
   A filter once left 3.4 s of singing where the director kept 60.9 s. Treat scores as review
   notes. Preserve the director's placements. Mark edits provisional only when the director
   explicitly wants to judge them in the cut.
5. Credit only what ran (`film-text` section 6a). Run `python3 "$SKILLS/film-project/scripts/check_layout.py" .`
   and report the usable result first. Put hard choices next to the picture with a recommended
   default (`film-director` section 3).

## Dependencies

The pack builder and window tools run with `python3`, ffmpeg and ffprobe (with libmp3lame for the MP3
fallback). The kit needs NumPy; its optional packages are listed in `references/kit.md`, “Run it”.
