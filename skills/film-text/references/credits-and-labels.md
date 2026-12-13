# Labels and credits

Read [The four rules](real-people.md#the-four-rules) for consent, attribution, reconstruction and the narrow
credits-only exception. A label cannot turn invented footage into a record. Follow film-director section 6
for the source log and generated-material cue sheet. Preserve visible and embedded provenance marks.

## From shots to labels

1. Start with film-project's `templates/shots.json.tmpl`. Check `provenance`, `label` and `labelWhere`
   after every replacement. A pan over a photograph uses the original pixels. Filling hidden areas with
   invented pixels changes its status. Reclassify the result before writing any copy.
2. For each on-screen occurrence copy the exact label into a `kind: "label"` row with the shot id in
   [the text cards](../templates/lower-third.json.tmpl). Use short, literal words such as
   “Reconstruction · AI-generated”. Start on the first frame. Keep through the shot, including each return
   and excerpt. For a director-approved shorter hold use `--label-hold SECONDS` and respect tier A.
3. Use one safe corner, mono type at tier A size (cap height at least 16 px on a 720-high plate), an under-stroke
   or solid backing.
   Clear faces, props, lower thirds and captions. [The label outline](../templates/LabelLayer.outline.tsx)
   draws from the same rows. Test the first frame, the last, captions on and the vertical version.
4. Run [the card check](documentary-text.md#before-export) and film-director section 6. Reconcile the
   credits against the cue sheet. The checker cannot decide if an illustration qualifies for credits only.
   A label left on replacement archive misleads just as much as a missing label.

## Credit wording

Write one sentence per craft used in the published file. Take the provider and model from the job record
or the picker on the day. Old folders and test renders gave wrong credits. The studio defaults for music,
stills and Flow video below were **checked 12 Dec 2026**. Keep the actual record for earlier films.

| Craft | Wording when true |
|---|---|
| Direction | “Creative direction by Denis Petrochenkov (realler13).” Use the agreed public credit. |
| Song | “Song made in Suno, with AI-assisted (OpenAI) lyrics.” Omit the lyric clause or change the attribution if the record differs. For an ElevenLabs music API track, name ElevenLabs and credit the actual writers. |
| Stills | “Stills made in Google Flow with Nano Banana 3.” Use the director's stills record. |
| Video | “Video made in Google Flow with Omni Flash 1.2.” Substitute the exact picker name. |
| Additional shots | Say which shots used which tool. Film 2's November 2026 credit was “Seedance 2.5 on Higgsfield for the sung shots.” This is historical. |
| Upscale | “Upscaled with Topaz” only for a file containing that upscale. Remove it for the smaller upload. |
| Code and edit | Name the maker, engine and scene for each contribution, for example “The edit is code too, in Remotion.” A discarded Blender test earned no credit when the released scenes used Three.js. A code-only film needs no generated picture line. |

Fill [the credits template](../templates/credits.md) from the shot records and approved names. Say which
people appear in their own footage, which scenes are reconstructions and what they are based on. Identify
fictional characters and the source of voices; where true, say that nobody real is generated or imitated and that
generated voices are modelled on no one. Keep the description accurate even when the director
chooses no end titles. Carry the same disclosure into every upload. See film-launch sections 2 and 10.

Credit open characters and kits with the required wording and link. For the adapted scorer retain
[the MIT notice](../scripts/LICENSE-claudia-kit.txt). Credit a cameo as fan art where appropriate.
For a fan work, name every company, publisher, person and artist shown, heard or named in the full
non-affiliation and non-endorsement line. A general short form fits the crawl. One filmed keynote excerpt
stayed out of promos because out of context it suggested endorsement.

## The end crawl

Get separate decisions on the crawl, closing title, captions and sung words. Film 8 kept credits in the
description. An approved closing title on another film did not imply approval of a full lyric overlay.

- Fill sources in order of appearance from the facts and source logs. Keep each line within 34 characters
  and check actual widths. A centred column in the middle third (x 427 to 853 at 1280) left room for
  end-screen elements either side.
- Film 3 used a silent tail of about 15 s. Film 4 put the crawl on a screen in the last wide because a
  second black ending felt redundant. End with the credits, rounding up to the next bar if needed.
- Use whole output pixels per frame. Seven plate pixels at 1.5× becomes 10.5 output pixels and judders.
  Snap to the output grid. Measure each line's fully visible time against [the reading floor](lyric-design.md#8-reading-sizes-and-holds).
  A requested 1.5× speed-up that broke the floor needed a signed exception.
- Under music, step down over a bar from the first credit and hold. Film 4 settled on -14 dB gain,
  measured 12.5 LU below the song. Fade picture and music together to a bar line. Decode the last frame
  when black is intended. The first export missed it.
- For a silent hold, slow without bounce over 12 to 18 frames, fading the preceding lines. Leave the
  closing block alone for at least a second. Check the render for clipped lines and drift at the stop.
