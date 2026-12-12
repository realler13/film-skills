# Presenting a decision

The director owns the taste and the money and answers in few words. A page or a sheet exists to make one decision
fast and correct. The checkpoints themselves, the spending rules and the decisions log are the `film-director`
skill's; this file is about what the director is shown.

## The rules

1. **One artefact and one question with a default** per checkpoint. Not three links and a paragraph: one page or one
   sheet, and under it "Which one? Default: A."
2. **Pictures, not descriptions.** A contact sheet, numbered stills, a five-second proof. Never "take B has a
   warmer feel": show A and B side by side with their ids.
3. **Every pick the director owes goes in one message, numbered, with the images.** They answer "1 B, 2 yes, 3 the
   second one" and go back to their day. Questions scattered over an afternoon get scattered answers.
   On a page it is different (director, 11 Dec 2026): "when you want a decision, that decision needs to come next to picture, I can't go up and down and up and down to get the number which you've decided to give to a picture." Each choice sits beside or directly under its picture or
   clip, and a choice between pictures puts "Pick this" on each picture card (`pagekit.choice`, `pagekit.pick`). A
   page never lists questions that send the director back up to find picture 3.
4. **Ids on everything.** Every still, take and shot on a page carries the id the answer will use.
5. **Say what the picture is.** Size, which frames, which clock, which cut. "Eight frames of shot 17 as the cut
   shows it, film frames 595 to 643" beats "a sheet".
6. **Faults and choices are separate lists.** A fault (six fingers, a frozen last second) is fixed without asking.
   A choice (which of two good takes, whether a slower read is better) goes to the director.
7. **Show early.** A 20 to 40 second excerpt before the whole film: one of the Claudia films was rejected for its
   look only after the whole film had been built.
8. **Nothing plays by itself, and nothing opens by itself.** Give the path or the local address. A film opened and
   played unasked drew "do not play automatically please" on film 2. Pages here use `preload="none"` or
   `preload="metadata"` and no `autoplay`.
9. **While the director is away: render, check, list paths. Spend nothing, play nothing, open nothing.**
10. **Record the answer verbatim and dated** in the decisions log. A later answer supersedes the old entry; the old
    one is never edited. A change after an approval makes that approval stale: ask again.

## Which artefact at which checkpoint

| Checkpoint (see `film-director`) | Artefact from this skill | The question |
|---|---|---|
| 3 Face and looks | a sheet of the face sheet, each look and a first frame or two, at full size | "Is this them?" |
| 4 Board | `board.html`: one card per shot with its picked frame, a note box per card | "N shots, M takes to generate (S s, about $E at list). Please flag anything by shot id." |
| 5 Prompts and cost | `book.html`: every prompt as it will be pasted, the budget line | "These N takes, about $X at list. Go?" |
| during the shoot | `book.html` rebuilt as files arrive; the director works through "ready to run" | none: it is a tool, not a question |
| after each round | one sheet per shot with the candidate takes, used frames lit | "1. Shot 12: take A or B? Default A." |
| 6 First cut | `review.html` with the excerpt, then the cut | "Accept, or what is wrong? Notes by shot id." |

Prices in a question are quoted "at list" with their date, from the provider's page that day (the `film-director`
skill's spending rules: silence never approves spending).

## A message that asks for picks

```
Three picks, then I can conform round 3. Sheets attached, ids on every tile.

1. Shot 12, the door: take A (opens fully, hand slightly soft) or take B (sharper, door stops halfway)?
   Default: A.   [12-A.jpg] [12-B.jpg]
2. Shot 25, the line: the Veo take sings it in 2.9 s against 1.6 s in the song. Run the lip-synced route
   for this one shot (4 s, about $X at list, <date>)?   Default: no, keep the current take.   [25-mouth.jpg]
3. Look "coat": is this the coat?   Default: yes.   [look-coat.png]

Nothing is running and nothing will be spent until you answer.
```

Each item names the shot, shows both options, says what differs in words a person can check against the picture,
and has a default. Money is its own numbered item and never has "yes" as its default.

## Getting notes back

- The board and review pages keep a note box per shot in the browser and have one button that copies every note as
  `id: note` lines. The director pastes that into the chat. Nothing is sent anywhere by the page.
- A long note becomes a parse: the note verbatim at the top of a notes file, then each point mapped to the shots it
  touches (the notes template is in `film-director`).
- After notes are applied, a checker that did not do the work renders each noted moment (before, at, after) and
  reports each note done or not (`film-takes`, `film-workflows`).

## What the director's browser will and will not do

- A page opened from disk (`file://`) may refuse the clipboard and downloads, and keeps its ticks apart from the
  same page served over `http://127.0.0.1`. Serve it (`scripts/serve.sh`) and keep to one address.
- A browser's video player does not reliably show a caption track embedded in an MP4. When captions matter, say so
  and give the `.vtt` file (the review template loads it as a separate track, off until selected).
- A phone is a different screen: if the film will be watched on one, send a frame to be looked at on one.

## Sending a page outside the machine

A working page is private by default: it holds unreleased pictures, prompts, reasons and file paths.

- Build a separate copy with `build_book.py ... --public --forbid NAME` (repeat `--forbid` for each personal name,
  account or machine name). It refuses to write a page whose data holds a home-folder path, an email address or a
  forbidden word, and leaves out the build time.
- Read the built page once yourself before it goes: reasons and notes were written for the team.
- The page links to image files; a copy elsewhere needs those files beside it, in the same relative places. Copy
  the pictures the page shows into the copy's folder; do not turn them into base64 inside the page.
- A page that shows a real person, or a reconstruction of one, goes only to people the consent covers, and its
  cards carry the reconstruction label (the `film-director` skill's rules for real people).
