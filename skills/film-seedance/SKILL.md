---
name: film-seedance
description: Makes Seedance 2.5 takes, the second video supplier after Google Flow and the route whenever a film needs lip sync, for sung or spoken takes moved to the real voice in reference mode. Reads its rows from the take plan, builds the job (first frame, face sheet, a gated window of the vocal stem), the structured prompt, whole-second takes of 4 to 15 s, upload packs and the generate-now rows, placement by measurement, and the three routes (website by hand, plan credits by MCP or CLI, the API through the adapted Claudia kit) with what each costs. Use when asked to 'write Seedance prompts', 'make her sing this line', 'lip-sync a take to the vocal', 'build the Seedance pack', 'the Seedance rows of the take plan', 'run the kit', 'how much will these takes cost', or 'Veo sings too slowly'.
---

# film-seedance

Folders: work inside the project layout of film-project (references/layout.md); this skill writes to
`09-takes/seedance/` (`prompts/<ID>.md`, the shot book `book.json` and `lyric.txt`, the spend ledger `ledger.jsonl`,
tracked sync maps in `sync/`, the vocal windows in `media/`, the kit's build folder in `out/build/`, its take folders
in `out/takes/`, upload packs in `out/web-rNN/`) and the Seedance clips of `09-takes/generate-now.json`; the director
saves website downloads in `out/raw/` under the site's names, and film-takes ingests them. It reads
`06-production/shot-inputs.json`, `08-frames/out/current/`, `07-sheets/out/cast/` and `01-song/`; never create new
top-level folders; run check_layout.py before reporting done.
A page is done only when its screenshots at desktop and 390 px, light and dark, have been looked at.

Seedance 2.5 in reference mode takes images **and an audio clip**, and moves the mouth to that audio. This skill
makes those takes: one job is a first frame, a face sheet, a few seconds of the real voice and a prompt written like a
script. It works for any character and any film. The examples are from two sources, always labelled: "film 2" is a
music video made in November 2026 ("Please Approve") and "the Claudia films" are the ten films of an open character
whose kit this skill adapts. Films 3 and 4 of the same series used no lip sync at all, by rule, and film 6 kept its
sung shots in Flow; their contribution here is the tool decision (section 1).

Terms used the same way throughout: a **job** is one request for one **take**; the **window** is the job's audio
clip; the **stem** is the voice alone; the **sheet** is the face-on reference sheet; the **book** is `book.json`, the
shot book; the **kit** is `scripts/kit/`.

Every price, quota and model version in this skill was recorded in October or November 2026. Re-check before quoting.

## Rules that come first

