# Labels and credits for generated and reconstructed material

A viewer must be able to tell a recording from a picture that was made. This page is how that is guaranteed by
data and checks, not by remembering. It applies the four rules in `real-people.md`; read that first. These are
production rules, not legal advice.

## The chain

```
shot data (provenance, label, labelWhere)        hand-edited; shots.json (template in the film-project skill)
        │
        ├── text cards: one "label" row per shot  hand-edited; templates/lower-third.json.tmpl
        │        └── check_text_cards.mjs --shots  fails when a label is missing, late, short or reworded
        ├── the label layer                        draws the rows; templates/LabelLayer.outline.tsx
        ├── credits                                templates/credits.md, written from the same column
        └── cue sheet of generated material        the film-director skill's check_provenance.py writes it
```

One column drives all four, so a generated shot cannot reach the export without its label, and a shot that was
replaced by real material cannot keep a label it no longer deserves.

## The provenance column

Every shot row says what it is. The values the film skills use:

| Value | Meaning | Label |
|---|---|---|
| `archive` | real footage or sound from a source | none; a source id is required |
| `interview` | a real recording made for the film | none; a source id is required |
| `photo-move` | a real photograph moved in code (push, pan) | none: every pixel is the photograph |
| `generated-broll` | generated pictures with no claim to be record | on screen, or in the credits only if the director decides so |
| `reconstruction` | a generated or staged depiction of something that happened | **on screen while it plays**, and in the credits |
| `graphic` | drawn in code: maps, type, diagrams | none: it is plainly graphic |

A photograph moved with a method that invents pixels (parallax that fills hidden areas, an image-to-video model)
is no longer `photo-move`: it is generated material and is labelled, or the method is not used on a photograph
the film presents as record (`film-motion`).

## The on-screen label

- **Wording.** Short and literal: "Reconstruction · AI-generated", "AI-generated image", "Illustration". The
  wording lives in the shot data; the text card copies it. The check compares the two strings.
- **When.** From the shot's first frame. Either for the whole shot (the default the check enforces) or for a hold
  the director sets for the film (`--label-hold SECONDS`), never less than the tier A reading time.
- **Where.** One fixed corner slot for the whole film, inside the safe area, never over a face, clear of where
  captions and lower thirds are drawn.
- **How.** The mono voice, at tier A size (cap height at least 16 px on a 720-high plate), on a chip or with an
  under-stroke so it reads on any picture. Quiet, not hidden: the weight of a date slug.
- **Every time.** A reconstruction that returns later in the film is labelled again. A label seen once in the
  first minute does not cover a shot in the fortieth.
- **In promos and excerpts too.** A vertical re-set carries the label inside its own safe area. A reconstruction
  cut out of the film and posted alone still says what it is.
- A label does not fade with the picture unless the layer is mounted under the fade; decide which and check the
  last shot.

What a label never does: make a likeness acceptable without consent, or make fabricated archive acceptable. A
generated "newsreel" with a label is still a fabricated newsreel. A generated picture that stands in for a missing
record looks like an illustration and is labelled as one.

## The credits

`templates/credits.md` has a section "How this film was made". Fill it from the shot data:

- what was generated or reconstructed, in plain words;
- the tools and models, with versions, for stills, video, voice or music, upscaling and restoration;
- what the reconstructions are based on, and that they are not recordings;
- whose likeness appears with whose agreement (the person, the family, the estate);
- which characters are fictional;
- that photographs moved in code are the original photographs.

Film 2's draft line is the plain form: "AI-generated music and visuals. Editing and motion graphics authored with
AI." An open character or an adapted kit is credited as its terms ask (for the kit these skills adapt: "adapted
from the Claudia kit, MIT, claudia.gallery").

The same lines go in the description of every upload.

## The cue sheet

Exported with the film: one row per generated or reconstructed shot, with its time range, provenance, label and
where it is shown, tool and model, prompt file, reference images, the people depicted and their consent record
ids. The `film-director` skill's template and check write it. It is the film's answer when someone asks "which
parts were made, and from what". (Its columns are this project's own proposal, modelled on a music cue sheet;
compare it with the Archival Producers Alliance tool kit before fixing them.)

## At upload (dated: read from secondary summaries in November 2026; re-check the primary pages)

- Platforms ask creators to disclose realistic altered or synthetic content at upload, and may add their own label
  or act on repeated non-disclosure. A synthetic version of a real person's voice is one named example.
- In the EU, the AI Act's transparency duties for synthetic media, including labelling deepfakes, were reported to
  apply from August 2026, with lighter duties reported for artistic and satirical works. That is a summary of
  summaries: the director takes it to someone qualified.
- Keep provenance marks. Do not strip invisible watermarks, content credentials or visible marks from generated
  takes, and do not crop a frame to remove one.

## Checks before export

```bash
node scripts/check_text_cards.mjs src/vfx/data/text-cards.json --shots 06-production/shots.json
python3 <film-director>/scripts/check_provenance.py 06-production/shots.json --root . --credits 11-cut/credits.md \
        --cue-sheet 11-cut/<slug>-cut-vNN-generated-material.csv
```

Then by eye, on stills over the delivered picture: the first frame of every labelled shot; one frame with captions
on; the label in every promo. And by the director: the credits read against the shot data.

## Worked examples

- Film 2 used an open, fictional character, so no likeness consent was involved; its own never-list still applied
  (an adult, nothing that reads younger, no sexualised framing, no celebrity names, no real brands).
- Film 1 ends on a real public figure's clip from a published keynote. What was done: a source tag on screen
  (event, session, timecode), a record with the URL, the exact seconds and the evidence for the words, a caption
  carrying the line as spoken, and the clip kept out of the promos, where alone it would read as an endorsement.
