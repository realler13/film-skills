# The lip-sync checkpoint: the director places the sung takes

Read this right after the sung takes (Seedance or any other lip-synced supplier) land, and before any cut is built
around the singing. It is the rule of `film-seedance` and `film-conform`, and the tools are in this skill's
`scripts/` (`lipsync_timeline.py`, `open_lipsync_editor.sh`, `lipsync_readback.py`); the pick page that comes
before or beside it is in `film-books` (`scripts/build_lipsync_pick.py`).

Contents: 1 what went wrong on film 8 · 2 the rule · 3 the takes file · 4 the commands, in order · 5 what to look
at after each step · 6 Kdenlive, not Remotion Studio · 7 what is not settled · 8 what could be automated later.

## 1. What went wrong on film 8 ("Post-Quantum Now", 6 Dec 2026)

- 24 Seedance takes, 107 s of singing. The automatic sync filter, the frame reviews and the cut builder together
  left **3.4 s** of singing in rough v26, about 2 % of the film; 21 of the 24 takes were on screen for 0.0 s.
- Each step was defensible on its own: a weak measured lag (correlations of 0.24 to 0.45), frame reviews that rated
  mouth rows high, a cut builder that kept every high row's frames out, a rule against mouths on a repeated phrase
  tail, and cover footage filling the holes. Nobody showed the director what had been thrown away; he found out by
  watching the cut.
- In Kdenlive, by eye and ear, the director **kept 19 takes and hid 5: 60.9 s of singing**, 18 times what the cut
  had used. He slid most kept takes later than the measured placement, by 6 to 34 frames, **median +17 frames**
  (0.57 s at 30 fps). Three moved much further (-98, -67 and +121 frames): those are re-placements, not small
  corrections.
- A sync score had been used as a gate. A take with a loose middle can still hold three good seconds; the filter
  dropped the whole take. "Not proven in sync" was treated as "out of sync".

`lipsync_readback.py` run on the director's saved project prints exactly these numbers (kept 19 of 24, 60.9 s,
median +17, range -98 to +121), which is how this port was tested.

## 2. The rule

1. **Right after the sung takes land, build the lip-sync timeline** in Kdenlive: the master WAV, the dry vocal stem
   with its waveform, and every take **full length on its own track at the measured lag**. The director places
   them. This is the lip-sync checkpoint; no cut is built around the singing before it.
2. **Placed takes are locked.** The cut builder never removes, trims or replaces a take the director placed. A
   review row on a placed take becomes a note for him, not a cut.
3. **The automatic lag and the sync scores are hints, never gates**: the lag is the starting position on the
   timeline, a score or a review row is a label beside the take. Absence of proof of sync is not proof of bad sync.
4. **Any tool that drops material lists what it dropped**, with seconds, on the review page (`film-books`), so the
   director sees what is not in the cut. `lipsync_readback.py` lists the takes he hid; a cut builder must list the
   sung seconds it left out and why.
5. Learn from his placements: compare the placed takes with the measured lags (`lipsync_readback.py` prints the
   median and range of the slides) and keep the result in the project's notes for the next film.

## 3. The takes file

One JSON file per round, written by the project from its take records (film-takes' sync measurements, the windows
the takes were made from). Paths are relative to the project root.

```json
{
  "fps": 30,
  "frames": 5460,
  "width": 1280, "height": 720,
  "master": "01-song/media/<song>.wav",
  "vocal": "<the dry vocal stem>.wav",
  "cut": "11-cut/out/<slug>-rough-v05.mp4",
  "takes": [
    {"take": "S140-t01", "shot": "S140", "file": "09-takes/seedance/out/S140-t01.mp4",
     "w0": 41.25, "lag": -0.458, "slot": [1230, 1290],
     "r": 0.32, "section": "Chorus 1", "action": "what the shot shows",
     "verdict": "FIX", "reason": "the earlier review's words", "usedSeconds": 0.0}
  ]
}
```

- `w0`: master seconds where the take's audio window starts, **the window the take was made from** (the dry stem
  window). Film 8 first read another window file whose start was 15 to 17 frames earlier for 14 of the 19 kept takes,
  which put them that much early on the first timeline: the window must be the one sent to the supplier.
- `lag`: the measured lag in seconds, positive when the mouth is late (`film-takes`, `scripts/take_sync.py`).
- `start` may replace `w0` and `lag`: the film frame of take frame 0, given directly.
- `fps` and `frames` of a take are read with ffprobe when absent. `slot` (film frames) puts a guide at the shot's
  place in the shot list.
- `cut` (optional) puts the current cut on the lowest video track, so the takes are placed in context.
- `r`, `section`, `action`, `verdict`, `reason`, `usedSeconds` are only shown on the pick page.

