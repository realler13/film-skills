# File handoffs for any agent

One reviewed brief works across sessions even when there is no shared history. Keep the existing
filenames for compatibility. The receiving agent can be any runner.

## 1. Give the reviewer the exact brief

Fill `templates/codex-prompt.md.tmpl`. Keep one fenced block in the target stage's `tasks/` folder: a numbered
file in `07-sheets/tasks/` or `08-frames/tasks/` for preparing cards or checking downloads. For a coded film the
brief itself is `06-production/tasks/CODEX-BUILD-BRIEF.md` (film-code's template); the filled prompt points to it.

List the film-relative inputs in reading order, one exclusive write target per role, numbered steps,
checks and reporting stops. For a build include the locked audio, frame count, size, build order and
what cannot change (`film-code` section 6). Give each repair a frame, measured cause and proposed fix.
Prove it on the next cut. Follow `film-project/references/layout.md` section 8 for any authorised commit. Stage named code
and text only. A handoff never authorises a commit by itself.

Review the exact block again after any edit. Check any prompt that also appears in data, a builder and
a generated page in all three places. One prompt pointed to a man on the right of a sheet when he stood
on the left. All three copies were wrong. Correct the source, rebuild and verify the copy button text.

## 2. Image work stops at the card or review

The director runs Google Flow with Nano Banana 3 (checked 12 Dec 2026). No agent generates or edits
images through a model, MCP or connector. This includes sheets, frames, repairs and generated upscales.
Code graphics and extracts of existing film frames remain separate. Use `film-stills`, “Run the stills stages”,
for the round and `film-books` section 4, for the generate-now page.

Give the lead the exact prompt, run order, ordered full-size attachments with their roles and save-as
name for each card. Hold cards that need a missing input. On return, check files and inspect downloads
at full size. Record PASS, FIX or REDO. Supply a new card for a repair. Keep failures in the log.
Never reuse the old subscription wording as authority to run a job.

For a first-frame batch record CAMERA APPROVAL, the dated `film-project/scripts/check_gates.py`
`<project> --before-frames <ids>` result, approval export, guide and per-shot layout lines,
shared-camera order and held IDs. Follow `film-blockout/references/rules.md` sections 5 to 8.
A first-frame guide and a Flow video ingredient (Omni, checked 12 Dec 2026, `film-flow` section 1) are different inputs. Follow the approved mode for video.

## 3. Decisions, checks and delivery

End the block with the director's dated, numbered decisions in their words. State that they override
conflicting reports. If one changes the book, follow `film-characters` section 4. Send an amendment
for a running job as a new short note at a natural stopping point. Never rewrite a running task.

For a build, check the filled handoff prompt that points the builder to `06-production/tasks/CODEX-BUILD-BRIEF.md`,
not the brief itself: film-code's brief has example code blocks and its own layout (checking the brief failed on
its examples, 12 Dec 2026). From this skill run `python3 scripts/check_codex_prompt.py --kind build "$prompt"`.
Use `--kind stills` (default) for card or download work and `--kind note` for an amendment.
Review warnings. The checker tests wording, never approval or the files themselves.

Give the director one line locally, with the resolved path in the session only:

```text
Read <absolute path of the task file> and follow the instructions in it.
```

Retyping a block loses edits. Keep private paths out of the saved brief.

## 4. Keep the log with the review

Append a section to the stage's `log.md` per round. Record decisions applied, changes, holds, every try,
input paths, prompts, SHA-256 and checks at each stop. Read the log last. A maker passed a prop on
the wrong hand and had previously misread the same side. Require the crop and file in the review.
