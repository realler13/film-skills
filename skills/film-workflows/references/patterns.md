# The patterns, with their stage lists

Sixteen workflow scripts were run on film 2 (a 151-second music video, 70 shots, November 2026): fifteen for the
film and one to compare ways of paying for a video model. A dozen more ran on film 1. Reduced, they are five
patterns. This file gives each pattern's stages as they ran, how the groups were sized, and what each one taught.
All names of shots, files and folders below are examples from those films.

Contents: A reviewers and cross-checker; B designers and judge; C writers, critic, assembler; D build with an
integrator; E research fan-out; choosing group sizes; what the script itself should do.

Models: see `model-split.md` (section 3 gives the model at each stage of every pattern). The "Ran as" notes
record what ran on those films, cheaper models included; they are history, not advice.

## A. Reviewers by group, then one cross-checker

**Ran as** (film 2): the take reviews of rounds 2, 3 and 4, three single-shot reviews, and the motion audit.

| Script | Reviewers | Split by | Cross-checker's job |
|---|---|---|---|
| round-2 take review | 5 | place group (morning; walks and lobby; work and grid; home, gate and end) plus one for all sung shots | continuity across groups, the final list |
| round-3 take review | 2 | silent shots; sung shots | first and last chosen frame at full size, continuity with neighbours, segment fills the shot exactly |
| round-4 take review | 2 | the same | the same |
| single-shot review (three times) | 1 | one shot, several takes | continuity and the final pick |
| motion audit | 3 | thirds of the film by frame range | coverage of every shot, each defect re-checked, three "natural" stretches re-opened, the one audit file |

**Ran as** (film 1): a frame-by-frame review of a finished cut in 11 segments of about 500 frames, on a cheaper
model, where every finding was then re-inspected at full resolution by a skeptic told to try to refute it.

**Roles.**
- *Reviewer:* gets the preamble, its name, its items. Returns one entry per item, including items with no finding.
- *Cross-checker:* gets the preamble and every reviewer's result as JSON. Checks coverage against the shot list
  and audits missed items itself; looks again at every positive finding; re-opens a sample of the negatives;
  checks what only a whole-film view shows (continuity with the shots either side, a segment that fills its film
  range exactly); writes the final file.

