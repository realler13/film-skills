---
name: film-ideation
description: "Plan a film, music video or documentary through the director's approval of the scenario and research (C1 to C3). Use for pitches, lyrics, a treatment review, Suno or ElevenLabs music auditions, choosing a song by ear, measuring the master WAV, a scenario shortlist, a paper edit, a storyboard, a shot list, a design panel, or fact-checking gags and screen copy. Hand the approved plan to film-project at G3."
---

# Film ideation

Start from the brief and finish with an approved plan on the recording's clock. Leave image and video generation to later stages.

**Folders** follow `film-project` section 3. Read `00-brief/` and the stage instructions first. Use `01-song/` for music,
`02-treatment/` for drafts, `03-review/` for reviews and analysis, `04-archive/` for real sources,
`05-research/` for evidence and `06-production/` for the shot list. Run commands from the film root with
`$SKILLS` set to the directory containing the skill folders. Paths like `templates/pitch.md` are relative to this skill.

## Decisions and scope

- Use `film-director` sections 3 and 4 for decisions, director pages and spending, including the current hold.
  A team once treated defaults on unseen pages as approvals. Ask for the director's actual answer.
- Follow `film-project` section 6 to record each answer and supersede it when inputs change.
- Give page data to the lead for `film-books/references/pagekit.md`, “Decisions sit next to their pictures”
  and “Checks”. The listening page needs a decision beside each playable take.
- For real material, apply `references/real-people.md`, “The four rules”, from the pitch on. For documentaries,
  start with `references/documentary-structure.md`. A paper edit needs actual selects before it can promise a scene.

## 0. Find the idea

Read `00-brief/brief.md` and `00-brief/FIRST-CONVERSATION.md`. Fill gaps from
`film-director/templates/first-conversation.md`. Keep any scores as supplied. The director once picked an 86 over a 94 for reasons
the numbers alone missed.

Use `templates/pitch.md` for three distinct pitches. If a pitch needs more than 120 words, narrow the premise.
Give the lead a job in this world and one device that carries the idea. In film 2 a permission dialog spread
from a phone to every surface. Test the device before the director picks a pitch.

- Can a stranger grasp it in a second and see it within three?
- Does its meaning change at least twice? Can you describe the last shot by what it does?
- Can the team build it? Decorative devices rarely survive a full shot list.

## 1. Draft and review the words and treatment (C1)

1. Start `05-research/RESEARCH.md` before writing factual lines. Follow `references/research.md` sections 1-6
   for claims, the audience test and the four checks on real clips. Keep rejected leads and the reason.
2. Use `references/sound-stage.md` sections 1-3 for the writing brief, versioned lyrics, score and factual review.
   Ask an independent reader to find the strongest objection (`references/treatment-review.md`).
3. Show the director that objection and the writer's answer with the score, research status and open issues.
   Obtain C1 for the words and treatment. A draft approval alone authorises no music spend.

## 2. Audition music and measure the pick (C2)

Use `references/sound-stage.md` sections 4-10 for the round approval, text-only Suno brief, listening checks,
embed page, ear pick, download and intake. For an approved ElevenLabs comparison see section 6 there.
A song chosen from a description once cost a second shoot. Only the director chooses, by ear.
If the hook repeatedly fails, use `film-hook` sections 3-7 and bring the new tests back to the same listening page.

## 3. From the recording to C3

Use `references/scenario.md` to turn the measured cues into a shortlist, separate suggestions and the
director's pick. Apply `references/storyboard.md` sections 1-8 to the shots. Every new film has a storyboard from
here on, a drawn panel per shot (director, 13 Dec 2026: "needs to be in the skill, so we have it from the get go"). Check the research and shot list
and record C3 before handing the package to `film-project` section 2. A code-only film uses the same song
clock. Follow `film-project/references/gates.md`, “Variants”, for the build brief.

| When needed | Read or run |
|---|---|
| A lighter board, a documentary audit or an automated package | `references/storyboard.md` section 9 onwards, `templates/board.json.tmpl` and `scripts/check_board.py`. The board supplements the required gate files. |
| Several plausible designs | `references/design-panel.md` for the inventory, competing approaches, scored recommendation and addenda. |
| Jokes, headlines, figures, quotes or factual lyrics on screen | `references/screen-copy.md` for reading time, source checks and `scripts/check_facts.py`. |

Use `python3` and each script's `--help`. Audio intake also needs ffmpeg and ffprobe. If a tool is missing,
report which checks remain open. Never claim a gate passed from a manual reading.
