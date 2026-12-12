// workflow-skeleton.js: the STRUCTURE of a film workflow (pattern A: reviewers by group, then one cross-checker).
// Not runnable as it stands: every <...> must be filled, and the script API (agent, parallel, pipeline, phase,
// log, args, schemas, resume) must be checked against the workflow-authoring skill before launch.
// Rules that shaped it:
//   - meta is a pure literal (no variables or template strings inside it).
//   - plain JavaScript, no TypeScript; no Date.now(), Math.random() or argless new Date() (they break resume).
//   - a failed or skipped agent comes back as null: filter, and carry a visible placeholder forward.
//   - on resume, finished agents are cached only while their prompts are unchanged: keep COMMON fixed and put
//     news in RESUME_NOTE, added only to agents that have not finished.

export const meta = {
  name: '<film>-<round>-<job>',
  description: '<One line: what is reviewed and what comes out>',
  phases: [
    { title: 'Review', detail: '<n> reviewers, by <group>' },
    { title: 'Cross-check', detail: 'coverage, re-check, the final file' },
  ],
}

// Absolute paths, set once. Scratch is on disk (scripts/scratch_init.sh), never a RAM-backed /tmp.
const P = '<absolute project path>'
const S = '<absolute scratch path>'
const JOB = '<job folder name under scratch>'

// Empty on a first run. On a resume: what changed since the finished stages ran (templates/resume-note.md).
const RESUME_NOTE = ``

// The shared preamble: the same text for every agent (templates/preamble.md). Eight parts:
// project, read first, material, measured facts, checklist, where to write, house rules, result shape.
const COMMON = `
You are <reviewing ...> of "<film>" (project ${P}). <Starting-folder warning, if needed.>

Read first: ${P}/AGENTS.md (the project layout), ${P}/CLAUDE.md, ${P}/<stage folder>/reviews/<previous review>.

Material:
- <takes / cut / stills, with sizes, fps, frame counts>
- The current picture as frames: ${S}/frames/<cut>/fNNNNN.jpg
- Sheets: ${S}/sheets/<pattern>.jpg

Already measured (confirm or overturn with evidence): <facts with frames>. Intentional: <...>. Stale: <...>.

Checklist: <from the skill that owns this stage>.

Folders: work inside the project layout (AGENTS.md); never create a top-level folder. Target folder in the
project: ${P}/<stage folder>/reviews/ (the cross-checker writes there). Write only under ${S}/${JOB}/<your name>/.
Do not edit project files.

House rules: frame numbers, not adjectives; look with your image-reading tool; a disagreement is a lead, not a
verdict; if the new take is worse, say so; list everything you checked. Heavy commands under a memory cap
("systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 <command>"), frames one at a time. Never write
into an existing media file. Spend nothing. Open nothing that plays. Print no key. Legal, brand or likeness
doubts go under forDirector.

Return JSON only: <the shape, written out>.`

// Result shapes: copy from templates/result.schema.json (review, auditReport, crossCheck, ...).
const REVIEW = { type: 'object', properties: { shots: { type: 'array' }, forDirector: { type: 'array' } }, required: ['shots'] }
const FINAL = { type: 'object', properties: { use: { type: 'array' }, reroll: { type: 'array' }, warnings: { type: 'array' }, forDirector: { type: 'array' } }, required: ['use', 'reroll'] }

// The work-list, found by scouting BEFORE the workflow: groups that share context.
const GROUPS = [
  { name: '<group-a>', items: '<shot ids or film range>', note: '<what is special, what to skip>' },
  { name: '<group-b>', items: '<...>', note: '' },
]
// Every id the run must cover, so coverage is computed here and not left to an agent's reading.
const ALL_IDS = ['<id>', '<id>']

phase('Review')
// Models: see film-workflows references/model-split.md. Set the model on every call.
// Reviewers look at frames: Opus, default effort. Lists and counts would be Sonnet at low effort.
const reviews = await parallel(GROUPS.map(g => () =>
  agent(`${COMMON}\n\nYOUR NAME: ${g.name}. YOUR ITEMS: ${g.items}. ${g.note}`,
    { label: `review:${g.name}`, phase: 'Review', model: 'opus', schema: REVIEW })))