1. **Real people.** No likeness of a real person without their consent: not a face as a first frame or sheet, not a
   voice as a window. Label generated or reconstructed material on screen or in the credits. Never present a
   generated take as archive footage. Keep generated characters clearly fictional or consented, and keep real names
   and brands out of prompts (the book's `lint.names`). Details for speaking shots: `references/spoken.md`.
2. **Money.** Nothing that costs money or credits is sent without the director's explicit yes and a cap, given at
   checkpoint C7 for the take plan (film-director). Print the provider's own quote; never quote a remembered price.
   One take per job. While the director is away, spend nothing.
3. **Never route around a refusal.** A provider's filter decline is free and final for that reference on that
   service: do not re-grade or blur the image, and do not make a silent take and put a mouth on it afterwards.
4. **Fix the source, not the take.** A fault in the first frame is in every frame of the take. Fix the still first
   (film-stills), then run the job.
5. **The director places the sung takes.** Right after they land, and before any cut is built around the singing,
   every take goes full length on its own track of a Kdenlive lip-sync timeline at its measured lag, over the
   master and the dry vocal waveform, and he places them (section 9). Placed takes are locked: the cut builder never
   removes them. The measured lag and the sync scores are hints, never gates, and any tool that drops material
   lists what it dropped.

## 1. When Seedance, and when not

| The shot | Use | Why |
|---|---|---|
| Someone sings or speaks and the lips must land on the real audio | **Seedance, reference mode, with the stem** | It hears the voice. Learned on film 2's sung shots: Veo sang the hooks too slowly, twice; Seedance with the vocal stem as the audio reference fixed it |
| A hard face shot where another model keeps redrawing the face | Seedance with the sheet | In film 2 it kept the face Veo lost: the sheet as the second image holds eye colour and freckles |
| A silent shot of the character | Whichever route already works and is paid for (film-flow), or Seedance without audio | Do not spend where the cheap route works: film 2 marked two sung shots "not needed" because the Veo take was already on the song |
| No person in the shot | film-flow, or Seedance image-to-video (`templates/seedance-noface.md`) | No sheet and no audio needed |
| A real photograph or archive shown as a record | **Neither.** Move it in code (film-motion) | Image-to-video invents pixels |

How a shot should move at all is film-motion's decision. This skill starts once the answer is "a Seedance take".

**The director's rule (decided 25 November 2026): when a film needs lip sync, it goes through Seedance**, with the
song's own vocal stem. No HeyGen avatars and no Grok for lip sync (both below). In the director's process Seedance is
the second supplier of step 7: Google Flow is the default for every take (film-flow), and a shot goes to Seedance only
when film-motion's take plan says so, row by row.

**Whether to lip-sync at all is a design decision.** A film whose lead never sings, mouths or speaks on camera is
legitimate and removes the hardest problem (film-flow). Films 3 and 4 had no lip sync by rule. Film 6
kept its sung shots in Flow with no extra spend and dropped Seedance: Flow cannot hear the song, so each sung prompt
carried one short line, the tempo and the timed mouth shapes, and each take was placed by its lips afterwards
(film-flow, film-takes). Decide it at the board, not shot by shot.

| `approach` in the take plan (film-motion's values) | Status, November 2026 | What goes in |
|---|---|---|
| `seedance-reference`: first frame, face sheet, window | **Used** (film 2, ten jobs; the Claudia films) | the still, the sheet, the stem window |
| `seedance-reference` with no reference: first frame only, no sheet, no audio | Used for shots with no face (Claudia films) | the still |
| `seedance-elements`: several components (a prop sheet, a second sheet, a place plate) in one generation | **Untested.** No project sent more than a first frame and a sheet; how many reference images the provider takes is not recorded | written by hand for a one-clip trial (`references/untested.md`) |
| `seedance-start-end`: start plus end frame | **Untested, not recorded in any project** for Seedance. Film 2's take that parked on a forced last frame was a Flow take | one-clip trial, same protocol |

Elements might fit when the first frame cannot hold everything the take needs: a prop that must enter, a second
character, a place the camera turns to. Until a trial passes, those shots are solved with a better first frame
(film-stills) or a join (film-motion).

**Other lip-sync tools, as weighed in November 2026** (free quotes and published pages only; re-check). Two kinds
were researched for film 4 and declined by the director, so Seedance stays this skill set's route:

- **A talking-portrait tool (HeyGen)** takes your still and your own audio, costs roughly a quarter as much per
  second, and makes "a portrait that talks, not a performance in a world": clear mouth shapes, but head motion that
  does not come from the scene. Its singing claims were marketing; nothing published tested singing. The director
  did not like its avatars.
- **A general video model with its own generated audio (Grok Imagine)** cannot take your vocal, and a tool that
  cannot take your own vocal cannot sing your song. At best it is cheap B-roll; with no face sheet, identity rests on
  the first frame alone, and its habit of making people talk is a risk in a mouth-closed film.

Two questions to ask of any such tool before testing it: can it take the film's own vocal window as input, and
does the vendor train on what is uploaded (a director may accept that for one film and not for another:
film-director, Spending).

## 2. From the take plan

Step 7 starts from film-motion's take plan, which lives in `06-production/shot-inputs.json`: one `take`
object per shot row (film-motion owns its schema, `film-motion/references/take-plan.md`; there is no separate
take-plan file). A row whose `take.supplier` is `seedance` is a job for this skill. What the row gives, and where it
goes:

| `take` field | Becomes | Note |
|---|---|---|
| row `id` | the job id, the pack folder, the take names | never renumbered |
| `inputs.still` | `@Image1` | film-stills; Claude looks at it at full size before writing the prompt |
| `inputs.references` | `@Image2`, the face sheet | film-characters; one file. None: image-to-video from the still. Two or more is elements, refused until its trial |
| `inputs.stem` | `@Audio1`, the gated window (section 4) | exactly `secondsPerOutput` long; none only with `silent: true` |
| `promptFile` | `prompt.txt` | `09-takes/seedance/prompts/<ID>.md`, written by Claude from the still, from `templates/seedance-*.md` |
| `secondsPerOutput` | the duration; the page's seconds | whole seconds, 4 to 15 |
| `outputs`, `retries`, `rate`, `ceiling` | cost at full retries = (outputs + retries) x seconds x `rate.amount`, checked against the ceiling | `rate.read` dates the price |
| `stillSha256` | the stale check | a new still makes its prompt stale: look again, rewrite |
| `approach` | `seedance-reference` | `seedance-elements` and `seedance-start-end` are refused until their trial passes |

```sh
python3 scripts/build_web_pack.py --plan 06-production/shot-inputs.json \
    --out 09-takes/seedance/out/web-r01 --round r1 --budget 60 --generate-now 09-takes/generate-now.json
```

`--plan` builds the same jobs as a kit jobs folder, runs the same checks plus the stale and ceiling checks, prints the
credits, and with `--generate-now` merges this skill's clips into the generate-now list that film-flow's
`make_flow_cards.py` writes (`{"clips": [...]}`). It replaces only the Seedance clips and keeps the others; film-flow
keeps the non-Flow clips in the same way, so the two may run in either order. film-books renders the file. On the kit route the
shot entries of `book.json` are written by hand from the same rows (`id`, `first_frame`, `duration`; no converter
exists), and the take plan stays the source of seconds and credits. Details: `references/web-pack.md`.

**The seconds are spent only on the director's C7 yes with a number** (film-director): the take plan and its cost are
approved before any take, free seconds included, because free seconds are a budget too.

## 3. The job

Three inputs, in this order, and a prompt:

| Name in the prompt | What | From |
|---|---|---|
| `@Image1` | The first frame: look, place, light, the camera's starting view. Nothing in front of the mouth; lips closed | film-stills |
| `@Image2` | The face-on reference sheet: face, hair and skin only; never shown as a shot. A whole sheet, never one face crop | film-characters |
| `@Audio1` | The window: the stem alone, exactly as long as the take | section 4 |

Settings go in the request, not the prompt: reference (omni) mode, a duration in whole seconds from 4 to 15, 720p
(1080p for a close-up shown large), the film's aspect ratio, sound on. Send stills as PNG at no more than the output
resolution. Never start two takes from the same first frame unless one continues the other.

The take's own soundtrack is thrown away. The real song or recording is laid back over the picture in the cut
(film-conform).

## 4. The window

Full recipe, numbers and failure table: `references/windows.md`.

1. **A line table from the stem's level**, not from speech recognition: a recogniser puts the word after a pause up
   to 2 s early. Building the table and separating stems is film-takes' subject; the kit's `songmap` does it.
2. **Hand-correct what the table gets wrong** and record why: the book's `line_fixes` and `line_fixes_why`. In film 2,
   24 lines needed it before any window was right.
3. **A 0.7 s silent lead-in** before the first word (0.5 to 1.0 copies best), so the mouth starts closed.
4. **Whole seconds**, 4 to 15, long enough to reach about 0.9 s past the last word and to the end of what the cut
   shows of the shot.
5. **Gated to this take's own lines**: silent outside them, 20 ms fades, never into a neighbouring line.
6. **One take per job**, one or two lines per take (one line for anything fast).

With a book, `shotbook build` cuts every window. For a single take:

```sh
python3 scripts/cut_window.py 01-song/out/stems/lead.wav 09-takes/seedance/media/S22-vocal-window.wav \
    --start 35.62 --end 37.42 --prev-end 35.40 --next-start 37.47 --mp3 --json
```

It writes exactly the whole-second length, reports where the voice sits and its level, and refuses a silent stem
(a stem separator can write all-zero files and exit 0: always check a stem's level).

Before cutting, **check the shot's whole film range against the words**, not only its own line. If the cut shows the
shot past the start of the next line, that word must be in the window, or the lips will be closed on it.

## 5. The prompt

Templates: `templates/seedance-sung.md`, `seedance-silent.md`, `seedance-noface.md`. Fixed sentences, rules and a
worked example: `references/prompt.md`. The skeleton, about 200 to 400 words, each thing said once:

```
【Audio Policy】 The soundtrack is @Audio1 itself, copied sample for sample with the same timing, pitch and level; do not re-sing or re-generate it, and add no music, other voices or sound effects.
【Generation Goal】 @Image1 sings @Audio1: <the shot in one sentence>. Her manner is <one mood>.
【Reference Asset Roles】
Use @Image1 as the first frame. This first frame defines <NAME>'s clothes, the set (<place>), the light and the camera's starting view.
@Image2 is <NAME>'s character reference sheet: use it for her face, her hair and her skin. It is never shown as a shot; its layout, its plain background and its several views are not used.
@Audio1 is <NAME>'s own voice and the complete soundtrack of this video. Her mouth follows @Audio1.
【Subject】 <NAME>: <identity text, word for word, once>, <the look>. Only one <NAME> appears.
【World】 <one paragraph>
【Performance Timeline】 What @Audio1 contains, and what happens at that moment:
0-1s: @Audio1 is silent; her mouth is closed; <action>.
1-3s: in @Audio1 she sings "<exact words>"; her lips form each of those words when it sounds in @Audio1; <one clause of movement>.
3-4s: @Audio1 is silent; her mouth is closed; <action>.
【Camera】 One continuous shot from the first frame's view, <one move>; no cuts.
【Core Requirements】
1. Lip sync word by word to @Audio1: mouth shapes match every syllable of @Audio1, its start and its end; her mouth rests closed while @Audio1 is silent.
2. Keep <NAME>'s face, hair and clothes as in @Image1 and @Image2 throughout; the set, its colours and the light stay as in @Image1.
3. Natural anatomy: hands with five fingers, no extra or fused fingers, no distorted limbs.
4. No on-screen text, captions or subtitles appear.
```

The rules that decide whether it copies:

- **Words in plain double quotes**, described as what @Audio1 contains.
- **A full stop between words performed straight through becomes a pause** in the take (0.5 to 0.9 s where the song
  dips 0.3 s). Write a comma; split the segment only where the voice really pauses.
- **A smile in the eyes**, lips closed until the voice begins. "Smiling" over sung words drew a toothy grin.
- **Turns go between lines.** Looks away, turns and big gestures belong to the silent seconds; each sung second gets
  one plain clause of movement, or the performer reads frozen.
- **One mood word; no posture rules.** Each mood word is obeyed literally, and "head upright" in a performance freezes
  it. Posture belongs to the sheet.
- **Timeline boundaries are whole seconds inside the gaps between lines.**
- **Every action is silent** when an action could make a sound: "Every action in this video is silent: the only sound
  is @Audio1."
- **No real names, no brands, no named styles.** Describe a look in its own words.

The identity text is pasted, never paraphrased (film-characters). For a performer who is not "she", or a spoken
line, the kit writes the sentences from the book's `pronouns` and `delivery` keys (`references/kit.md`).

## 6. Three routes and their billing

Details, recorded prices and the refusal rules: `references/routes-and-costs.md`.

| Route | Bills | Good for |
|---|---|---|
| **Website, by hand**, from an upload pack | The plan's credits and perks, including promotional free seconds | A few takes; free seconds; the director watching each one land |
| **Plan credits by MCP or CLI** (the higgsfield-generate skill) | The same plan credits. Website perks such as "unlimited" were recorded as not carrying over | An unattended batch on a plan with credits |
| **The API**, through the kit's `run` | A separate prepaid balance in US dollars; the plan plays no part | Many takes with a ledger and a hard cap |

The three do not share money.

**Print the provider's own quote, never a remembered price.** Two recorded prices for the same thing differ: Seedance
2.5 at 720p on one provider's API (Higgsfield) was $0.4622 a second in October 2026 (the kit's built-in list) and $0.2647 a second
in November 2026 (film 2's notes). The kit's dry run prints the October list unless you pass `--rate` with today's
price. Count the seconds, plan twice that for re-rolls, give the director one line with the date of the price, and
wait for a yes and a cap.

What film 2 paid for its sung takes: nothing. Ten jobs of 4 to 6 s (eight of them 4 s, to make the allowance last),
run by the director on the website's free seconds.

## 7. The web pack and page

For the website route. Full options: `references/web-pack.md`.

```sh
python3 scripts/build_web_pack.py 09-takes/seedance/out/build/jobs --out 09-takes/seedance/out/web-r01 \
    --round r1 --budget 60 --save-to "09-takes/seedance/out/raw/" --title "Sung takes, round 1"
```

Per job it writes a folder with the files **named in upload order** (`1-first-frame.png`, `2-face-sheet.png`,
`audio-<id>.wav` and a 320 kb/s `.mp3` in case the site refuses WAV), `prompt.txt` and `settings.txt`, plus one
`index.html`: a card per job with the images, an audio player, a copy button for the prompt, the settings line, and a
done tick that is keyed per round and adds up the seconds against the free allowance. It checks every job first (files
exist, the audio is exactly the take's length and not silent, every `@` name has an input) and writes nothing if one
fails. Jobs can come from the kit or be written by hand from `templates/settings.json.tmpl`.

The instruction on the page that matters most: "If the site names the uploads differently from @Image1, @Image2 and
@Audio1, keep the order and use the site's names in the prompt."

## 8. The kit route

`scripts/kit/` is an adapted copy of the Claudia kit (adapted from the Claudia kit, MIT, claudia.gallery; licence in
`scripts/kit/LICENSE`, changes in `scripts/kit/ADAPTED.md`). Every command, option and book key:
`references/kit.md`. Run from this skill's `scripts/kit/` folder, with `kit` standing for
`uv run --no-project --python 3.13 --with numpy --with pillow python -m claudia_kit` and `BOOK` for the path to
`09-takes/seedance/book.json` (every path inside the book is relative to the book's own folder, so the template
reaches the song, the sheets and the first frames with `../../`; its `build` and `takes` keys put every media file
the kit writes in `out/`, and its `ledger` key keeps the spend record beside the book):

```sh
cp ../../templates/book.json.tmpl <film>/09-takes/seedance/book.json     # then fill it: character, subject, sheet, looks, shots
kit songmap all BOOK              # the line table; fix edges with line_fixes
kit shotbook build BOOK           # a job file and a window per shot; read each printed line
kit shotbook lint BOOK            # until 0 errors; read every warning
kit shotbook board BOOK           # 09-takes/seedance/out/build/board.jpg: show it, with the quote, to the director
kit run BOOK --provider higgsfield --max-usd 20 --rate <today's $/s> --dry-run
kit run BOOK S01 --provider higgsfield --max-usd 20 --rate <today's $/s>     # only after an explicit yes
```

The cap is required: there is no submit without `--max-usd`, a submit that would pass it is refused, and a paid submit
is never retried. `09-takes/seedance/ledger.jsonl` (the book's `ledger` key, tracked) holds one line per paid submit; quote real spend from the provider's bill, not
from the ledger. The same jobs feed the web pack, so a project can start on free seconds and move to the API without
rewriting anything. A free demo that sends nothing is in `references/kit.md`.

## 9. Placing the take

A take does not come back on time: phrases landed 0.6 s early to 0.4 s late, each with its own offset. film-takes
owns the measurement; the kit's commands are:

```sh
kit sync align BOOK S01 ; kit sync check BOOK S01     # cost per phrase: under about 0.2 is a clean copy
kit sync lips BOOK S01 --face-model face_landmarker.task     # lips shut on every b, m and p?
```

Then look at it with the real audio laid over. Film 2's takes scored 0.06 to 0.39; the one at 0.88 was made again.

**The lip-sync checkpoint** (film-conform, `references/lipsync-timeline.md`). The measurement is the starting
position, not the verdict. On film 8 (24 takes, 107 s of singing) an automatic sync filter, used as a gate, left
3.4 s of singing in the cut; in Kdenlive the director kept 19 takes, 60.9 s, sliding most a median of +17 frames
later than the measured lag (three re-placed by -98 to +121 frames). So, as soon as the takes are filed:

1. optionally the pick page with every take and the master at its lag, keep or drop by frame:
   film-books `scripts/build_lipsync_pick.py`;
2. the timeline: film-conform's `scripts/lipsync_timeline.py`, each take full length on its own track; the director
   places, trims and hides takes in Kdenlive, opened with film-conform `scripts/open_lipsync_editor.sh` (handed to
   him with full paths);
3. his placement read back with film-conform's `scripts/lipsync_readback.py`: the locked input of every later cut.
   A review row on a placed take becomes a note for him, not a cut.

Use Kdenlive, not Remotion Studio: Studio cannot drag prop-timed clips, a double-click opens the code, and its
number props need step 1 and integer validation. Unresolved (Dec 2026): whether the lag correction had the wrong
sign or was only too small; check it on the first takes he places before trusting the lag or adding an offset.

## 10. Lessons, each from a take that cost something

| Lesson | Where it came from |
|---|---|
| **A gate too short leaves the lips closed on the next word.** One job's gate closed at the end of its own line, but the cut shows the shot 0.7 s longer and the next line starts there. A re-run is a paid job | film 2 |
| **The timing table must be right before any job is cut.** The first table split hooks at a P closure inside a word and left a line untimed; the first gate ran 0.2 s into the next line | film 2 |
| **Seedance re-frames; fix it with a crop.** In reference mode the still is a reference, not a guaranteed first frame. A take came back head-to-knees from a mid-thigh still, with a stray chrome disc across the knees. A 16:9 crop back to the still's framing (`[104, 0, 1072, 603]` of 1280×720, a 1.19× upscale) restored it and removed the disc | film 2 |
| **First-frame faults carry over.** Two microphones in the still means two in the take; a take from an old low-angle still had to be made again after the still was fixed | film 2 |
| **A provider's filter decline is free and final** for that reference on that service. Ask the director, re-stage or drop the shot | Claudia films |
| **The first two frames of a take are never shown**: the first is the input still, sharper than what follows, and it pops | Claudia kit |
| **Never slow a sung take.** A map under 1× repeats frames and the motion steps. Cut away or make the take again | Claudia films; film 2's review |
| **Face size decides identity.** At full length the eye corners were about 38 px apart at 1280×720 and Veo redrew the face every time; a still from mid-thigh up (75 px or more), run on Seedance with the sheet, held it | film 2 |
| **A take can add an expression nobody wrote** (a toothy grin on a quiet word). Review a Seedance take like any other | film 2 |
| **Try one take before a batch**, on any new provider, wording or method | Claudia films |
| **No lip-sync model afterwards.** Re-syncing mouths on finished takes was "forced and glitchy". A changed song means new takes from the original stills | Claudia films |

## 11. First and last frames, and a provider trap

**A last frame on Seedance is untested** (no project recorded one, November 2026). Run it as a one-clip trial
(`references/untested.md`) before any row of the take plan relies on it.

- Name both frames in the prompt ("Use @Image1 as the first frame." / "Use @Image3 as the last frame.") and say what
  each defines. **Make the last frame as an edit of the first** (film-stills): two frames made separately do not
  share a camera, and the model joins them with a dissolve.
- A take forced onto a last frame can park on it and freeze (a Flow take in film 2); continuing from that frame and
  joining is in film-motion. Plan the edit length to end before the parked tail.
- **The first-frame-only provider trap.** On one aggregator (OpenRouter, recorded September to October 2026), a
  request that carried a first frame silently dropped the audio reference: the take made its own soundtrack and
  nothing could sync. There, sung takes go in reference mode with the still as an image reference. On the provider
  the Claudia films used for face shots (Higgsfield), a start image kept the audio. On any provider new to the
  project, run one sung take and confirm it heard the window before a batch.
- A model that takes a first frame only (no sheet, no audio) cannot lip-sync to the song: its takes are placed by
  the lips, approximately. Frame around it (medium shots, cutaways) or use Seedance.

## 12. In the credits

The credits line for these takes is owned by film-text, which holds the wording film 2 used ("Seedance 2.5 on
Higgsfield for the sung shots"). Use it only in a film that ran Seedance, and do not restate other wording here.

## Files in this skill

| File | Read it when |
|---|---|
| `references/prompt.md` | Writing or reviewing a prompt: fixed sentences, every rule with its cost, the three kinds, first and last frames |
| `references/windows.md` | Cutting a window, fixing line times, diagnosing closed lips or a lost first word |
| `references/routes-and-costs.md` | Choosing a route, quoting, a refusal, a block |
| `references/kit.md` | Running the kit: every command and option, `book.json` keys, pronouns, the ffmpeg and Python fixes, the free demo |
| `references/web-pack.md` | Building a pack from the take plan or from jobs, hand-written jobs, running a round, the generate-now rows |
| `references/untested.md` | Elements (several reference images) or a last frame: the one-clip trial and what to record |
| `references/spoken.md` | A spoken line, narration or a documentary reconstruction (untested; consent rules) |
| `templates/seedance-sung.md`, `seedance-silent.md`, `seedance-noface.md` | Prompt templates to fill |
| `templates/book.json.tmpl`, `settings.json.tmpl` | A shot book skeleton; one hand-written job |
| `scripts/cut_window.py` | One window from a stem (standard library and ffmpeg; `--help`) |
| `scripts/build_web_pack.py` | Upload packs and the page, from a jobs folder or `--plan` (standard library and ffmpeg; `--help`) |
| `scripts/kit/` | The adapted kit (numpy and ffmpeg; every stage has `--help`) |
| film-conform `references/lipsync-timeline.md` | The lip-sync checkpoint after the takes land: the takes file, the Kdenlive timeline, the read-back, what is unresolved |

## Related skills

| Need | Skill |
|---|---|
| Stems, the line and word tables, lip measurement, reviewing and placing takes | film-takes |
| First frames, last frames as edits, repairing a still | film-stills |
| The identity text, the reference sheet, looks, consent for a likeness | film-characters |
| Takes without a voice, by hand in Flow; the Flow rows of generate-now | film-flow |
| Which supplier and approach per shot, the take plan and its budget; joins, continuations, code-made moves | film-motion |
| The generate-now page and the cut review page (render only) | film-books |
| Credits wording | film-text |
| Cutting the takes into the film with the real sound; crops and retimes | film-conform |
| Checkpoints, spending approvals, where the project stands | film-director |
| The credits route's CLI and models | higgsfield-generate |
| The original method, its character and every prompt its films ran; it covers the same pipeline, so this skill does not copy more of its kit | claudia |
