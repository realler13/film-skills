---
name: film-shorts
description: "Plan and cut a release's Shorts after the 4K master. Use for film excerpts, talking heads, screen recordings, punch-ins, a requested new shot, vertical and horizontal exports, copy, calendar slots or Buffer drafts. Check the edit data, encoded files, links and draft ledger. Never publish."
---

# Film shorts

After the director approves the 4K master (`film-finish`), plan the set and get the C12 decision
(`film-director`, checkpoints). An early edit of the film changes both the crops and the sound under every Short.
Prepare drafts only. The director controls scheduling.

## 1. Plan the set

Use `film-project`, `references/layout.md` for paths and its `scripts/check_layout.py` before handoff.
Run examples at the film root with `SHORTS` set to this skill directory.

1. Agree the number and mix before placing dates. Earlier releases used about 15 normally and 30 for a large
   set. A larger order can come in rounds. Start with excerpts and add making-of pieces once their evidence is ready.
2. Propose a source per Short, with the reason and cost. Ask the director to pick. Reuse the final, kept material
   or the film's code (`film`), or his recording (`real`). Add `generated` only at his express request.
3. Start `14-shorts/shorts.json` from `templates/shorts.json.tmpl` (`project.json`, `paths.shortsPlan`).
   Keep one record per id with kind, source, aspect, texts and status (`plan`, `draft`, `built`, `delivered`).
   The plan holds order. The calendar holds dates.
4. In `14-shorts/PLAN.md` give each Short a distinct idea and a beat table. A hook loop or a sting alone is an
   extra. Repeating the same scene under new titles filled slots without giving viewers another story.

  | Kind | What it is | Watch for |
  |---|---|---|
  | story moment | a scene of the film, reframed | the character on screen in the first second |
  | sing-along | a chorus or hook with the words set big | the words are the film's own word data |
  | making-of | approved stills, kept earlier cuts, the method | each claim names the file it comes from |
  | pause-here detail | something in the frame worth a second look | say where to look in the description |
  | character canon | who the character is, her marks and rules | the canon's words, not a paraphrase |
  | rules or series | a rule of the method, one of a numbered set | a series runs in its order |
  | teaser | before the film is out: curiosity without the reveal; only for a film the director approved a teaser for (`film-launch`, Teasers) | no link that does not work yet; a hidden word gets a bleep and a bar |
  | sting | the shared end card alone, or a very short hook | an extra, never one of the requested set |
  | tips from screen recordings | a real tip shown on the director's own machine (film 1) | checked against the manual and on that machine |
  | to camera | the director talking about the film or the method (Branch C) | his own consented recording; **untested (Nov 2026)** |

### Beat table

Use output frames at the Short's rate. Keep source times in the plan alone.

| Frame | Verb | Object of attention | Visible change |
|---|---|---|---|
| 0 | She turns | Her face | She is already on screen |
| 45 | A card lands | Its words | New card on a new shot |
| 120 | The chorus starts | Her mouth and the words | Cut on the bar, words change colour |

Merge rows with no visible change. If the subject leaves the crop, change the crop or beat.
Watch the sample and first render muted, then listen without picture. Autoplay can hide a weak
opening and pictures can mask a gap in the sound. Adapted from MengTo/Skills (MIT, December 2026).

## 2. The opening and the two aspects

**Frame 0 of the encoded Short is the cover.** Write `frame0` and `cover: 0` in the plan.
Start on the subject or a readable card. Avoid fades, black, and the first two unstable frames of a generated take.
Never supply a separate cover, poster or later time. A batch of separate covers could not travel with the drafts.

Fill 9:16 with one full-height crop or two cropped panels stacked edge to edge.
Reject letterboxing, including a wide player on blurred fill. A half-black pack passed an earlier review.
Show the actual opening in a player on the plan page so a bad crop is visible before approval.
For `horizontal: true` derive 1920x1080 from the same ranges and reset the cards. Make both for real
footage and where requested for excerpts, typically 9:16 for YouTube and 16:9 for X.

## 3. Choose the edit

- **A, film.** Use the delivered sound and picture from `13-final/`. Follow section 4.
- **B, generated.** [Plan the extra shots and approvals](references/generated-shorts.md), then use section 4.
- **C, real.** [Plan the recording and edit](references/real-footage.md) before the session. Use
  `templates/recording-plan.md` in `14-shorts/tasks/` and `templates/real-short.json.tmpl` for
  `14-shorts/<id>.edit.json`. Use recording seconds and the format's agreed length in place of bars,
  bed and card holds. Never trim a thought just to fit.

## 4. Edit to music

Keep `14-shorts/edit-notes.md` with the reason for each range and cut. Use zero-based film frames, out exclusive.