Per take, on the film clock (frame 0 = sample 0 of the master): `start = round(fps x (w0 - lag)) + offset`, the film
frame where take frame 0 sits. `trimIn` and `trimOut` (exclusive) count take frames at the take's own rate. The used
part plays at 1x from `start + ceil(trimIn x fps / takeFps)` to `start + ceil(trimOut x fps / takeFps)`: a sung
take is never retimed.

## 4. The commands, in order

Run from the project root. Commands handed to the director use full paths, because the skill folders are not on
his PATH (`film-workflows`).

```bash
# 0. (optional) the pick page: every take with the master at its lag, keep/drop, IN/OUT by frame (film-books)
python3 ~/.claude/skills/film-books/scripts/build_lipsync_pick.py 11-cut/lipsync-r01-takes.json \
    --out 09-takes/pages/lipsync-pick.html --media 09-takes/seedance/out/pick \
    --words 03-review/analysis/words.json --key <slug>-lipsync-r01

# 1. the timeline: base layout (rewritten each run) and the Kdenlive project (written once, never overwritten)
python3 ~/.claude/skills/film-conform/scripts/lipsync_timeline.py 11-cut/lipsync-r01-takes.json \
    --base 11-cut/lipsync-r01.json --project 11-cut/lipsync-r01.kdenlive
python3 ~/.claude/skills/film-conform/scripts/lipsync_readback.py 11-cut/lipsync-r01.kdenlive --check   # 0 differences

# 2. the director places the takes (through a render slot)
~/.claude/skills/film-workflows/scripts/render_slot.sh --slot 1 --mem 8G -- \
    ~/.claude/skills/film-conform/scripts/open_lipsync_editor.sh 11-cut/lipsync-r01.kdenlive

# 3. read his placement back: the locked input of every later cut
cp 11-cut/lipsync-r01.kdenlive 11-cut/lipsync-r01-director-<date>.kdenlive        # a dated safety copy
python3 ~/.claude/skills/film-conform/scripts/lipsync_readback.py 11-cut/lipsync-r01.kdenlive \
    --out 11-cut/lipsync-r01-edit.json
```

`--dry-run` on `lipsync_timeline.py` and `build_lipsync_pick.py` prints the layout and writes nothing.
`lipsync_timeline.py --offset N` adds N film frames to every start (section 7 before using it).

## 5. What to look at after each step

- **After step 1**: the `--check` read-back reports 0 differences (the round trip is exact); `melt` loads the project
  (the script runs it when installed). Open it once yourself: every take on its own named track, the vocal stem's
  waveform visible, the guides at the shot slots. Takes that overlap are normal here.
- **After step 3**: the printed differences per take (`start +17`: the take plays 17 frames later), the NOTE lines
  (takes with no clip, split clips, a take on another take's track, overlaps between used takes), the kept count,
  seconds and slide median. Overlaps between used takes are a question for the director, not something to resolve
  silently. Then build the cut with the placed takes locked, and say on the review page what the cut left out.

## 6. Kdenlive, not Remotion Studio

Film 8 tried both. In Remotion Studio the takes' timing came from the composition's props, so the timeline could not
drag them, and **a double-click on a clip opens the code**. Nudging number props with the arrow keys worked but was
slow, and the props needed two fixes to work at all: **every frame number needs `step 1`** (Studio steps by the
schema's `multipleOf`, 0.0001 without it) **and integer validation** (Studio saved 206.0001 while its field said
"expected int"; the reader refuses anything that is not a whole frame). The same holds for any number field a person
edits in a page (the pick page's IN and OUT fields have `step=1` and are rounded). For placing takes against audio,
use Kdenlive: drag, trim, switch a track off. Both round trips were tested at 0 differences.

## 7. What is not settled

- **The sign or size of the lag correction.** On film 8 the automatic placement was early by about half a second.
  Not proven: whether the correction was applied with the wrong sign, or was only too small. Before trusting the
  lag on a new film, compare the first takes the director places with their measured lags (step 3's summary) and
  check the sign in the code that turns the lag into a window and a start. Only then use `--offset`.
- Whether the slide depends on the phrase or the take, rather than being one offset: not measured.

## 8. What could be automated later (none replaces the pass by eye)

- A phoneme check: force-align the dry vocal to the lyrics (a forced aligner, or word timestamps), then check the
  mouth per phoneme from face landmarks per frame (closed on m, b, p; open on vowels), for a per-word verdict ("'now'
  at 10.6 s: mouth open 3 frames late") instead of one correlation per take.
- Calibrate any such check on the director's choices (the kept and hidden takes, his slides) and measure how often it
  agrees with him on held-out takes before it decides anything.
- A running sync curve per take, so the good stretch inside a loose take is visible and can be kept.
