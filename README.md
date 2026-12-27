# Presales AI Kit

ICS Compute's shared AI setup for presales and solution architects: skills, steering, an example agent and hooks, MCP servers, and a safe installer. It turns a plain chat assistant into one that follows the ICS way of working (SOW, timeline and mandays, topology, deck, validation) and can reach Drive and Gmail.

- Works in **Kiro IDE and Kiro CLI** (skills, steering, hooks, MCP).
- Works in **ChatGPT, Gemini and Claude** through the `portable/` folder (instructions and files you attach).
- **Installing never overwrites** what you already have. Existing skills and steering are skipped and listed.

> **Confidential, internal.** This repository contains ICS internal material and customer briefs. Keep the repository private. Do not copy customer files into AI accounts the company has not approved.

Docs: [what is what](docs/01-what-is-what.md) · [working habits](docs/02-working-rules.md) · [use cases](docs/03-use-cases.md) · [MCP setup](docs/04-mcp-setup.md) · [FAQ](docs/05-faq-troubleshooting.md)

---

## Quick start (you do it)

```bash
git clone https://github.com/farhanridho/presales-ai-kit.git
cd presales-ai-kit
python3 -m pip install -r requirements.txt        # Python libraries (see SYSTEM-REQUIREMENTS.md)
npm install                                        # optional: pptxgenjs and docx helpers (Node 20+)
python3 install/install.py --dry-run               # shows what would change; changes nothing
python3 install/install.py                         # installs, skips anything you already have
python3 install/install.py verify                  # checks skill headers, the router, dependencies
```

Access: the repository is private. Ask the owner (Farhan Ridho) to add your GitHub account. Until the work on branch `initial-kit` is merged into `main`, clone that branch: `git clone -b initial-kit https://github.com/farhanridho/presales-ai-kit.git`. The repository may move to the ICS organization later; the owner will announce the new URL.

Windows: `powershell -ExecutionPolicy Bypass -File install\install.ps1 --dry-run` (then without `--dry-run`).
Then restart Kiro or open a new chat. Remove everything the kit added with `python3 install/install.py uninstall`.

Options: `--only a,b` · `--no-third-party` · `--no-customers` · `--with-hooks` · `--with-agents` · `--workspace PATH` (install into one project instead of your home folder) · `--update` (replace what this kit installed earlier, with a backup) · `--install-requirements`.

---

## AI Agent Instructions (for the assistant that reads this file)

If a user asked you to "read the README and set up the kit", do exactly this. Work carefully; this touches the user's configuration.

**Which assistant are you?**
- Kiro (IDE or CLI) or any agent that can run shell commands and write files: follow steps 1 to 8.
- ChatGPT, Gemini, Claude (chat) without file access: do not try to install. Read `portable/README.md`, use `portable/ics-presales-instructions.txt` as your standing instructions, and tell the user to run the Quick start themselves if they use Kiro.

**Rules you must not break**
- Never overwrite, delete or edit the user's existing skills, steering, hooks, agents or `mcp.json`. The installer already skips what exists. If you need to change something of theirs, show the change and wait for a yes.
- Run `--dry-run` first and show the user the result before the real install.
- Never ask the user to paste a password, token or key into chat. Never print the contents of key files.
- Do not install hooks, agents or MCP servers unless the user says yes to each.

**Steps**
1. Check prerequisites: `python3 --version` (3.9+), `git --version`. Read `SYSTEM-REQUIREMENTS.md`. Report what is missing and how to install it; do not install system software without asking.
2. Install the libraries: `python3 -m pip install -r requirements.txt`. If Node 20+ exists, run `npm install` in the repo folder. Skip `requirements-optional.txt` unless the user needs OCR, the MCP servers or browser tests; ask.
3. Look at what the user already has: list `~/.kiro/skills`, `~/.kiro/steering`, `~/.kiro/hooks`, `~/.kiro/settings/mcp.json` (read only; do not print env values). Note any skill whose folder name matches a kit skill (the installer will skip it).
4. Run `python3 install/install.py --dry-run`. Summarize: what will be installed, what will be skipped because it exists. Ask the user to confirm, then run `python3 install/install.py`.
5. Run `python3 install/install.py verify`. Fix every WARN about the kit's own skills (see step 6).
6. **Skill descriptions.** Kiro decides which skill to load by matching the user's request to each skill's `description`. For every skill the kit installed (listed in `~/.kiro/ics-presales-kit-manifest.json`), check the description: it must say what the skill produces, contain "Use when ..." with words people really type (English and Indonesian), and be 1,024 characters or less. Rewrite any weak description in the installed copy. Keep `name` equal to the folder name. Follow the example in `docs/02-working-rules.md`.
   For skills the user already had before the kit: do not edit them. List the ones with weak descriptions, show a proposed new description for each, and apply only if the user says yes.
