# The skills sweep

**Why.** The skills are written precisely so that nothing gets redone and no tokens get burned reinventing solved
problems. The sweep makes every film use them. It was added on 6 Dec 2026, after agents on a new film rebuilt
badly what two earlier films had already solved (film 4's screens compositing, film 8's lip-sync placement), because
those tools lived only in the earlier films' repositories.

**When.** While the written material is being finalised (treatment, scenario, shot list, any written plan), before
any generation or build work, so that it is part of the package at gate G4. Again whenever the treatment or the
shot list changes materially: the map records their hashes, and a change makes it stale, which reopens G4.

**Who.** The film's lead. Stage agents read the map before they start and load the skill it names for their item.

## 1. Check that the skills are intact

```bash
python3 ~/.claude/skills/film-project/scripts/check_skills.py
```

It reads film-director's routing table (section 7) for the skills it names, and for each one checks that it is
installed beside film-project, that the installed copy equals its source (install.sh writes the source folder into
each copy's `.film-skills` marker; `--source DIR` names another), and that every `scripts/...` path its SKILL.md
names exists. A stale copy is fixed by running the film-skills `install.sh`, never by editing the installed copy.

## 2. Map the film to the skills

Write `06-production/skills-map.json` (format in `scripts/check_skills.py --help`). One item per shot or group of
shots, per element that recurs (a wall of screens, a porthole, a card style, a prop that must be tracked) and per
stage. Each item names:

- `skill`: the film- skill that covers it;
- `use`: the specific tool or reference in that skill (film-graphics `scripts/screens/`, film-seedance `references/windows.md`), checked to exist;
- `agent`: which agent loads that skill and does the work.

What to look for in the written material, with the usual owner (check the skill's own file table; this list is a
starting point, not the map):

| In the material | Usually |
|---|---|
| sung or spoken lines on a face | `film-seedance` (takes, windows), `film-takes` (lip table), `film-conform` (the lip-sync timeline the director places) |
| real footage or interfaces on screens, windows, mirrors, portholes | `film-graphics` (`references/screens.md`, `scripts/screens/`) |
| words on screen: cards, lyrics, captions, credits | `film-text`; reading floors and the reading audit |
| props, sets, cast that must stay the same | `film-characters`, `film-blockout`, `film-stills` |
| code-made pieces, CGI, holograms | `film-code` |
| how each shot moves, joins, repairs without a new generation | `film-motion` |
| the cut, versions, notes | `film-conform`, `film-books` (review page) |
| finish, launch, Shorts, posting | `film-finish`, `film-launch`, `film-shorts`, `film-publish` |
| several agents, renders, model choice | `film-workflows` |

The stages `cut`, `review`, `finish`, `launch` and `shorts` each need an item (`"stage": "cut"`); a film that drops
one lists its own `"stages"`.

## 3. List the gaps

Anything no skill covers is an item with `"gap": "no skill: new method"`. Before inventing one:

- search the earlier films' repositories (the director's projects folder, every film's `tools/`, `12-notes/`,
  project story file (`PROJECT-STORY.md` or the name the director chose), and `git log`) and every skill's references for the same problem;
- write what was searched and found in `"checked"`;
- ask the director; record his answer in `DECISIONS.md` and in `"director"`. A new method needs his yes.

A gap that was solved on an earlier film but never made it into the skills is a skills change: bring the tool into
the skill (film-skills repository, then install.sh) rather than copying it into the film.

## 4. Record and pass the gate

```bash
python3 ~/.claude/skills/film-project/scripts/check_skills.py --map . --record
python3 ~/.claude/skills/film-project/scripts/check_gates.py . --require G4
```

`--record` runs the skills check, stamps the date, the result and the SHA-256 of the treatment, the working
treatment (`03-review/treatment-vNN.md`), the shot list and the shot inputs, and writes `06-production/SKILLS-MAP.md`
from the JSON. Fix every problem it lists. G4 fails while the map is missing, stale, has a shot or stage with no
item, names a tool that does not exist, has an item with no agent, or has a gap without `checked` and `director`.
