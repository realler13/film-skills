# Film skills

Twenty-one Claude skills (Agent Skills, for Claude Code and claude.ai) for making a film,
music video or documentary with AI tools, from the first idea to the launch post. They hold a method, not a
product: a full pre-production package before any picture is generated, stable characters, props and sets,
every way to create motion, hand-run video takes with a budget, code-made video, strict review, sync by
measurement, an edit that is data, code-drawn graphics, words on screen, a 4K finish, HTML working pages,
multi-agent workflows, a launch kit, Shorts and a release page.

They follow one director's process of 30 November 2026, in thirteen steps from lyrics to posting, and were written
from seven AI music videos made or begun in November 2026 by that director working with Claude Code, and
from the published Claudia method (parts adapted from the Claudia kit, MIT, claudia.gallery). The films and the
character are **worked examples**: every rule is written for any character and any film, and each one names the
mistake that taught it.

| | Film | What it taught | Watch |
|---|---|---|---|
| film 1 | "Arch, by the Way" | a code-drawn graphics pass over a finished picture, tracked marks, an upscale, vertical promos | https://youtu.be/bft6GLKJH40 |
| film 2 | "Please Approve" | rebuilding a cut over five regeneration rounds; lip sync from the real vocal; reviewers and a cross-checker | https://youtu.be/kqX1u7MDRsU |
| film 3 | "Five Percent (Still Mine)" | a treatment reviewed before any picture; real news footage on the screens of a generated world; fixing in the edit first; a 1080p master and a launch kit | https://youtu.be/rnPHds4tPw8 |
| film 4 | "Stop Slop (Never)" | a continuity bible, one reference sheet per prop, hands and props checked strictly, a regeneration list that drives what is generated next, a 4K upload file, a Shorts calendar | https://youtu.be/WPT4pFGKBc8 |
| film 5 | "A Pint or Two (Dating Models)" | a film made entirely in code (Three.js), built by Codex from a written brief; determinism checks by frame hash; a native 3840x2160 master | https://youtu.be/mTrRoJYQk4Y |
| film 6 | "Six Inches (Software Factory)" | mixed media: about 82% code with generated band takes on screens; takes matched to stills by measurement; lip fit by measured speed | https://youtu.be/lxLgcX9W9b8 |
| film 7 | (title when released) | the template film: the whole pre-production package (treatment, research, shot list, character, location and prop bibles, a model book, a take plan with a budget) written and reviewed before any take | in production |
| film 8 | "We Need to Get Post-Quantum Now" | a song that did not hook, measured against film 2, rethought by a panel and given a cheap test (`film-hook`, added 4 Dec 2026) | https://youtu.be/k-sHJXL3m1k |

Prices, model names, quotas and platform rules in the skills carry the date they were last checked, next to
each fact ("checked 12 Dec 2026"; facts not re-checked in that pass keep their older month). They change
often: re-check any of them before spending or publishing.

New to skills? A skill is a folder of instructions, scripts and templates that Claude loads when a task calls for
it. Anthropic's overview: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/overview. Using skills
in claude.ai: https://support.claude.com/en/articles/12512180-use-skills-in-claude.

## The skills

Start with `film-director`: it holds the thirteen steps in order, the twelve director checkpoints and the spending
rules, and sends you to the others. A new project then goes to `film-project`, whose gate (G4) must pass before
any image or video credit is spent.

