# Likeness and consent

A documentary depicts real people. The rules shared across the film skills are in `real-people.md`, beside this
file; read that first. This file adds what belongs to characters: which case you are in, consent for a likeness,
estates, training on photographs, and how a reconstruction stays honest. The four rules are repeated here so the
file can be read alone. It is working practice, not
legal advice. Where the law, a platform or a broadcaster asks for more, do more, and get a legal review for any
generated likeness of a real person.

## The four rules

1. **No likeness of a real person without their consent.** Likeness means face, body and voice. It covers stills,
   takes, a reference sheet built from their photographs, and photographs uploaded to train an identity model.
2. **Label generated or reconstructed material**, on screen at the moment it plays and again in the credits with the
   tools named.
3. **Never fabricate archival footage presented as genuine.** No generated "newsreel", "home video", "photograph" or
   "document" shown as record; no period grain, date stamps or channel logos added to generated material.
4. **Keep generated characters clearly fictional, or consented.** A composite or invented person is named as such.
   A fictional character never gets a real person's name, face or voice.

## Which case is this?

| Case | May generate | Must have |
|---|---|---|
| A fictional character | Yes | A canon that names no real person; the label for generated material |
| A real person, consenting, depicted as themselves | Yes, within the consent's scope | A consent record; their review before release; labels |
| A real person, living, no consent or not asked | No likeness. Archive, interview, or no-face reconstruction | Sources logged (`archive-footage`) |
| A real person who has died | Only with the written agreement of the estate or closest family, and say so | The agreement on file; a credit line; labels |
| A minor | No generated likeness | Archive handled with the guardians' agreement |
| A public figure | The same rules. Being public is not consent to a generated likeness | As above |
| A subject who must stay anonymous | A clearly fictional stand-in or a silhouette, labelled as not the person | Their agreement to the stand-in; the voice altered only with consent |
| A bystander in a reconstruction | An anonymous, defocused silhouette with no face | Nothing more |

## Consent: written, specific, revocable

A yes in conversation is not a record. Use `templates/consent-record.md`, saved as
`04-archive/consent/<person-id>.md`. A usable consent says:

- **Who** consents, and that they are the person depicted or entitled to speak for them.
- **What** is made: stills, moving images, voice; reconstruction of which events or periods.
- **How**: which photographs or recordings they supply, whether an identity model is trained on them, on which
  service, and what happens to the photographs and the trained model afterwards (deleted on a named date, or kept
  for named later uses).
- **Where it is shown**: which film, which cuts and promos, which outlets, for how long.
- **What is never done**: named exclusions. Sensible defaults: no words put in their mouth, no intimate or
  degrading scenes, no use outside this film, no use in advertising, no passing the model or photographs to anyone.
- **Review**: they see every scene that depicts them before release and can ask for changes.
- **Withdrawal**: they can withdraw before release and the material is removed; what can and cannot be undone after
  release is said plainly.
- **Labels**: how the material is labelled on screen and in the credits.

Keep the signed record outside the published project. Inside the project, `04-archive/consent/<id>.md` holds only the
record's id, date and scope and says where the signed copy is kept (`film-director`'s `check_provenance.py` looks
for that file); the shot data refers to the person by id (`P1`). Check the
scope again whenever a new scene, a promo cut or a new outlet is added: consent to a scene is not consent to a
trailer.

Consent can be given for less than was asked. Design for that: build the scene so the no-face version works.

## Estates

- Ask the estate or the closest family, in writing, with the same scope as above. Record who agreed and in what
  capacity.
- Say in the credits that the depiction was made with their agreement.
- If nobody can be found or nobody agrees, do not generate the likeness. Use archive, or the no-face route.
- Rights in a dead person's likeness differ by country and can last decades: this is a question for a lawyer, not
  for a prompt.

## Training on a real person's photographs

The technical side is in the `higgsfield-soul-id` skill. Before using it:

- Only photographs the person supplied for this purpose. Not photographs found online, not frames from someone
  else's footage, not group photographs with other people in them.
- The consent record names the training, the service and the deletion date.
- The trained model's id is a secret of the project: it does not go in a published file, a prompt book or a
  handoff.
- When the film is finished, do what the consent says with the photographs and the model, and note the date.

## Reconstructions that stay honest

- **No face is the default.** Silhouettes, hands, backs, objects and places. Film 2 holds a person for a whole film
  with one quoted description of a hand and one prop still.
- **A designed face that is nobody's.** If a reconstruction needs a face, design a character (canon, sheet, looks)
  that is deliberately not the real person, and say on screen that it is a reconstruction.
- **Do not model the face on the real person** without consent, even "loosely". Do not put the real person's name
  in a prompt: names pull likenesses.
- **Do not make it look like archive.** A generated image that stands in for a missing record must look and be
  labelled as an illustration.
- **No invented speech or action.** A reconstruction shows what the sources support. Nobody generates a real person
  saying something, and no synthetic voice or generated mouth goes on an interviewee without explicit consent and a
  label. (Worked example, film 1: a pass that put generated mouths on finished takes was withdrawn even
  though the character was fictional. For a real person the default is never.)
- **Period cues are checked**, shot by shot.

## Labels

- On screen while it plays: a corner slug or lower third, for example "Reconstruction · AI-generated". Drawing it is
  `film-text`'s job; it is driven by the provenance column in the shot data (`film-director`), with values such as
  `archive`, `interview`, `photo-move`, `generated-broll`, `reconstruction`, `graphic`, so a generated shot cannot
  reach the export without its label.
- In the credits: what was generated and with which tools.
- At upload: platforms ask for disclosure of realistic synthetic content and may label it themselves. In the EU,
  transparency duties for synthetic media under the AI Act apply from August 2026. Both were read from secondary
  summaries in November 2026: re-check the platform's and the regulator's own pages before release.
- Keep provenance marks. Do not remove invisible watermarks, content credentials or visible marks from generated
  takes.

## Safeguards for any generated person

- Adults only; nothing that reads under-age; no sexualised framing. Reject takes that drift younger.
- No real brands, channel names or logos unless cleared; check every take for ones the model added.
- When a provider blocks a scene or declines a face reference, stop and ask the director. Never alter an image to
  get past a filter, and never route the request to another service to avoid the block.
- Possible legal or brand problems are surfaced to the director, not decided by the model.

## Further reading (not read in full for this skill)

The Archival Producers Alliance has published guidelines and a tool kit on generative AI in documentary. They were
reached here only through secondary coverage, which reports that they advise legal review and considering consent
beyond what the law requires, prefer primary sources, and warn that generated material can muddy the historical
record. Read the primary documents and follow them where they are stricter than this file.
