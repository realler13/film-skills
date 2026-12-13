# AGENTS.md

This repository holds Agent Skills for making a film, music video or documentary with AI tools. They are written
for any agent (Claude Code, Codex, Gemini CLI, Antigravity and others), not for one product.

- Each skill is a folder `skills/<name>/` with a `SKILL.md` (frontmatter `name` and `description`, then the
  instructions), `references/` (read when the SKILL.md points there), `scripts/` (run with `python3` or `bash`)
  and `templates/`.
- To choose a skill, read the `description` lines of the `SKILL.md` files, or the table in `README.md`. When the
  task is a whole film, start with `skills/film-director/SKILL.md`: it routes to the others.
- Follow a skill as written. Where it names a tool of one agent (for example "the Read tool"), use your own
  equivalent action: read the file, run the command, ask the person.
- Nothing in a skill spends money, posts, uploads or sends anything without the person's explicit yes.
- To install the skills into your agent's skills folder: `./install.sh` (Claude Code) or `./install.sh --agents`
  (`~/.agents/skills`, read by Codex, Gemini CLI and Antigravity). See "Install in other agents" in `README.md`.
- Checks before changing a skill: `python3 tools/package.py --check`.
