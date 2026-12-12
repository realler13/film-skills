# Format capture: one entry and one proposal

<!-- When the director likes a result, fill both parts the same day. Part 1 goes into the project's formats file
     (14-shorts/FORMATS.md for Shorts, owned by film-shorts; the project manual's notes otherwise). Part 2 is shown to the
     director; the skill changes only after his yes, and the change is logged in the skills' changelog.
     The habit of keeping a liked format in a skill is Claire Vo's (How I AI, 30 Nov 2026), credited. -->

## Part 1: the formats-file entry

### {{FORMAT NAME}} ({{DATE}})

- **What he liked**, in his words: "{{quote}}"
- **The result that shows it**: `{{path to the file}}` (SHA-256 `{{hash}}`), {{frames or seconds that matter}}
- **The correction that produced it**, as numbers, not adjectives:
  - before: {{e.g. card held 38 frames, type 64 px, cut 6 frames after the downbeat}}
  - after: {{e.g. card held 54 frames, type 88 px, cut on the downbeat}}
  - the prompt or data line that changed: `{{file}}`, `{{old}}` to `{{new}}`
- **When it applies**: {{which kind of Short, shot or page}}; **when not**: {{exceptions he gave}}

## Part 2: the proposal for the owning skill

- **Skill and section**: `{{film-...}}`, section {{N}} ({{title}})
- **Text to add or replace** (quoted, ready to paste):

  > {{the rule, one to three sentences, with the numbers}}

- **Evidence**: the entry above, {{date}}.
- **Director's answer**: {{yes / no / changed}} on {{date}}. Applied in the skills on {{date}}: {{changelog line}}.