7. **Router.** The kit installs `~/.kiro/steering/ics-presales-router.md` (`inclusion: always`), a small table that maps task types to skills. If the user has their own skills that belong in it, create a **new** file `~/.kiro/steering/ics-presales-router-local.md` (also `inclusion: always`, under 40 lines) with their rows. Do not edit the kit's router or the user's existing steering.
8. Offer, one by one, and only install on a yes: `--with-hooks` (3 examples, see `hooks/`), `--with-agents` (`agents/ics-validator.json`; see FAQ about format), the MCP servers (`docs/04-mcp-setup.md`; credentials must be created by the user), the `rea` MCP server for the `reverse-engineer-anything` skill (add the `rea` entry from `mcp/mcp.example.json` to the user's `mcp.json` only after showing it; do not run `npx rea-agents setup` without a yes, because it edits the agent configuration; remind the user of `third-party/skills/reverse-engineer-anything/DISCLAIMER.md`), and a dependency check for LibreOffice (renders Office files so layouts can be checked).
   Finish by telling the user: what was installed, what was skipped, what needs their action (credentials, restart Kiro), and how to uninstall.

**When you work for the user later:** follow `steering/ics-presales-router.md` (it is installed for you): load the matching skill before starting, edit existing files instead of generating from scratch, validate deliverables, draft emails first and never send without an explicit yes, and say in one line which skill you used.

---

## What is inside

| Folder | Contents | Installed to |
|---|---|---|
| `skills/` | ICS skills: `ics-ppt`, `sow-generator`, `timeline-mandays-dataai`, `ics-validator`, `aws-topology-house-style`, `aws-drawio-topology`, `drawio-aws-diagram`, `pdf` | `~/.kiro/skills/` |
| `third-party/skills/` | Copies of open-source skills with their licenses: `impeccable`, `hallmark`, `frontend-slides`, `docx`, `xlsx`, `pptx`, `anthropic-pdf` and more. List: [third-party.md](third-party.md) | `~/.kiro/skills/` |
| `steering/` | `ics-presales-router.md` (always on), brand kit, validation, AWS icons, design routing, AI platform best practices; `customers/` has the customer and strategy briefs (loaded only when relevant) | `~/.kiro/steering/` |
| `assets/ics-brand/` | Logos, backgrounds, icons, deck template, `DESIGN.md` | `~/.kiro/ics-assets/ics-brand/` |
| `hooks/` | 3 example hooks (validate deliverables, protect main, email draft-first). Not tested inside Kiro yet | only with `--with-hooks` |
| `agents/` | `ics-validator.json` (reviewer agent definition) | only with `--with-agents` |
| `mcp/` | Source of the Google Drive and Gmail MCP servers, config example. No credentials | you configure it |
| `portable/` | Instructions and prompts for ChatGPT, Gemini, Claude | read by the assistant |
| `session/` | The single-file HTML presentation for the sharing session. Open it in Chrome (arrow keys, Space, `G` for the slide list) | n/a |
| `extras/kirocrew/` | Multi-agent examples from Kiro Crew (supervisor/worker, council). Reference only | not installed |
| `from-laptop/` | Script to collect local Kiro assets (for example REA) into the kit | n/a |
| `install/` | Installer (`install.py`, `.sh`, `.ps1`), portable index builder | n/a |

## How skills trigger without naming them

1. Every ICS skill description says what it produces and "Use when ..." with English and Indonesian trigger words.
2. One small steering file (`ics-presales-router.md`, always on) maps task types to skills, states the working rules (edit not create, validate, email draft-first) and asks the AI to name the skill it used.
3. `install.py verify` checks that names match folders and descriptions are present.

## Update

```bash
git pull
python3 install/install.py --dry-run
python3 install/install.py --update     # replaces only what this kit installed earlier; backup in ~/.kiro/ics-backup/
```

## Contributing

1. `git checkout -b add-<your-skill>`
2. Put the skill in `skills/<name>/SKILL.md` (name = folder name, description with "Use when"), plus `references/`, `scripts/` if needed. No credentials, no personal data you do not want shared.
3. Test it in your own Kiro: copy it to `~/.kiro/skills/` and try three real requests.
4. Run `python3 install/install.py verify` and `python3 install/build_portable_index.py`.
5. Push the branch and open a pull request. Do not push to `main` directly.

## Layout notes

- Paths inside skills use `~/.kiro/...` so they work after install on any computer.
- Python 3.9+. Tested on Python 3.12 on Linux. The Windows script is untested.
- Source of the ICS skills: Farhan Ridho (Data and AI Product Specialist, Business Development and Solution) with his AI assistant. Questions: farhan.ridho@icscompute.com.
