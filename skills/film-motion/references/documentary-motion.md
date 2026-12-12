# Motion in a documentary

A documentary mixes material the viewer must be able to trust (photographs, documents, footage, interviews) with
material made for the film (graphics, generated B-roll, reconstructions). The way a shot moves must never blur
which is which. Read [real-people.md](real-people.md) first.

The music videos behind this skill were not documentaries. What follows applies their methods and states the
rules a documentary adds; where a practice is a proposal rather than something a film did, it says so. Rules marked
"(a documentary, 2026)" come from the motion package of one in production ([designed-pieces.md](designed-pieces.md)).

## By kind of material

### Photographs

- Move them in code only (`scripts/photo_move.sh`, [code-moves.md](code-moves.md)). Every pixel stays the
  photograph.
- Give the move a reason: land on the face as the name is said, travel from a person to what they hold, pull back
  to show who else was there.
- Shape: decide crop or background per photograph. A crop that removes a person changes what the photograph says.
- A small parallax is acceptable only if it adds or moves no person and nothing invented becomes readable. If in
  doubt, do not.
- Never image-to-video, never "bring this photo to life", never a model that makes the people in it blink or
  smile. That is fabricating footage of real people.
- No learned upscaler or "restoration" that re-draws faces without saying so on screen. Plain scaling (Lanczos) is
  fine.
- Name the clip after the photograph's id in the sources log (`archive-footage` builds the log), so every moving
  photograph traces back to its source.

### Documents, maps, letters, newspapers

- A code move to the passage, then a highlight, underline or pulled quote drawn in code (`film-graphics`,
  `film-text`).
- The text shown must be the real text. Re-typeset a quote as a graphic if the scan is unreadable, and show the
  source; never ask a model to "recreate" the page.

### Interviews and real footage

- Found and cut, not generated: `transcript` for word times and the quote, `shotfinder` for the cut,
  `archive-footage` for download and the sources log.
- Motion is limited to what an editor does: a reframe, a slow push in code on the footage, a dissolve.
- Never a generated mouth, a synthetic voice, or a lip-synced take of a real person. (Film 1 tried a
  generated-mouth pass even on its generated, fictional takes and withdrew it; on a real person it is not an option.)
- Video edit and extension models re-render every pixel: not on record footage.
- **Archive that is not the film's shape plays inside a drawn object** (a television set, a print on a moving
  back) rather than in bars. The record's pixels are never treated there: no scan lines, no grain; the picture is
  only scaled and cut to the tube's shape. A tape-degrade look, where the director wants one, goes on real archive
  only and never on generated material, which must not pass as old (a documentary, 2026).
- **Every piece of footage carries a source graphic** (title and source), drawn from the sources log (a
  documentary, 2026: the editor's ask).
- **A traced or redrawn treatment of a real picture leaves no hole where a face is excluded**: the whole real
  picture shows dimly under the treatment ([designed-pieces.md](designed-pieces.md)).

### Generated B-roll (places, objects, weather, hands)

- The film-making rules carry over unchanged: an approved still first (`film-stills`); one action per take timed
  in seconds, one camera move; blank screens and no lettering, with text added in code; two takes, keep one; review
  on a contact sheet by someone who has not read the prompt (`film-takes`); scan for takes that stop
  ([motion-audit.md](motion-audit.md)); conform by data (`film-conform`).
- It must not look like archive: no period grain, date stamps, channel logos or "home video" styling added to make
  generated material pass as record.
- Label it on screen while it plays.

### Reconstructions

- A reconstruction character is a designed character: a reference sheet, a look sheet per outfit, one identity
  text pasted word for word (`film-characters`).
- Do not model the face on the real person unless that person, or their estate, has agreed in writing.
- The honest alternative many documentaries use: silhouettes, hands, backs, objects and places. Film 2 shows one
  of its two characters only as a pair of hands, the same in every shot, and everyone else as "an anonymous,
  defocused silhouette with no face and no action of their own".
- Period accuracy is a check, not a hope: list the period cues (clothes, vehicles, signage, technology) in the
  shot's checks.
- Label it on screen while it plays, for example "Reconstruction · AI-generated".

### A subject who must stay anonymous

A clearly fictional stand-in or a silhouette, labelled as such, with the real voice altered only with consent. Say
on screen that the image is not the person.

## Making the rules checkable

- **A provenance column in the shot data** (proposed for the next film; `film-director` scaffolds it): every shot
  is `archive`, `interview`, `photo-move`, `generated-broll`, `reconstruction` or `graphic`. The motion method
  allowed for a shot follows from it:

  | Provenance | Allowed motion |
  |---|---|
  | `archive`, `interview` | cut, reframe and push in code, dissolve |
  | `photo-move` | code move; at most a small parallax |
  | `generated-broll`, `reconstruction` | any rung, with a label |
  | `graphic` | code |

- **The label layer is drawn from that column**, so a generated shot cannot reach the export without its label
  (`film-text`).
- **Keep provenance marks.** Do not remove SynthID, C2PA credentials or visible watermarks from generated takes.
- **When a provider blocks a scene, stop and ask.** Never route round a block.