const failed = GROUPS.filter((g, i) => !reviews[i]).map(g => g.name)
const all = reviews.filter(Boolean).flatMap(r => r.shots || [])
const covered = new Set(all.map(s => s.id))
const missing = ALL_IDS.filter(id => !covered.has(id))
log(`review: ${all.length} items from ${reviews.filter(Boolean).length}/${GROUPS.length} reviewers; missing: ${missing.join(', ') || 'none'}`)
// An empty review is a failure, never a pass.
if (!all.length) return { ok: false, why: 'no reviewer returned anything', failed }

phase('Cross-check')
// Final judgement: Fable. High effort because this file decides rerolls or fixes; leave it out when it does not.
const final = await agent(`${COMMON}
${RESUME_NOTE}
YOU ARE THE CROSS-CHECKER. The reviewers' reports:
${JSON.stringify(all)}
Reviewers that returned nothing: ${failed.join(', ') || 'none'}. Items nobody covered: ${missing.join(', ') || 'none'}: review those yourself.
<The numbered tasks from templates/crosschecker-brief.md.>
Write ${P}/<stage folder>/reviews/<final file> (.part, check, rename). That file is the only project file you write.`,
  { label: 'cross-check', phase: 'Cross-check', model: 'fable', effort: 'high', schema: FINAL })

return { ok: Boolean(final), reviews: all, failed, missing, final }

// ---------------------------------------------------------------------------------------------------------
// The other patterns change only the stages (references/patterns.md has the stage lists):
//
// B. Designers + judge
//    phases: Inventory -> Treatments -> Judge
//    inventory = await agent(CONTEXT + inventory brief)                       // text
//    treatments = await parallel(ANGLES.map(a => () => agent(CONTEXT + inventory + a.brief)))
//    spec = await agent(CONTEXT + ANGLES.map((a, i) => `=== TREATMENT "${a.key}" ===\n${treatments[i] || '(missing: this designer failed)'}`).join('\n\n') + judge brief)
//
// C. Writers -> critic -> assembler
//    phases: Write -> Critique -> Assemble
//    written = await parallel(GROUPS.map(...writer, schema ENTRIES)); assets = await agent(...)   // or in the same parallel
//    missing = decided ids minus written ids                                   // computed here
//    critique = await agent(critic brief + JSON of all + missing, { schema: CRITIQUE })
//    assembled = await agent(assembler brief + JSON.stringify(critique || { problems: [], verdict: 'critic failed' }))
//
// D. Build with an integrator
//    phases: Foundation -> Build -> Integrate -> Verify -> Fix
//    foundation = await agent(CONTEXT + integrator-first brief, { schema: BUILD })
//    built = await parallel(ROLES.map(r => () => agent(CONTEXT + foundation report + r.brief, { schema: BUILD })))
//      // each r.brief names its folders from the layout and ends: run check_layout.py before you report done
//    integrated = await agent(CONTEXT + reports + integrator brief, { schema: BUILD })
//    verdicts = await parallel(LENSES.map(l => () => agent(CONTEXT + reports + RESUME_NOTE + verifier brief + l.prompt, { schema: VERIFY })))
//    issues = verdicts.filter(Boolean).flatMap(v => v.issues.map(i => ({ lens: v.lens, ...i })))
//    fix = issues.length ? await agent(CONTEXT + reports + RESUME_NOTE + fixer brief + JSON.stringify(issues), { schema: BUILD }) : null
//
// E. Research fan-out
//    phases: Research -> Recommend
//    found = await parallel(SOURCES.map(s => () => agent(RESEARCH_COMMON + s.brief)))
//    recommendation = await agent(RESEARCH_COMMON + reports + 'Check anything doubtful against the sources yourself. Recommend one route and a runner-up, with the steps.')
