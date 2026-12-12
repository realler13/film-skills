// hook-panel.workflow.js: the STRUCTURE of the hook rethink panel (references/panel.md), generalised from the
// script run for film 8 on 4 Dec 2026. Not runnable as it stands: fill every <...>, choose each model from
// film-workflows references/model-split.md, and check the script API (agent, parallel, pipeline, phase, log,
// schemas, resume) against the workflow-authoring skill before launch. Several agents are opt-in: launch it only
// when the director has agreed to a panel. It spends nothing and writes nothing in the project.
// Rules kept from film-workflows templates/workflow-skeleton.js: meta is a pure literal; plain JavaScript; no
// Date.now() or Math.random(); a failed agent comes back as null, so filter and say so.

export const meta = {
  name: '<film>-hook-rethink',
  description: 'Find why the song does not hook, study the canon songs and the director\'s hits, and propose three directions with paste-ready Suno requests',
  phases: [
    { title: 'Study', detail: 'canon songs, the director\'s hits against this song, hook craft for this title' },
    { title: 'Directions', detail: 'five writers, each a different genre and voice' },
    { title: 'Judge', detail: 'two judges and one adversarial critic per direction' },
    { title: 'Synthesize', detail: 'three directions, a recommendation and a cheap test plan' },
  ],
}

const P = '<absolute film project path>'          // READ ONLY for every agent
const S = '<absolute scratch path outside the project>'
// One model per role, from film-workflows references/model-split.md (on 4 Dec 2026 every role ran on one model).
const M = { study: '<model>', writer: '<model>', judge: '<model>', critic: '<model>', synth: '<model>' }

// The shared context: fixed text, so finished agents stay cached on a resume.
const CTX = `Film: "<title>", <kind of film> (<character credit line, if any>). Project ${P} (READ ONLY; write only
under ${S}/<your name>/). Current lyric: ${P}/02-treatment/words/<lyrics-vNN.md>. Requests sent so far:
${P}/01-song/tasks/<suno-brief-rNN.md ...>. Verified facts the lyric may use: ${P}/05-research/RESEARCH.md
(<ids>). Diagnosis: ${P}/01-song/reviews/HOOK-DIAGNOSIS-r<NN>.md. Measured: <one paragraph: verse and chorus
medians, lift, band spread, against the reference>.

THE DIRECTOR, verbatim (<date>): "<his words>". Kept: <the title as the chorus, the subject>. Lifted: <old rules
he has now lifted>.`

phase('Study')
const [canon, hits, craft] = await parallel([
  () => agent(`${CTX}\n\nStudy the character's canon songs: <where they are; for Claudia:
the installed skill claudia, references/song.md, references/canon.md, films/*/prompts-suno.md>. Report what they sound like (genres, tempos,
voices), how hooks are built, recurring devices, what is canon about the voice and what is free, and which are
most catchy and why. Under 500 words, cite files.`, { label: 'canon songs', phase: 'Study', model: M.study }),
  () => agent(`${CTX}\n\nStudy the director's own films that worked: <project paths, most viewed first, with view
counts and date>. For each: the hook in exact lines, the structure, the style prompt if recorded, what makes the
chorus land. Then what this lyric and its requests do differently, line by line, that kills the hook. Under 600
words.`, { label: "director's hits", phase: 'Study', model: M.study }),
  () => agent(`${CTX}\n\nAs a pop songwriter and producer: how to make "<title line>" an earworm. Its syllables and
stresses, three rhythmic settings with stress marks, post-chorus devices, a cold open on the hook, repetition
counts, verse economy, and which genres make a mouthful phrase catchy (genres and widely known reference tracks to
study, never to copy). Under 500 words.`, { label: 'hook craft', phase: 'Study', model: M.study }),
])
const study = `CANON SONGS:\n${canon || '(agent failed)'}\n\nDIRECTOR'S HITS vs THIS SONG:\n${hits || '(agent failed)'}\n\nHOOK CRAFT:\n${craft || '(agent failed)'}`

