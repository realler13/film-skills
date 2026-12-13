# Thirteen stages from brief to release

Use the stage to route the work. Read [the checkpoints](checkpoints.md) for the decisions.
For the exact files and exceptions use `film-project/references/gates.md`, “The table” and “Variants”.
G0 and G13 have no director checkpoint. Each applicable G1 to G12 needs its corresponding answer.

| Stage | Work and output | Owner and section | Gate |
|---|---|---|---|
| 0 | Capture the brief and answers, initialise the project (the world book starts here and grows at every stage) | `film-project` section 1 | G0 |
| 1 | Draft words and a first treatment with the director. Score the lyrics and ask a reviewer to challenge the story | `film-ideation` section 1. `film-text` section 2 | G1 |
| 2 | Prepare a listening page, lock the chosen sound and record its hash. If the chorus falls flat, measure it before another round | `film-ideation` section 2. `film-hook` sections 3 to 7 | G2 |
| 3 | Revise the scenario from the WAV, shortlist additions, source factual jokes and clips, time the cues and check the shot list | `film-ideation` section 3 | G3 |
| 4 | Review cast, set, prop and continuity bibles, catalog, model book, shot inputs, blockouts, cameras, pages and the storyboard (a drawn panel per shot, no placeholders). Record casting and look decisions | `film-project` section 2. `film-characters` sections 2 to 5 and 7. `film-blockout` sections 2 and 3. `film-books` section 2 | G4 |
| 5 | Review sheets, wall views, props and fixes. Apply the director's camera choices | `film-stills`, “Review and file checks”. `film-blockout` sections 3 and 4 | G5 |
| 6 | Review planned starts and required ends against the approved sheets and camera. Use the reference board for ingredient shots without a start | `film-stills`, “Run the stills stages”. `film-flow` section 1 | G6 |
| 7 | Plan a supplier, approach, outputs, seconds, retries and cost per shot. After approval run the cards, match the downloads and review usable seconds | `film-motion` section 2. `film-flow` sections 1 to 4. `film-seedance` section 3. `film-takes` sections 1 to 3 | G7 before takes |
| 8 | Build code pieces, footage slots and effects. Record frame hashes before using the pieces | `film-code` sections 3 to 6 | No separate gate. Required for G8 |
| 9 | Build the 720p rough cut from edit data, then add motion, screens and CGI after approval | `film-conform` section 0. `film-graphics` sections 1 to 10 | G8 |
| 10 | Show frame, take, shot and iterations with the cut. Route notes and verify the changed frames each round | `film-books` section 3. `film-conform` section 0 | G9 repeats |
| 11 | Lock the final cut, finish each element, verify the 4K master and upload file, then prepare the recipe, journal, world book, thumbnails, posts, the pinned comment, release page and weekly slot; the long film is a YouTube Premiere by default (C11) | `film-finish` sections 1 to 7. `film-launch` sections 1 to 6 and 8. `film-publish` sections 2 to 4 and 6 | G10, G11 |
| 12 | Plan Shorts after the 4K master, using the film, a recording or new material | `film-shorts` sections 1 to 6 | G12 |
| 13 | Prepare Buffer drafts for the slot approved at C11. Leave scheduling and posting to the director. After release the director posts and pins `PINNED-COMMENT.txt` on the watch page; Shorts get no Premiere and no pinned comment | `film-launch` sections 7 to 9. `film-shorts` section 7 | G13 |

## What changes the route

- Before C4 and after material changes to the treatment or shot list, repeat the skills sweep
  (`film-project/references/skills-sweep.md`, sections 1 to 4). Check earlier films for a solved problem
  before proposing a new method. Put uncovered work to the director.
- Code-only films skip generated sheets and takes. G5 to G7 still check the build data, a reviewed
  sequence and the full build. Film 5 archived its generated version when the televisions stopped needing
  footage. A reverse-order check later matched all 4,135 sampled frames.
- A documentary starts with the source log. Only apply generation stages when the project includes
  generated shots. See [the documentary chain](documentary.md).
- In mixed films choose by shot. Film 6 kept roughly 82% in code. Its generated band takes played on screens
  exported as separate layers. Switching from Blender to Three.js kept the set measurements, shot list and song.

## What earlier films taught

- **Film 7.** Ninety shots shared a catalog of 137 entries. One rename could change the book, the shot inputs
  and several pages. Rebuild those views from the owning data. Keep shot IDs stable and slot inserts between them.
- **Film 2.** A first cut used unrelated faces for the same walk. Shared sheets fixed the identity. The repair
  lists shrank from 30 shots to one join. Re-measure tracked layers wherever the picture changed.
- **Film 3.** Four treatment drafts exposed story problems before picture work. Eleven news clips later needed
  source tags that read on a phone. Review the smallest actual screen, including its credit.
- **Earlier sung films** (adapted from the Claudia kit, MIT, claudia.gallery). Place shots on measured bars and
  write the lines each one sings. A recogniser clipped initial words, one offset lost sync after a pause,
  and a prop over a mouth hid the sync evidence. Check vocal windows and lip events before committing to a
  performance (`film-takes` sections 5 and 6). Fix a repeated fault in its input before hand-patching frames.
- A contact-sheet command failed on FFmpeg n9.1 in November 2026 with `-vsync 0`. For that setup the replacement
  was `-fps_mode passthrough`. Check the installed command and count decoded frames (`film-books` section 7).
