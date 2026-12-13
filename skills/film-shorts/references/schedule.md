# The schedule

When each Short goes out, on which channel, and what the build refuses. Platform behaviour and the caps are as
the director set them in November 2026: re-check them with him for every release.

Contents: 1 one calendar · 2 caps live in the calendar · 3 worked example: the caps of 30 Nov 2026 · 4 the rules
between channels · 5 placing a pack · 6 gates per Short · 7 what is already posted.

## 1. One calendar

- **One calendar is the source of truth** for every film and channel: data with a builder that fails on a broken
  rule, and pages that only read it (`film-publish`). A date anywhere else is a copy.
- The Shorts plan (`14-shorts/shorts.json`) holds the intended order only (`schedule_note`); the dates are the calendar's.
- **The director's own scheduled or posted rows are never touched**: no new time, no new text, no draft. They carry
  flags (`scheduled`, `posted`, or "scheduled by him" on X) and are exempt from the caps; when they push a day over
  a cap, the build warns and names them, and he decides.
- Prepare drafts only. See [delivery.md](delivery.md).

## 2. The caps live in the calendar, and its build enforces them

- The caps are data of the calendar (its rules and its builder), not prose in a skill and not remembered by an
  agent. In film 4's calendar the caps sit in the builder's checks, each with the date and the director's words
  that set it as a comment, and the rules text of the calendar data says the same in plain words.
- The build **fails** on a row of ours that breaks a cap, and **warns** when only the director's own rows push a day
  over.
- When the director changes a cap, change it in that one place the same day, rebuild, and run the re-plan if rows
  now break it. A re-plan is a script that writes a new calendar file beside the old one and lists every moved row;
  it runs only after his yes.

## 3. Worked example: the caps of 30 Nov 2026 ("X 5/5/4")

Historical limits from film 4. Check live counts and dated decisions before placing each pack.
A later exception for one slot or a higher cap needs explicit approval recorded against its scope.
Never apply it across other channels or dates.

| Channel | Rule |
|---|---|
| X | planned rows of ours at most **5 a day to Wed 23 Dec**, **4 a day from Thu 24 Dec**; replies in a thread do not count; no two posts at one time; no X on 25 Dec, 31 Dec and 1 Jan; a release day is the film post plus at most two others |
| YouTube Shorts | at most **3 a day from 30 Nov to 13 Dec** (the one-per-film rule relaxed), then **at most 2 a day and 1 per film** |
| Both | Shorts the director scheduled himself (YouTube Studio, X, or "scheduled" in the scheduling tool) are exempt |

Earlier caps, kept as history: 2 Shorts a day across all films (26 Nov, when the director felt he "was posting like
crazy" without a plan); X "target 3, at most 4" (28 Nov). A cap is a ceiling, not a target.

## 4. The rules between channels

- **A Short's X post goes the same day after its YouTube time, or the next day.** Never before its YouTube day, and
  on the same day only after the YouTube time (the build fails both). Plan both slots together, in one row pair.
- **One release a week** (the director's process of 30 Nov 2026, step 13; film 4's calendar re-plan of that day
  made it final). In December 2026 that was Thursdays, YouTube 08:30 and the X film post 09:00 Pacific. A release day carries the film post plus at most
  two other X posts.
- **Freshness over spacing when content risks going stale** ("we can't let the content become stale"): near a
  release, mix the new film's Shorts with the older films' rather than hold them back for even gaps.
- Shorts that share more than about 15 s of sound go several days apart; a numbered series runs in its order.
- **No Short under 28 s is reused on X** (the director, 28 Nov 2026, about the first short packs).
- Hashtags on X: none on a Short's thread (`texts.md`).
- A Short that repeats the idea or title of a Short already scheduled is placed far from it, or dropped. Check the
  calendar text for repeats before placing a pack.

## 5. Placing a pack

Use a project placement script in `tools/` with this behaviour.

- It reads the Shorts plan (`14-shorts/shorts.json`), the texts (`14-shorts/texts/`) and a slot list, and writes a row per eligible channel and approved aspect into the
  calendar data, new file beside the old and renamed into place.
- A row already there is replaced, unless the director scheduled or posted it: then it is left alone.
- Do not place a Short awaiting approval. Show the decision on the plan page only.
- `--dry-run` prints the rows; the calendar build runs after it and must pass.
- Slots: a fixed set of daily times (film 4: 08:30, 12:30, 17:30 Pacific for YouTube; 09:00, 12:30, 17:30 for X,
  a fourth at 20:00 only when needed). Write the slot list as data so a re-plan can move a whole pack.

## 6. Gates per Short

Each planned Short carries `notBefore` (a date: the film's release, a fact that becomes true) and `waitsOn` (its
build, a recording, a required source). The calendar shows a gated row as waiting and the sync skips
it with the reason.

## 7. What is already posted

**Check the channel, not the repository.** Build the "posted" list from the channel's public list of videos,
matched by exact title and video id. Compare with the live queue before trusting counts. In one pack every "ready" Short of a film had already been made public by the director,
while the repository still called them ready.
