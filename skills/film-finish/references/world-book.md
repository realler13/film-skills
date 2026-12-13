# The world book

Every film ends with a world book: every character, location, prop, institution and piece of lore in one place
that can be explored and reused for Shorts, a sequel or the next film. It is part of the release kit with the
recipe and the production journal (director's standing rule, 12 Dec 2026). The format comes from film 7's world
book, the first one made (6 Dec 2026).

## When

The world book is part of every new film from the start (director, 13 Dec 2026: "for the skill we need to have it
from the get go"). `film-project`'s `init_project.py` puts the template at `06-production/world/world.json` at G0.
Each stage adds what it settles: the premise and lore at C3, characters, locations, props and institutions as their
bibles pass G4, what the final cut keeps at C10. At G11 the example entries and `_about` are gone, every canon line
is quoted from its file, and the pages are built. Films finished before 12 Dec 2026 get one only when the director
asks.

## Files

| File | What it is | Who writes it |
|---|---|---|
| `06-production/world/world.json` | The one source. Schema: `templates/world.json.tmpl` | the lead, by hand |
| `06-production/world/WORLD.md` | The book as text | `scripts/build_world.py` |
| `06-production/pages/world.html` | The book as a page: sections, search, pictures, a Copy button per identity block | `scripts/build_world.py` |
| `06-production/pages/world-proposed.html` | The director's page: each PROPOSED line beside its entry's picture | `scripts/build_world.py` |
| `06-production/world/README.md` | What the folder holds, the rebuild command | the lead |

Never edit the generated files: edit `world.json` and run `python3 "$SKILLS/film-finish/scripts/build_world.py" .`
from the film root (`--check` checks without writing). Gate G11 needs all three generated files
(`film-project/references/gates.md`). The builder needs the film-books
`pagekit.py`: beside this skill, or its folder on `PYTHONPATH`.

## Sections and entries

Sections, in this order: `lore` (the world and the premise), `institutions` (institutions and factions: who
employs whom, who decides), `characters`, `locations`, `props`, `design` (rules of the look), `timeline` (the
final cut beat by beat, in master frames). Every entry has `id`, `name`, `summary`, `canon`, `details`,
`identity_block`, `images`, `shots`, `sources`; optional `proposed`, `also` (merged ids), and on the timeline
`beats`, `frames`, `fps`. Top level: `title`, `film`, `updated`, `opening`, `how_to_read`, `source_order`,
`image_notes`, `sections`, `open_questions`, `not_recorded`.

## The rules

- **Facts only from the project's files and the director's decisions.** Each canon line is
  `path: "words quoted exactly"`; the builder refuses a canon line without its file. Where two files disagree,
  quote both and add an open question. Film 7's first draft called the lead "an idol" from an early file after the
  director had ruled it out: check every entry against `DECISIONS.md` before the build.
- **Follow the film as built.** The timeline and every entry follow the final cut and `13-final/FINAL.md`, not the
  original plan. Film 7's book gave the song's length as the film's; take the running time from `FINAL.md`.
- **Gaps are PROPOSED, never canon.** What the world needs and no file holds goes in the entry's `proposed` list
  (`{"text", "why"}`). The builder writes them on `world-proposed.html`, each beside its entry's picture and
  pre-ticked "Keep as proposed (not canon)", so an unanswered line stays proposed. Record the director's answers in
  `DECISIONS.md`, then move approved lines into `canon` with `DECISIONS.md` as their source.
- **Write "Not recorded"** where nothing says; never leave a gap implicit.
- **Only the film's kept pictures.** Each entry shows the pictures that made the film (kept sheets and stills,
  frames of keeper takes in the cut, code pieces as cut). Rejected or failed pictures stay in the review logs,
  never in `world.json` or on the pages. Film 7's first book used early sheets the film never used. JPEG under 1200 px wide for pictures
  made for the book; paths relative to the film root; a missing path stops the build.
- **Real-world facts** (dates, papers, people) are checked against a source and cited, as in the recipe.
- Plain English, no em-dashes (the builder refuses one), no marketing language. Real people follow
  `film-director` section 6.
- Look at `world.html` and `world-proposed.html` at 1440 and 390 px, light and dark, before calling it done. Run
  the render from the lead's shell, not an agent's sandbox.