- Film 1 also withdrew a pass that put generated mouths on its finished plates, even though the character in them
  was fictional. For a real person the default is never: nobody generates a real person saying something.

## The end crawl (films 3 and 4)

Film 3's note: "add some credits at the end in the middle, running like a film till the end ... the endscreen
will not close it in if it will be in the middle."

- **Where**: one centred column in the middle third of the frame (x 427 to 853 of 1280). A video platform's
  end-screen elements go to the left and right of it; nothing is drawn outside the column.
- **When and where**: two ways that worked. Film 3: over the silent end screen after the sound ends (about 15 s,
  `film-conform`). Film 4: **on a set in the film's last wide**, under the music, because a crawl over black after
  the picture read as a second ending ("this runs too fast and then we have a black credit score ... the score goes
  on one of our screens in the middle"); drawn into the set's picture by the screens pass (`film-graphics`).
- **Not padded.** The film ends where the credits end. Film 4's director supplied an extended music track for them,
  then: "do we need to extend that much? we can cut to fadeout where the end credits end, we don't need to
  artificially prolong the credits". The length is the credits' length rounded up to a bar line.
- **The speed is the director's.** After a first pass at reading speed: "make the sequence for credits faster 1.5x
  or so, has to be fast". A crawl faster than the reading floor carries a signed waiver.
- **The music under the credits** steps down over one bar from the first credit frame and holds (film 4: a gain of
  -14 dB, measured 12.5 LU under the song, after "6-8 dB lower again"); picture and music fade together over the
  last bars and land on a bar line; the last frame decodes black (check it: the first export's did not).
- **Speed**: a whole number of output pixels per frame at the delivery size, so every line moves together. A
  crawl of 7 plate pixels a frame is 10.5 at 1.5x; give the layer a `grid` and snap to it (`film-graphics`).
- **Reading**: every line is whole on screen for at least its reading floor (section 4 of the skill), and is at
  most 34 characters, so it fits the column at a readable size.
- **Content from data**: the sources are filled from the facts file and the sources log in order of appearance,
  not typed. Roles and tools use the director's wording.
- **The ending** over a silent end screen: the crawl does not run off. It slows over 12 to 18 frames with no bounce and holds for a second
  or more on the closing block alone; the lines above it fade out during the slow-down.
- **Checks**: on the data (line lengths, floor, order against the facts file) and on rendered frames (the closing
  block is alone and still on the last frames; no line is cut by the frame edge while readable).

## Credit wording: the picker's name, and the fan-work line

A worked example of a director's own credit block (films 1 to 3; the wording is his and is quoted with his public
credit):

> Creative direction by Denis Petrochenkov (realler13). Graphics by Claude, working in Claude Code.
> Song made in Suno, with AI-assisted (OpenAI) lyrics. Stills: OpenAI image generation via Codex. Video: Google
> Flow with Omni 1.2; upscaled with Topaz. The edit is code too, in Remotion.
> Claudia is an open character by @anabology: https://claudia.gallery
> Fan work. Not affiliated with or endorsed by <every company, person and artist shown or named>.

Film 1's published description used shorter forms ("with AI-assisted lyrics", "Stills: OpenAI image
generation"); the block above is the series wording, which films 5 and 6 use word for word.

Where a second video tool made part of the picture, the same block gains one sentence that says which part, as
film 2's did: "Seedance 2.5 on Higgsfield for the sung shots." Leave it out of a film that did not use it.

The current wording per craft, dated November 2026, is the table in section 6a of the skill; this skill is its one
owner and the other film skills point to it. Write "Omni 1.2", never "Veo", even where project folders and older
notes say Veo.

**Code-made picture is credited by its engine**, one plain sentence that says what the code made and who built it:

- Film 1: "The edit is code too, in Remotion." (the graphics and the edit; the picture was generated).
- Film 5, code only: "The film is code: a Three.js scene built and rendered by Codex from Claude's shot list,
  character bible and frame-by-frame review notes." It has no stills or video line and says instead that nothing
  in the picture is a generated image or video.
- Film 6, mixed: "The factory, the control booth and the racing game are code: Three.js scenes built and rendered
  by Codex from Claude's shot list." Then: "The band is generated. Stills: OpenAI image generation via Codex.
  Video: Google Flow with Omni 1.2." The edit names its own tools: "The edit is code too, in Python and FFmpeg".
  (Film 6's description is a draft on 30 Nov 2026; the film is not yet published.)
- Blender: name it only when a Blender render is in the published film. Film 6 tested a Blender render and then
  moved its coded scenes to Three.js, so its credits name Three.js. A published Blender credit line is not recorded.

What generalises:

- **Name the model the tool's picker showed on the day**, not the family name in folder names or older notes. A
  publish checker can refuse a wrong name (film 3's refused its description if an older model name appeared).
- **One sentence per craft**: direction, graphics, song and lyrics, stills, video, upscale, edit, code-made
  picture. Leave out a craft the film did not use.
- **"Upscaled with ..." is true only of the file that was upscaled.** If the smaller file is published, the words
  come out; the upload notes carry this as a check.
- **An open character is credited by its terms**, with the link its licence asks for; a cameo of someone else's
  character is credited as fan art.
- **The fan-work line names everyone**: every company, publisher, person and artist shown, heard or named. In the
  crawl a short form is enough ("not affiliated with or endorsed by any person, publisher or tool shown or
  named"), with the full list in the description.
- **Say what is real and what is generated** in one plain sentence each: the people in the news clips are real and
  appear only in their own footage, each with its source on screen; nobody real is generated or imitated; generated
  voices are modelled on no one.
