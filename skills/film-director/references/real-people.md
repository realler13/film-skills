# Real people: the rules every film skill follows

A documentary may depict real people, and a generated picture of a real person can do harm that no later edit
undoes. These rules hold in every stage: stills, takes, voices, training an identity model, graphics, credits.
They are production rules, not legal advice; where a release, a broadcaster's policy or a law applies, the director
takes it to someone qualified.

"Film 1" to "film 4" below are the AI music videos this skill set was learned on; they are worked examples,
not assumptions about your film.

## The four rules

1. **No likeness of a real person without their consent.** Likeness means face, body and voice, in stills, in takes
   and in training (a trained identity model is a likeness). Consent is written, specific (which film, which scenes,
   which outlets, face or voice or both) and revocable before release. For someone who has died, ask the estate and
   say so in the credits. No consent yet: the person appears only in real material, or as hands, backs, silhouettes,
   objects and places. Being a public figure is not consent, and no likeness of a minor is generated. The cases, the
   consent record and estates are worked through in the `film-characters` skill (`references/likeness-and-consent.md`).
2. **Label generated or reconstructed material.** On screen at the moment it plays (a lower third or corner slug
   such as "Reconstruction · AI-generated") and again in the credits, with the tools named. Purely illustrative
   generated shots with no person and no claim to be record may carry their label in the credits only, if the
   director decides so; a reconstruction is labelled on screen.
3. **Never fabricate archive presented as genuine.** No generated "newsreel", "home video", "photograph" or
   "document" shown as record. No period grain, date stamps or channel logos added to generated material. No
   upscaler or restorer that re-draws detail on real archive without saying so. A generated image that stands in for
   a missing record looks like, and is labelled as, an illustration.
4. **Keep generated characters clearly fictional or consented.** An invented or composite person is named as such.
   A fictional character never gets a real person's name, face or voice.

## What follows from them

- **Never generate a real person saying something.** No synthetic voice, no lip-synced take, no "restored" mouth on
  an interviewee without their explicit consent and an on-screen label. (Worked example, film 1: a pass that
  put generated mouths on finished plates was withdrawn even though the character was fictional. For a real person
  the default is never.)
- **Do not model a reconstruction's face on the real person** unless they, or their estate, agreed. A reconstruction
  character is otherwise a designed character with their own sheet (see the `film-characters` skill).
- **Image-to-video invents every pixel after frame 0.** Never run it on a real photograph that the film presents as
  record. Move real photographs in code (see the `film-motion` skill).
- **The real thing stays real.** Where real footage exists, it is the picture; generated moves start and end on real
  frames and are labelled.
- **An anonymous subject** can be shown as a silhouette or as a clearly fictional stand-in, labelled as not the
  person; the real voice is altered only with consent.
- **Adults only, no sexualised framing, nothing that reads under-age** for any generated person. Reject takes that
  drift younger.
- **No jokes at a real person's expense**, and no statement about a real person or company on screen beyond what
  a primary source supports (the facts file in the `film-ideation` skill).
- **Real brands, logos and channel names**: ask for none in prompts and check every take. A real mark found in a
  take is listed for the director, not decided by the production. (Worked example, film 2: a real company's logo
  appeared on a generated vehicle and went on the director's list.)
- **Provider prompt tools written for one character** (such as the Claudia MCP's prompt builders, which always write
  that character's identity) must not be used to describe a real person.
- **When a provider's filter declines a scene, stop and ask.** A decline is final on that service; check the provider record for any charge or refund. Never
  re-grade, blur or otherwise alter an image to get it past a filter.
- **Keep provenance marks.** Do not remove SynthID, C2PA credentials or visible watermarks from generated takes.
- **Every dated fact drawn on screen is checked against a primary source**, with the source kept beside the line; an
  unverified figure stays off screen (see the `film-ideation` and `film-text` skills).
- **Publishing:** switch on each platform's AI-content disclosure and name the tools in the post.
- **Without consent, real people appear only in their own real, attributed footage**, with a source tag visible while
  it plays. A generated likeness needs the written consent of rule 1 (director, 13 Dec 2026), is labelled as rule 2
  says, and stays inside what the consent covers. No one is ever given words they did not say. Check what an extract makes a
  person seem to say: a quote cut after one qualifier and before another can reverse its emphasis.
- **Take real material from its maker's own first post**, never from a reupload or a compilation, log every select
  (URL, seconds, licence field, basis, hash) and credit it on screen and in the description.
- **Write the basis of use as the director's stated basis, never as a clearance.** No file, page or post says that
  material is "cleared" or "lawful"; it says what the director relies on, that no permission was requested, and
  what replaces the material if a rights holder objects.
- **Blur commenters; keep their words.** A private person whose comment or post appears on screen has the handle and
  avatar blurred. Their identity stays in a private log and in nothing that is published.
- **Fictional brands, channels and notices stay distinct from real ones**: no real utility, company or place on an
  invented notice, and no invented notice in the same frame as a sourced number or a source tag.
- **Private details stay private.** No personal names, addresses, account ids or keys in prompts, logs, shared
  pages or file names. Working files that agents read say "the director" and "the subject".

## How the rules are made checkable

- **A provenance column in the shot data.** Every shot row says what it is: `archive`, `interview`, `photo-move`,
  `generated-broll`, `reconstruction` or `graphic`. Labels are drawn from that column, so a generated shot cannot
  reach the export without one. `film-director`'s `scripts/check_provenance.py` fails the build when a label, a
  source id or a consent record is missing.
- **A consent record per person**, a file in the project (`04-archive/consent/<id>.md`), named in the shot data's `people`
  table. The record template is in the `film-characters` skill. The file the check looks for holds the record's
  id, date and scope and says where the signed copy is kept; the signed copy and the person's full name can stay
  outside the project. Refer to people by id (`P1`) in shot data, prompts and file names, and never publish
  `04-archive/consent/` (the scaffold's ignore file leaves it out).
- **A generated-material cue sheet** exported with the film: shot, time range, tool and model, prompt file,
  reference images, consent record. It is this skill set's own proposal, modelled on a music cue sheet.

## Background, dated November 2026 (re-check before relying on it)

These were read through secondary coverage, not the primary documents; read the primary text before quoting it.

- The Archival Producers Alliance published guidelines on generative AI in documentary in 2024, with a tool kit and
  case studies in 2025: they advise considering consent beyond what the law requires when AI transforms a subject's
  likeness, prefer primary sources, and warn that generated material can muddy the historical record.
- YouTube requires creators to disclose realistic altered or synthetic content at upload.
- In the EU, the AI Act's Article 50 transparency duties, which include labelling deepfakes, apply from 2 August
  2026.

Sources of these rules: the four films' own rules files and never-lists, the Claudia canon's release norms (adapted
from the Claudia kit, MIT, claudia.gallery), and research for this skill set on 23 November 2026.

This file is the same in every film skill that carries it (the master copy is `shared/real-people.md` in the
film-skills folder; `tools/package.py` copies it into the skills).
