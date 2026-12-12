# Media kept out of git

This repository has no media of its own: everything in it (the skills' `SKILL.md` files,
references, scripts, `shared/`, `tools/`, `install.sh`) is committed. The `.gitignore` still ignores the usual media extensions, `.env*`,
`__pycache__/` and `node_modules/`, so that a test render or a downloaded frame dropped
into a skill folder is not committed by accident.

| Group | Where | Size | In git |
|---|---|---|---|
| claude.ai upload packages, one per skill | `dist/*.zip` (built by `tools/package.py` from `skills/`) | about 1 MB, 14 files | yes, deliberately (small) |

The films these skills describe keep their media in their own project folders; see each
project's `MEDIA.md`. No checksum manifests exist here.
