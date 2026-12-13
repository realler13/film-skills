# Recording plan: {{RECORDING IDS}} for Shorts {{NUMBERS}}

<!-- Fill with the director before he records (Branch C, references/real-footage.md). The shape follows
     film 1's recording plan for its tips Shorts (November 2026): setup checklist, one section per take with timed
     steps, must-be-visible and avoid lists, a close-the-session checklist, and every key checked on the machine
     it is recorded on. Plain steps; the director reads it while recording. Saved, filled, as
     14-shorts/tasks/recording-plan-NN.md; the recordings go into 14-shorts/media/. -->

One sitting, about {{minutes}} minutes, before **{{date}}**. {{N}} recordings, {{3}} good takes of each.
Recorded on {{camera or machine}}; every key and menu below was checked on that machine on {{date}}.

## 0. Numbers agreed before recording

| Number | Value | Why |
|---|---|---|
| Recording size | {{3840x2160}} | a 9:16 window of 3840x2160 is 1215x2160: about 12% punch-in before upscaling at 1080x1920. From 1920x1080 the window is 607x1080, upscaled 1.78 times before any punch-in |
| Frame rate | {{30}} fps | {{the edit's rate}} |
| Sound | {{camera mic / separate mic / none}} | {{decided with the director}} |
| punchInMax | {{1.12}} | "{{no tighter than the shoulders}}" |
| Length range | {{20 to 60 s}} | per format, in 14-shorts/FORMATS.md |
| Captions | {{none / speech-timed}} | per format, in 14-shorts/FORMATS.md |

## 1. Setup (once)

- [ ] **Notifications silenced** ({{how, on this machine}}); night light and idle lock off.
- [ ] **Nothing personal in frame**: desk, wall, screen behind, other windows, file lists, history, clipboard,
      account names. {{specific items to clear}}
- [ ] Camera: {{position, height, distance}}; light: {{source}}; framing wide enough that a 9:16 window at zoom
      1.0 holds head and shoulders with room above.
- [ ] Screen recordings: whole display, {{no audio}}, a neutral folder outside the home folder, an empty workspace.
- [ ] **Test take, 10 s.** Check it with `ffprobe` (size, rate, sound) and step through it. Keep it out of the edit.

**Every take:** hold still about **2 s** before the first word or key and **2 s** after the last. Leave about 1 s
between presses. Rename the file at once: **`{{R1}}-take{{N}}.mp4`**. Keep originals read-only in `14-shorts/media/`.
The lead prepares masked copies in `14-shorts/out/`.

## 2. The takes

### {{R1}}: {{what it shows}} (Short {{N}}). About {{12}} s, {{3}} takes

{{Starting state.}}

1. 0 s: {{hold on ...}}
2. {{2}} s: {{say / press ...}}
3. {{...}}

Must be visible: {{...}}. Avoid: {{...}}.

<!-- one section per recording -->

## 3. Close the session

- [ ] Settings back as they were (notifications, idle lock, night light, font size).
- [ ] Every file renamed, with a tick against the best take of each: {{R1}} [ ] {{R2}} [ ]
- [ ] First and last frame and any status bar of each best take looked at, for anything private.

## 4. Keys and menus checked

| Key or menu | Manual says | This machine | Used in |
|---|---|---|---|
| {{...}} | {{...}} | {{same / different: what}} | {{R1}} |

## 5. Plan mismatches

<!-- Anything the plan or the Shorts' cards say that the machine or the recording does not show, and what was
     changed (the card, the take, or the plan). -->
