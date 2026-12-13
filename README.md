# Film skills

Twenty-two Agent Skills for making a film, music video or documentary with AI tools, from the first idea to the
festival entry. They are plain folders (a `SKILL.md`, references, scripts, templates) in the open Agent Skills
format, so they work in **Claude Code, Codex and Gemini CLI or Antigravity (`agy`)** alike; the films below were
made with all three. They hold a method, not a product: a full pre-production package before any picture is
generated, stable characters, props and measured sets, hand-run video takes with a budget, code-made video, strict
review, sync by measurement, an edit that is data, code-drawn graphics, words on screen, a 4K finish, decision
pages for the director, multi-agent workflows, a launch kit, Shorts, a release page and festival entries.

The method is one director's, in thirteen stages with twelve checkpoints, written from the films below and from
the published Claudia method (parts adapted from the Claudia kit, MIT, claudia.gallery). The films and the
characters are **worked examples**: every rule is written for any film, and each one names the mistake that
taught it. Nothing in a skill spends money, posts, uploads or submits without the person's explicit yes.

## The films

| | Film | What it taught | Watch |
|---|---|---|---|
| film 1 | Claudia, "Arch, by the Way" | a code-drawn graphics pass over a finished picture, tracked marks, an upscale, vertical promos | https://youtu.be/bft6GLKJH40 |
| film 2 | Claudia, "Please Approve" | rebuilding a cut over five regeneration rounds; lip sync from the real vocal; reviewers and a cross-checker | https://youtu.be/kqX1u7MDRsU |
| film 3 | Claudia, "Five Percent (Still Mine)" | a treatment reviewed before any picture; real news footage on the screens of a generated world; fixing in the edit first | https://youtu.be/rnPHds4tPw8 |
| film 4 | Claudia, "Stop Slop (Never)" | a continuity bible, one sheet per prop, hands and props checked strictly, a regeneration list, a 4K upload file, a Shorts calendar | https://youtu.be/WPT4pFGKBc8 |
| film 5 | "A Pint or Two (Dating Models)" | a film made entirely in code (Three.js), built by Codex from a written brief; determinism by frame hash; a native 4K master | https://youtu.be/mTrRoJYQk4Y |
| film 6 | "Six Inches (Software Factory)", feat. Claudia | mixed media: about 82% code with generated band takes on screens; takes matched to stills by measurement | https://youtu.be/lxLgcX9W9b8 |
| film 7 | (title when released) | the template film: the whole pre-production package reviewed before any take; the first festival run (below) | out 17 Dec 2026 |
| film 8 | Claudia, "We Need to Get Post-Quantum Now" | a song that did not hook, measured against film 2, rethought by a panel and given a cheap test (`film-hook`) | https://youtu.be/k-sHJXL3m1k |

Links checked 13 Dec 2026: all seven open on YouTube. Four more films are uploaded or in production for December
2026 and January 2027; they join the table when they are public.