**Who writes where.** Reviewers: only `<scratch>/<job>/<name>/`. The cross-checker: one project file in the
`reviews/` folder of the stage it judges (or `12-notes/CHECK-vNN.md`), named in its brief ("that file is the only
project file you write").

**Stop.** After the cross-check. A shot with no usable take keeps its current plate and is listed for a reroll,
with the change to make to its prompt.

**Lessons.**
- Split sung shots from silent ones: a sung shot needs lip measurement and a silent one does not, and one reviewer
  doing both does both thinly.
- A single-shot review still gets a cross-checker. One reviewer comparing takes of one shot does not look at the
  shots either side; the cross-checker does.
- Tell reviewers what is already known and being fixed, and what stillness or oddity is intentional. Otherwise the
  result is full of things everyone knew.
- A whole-frame measurement can miss what a region would catch (film 2: a motion scan found the one shot where
  everything stopped; a person frozen while rain kept falling would not show). Say what the measurement cannot
  see, and make looking part of the method.
- Calibrate on the director's own verdicts when there are some. The Claudia method records reviewers scoring a cut
  6 to 7.5 that the director called perfect; agents find faults in anything.

## B. Designers, then a judge who is also the final author

**Ran as** (film 2):

| Script | Stage 1 | Designers | Judge writes |
|---|---|---|---|
| graphics design | a beat inventory: every story and joke beat on the film clock | 3, by angle (the interface as the world; typography carrying a second joke; everything inside the picture and tracked) | the build spec, opening with a scorecard and what was taken from each |
| lyrics and gags design | none | 2 (a lyric placement map; extra gags) | an addendum to the spec |
| news design | none | 2, two angles | an addendum; the judge also verifies facts and legibility |

**Roles.**
- *Inventory writer* (optional, first, alone): the list every designer must place or drop. Without it each
  designer finds a different subset and the treatments cannot be compared.
- *Designer:* works alone from a stated angle, to the same outline and the same level of precision as a named
  reference spec. Every inventory item is placed or dropped with a reason.
- *Judge:* scores each treatment from 1 to 10 on named criteria (film 2 used: story clarity, how the jokes land
  without clutter, legibility at both delivery shapes, tightness to the music, feasibility with the tools at hand,
  consistency with the character's canon). Picks a base, grafts, cuts, settles conflicts in a table with a reason,
  writes the spec in full.

**Who writes where.** Everything in `<scratch>/design/`. The spec moves into its stage folder when the director
has read it (a motion-pass spec: `11-cut/motion/SPEC.md`).

**Stop.** At the spec. A failed designer is passed to the judge as "(missing: this designer failed)", not hidden.

**Lessons.**
- Angles must really differ, and each must be a complete position, not a slice. Three designers with the same
  brief give three versions of one idea.
- The judge writes the final text. A judge who only ranks leaves someone else to merge, and the merge is where the
  quality is.
- Name the bar ("at the level of precision of this spec: zones in pixels, motion in frames, data shapes, one owner
  per layer") and give the path. "Be precise" does nothing.
- Ask for what the design needs from other stages (blank screens in regenerated shots, space, eyelines), so the
  design can change the footage while that is still cheap.
- The content of a design brief belongs to `film-ideation`; of a graphics spec, to `film-graphics` and `film-text`.

## C. Writers, a critic, an assembler

**Ran as** (film 2): the regeneration list. Six writers by place group plus one for shared assets (looks, props,
places); one critic; one assembler.

**Roles.**
- *Writer:* one group's entries, each in the fixed entry shape, also saved to `<scratch>/prescribe/<group>.json`.
- *Critic:* reads the rules and the decisions first, then every entry. Lists every problem "with its exact fix
  (quote the text to replace and give the replacement)", under four heads: completeness (every item decided has an
  entry with all its fields); consistency (wardrobe text word for word, the same prop everywhere, attachment
  order, file names, no two entries sharing a file); the rules (the project's never-list and prompt rules); story
  and timing (each entry does what was decided, at the right film range).
- *Assembler:* applies the fixes that are right, leaves and reports the ones it disagrees with, adds the entries
  that need no writer, writes the data file to `.part`, checks that it parses, renames it into place, runs the
  page builder and confirms its count.

**Who writes where.** Writers in scratch. The assembler: the one data file in its stage folder (for a regeneration
list, `09-takes/regen-NN.json`), then the generated page in that stage's `pages/`.

**Stop.** After one critique and one assembly.

**Lessons.**
- The script computes what is missing (decided ids minus written ids) and tells the critic; do not leave coverage
  to an agent's reading.
- "Problem + exact replacement" is what makes a critique usable. A critic that says "wardrobe is inconsistent in
  places" has only moved the work.
- Pass the critic's result to the assembler with a fallback (`{problems: [], verdict: 'critic failed'}`) so a dead
  critic does not stop the assembly, and the report says the critique did not happen.

## D. A build with an integrator

**Ran as** (film 2):

| Script | Stages |
|---|---|
| graphics foundation | integrator alone (shared files, data, fonts, compositions) → three builders in parallel (the kit, the insert effect, the tools) → the integrator re-checks the tree, type-checks, renders every bench |
| graphics layers | three trackers in parallel (phones; desks, displays and faces; world surfaces) → four layer builders in parallel, each given the trackers' reports → the integrator mounts, checks, previews key frames, fixes |
| tools fix | three fixers in parallel → one baker that depends on them → two verifiers (pictures; checks and code) → one repair pass |
| lyrics build | builder (data) → layer (drawing) → gate (checker) → three verifiers (data, picture, code) → one fix pass |

**Ran as** (film 1): one builder per component, each owning its files and checking its own stills; an independent
visual review of rendered stills against the spec on a cheaper model; the builder then addresses the review.

**Roles.**
- *Foundation / integrator:* owns the shared files. First it creates them and the contract; last it applies the
  builders' requests "that are right (say which you rejected and why)", wires the seams, runs every check,
  renders and looks at the key frames, updates the how-to.
- *Builder:* owns its folders. "Shared files are read-only for you: if one needs a change, do not make it; say
  exactly what and why in your result." Proves its work with stills it has looked at.
- *Verifier:* built nothing. "Do not edit project files; write only under `<scratch>/verify-<lens>/`. Try to find
  what is wrong; report only issues you have evidence for, each with where, what, evidence and a concrete fix.
  List what you checked and found right under passed." One lens each: the data recomputed by hand in places, the
  picture rendered and looked at, the code read against the contract.
- *Fixer:* "First confirm each issue yourself (a verifier can be wrong; if you find one wrong, say why and leave
  it)." Fixes blockers and majors, and minors that are cheap and safe; re-runs the checks; re-renders the stills
  the fixes concern and looks at them. Reports rejected and open items by name.

**Who writes where.** A table in the spec: one row per role, its folders, and "shared files: integrator only". Every
folder in the table is inside the project layout (film-project `references/layout.md`): code under `src/vfx/` or
`src/pieces/<piece>/`, data the film reads under `src/vfx/data/`, renders under the stage's `out/`; no role creates a
top-level folder, and each builder runs `check_layout.py` before reporting done. One owner for each shared data file
(film 2: one tracker owned the face boxes).

**Stop.** One fix pass. What remains goes back as "open:" with an owner. The fix stage is skipped by the script
when there are no issues.

**Lessons.**
- Exclusive folders are what make parallel builders safe without version control. Two agents editing one file is
  the failure to design out.
- Later stages get earlier reports in their prompt, each under a heading, with "(no report)" for a failed agent.
- A checkpoint folder is made before the build and named in the preamble, so verifiers can diff against it.
- Determinism is a house rule for anything rendered: the same frame in a different order must give the same bytes.
- Builders render stills, not sequences, while others are working (cores and memory are shared).
- Accepted exceptions are written into the preamble ("decisions already made on the integrator's open points"),
  so verifiers do not report them again.

## E. Research fan-out

**Ran as** (film 2): three researchers, one per provider of the same video model, each from the provider's own
pages, then a recommender who compared them and wrote the steps. (Film 1: three readers on a video API's public
documentation, then a verifier that cross-checked every claim against the documentation and consolidated.)

**Roles.**
- *Researcher:* one source. Reads the primary pages, quotes prices and limits with the page and the date, says
  what it could not find.
- *Recommender:* "Check anything that looks inconsistent or doubtful against the sources yourself." Then
  recommends the simplest route for this person and this job, and a runner-up, each with the steps.

**Who writes where.** Nothing in the project. **Stop.** At the recommendation; the director chooses.

**Lessons.**
- Prices, quotas and model lists moved within weeks during both films. Every figure carries its date, and the
  provider's own quote is taken again before money is spent.
- Researchers must not put the project's private details into search queries or requests to outside services.

## Choosing group sizes

- Group by what shares context: a place, a look, a kind of problem. A reviewer who has seen one corridor shot
  knows what the next should match.
- Film 2's sizes, for scale: 2 to 5 reviewers for a round of takes; 3 auditors for a 70-shot cut; 6 writers plus
  one for shared assets for a list of 30 shots; 3 trackers; 4 layer builders. Film 1 used 11 reviewers of about
  500 frames each for a frame-by-frame read.
- One item per agent is right only when each item is heavy (one shot with several takes and a sync measurement).
- More agents mean more shared load. Film 2's builders were told the machine's size in the preamble ("10 cores
  ... render stills, not long sequences, while others work").

## What the script itself should do

The script API belongs to the `workflow-authoring` skill. What mattered here:

- A schema on every call whose result the script reads. Free text only where the result is a document.
- Dead agents: filter them out, and carry a visible placeholder into the next stage.
- Coverage, counts and the pass or fail of a round are computed in the script.
- Log the totals between stages ("verify: 14 issues (5 blocker/major)").
- Skip a stage that has nothing to do (no issues, no fix pass).
- No clock or random calls in the script (they break resume); a timestamp is passed in as an argument.

## F. The notes round (film 3)

Stages, each a separate agent: **diagnostician** (traces each note; writes one file; "nothing was changed but this
file") → **builder** (edit data and layers; the smallest fix that holds; Opus) → **independent
reviewer** (Fable, an agent that built nothing; stills over the new base; verdicts, blockers, "for the director", "still to be seen
in motion") → **finisher** (answers each blocker; appends "Fixes" to the review) → **exporter** (gates, then a new
name) → **the lead looks** → the director.

What went wrong when a stage was skipped: without the diagnosis a note about missing thumbs would have become a
regeneration (it became a punch-in); without the independent review a credits crawl shipped lines that moved by
different whole pixels on the same frame; without the lead's own look, a half-black promo pack reached the
director.

## Reviewers at stops (film 4)

Five reviewers at a stills stop and four for the takes, by scene. Group sizes of about thirty stills or about
forty-five takes each kept every pick opened at full size. The merged file is written by the lead after a second
look at every disagreement, and says where it overrules a reviewer and why earlier reviews passed what failed.

## Reviewers of a cut (film 4)

From first cut v3 on, every cut had two independent reviewers, one per half of the film, each told "you did not
build any of this":

- **They judge the export**, decoded losslessly to frames, never the builder's intermediate files; a graphics layer
  that is not exported yet is judged provisionally and named as such.
- **They re-run the builder's checkers on those frames and add tests of their own** that do not use the builder's
  intermediate data (for the screens, a bleed test that ignores the composite's matte, an edge-jitter test against
  the plate's own bezel). Tools find frames; eyes decide every verdict, plate beside export at 1 to 5x.
- **Verdicts** BLOCKER, SHOULD FIX, NIT and OK, each with frames, and a "Not checked" section.
- **Against the director's notes line by line**, then the whole half. The blocker is what he would see by playing,
  even for three frames.

They found what the builder's own check files missed in every round: a fix claimed and not in the export, a
see-through remote, a sleeve replaced by the picture, a readout drawn through a jacket.
