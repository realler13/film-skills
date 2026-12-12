# Google Flow facts (dated) and how to re-check them

Every fact here carries the date it was recorded and how. Product facts change monthly: re-check them in the
picker on the day of a batch, and write the answer with its date into `09-takes/README.md` (suppliers in use). A fact recorded
"through a summariser" was read from a web search summary of Google's help page on Flow credits, not from the page
itself.

## 1. What the films did (first-hand, from the project files)

| Fact | Recorded | Source |
|---|---|---|
| Veo 3.1 in Flow, Frames to Video, 16:9, first frame and optional last frame, 8 s | early November 2026 | films 1 and 2 |
| The model the picker showed as "Omni 1.2", Frames to Video, 16:9, start frame and optional end frame | 24 to 27 November 2026 | films 4 and 6 (their task files) |
| "Omni Flash 1.2", 720p, first frame only, 4 or 6 s, one output per try | 30 November 2026 (planned, not run) | film 7's take book |
| Every take run by a person in the browser; no script submitted a job | all films | no API route was used |
| Veo 3.1 downloads: 1280x720, 24 fps, 192 frames for 8 s, H.264 with AAC sound at 48 kHz (the sound is the model's invention) | measured on film 2's takes | `ffprobe` |
| Omni 1.2 takes come back 1280x720 at 24 fps | 27 November 2026 | film 6's prompt book; its lip fit works on 24 fps take frames |
| Flow names downloads from the prompt's opening plus a short code; long names carry a real ellipsis (U+2026) | films 1 and 2 (5 names in film 1, 20 files in film 2) | the takes folders |
| x4: four outputs from one generation, priced as four outputs | 27 November 2026 | film 6's prompt book |
| Planning rate: 3 credits per generated second at 720p (Omni Flash 1.2) | 30 November 2026 | film 7's take book, from Google's Flow rates page; re-check in the picker |

## 2. Recorded product facts (re-check before spending)

Recorded 23 November 2026 through a summariser.

| Fact | Recorded value |
|---|---|
| Daily credits | 50 Flow credits a day on any account, not carried over |
| Monthly credits on top | 200 (AI Plus), 1,000 (AI Pro), 10,000 and 25,000 (the two AI Ultra tiers) |
| Veo 3.1 Lite (4, 6 or 8 s, 720p) | 10 credits a generation (5 on Ultra) |
| Veo 3.1 Fast | 20 credits a generation (10 on Ultra) |
| Veo 3.1 Quality (8 s) | 100 credits a generation |
| 1080p upscaling in Flow | free for subscribers; 4K is 50 credits, Ultra only |
| Veo Extend | retired on 5 November 2026; extending a clip needed Omni Flash 1.2 and a paid plan (3 to 10 s added, 1 credit a second at 360p, 3 at 720p) |
| Listed for retirement on 5 December 2026 | Veo 3.1 Fast, Veo 3.1 Quality, Omni Flash 1.1. **A dated notice, not a standing fact: re-check on the day.** After that date, do not plan on those tiers until the picker confirms what is offered. |
| After 5 December 2026 (recorded 5 December, from public guides) | Omni Flash 1.2 is Flow's main model; Veo 3.1 Fast and Quality and Omni 1.1 have left Flow. Omni: 1 credit a second at 360p, 3 at 720p; seconds 11 to 15 cost double (2 and 6); up to 6 reference images per the Morphic guide; on 11 Dec notes said 5 or more for standard generation and 3 for Omni Extend (no fixed house limit; fewer references drift less; card-guide section 8). Confirm in the picker. |
| Provenance | outputs carry an invisible SynthID watermark; reports on a visible watermark and on C2PA Content Credentials in downloads conflicted between secondary sources |

Film 6's planning table (27 November 2026) priced the same 30 outputs four ways from these numbers: 10 an output
(Lite class), 20 (Fast class, its planning figure), 24 (8 s at 3 a second) and 100 (Quality class). Its own note:
Omni 1.2's price "was not read from here". That is the honest state: read the price in the picker.

What follows even if the numbers move:

- A film's worth of takes is many days of free credits or a paid plan. Film 7's plan, 1,206 credits with every
  planned retry, is about 24 days of 50 free credits. Do the sum with the day's numbers and show it at C7.
- Write the method, not the model, into the plan: first frame, optional last frame, continue from a frame. If the
  named model is gone, the nearest frames-to-video model in the picker takes the same card; run one clip first and
  compare before running the list.
- Do not plan on a built-in extend. The join in SKILL.md section 7 needs only Frames to Video.
- Do not remove watermarks or credentials. A documentary should want that provenance to survive.

## 3. The re-check step

Ask the director (the account is theirs; sign-ins and two-factor prompts go to the person) to read out or
screenshot, and write the answers with the date into `09-takes/README.md`:

1. Flow's model picker: which frames-to-video models are offered, which accept a first frame, a last frame or
   elements, the durations, the resolutions, whether sound can be turned off, the outputs per generation.
2. The credits shown per generation for each, and the account's remaining daily and monthly credits.
3. Google's help page on Flow credits, for the allowance and any retirement notices.
4. One downloaded take, probed locally, to confirm size, frame rate and frame count:
   ```bash
   ffprobe -v error -select_streams v:0 -count_frames \
     -show_entries stream=codec_name,width,height,r_frame_rate,nb_read_frames -of csv=p=0 TAKE.mp4
   ```
   (Film 2's takes print `h264,1280,720,24/1,192`.)

Then pass the rate to the card builder (`scripts/make_flow_cards.py --rate N --rate-date YYYY-MM-DD`) so the book
prints where its number came from.

## 4. Not known (November 2026)

- Whether Omni 1.2 offers an elements or ingredients input in Flow, and at what price: not recorded
  (`references/omni-modes.md`, section 5).
- The frame count of a 4 s or 6 s Omni take: not recorded; probe the first take (section 3, item 4).
- Whether Flow downloads carry C2PA credentials or a visible watermark on each plan.
- Whether the terms of the director's plan allow commercial release: check the plan's terms before release.
- Any API route to Flow: no film used one, and this skill describes the hand-run method only.