Prices, model names, quotas and platform rules carry the date they were last checked, next to each fact ("checked
12 Dec 2026"). They change often: re-check any of them before spending or publishing.

## The skills

Start with `film-director`: it holds the thirteen stages, the twelve director checkpoints (C1 to C12) and the
spending rules, and sends you to the others. A new project then goes to `film-project`, whose gate G4 must pass
before any image or video credit is spent.

| Skill | Use it to |
|---|---|
| `film-director` | Plan or resume a film from the brief to the 4K release: stages, checkpoints, spending, consent and provenance, routing notes, the final record. |
| `film-project` | Create the numbered project layout, the pre-production package and the decision record; map shots to skills; check gates G0 to G13. |
| `film-ideation` | Stages 1 to 3: pitch, lyrics, treatment review, music auditions picked by ear, the scenario, research, a storyboard and the shot list. |
| `film-hook` | Diagnose a flat song against a reference, rewrite a weak chorus, test three directions cheaply. |
| `film-characters` | Cast, props and places kept consistent: bibles, scale sheets, continuity, reference sheet prompts, drift checks, consent records. |
| `film-blockout` | Measured 3D grey-box locations, one camera per shot approved by the director, guide renders for every card in a built set. |
| `film-stills` | Image cards for the director and the review of what comes back: sheets, walls, first and last frames, fix rounds, file checks. |
| `film-motion` | How each shot moves, one supplier and approach per shot, the take plan with a budget, joins and loops, motion review. |
| `film-flow` | Google Flow Omni video cards from the take plan: ingredients, frames, continuations, prompt and attachment checks, the generate-now list. |
| `film-seedance` | Seedance takes that follow a sung or spoken line, when the credits allow: vocal windows, reference prompts, upload packs. |
| `film-takes` | Take intake by measurement, independent review, usable windows, regeneration lists, stems, word times and lip checks. |
| `film-code` | Video made in code (Three.js, Blender, Remotion): build briefs, deterministic renders, frame hashes, native 4K. |
| `film-conform` | A frame-accurate cut against the master recording: sung takes placed, edit lists, review copies, notes, export checks. |
| `film-graphics` | The motion graphics pass over the rough cut with Remotion: layers, screen replacements, tracking, mattes, overlay export. |
| `film-text` | Words on screen and in caption files: singable lyrics, timing to the voice, reading time, labels, credits, captions. |
| `film-books` | The director's decision pages with one page kit: shot list, production book, storyboard, generate-now, picks, cut review. |
| `film-finish` | Lock the cut, upscale or render native 4K, verify the master and upload file, write the recipe, production journal and world book. |
| `film-launch` | The release package, posting nothing: the YouTube pack with a checker, thumbnails, the pinned comment, X and LinkedIn copy, a carousel. |
| `film-shorts` | The Shorts after the master: excerpts, punch-ins, two aspects, copy, calendar slots, drafts. Never publishes. |
| `film-publish` | One local release page per film from data: calendar, files, credits, upload settings, checklist. Posts nothing. |
| `film-workflows` | Film work with several agents: reviewers and cross-checkers, panels, hand-offs, render slots, resuming a stopped build. |
| `film-festivals` | Festival entries, submitting nothing: official calls, eligibility, fees, AI rules, forms, packages, upload folders. Also in its own repository, [film-festivals](https://github.com/realler13/film-festivals). |

Each skill is a folder under `skills/`: `SKILL.md` (what to do and when), `references/` (read when needed),
`scripts/` (standalone tools, each with `--help`) and `templates/`. The skills link to others that may already be
installed and do not repeat them (`claudia`, `archive-footage`, `transcript`, `shotfinder`); they work without them.

## The method as it stands (13 Dec 2026)

These are standing rules the director set; each skill carries them where they apply.

- **One folder layout.** Every film uses the numbered layout `00-brief` to `15-buffer` (below); every agent works
  inside it, and `check_layout.py` runs at every gate.
- **One page format for decisions.** Every review or generate-now page is built with the shared page kit
  (`film-books`): each decision sits beside its picture or clip and starts pre-ticked with a marked default; the
  answers are saved as a JSON file in that stage's `reviews/` folder; every page shows "built YYYY-MM-DD HH:MM PT",
  printed too on documents that leave the studio.
- **Plan before pixels.** The storyboard is drawn from the start and checked at G4; a world book is started at G0 for
  every new film; the setup asks which services the director uses; agents search the project before asking him for
  a file.
- **Measured sets.** A shot in a built set gets a camera the director approved on the blockout page, and its guide
  render is attached to every card, Omni ingredients included; only the director waives one.
- **Routing.** Silent picture is Google Flow Omni (it beat LTX-2.5 and Wan 2.2 on all four silent shots of a
  13 Dec 2026 bake-off). Lip-sync close-ups only go to LTX-2.5 on a rented RunPod GPU: locked camera with an end
  frame, the background motion in the prompt, and a hard stop on the pod, which bills while it runs. Seedance only
  when the credits allow. The director runs the image and video cards himself.
- **Real people.** No generated likeness without written consent (`shared/real-people.md`).
- **Release.** Every long film is a YouTube Premiere, set up about a week ahead, with a pinned comment; titles name
  the character series ("Claudia | ...") or the film alone; teasers only for a film the director approved one for.
  Direct posting is the default; a scheduling tool only when the director has it and asks.

### Four lessons, if you read nothing else

1. **Review the idea before the pixels.** Four treatment drafts cost less than one regenerated film.
2. **If it doesn't read, it isn't there.** Two short lines per screen, big, held long enough for a phone.
3. **Hands and props are never "fine for video".** A fault in the first frame is in every frame of the take.
4. **Fix it in the edit first.** When the edit is data, a note is a changed number and a rebuild.

## Real people

Every skill follows the same rules, in `shared/real-people.md`: no likeness of a real person without their
consent; generated or reconstructed material is labelled on screen or in the credits; nothing generated is
presented as genuine archive; generated characters stay clearly fictional or consented; real people appear only in
their own real, attributed footage; private individuals are not named. They are production rules, not legal advice.

## Project layout

Every film these skills touch uses one folder standard, `numbered-v1`, set by the director on 30 November 2026:
"we need to have the folder structure and any other agent should go and work under that structure." **Every agent
(Claude, Codex, Gemini, review subagents, post writers) works only inside it**: no new top-level folder, no loose
file at the root, each file in the folder of its stage, the folder's `README.md` read before writing, media only in
`out/` (made for the film) or `media/` (received as is), and `check_layout.py` run before saying the work is done.

```text
<film>/
  AGENTS.md  CLAUDE.md  LAYOUT.md  README.md  HANDOFF.md  DECISIONS.md  project.json  MEDIA.md  .gitignore
  00-brief/       the brief and the first conversation
  01-song/        the song: SONG.md, lyrics, the master, stems
  02-treatment/   the treatment and the words
  03-review/      treatment review, song analysis, cues
  04-archive/     real sources: SOURCES.md, sources.csv, one folder per source, consent records
  05-research/    research reports and checked facts
  06-production/  the package: shot list, catalog, shot inputs, cast, locations, continuity, blockouts, model book
  07-sheets/      reference sheets (cast, props, sets)
  08-frames/      first frames
  09-takes/       video takes, one folder per supplier
  10-code/        code-made pieces: specs, hash records, renders
  11-cut/         the edit as data, sound, the motion pass, cut renders
  12-notes/       the review loop: notes, responses, checks
  13-final/       the lock: FINAL.md, master, recipe, journal and world book (06-production/world/), launch pack
  14-shorts/      the Shorts
  15-buffer/      scheduling drafts
  src/  public/  tools/  checkpoints/     machinery: code, static files, scripts, snapshots
```

From stage 4 on, the folder number is the stage number plus 2. `film-project` holds the standard
(`skills/film-project/references/layout.md`, and the same as data in `templates/layout.json`), builds it
(`init_project.py`, with a `README.md` in every folder and an `AGENTS.md` any agent reads), and checks it
(`check_layout.py`, exit 1 on any violation; `check_gates.py` runs it at every gate). An existing film moves only
when the director picks it; until then its `LAYOUT.md` lists each kept older folder under "Deviations". Since 30
November 2026 every skill uses the numbered paths in its text, templates and script defaults, and each `SKILL.md`
opens with a "Folders:" line naming where that skill writes; old flat names appear only as the history of a named
film. What is still open is in sections 11 and 18 of `layout.md`.

## Install

```bash
git clone https://github.com/realler13/film-skills.git && cd film-skills
./install.sh              # Claude Code: copies every skill to ~/.claude/skills/<name>/
./install.sh --agents     # Codex, Gemini CLI, Antigravity: ~/.agents/skills/<name>/
./install.sh --dry-run    # shows what would happen
./install.sh --only film-flow --dest <project>/.claude/skills    # one skill, into one project
./install.sh --uninstall  # removes only what this script installed
```

Each installed folder carries a marker file, `.film-skills`. A later run replaces a folder that has the marker and
refuses to touch a folder of the same name that does not. New skills are picked up by the agent's next session.
The installer needs only bash.

### Where each agent looks

The skills are plain folders: a `SKILL.md` with the standard frontmatter (`name`, `description`), Markdown
references, and scripts that run with `python3` or `bash`. Any agent that reads Agent Skills can use them.

| Agent | Where it looks (checked 12 Dec 2026) | Install |
|---|---|---|
| Claude Code | `~/.claude/skills/<name>/`, or `<project>/.claude/skills/` | `./install.sh` |
| Codex CLI | `~/.agents/skills/<name>/`, or `<repo>/.agents/skills/` (the older `~/.codex/skills/` still works) | `./install.sh --agents` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/`, or `<workspace>/.gemini/skills/` (a workspace must be trusted) | `./install.sh --agents` |
| Antigravity CLI (`agy`) | `~/.agents/skills/`, or `<workspace>/.agents/skills/` | `./install.sh --agents` |
| Any other agent | point it at `AGENTS.md` in this repository, or at one skill's `SKILL.md` | none |

`AGENTS.md` at the root tells an agent that opens this repository where the skills are and how to pick one.

What the scripts inside the skills need, when you run them: `python3` (3.10 or later), `ffmpeg` and `ffprobe`
for anything that touches video, `uv` for the scripts that declare their own Python packages, `node` for the
`.mjs` tools (and `playwright-core` with a Chromium build for `film-blockout`'s renders and page check), a Remotion project for `film-graphics`, a Chromium browser and poppler for the carousel in
`film-launch`. Each script's `--help` says what it needs. Most were tested only on Linux with GNU tools.

## Upload to claude.ai

`dist/` holds one zip per skill, with the skill's folder at the zip's root.

1. In claude.ai open Settings > Capabilities and make sure code execution is on.
2. Under Skills choose to upload a skill, and pick `dist/<name>.zip`.
3. Repeat for each skill you want; `film-director` first. Switch each one on.

In a chat there may be no shell, no `ffmpeg` and no network: the text, templates and standard-library scripts
still work there; the tools that need video software or a paid service do not.

## What is not included

- **No media.** No film, take, still, song or archive clip is in this repository; the films are linked above.
- **No project files of the films**: their prompts, edits, reviews and source logs stay in their own projects.
  What the skills quote from them is quoted as a worked example.
- **No research notes.** The notes these skills were written from are not published.
- **No accounts, keys or paid services.** Several skills describe tools that cost money; nothing here spends
  anything, and every skill tells the agent to wait for an explicit yes before a paid step.
- **No guarantee about any tool.** Models, prices and platform limits change monthly; the method is what lasts.
- **No legal advice.** The rules for real people and real material are a production's own rules.

## Changing the skills

1. Edit the files under `skills/`. Never edit the installed copies: the next install replaces them.
2. A text shared by several skills is edited once, in `shared/`. `tools/package.py` copies each file there over
   every `skills/<name>/references/<same name>` that exists.
3. Check and rebuild the zips, then install:

   ```bash
   python3 tools/package.py --forbid "<a name that must not appear>"   # checks, then writes dist/*.zip
   ./install.sh
   ```

   `package.py` prints the frontmatter table (name, description length, body lines), then fails on a home-folder
   path, an email address, a key-like string, a forbidden word, or a link to a file or skill that does not
   exist. `--check` runs the checks without writing zips.
4. On claude.ai, upload the new zip of each changed skill in place of the old one.

`CHANGELOG.md` says what changed and why.

## Layout

```
skills/<name>/     the twenty-two skills (the source)
shared/            text carried by several skills (real-people.md)
tools/package.py   sync, checks and zips
tools/public_tree.py   a clean copy of what ships, scanned for private text
tools/build-review-page.py   the private release review page (release/index.html)
dist/<name>.zip    for claude.ai
install.sh         for Claude Code (default) and the ~/.agents/skills agents (--agents)
CHANGELOG.md       what changed, by skill
```

## Credits and licence

Made by Denis Petrochenkov (realler13) with AI agents: Claude Code, Codex and Antigravity.

Parts of the method, and the code under `skills/film-seedance/scripts/kit/` and
`skills/film-text/scripts/claudia_kit_lyric.py`, are adapted from the Claudia kit (MIT, claudia.gallery);
its licence text is kept beside the code. Claudia is an open character by anabology (claudia.gallery) and appears
here only as a worked example.

The films are fan work, not affiliated with or endorsed by any person, publisher or tool they show or name. The
skills name tools only to say how they behaved on a given date.

`film-festivals` also ships on its own at https://github.com/realler13/film-festivals.

Everything in this repository (the skills' text, the references, the templates, the scripts and tools) is under the MIT licence: see `LICENSE`.