// Five briefs that differ in genre AND voice; one wildcard. 4 Dec 2026 used 1999 Eurodance, hyperpop, a drum and
// bass anthem, an electroclash duet and a wildcard. Never a genre an earlier film of this character used.
const DIRS = [
  { key: '<genre-1>', brief: '<era, genre, tempo, the hook singer, how the title is set>' },
  { key: '<genre-2>', brief: '<...>' },
  { key: '<genre-3>', brief: '<...>' },
  { key: '<duet-or-answer>', brief: '<a second voice or device that answers the title>' },
  { key: 'wildcard', brief: 'your own most catchy idea (any genre, any voice or voices), the title as the hook, fun first' },
]
const DIR = { type: 'object', properties: {
  title: { type: 'string' }, oneLine: { type: 'string' }, whyCatchy: { type: 'string' },
  hookIn30s: { type: 'string', description: 'what the listener hears in the first 30 s' },
  structure: { type: 'string' },
  lyric: { type: 'string', description: 'full lyric, short section tags, performance notes; chorus built on the title' },
  sunoStyle: { type: 'string', description: 'at most 1000 characters, paste-ready, no artist names, no quoted lyric words' },
  sunoExclude: { type: 'string' }, voices: { type: 'string' },
  filmFit: { type: 'string', description: '2 or 3 lines: how it fits the film' }, risks: { type: 'string' } },
  required: ['title', 'oneLine', 'whyCatchy', 'hookIn30s', 'structure', 'lyric', 'sunoStyle', 'sunoExclude', 'voices', 'filmFit', 'risks'] }
const SCORE = { type: 'object', properties: { hook: { type: 'number' }, first30s: { type: 'number' }, singAlong: { type: 'number' },
  fresh: { type: 'number' }, characterFit: { type: 'number' }, sunoFeasible: { type: 'number' }, total: { type: 'number' },
  note: { type: 'string' } }, required: ['hook', 'first30s', 'singAlong', 'fresh', 'characterFit', 'sunoFeasible', 'total', 'note'] }

const judged = await pipeline(DIRS,
  d => agent(`${CTX}\n\nSTUDY:\n${study}\n\nWrite ONE complete song direction: ${d.brief}. Goal: catchy, the hook in
the first 30 seconds, the title impossible to forget (set it rhythmically however serves the hook, keep the
words). Only facts from the verified list; no invented numbers; no company or real-person names in the lyric.
Fewer, punchier verse lines; a post-chorus hook; repetition. Feasible in Suno. Return the structured direction.`,
    { label: `direction: ${d.key}`, phase: 'Directions', schema: DIR, model: M.writer }),
  (dir, d) => parallel([
    ...[0, 1].map(j => () => agent(`${CTX}\n\nJudge ${j + 1}: score this direction 1 to 10 on hook, first30s,
singAlong, fresh, characterFit, sunoFeasible; total = sum; one-line note. Be tough: the director found the last
versions boring.\n\n${JSON.stringify(dir)}`, { label: `judge ${j + 1}: ${d.key}`, phase: 'Judge', schema: SCORE, model: M.judge })),
    () => agent(`${CTX}\n\nAdversarial critic: why would this still bore the director by 0:30? Which lines kill the
hook? What would Suno likely get wrong with this prompt? Under 200 words.\n\n${JSON.stringify(dir)}`,
      { label: `critic: ${d.key}`, phase: 'Judge', model: M.critic }),
  ]).then(r => ({ key: d.key, dir, scores: r.slice(0, 2).filter(Boolean), critic: r[2] || '(critic failed)' })),
)
const pool = judged.filter(Boolean)
  .map(j => ({ ...j, avg: j.scores.reduce((s, x) => s + x.total, 0) / Math.max(1, j.scores.length) }))
  .sort((a, b) => b.avg - a.avg)
log('averages: ' + pool.map(p => `${p.key} ${p.avg}`).join(', ') + `; directions returned ${pool.length} of ${DIRS.length}`)

phase('Synthesize')
const report = await agent(`${CTX}\n\nSTUDY:\n${study}\n\nDIRECTIONS (scored, best first):\n${JSON.stringify(pool)}\n\n
Write the director's report as Markdown text (do not write files), in the shape of <skill>/templates/directions.md:
1. Why the current song does not hook, 5 bullets, each with a line, a prompt word or a measurement.
2. What the canon songs and the director's hits teach, 5 bullets, hooks quoted exactly.
3. THREE directions: refine the top scorers, graft ideas, fix every critic's point. For each: title, one line, why
it hooks, the first 30 s with times on paper, the full revised lyric, a paste-ready style of at most 1000
characters with its exclude list, the voices, the main risks.
4. Which one first, and the cheap test: one request per direction (2 takes each), the first 45 s only, four
questions, reject on the first no, measure the survivors (lift of 7 semitones or more).
Plain direct English, no flattery.`, { label: 'report', phase: 'Synthesize', model: M.synth })

// The lead recounts every count in the report (hook_lint.py), reads it against the files, saves it as
// 01-song/reviews/HOOK-DIRECTIONS-rNN.md and shows it to the director. Nothing is generated before his yes.
return { ranking: pool.map(p => ({ key: p.key, avg: p.avg, title: p.dir.title })), report }
