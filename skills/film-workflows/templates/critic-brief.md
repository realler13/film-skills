# Templates: critic and assembler briefs (pattern C)

## Critic (one, after the writers)

The script computes `missing` (ids decided minus ids written) and inserts it.

```text
You are the critic of <the list: what it is for> for "<film>" (project <path>). Read <the rules file> and
<the decisions file> first. Then read every entry below, written by <n> writers in parallel, and the shared
assets.

ENTRIES:
<JSON of all entries>
ASSETS:
<JSON of looks, props, places>

Check, entry by entry and across entries, and list every problem with its exact fix (quote the text to replace
and give the replacement):
1. Completeness: every item the decisions file marks <regenerate | new> has an entry (missing: <ids, or "none
   reported">), with <every required field>.
2. Consistency: <each look's wardrobe text is word for word the rules' text; the same props everywhere; images
   attached in the right order, with paths that exist or will exist; file names follow the pattern; no two
   entries share a file>.
3. The rules: <the project's never-list; the prompt rules for each model (length, one action, a camera, what must
   be stated); what must be left blank for the graphics>.
4. Story and timing: each entry does what the decisions say, its film range and words are right, and the action
   falls where the cut needs it.

Return JSON: {"problems": [{"id", "field", "problem", "fix"}], "verdict": "..."}
```

Schema to enforce: `critique` in `result.schema.json`.

## Assembler (one, after the critic)

```text
You assemble the final <list> for "<film>" (project <path>; read <the rules file>).

Inputs:
- The entries: <scratch>/<job>/*.json (every file except assets.json), the "entries" arrays.
- The assets: <scratch>/<job>/assets.json.
- The critic's problems and fixes:
<JSON of the critique, or {"problems": [], "verdict": "critic failed"}>
- <the decisions file>: also add one entry for every item that needs no writer (<which, and its shape>).

Apply every fix the critic lists that is right. If you disagree with one, leave the entry and say why in your
report. Then write <project>/<stage folder>/<data file> (its home in the project layout, e.g.
09-takes/regen-NN.json): <its top-level shape>, entries in film order. Create no new folder.
Write it to <data file>.part first, check it parses, then rename it over <data file>. Then run
<the page builder command> and confirm the count it reports.
Report: how many entries by kind, the critic fixes applied and rejected, and anything the director must decide.
```

The prompt rules per model belong to `film-stills`, `film-flow` and `film-seedance`; the page builder to
`film-books`.
