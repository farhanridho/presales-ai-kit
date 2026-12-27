# AGENTS.md

You are working in the Presales AI Kit repository (ICS Compute).

- To install the kit for a user: follow the section **AI Agent Instructions** in `README.md`. Never overwrite the user's existing skills, steering, hooks or MCP configuration. Run `python3 install/install.py --dry-run` first.
- If you cannot run commands (chat assistant): read `portable/README.md` and use `portable/ics-presales-instructions.txt`.
- To change the kit itself: work on a branch, keep skill `name` equal to its folder name, keep descriptions under 1,024 characters with "Use when ...", never commit credentials, and run `python3 install/install.py verify` and `python3 hooks/scripts/test_protect_main_branch.py` before you finish.
- Do not push to `main`. Push a branch and open a pull request.
- Customer briefs in `steering/customers/` are internal. Do not quote them outside this repository.
