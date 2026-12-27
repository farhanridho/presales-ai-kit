# from-laptop: bring local Kiro assets into the kit

Some skills and MCP servers live only on one laptop (for example REA, Reverse Engineer Anything). To add them:

1. On that laptop, in a clone of this repo: `python3 from-laptop/collect_kiro_assets.py`
2. Open `from-laptop/collected-YYYYMMDD/INVENTORY.md`. Delete anything private or customer-sensitive from the folder.
3. Hand the folder to the kit owner, or commit it on a branch: `.gitignore` excludes `from-laptop/collected-*/` on purpose, so remove that one line first, then `git checkout -b add-laptop-assets`, `git add from-laptop`, `git commit`, push the branch and open a pull request.
4. The owner moves each skill into `skills/` (or `third-party/skills/` with its license), rewrites its description (see `docs/02-working-rules.md`, "Skill descriptions"), and adds it to the router table.

MCP server definitions are saved with every env and header value replaced by `***MASKED***`. Never commit real tokens.