| Skill | Use it to |
|---|---|
| `film-director` | Run a film from idea to export: the thirteen-step pipeline, the twelve director checkpoints (C1 to C12), spending (every yes before the spend), routing notes by kind, the final record, the rules for real people and real material. Routes to every other skill. |
| `film-project` | Create a project: the full pre-production package (song, treatment, research, cues, shot list, cast and props, bibles, catalog, model book, shot inputs, pages), the folder standard every agent works under (numbered-v1, checked by `check_layout.py`), naming, stage gates G0 to G13 and the gate checker. Generating tools call it with `--require G4`; each first-frame batch with `--before-frames` (the camera gate). |
| `film-ideation` | Steps 1 to 3: Codex drafts the lyrics and first treatment, Suno through its MCP and the ear pick, the WAV handed over untouched, the scenario with a shortlist, research in one checked format, and the shot list. |
| `film-hook` | Rescue a song that does not hook: measure the sung melody against a reference hit (where verse and chorus sit, the chorus lift), read the lyric and the Suno request for what flattens it, study what hooked before, run a panel into three new directions, and test them cheaply on the director's yes. |
| `film-characters` | Write the books at depth: a bible per role and per set, a scale sheet, a props bible, the continuity bible, face, look and prop sheets, drift checks, consent records for real people. The book wins by default. |
| `film-blockout` | Build each location as a measured three.js grey box before any still: one geometry file and one cameras file per location, an interactive page where the director moves and approves every shot's camera, a script that applies his export, per-shot prompt lines with the guide render and coordinates, and a gate that blocks stills until the camera is approved. |
| `film-stills` | Sheet rounds (cast, props, sets with four wall views), the review document, Codex fix rounds and the action pass, then first frames in batches, the strict hands-and-props check, and a file check on every round. |
| `film-motion` | Choose the motion for each shot, cheapest and most honest first, and one supplier and approach per shot; the take plan with a budget per supplier, checked before any credit. |
| `film-flow` | Run image-to-video takes by hand in Google Flow: cards and budget lines built from the take plan, prompt rules, the Omni modes, regeneration rounds, known failures. |
| `film-seedance` | Make takes with Seedance, above all sung takes lip-synced to the real voice: rows from the take plan, audio windows, prompts, web upload packs, untested modes kept behind a one-clip trial. |
| `film-takes` | Take intake by measurement, an independent strict review, verdicts as data with clean seconds, the regeneration loop, stems and word timings, the lip check table. |
| `film-code` | Video made in code, as a whole film or as pieces of a mixed one: Three.js, Remotion, Blender on a second machine, HyperFrames (untested); the determinism contract, safe rendering, footage slots, native 4K. |
| `film-conform` | Turn takes and code pieces into a picture: 720p first, the rough cut as data, a labelled cut, version names, the notes loop as data, frozen revisions, verifying an export by what changed. |
| `film-graphics` | The motion pass after the rough cut, with Remotion: the spec, layers, tracking, screen fill-ins, CGI layers from code, bleep and bar, checks inside the build loop, overlay export. |
| `film-text` | Put words on screen and in caption files: the lyric score before Suno, sung lyrics timed to the voice, reading floors, labels, the credits crawl, the caption track; owns the credits wording for the tools. |
| `film-books` | Build the pages a director decides from: the shot list page, the production page, spaces, the model book, generate-now, the cut review page with frame, take, shot and iterations, a page check. |
| `film-finish` | Finish a film once the cut is final: the lock and the final record, Topaz for generated picture and native renders for code, the frame check, the 4K master and upload file, the recipe, the production journal and the world book. |
| `film-launch` | The 4K publication package and post nothing: the video platform pack with a checker, thumbnails from 4K frames, the X post, the long post with a PDF carousel, the film as Buffer drafts. |
| `film-shorts` | Run the Shorts after the 4K master and post nothing: from the film, newly generated or the director's own footage (cuts on silences, punch-ins), two aspects, the plan as data, texts, schedule, drafts in a scheduling tool. |
| `film-publish` | Build one release page per film from a data file: status, a timeline read from the posts calendar, one release a week, the finish and Buffer state, the upload settings as cards, a checklist that keeps its ticks. |
| `film-workflows` | Run film work with several agents and keep long sessions safe: patterns, which model builds and which checks (dated), hand-offs to Codex, format capture, render slots, a second machine, resume notes. |

Each skill is a folder under `skills/`: `SKILL.md` (what to do and when), `references/` (detail, read when
needed), `scripts/` (standalone tools, each with `--help`) and `templates/` (prompts, data files, pages). `SHARE-DESCRIPTION.txt` is the
short description (at most 200 characters) that the zips in `dist/` carry for the Claude app, which caps it there.

The skills link to others that may already be installed and do not repeat them: `claudia`, `archive-footage`,
`transcript`, `shotfinder`, `higgsfield-soul-id`, `higgsfield-generate`. They work without those.

### Four lessons, if you read nothing else

1. **Review the idea before the pixels.** Four treatment drafts cost less than one regenerated film.
2. **If it doesn't read, it isn't there.** Two short lines per screen, big, held long enough for a phone.
3. **Hands and props are never "fine for video".** A fault in the first frame is in every frame of the take.
4. **Fix it in the edit first.** When the edit is data, a note is a changed number and a rebuild.

And one from the day these were packed for release: **render on the software renderer, a few at a time.** Several
agents firing GPU renders at once took the whole desktop session down (`film-graphics`, `film-workflows`).

### Real people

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

## Install in Claude Code

```bash
git clone https://github.com/realler13/film-skills.git && cd film-skills
./install.sh              # copies every skill to ~/.claude/skills/<name>/
./install.sh --dry-run    # shows what would happen
./install.sh --only film-flow --dest <project>/.claude/skills    # one skill, into one project
./install.sh --uninstall  # removes only what this script installed
```

Each installed folder carries a marker file, `.film-skills`. A later run replaces a folder that has the marker
and refuses to touch a folder of the same name that does not (the script then exits 1 after doing the rest).
New skills are picked up by the next Claude Code session. The installer needs only bash.

## Install in other agents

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
skills/<name>/     the twenty-one skills (the source)
shared/            text carried by several skills (real-people.md)
tools/package.py   sync, checks and zips
tools/public_tree.py   a clean copy of what ships, scanned for private text
tools/build-review-page.py   the private release review page (release/index.html)
dist/<name>.zip    for claude.ai
install.sh         for Claude Code
CHANGELOG.md       what changed, by skill
```

## Credits and licence

Made by Denis Petrochenkov (realler13) with Claude, working in Claude Code.

Parts of the method, and the code under `skills/film-seedance/scripts/kit/` and
`skills/film-text/scripts/claudia_kit_lyric.py`, are adapted from the Claudia kit (MIT, claudia.gallery);
its licence text is kept beside the code. Claudia is an open character by anabology (claudia.gallery) and appears
here only as a worked example.

The films are fan work, not affiliated with or endorsed by any person, publisher or tool they show or name. The
skills name tools only to say how they behaved on a given date.

Festival submissions are a separate skill, `film-festivals`, in its own repository.

Everything in this repository (the skills' text, the references, the templates, the scripts and tools) is under the MIT licence: see `LICENSE`.
