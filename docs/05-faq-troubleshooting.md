# FAQ and troubleshooting

**A skill does not trigger.**
Say what you want in the words of its description, or type `/skill-name` to load it. Then run `python3 install/install.py verify`: it checks the name matches the folder and the description exists and is not too short. A skill with a vague description (for example "helps with PPT") is the usual cause. Rewrite it (see `docs/02-working-rules.md`). Check the router: `~/.kiro/steering/ics-presales-router.md` must exist and start with `inclusion: always`.

**The installer says "skip ... yours, left untouched".**
You already had a skill or steering file with that name. The kit never overwrites it. To use the kit version, rename or move yours, then run the installer again. To get a newer kit version of something the kit installed, use `--update` (a backup is kept).

**I want to remove everything the kit added.**
`python3 install/install.py uninstall`. It removes only the paths in the manifest `~/.kiro/ics-presales-kit-manifest.json`.

**I only want some skills.**
`python3 install/install.py --only sow-generator,timeline-mandays-dataai,ics-validator` and add `--no-third-party --no-customers` if you do not want those.

**Customer briefs load when I do not want them.**
They are `inclusion: auto`: they load only when your request matches the customer's description. Skip them with `--no-customers`, or delete the file.

**Two skills fight (for example `pptx` and `ics-ppt`).**
The router says the ICS skill goes first. If it still picks the wrong one, make the descriptions more specific, or type `/ics-ppt`.

**Windows paths.**
Skills write `~/.kiro/...`. Kiro expands `~` to your home folder. If a script fails on a path, run it from Git Bash or WSL, or tell the AI your real home path.

**Kiro CLI vs IDE.**
Skills in `~/.kiro/skills` and steering in `~/.kiro/steering` are read by both. Hooks in `.kiro/hooks/` work in both; `~/.kiro/hooks/` (global) is CLI V3 only. The agent file `agents/ics-validator.json` is a definition in Kiro Crew format; in plain Kiro use the `ics-validator` skill instead, or adapt the file with the agent configuration reference at kiro.dev/docs/custom-agents.

**Layout looks wrong in the file the AI made.**
The AI cannot see Word or PowerPoint unless the file is rendered. Install LibreOffice (see `SYSTEM-REQUIREMENTS.md`), or open the file and send a screenshot back with "fix this one thing".

**Is the data safe to put in a chat?**
Follow ICS policy for the AI tools you use. This repo contains internal ICS material and customer briefs: keep it private, and do not paste customer data into an AI account the company has not approved.