- Aim for 28 to 34 seconds including the shared sting (last image, title, one line). The first 15 to 25 second
  packs felt cut short. Show the character in the first second.
- Use one continuous audio `bed` so the music never skips. Cover it exactly with ordered picture segments.
  Hold shots a bar or two. Cut on bars in a steady stretch. A cut in a fill or build still feels early.
  Give any off-bar cut a `reason`. Reframe at each source cut.
- Hold a card within one shot for at least `max(1.5, 1 + characters / 12)` seconds, longer if
  `film-text` section 4 reading floors require it. Cards across cuts were unreadable. Enlarge recordings and stills too.
- A crop loses the film's karaoke band. Reset a whole sung line large and accent each word at its measured
  onset (`film-text` sections 3 to 5). Omit it on card-led cuts and wherever the original line is already visible.

### Sound joins, all sources

A bar-aligned sting can still jump in level. On the encoded file compare the last 0.4 s before and first 0.4 s
after each actual audio join with FFmpeg `ebur128` momentary loudness. Measure speech on each side of a pause,
excluding the pause. Log both numbers. Over 6 dB fails. Move the join or choose another stretch and measure
again. The steady-bar and loudness tests come from huashu-motion (MIT, December 2026), untested on a pack.

## 5. Check, render and review

```bash
python3 "$SHORTS/scripts/check_shorts_plan.py" 14-shorts/shorts.json
python3 "$SHORTS/scripts/punch_in.py" 14-shorts/rf-01-slug.edit.json  # Branch C dry run
```

Check timing, layout, generated shot ids or real ranges, consent, zoom and length before rendering.
The edit file takes precedence over inline real ranges. A missing `source` in an old plan means `film`.
[Choose the renderer and inspect the export](references/render-vertical.md), including section 12 for both
aspects. The lead watches every file with sound, first frame to last. Two review passes missed visible faults.
Save sheets in `14-shorts/out/sheets/` and findings in `14-shorts/reviews/QC-NN.md`.

## 6. Second edit, texts and link audit

For an approved second edit use `film-workflows/references/models.md`, “Starting another session”.
Give the editor `templates/gemini-cut-brief.md` as `14-shorts/tasks/gemini-cut-brief-NN.md`. Request a cut
list and captions for one recording first. For speech cuts use [real footage](references/real-footage.md),
sections 5 to 10. Compare both cuts under section 5 and show the kept results side by side for a decision.
Gemini as second editor was untested in Nov 2026. Record the director's pick, numbers and supporting file
in `14-shorts/FORMATS.md` from `templates/FORMATS.md.tmpl` per `film-workflows` section 13.
Copy `lengthRange` into the plan's `formats` for validation.

### Write the copy

[Write the texts](references/texts.md), then run
`python3 "$SHORTS/scripts/check_shorts_plan.py" 14-shorts/shorts.json --strict`.
It checks presence, placeholders, the required credit, title and description lengths and estimates X counts.

Run a project link check over every text file (`14-shorts/texts/`, `15-buffer/texts/`), the calendar and the drafts
(`15-buffer/posts.json`), and read its report:

1. **This film's own links**: every `Full film:` on the video platform is this film's video, on X this film's X post.
   Copied links have sent viewers to a different film.
2. **Cross-film lists** ("Before this one") name films that are public on that day, with live links.
3. **No stale placeholder**: `[Short link]`, `[LINK]`, "coming to this channel" for a film already out, "[... X
   post]". The list grows with every one found.
4. **Three copies agree**: the text file, the calendar row and the draft. A row whose text changed after its draft
   was made is flagged, never silently pushed again.

**Edit a hard-linked text file in place**: open it `r+`, write, truncate. Never `sed -i` and never
write-and-rename: both make a new file, the link breaks, and the other names keep the old text. After any edit,
check the link count (`stat -c %h`) and that both names hold the same bytes.

## 7. Calendar and delivery

Build the player and copy page in `14-shorts/pages/` using `film-launch` section 8. Rebuild after each
delivery. Follow `film-books` section 9. Never open playback for the director unasked.
[Place approved rows](references/schedule.md), then [prepare drafts](references/delivery.md).
Reconcile actual channel and queue state before reporting. Lead with what is ready and what needs a decision.
A Short is never a Premiere and has no pinned comment (those are for the long film, `film-launch` section 2).
Buffer drafts only when the director has Buffer and approves them; otherwise the director posts directly
(`film-launch/references/buffer-film.md`, section 1).

Mark finished entries `delivered`. A correction gets a new id, version, `supersedes` and `changed`.
Keep the previous file out of the queue. When a phone overlay hides a word in 9:16, replace only the
affected version after approval. An approved 16:9 export may still be right.
