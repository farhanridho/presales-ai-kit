# Steering, skill, MCP, hook, agent: what is what

One page. Facts from the Kiro docs (kiro.dev/docs/skills, /steering, /hooks), checked in December 2026.

| Block | In one sentence | Lives in | Loads when | Use it for |
|---|---|---|---|---|
| **Steering** | Rules the AI reads without being asked | `~/.kiro/steering/*.md` (global), `.kiro/steering/` (project) | Depends on `inclusion:` in the file header: `always`, `auto` (when your request matches its description), `fileMatch`, `manual` | Standards, brand rules, how we work, customer background |
| **Skill** | A procedure with scripts and templates | `~/.kiro/skills/<name>/SKILL.md` | At start only the name and description are read. The full skill loads when your request matches the description, or when you type `/skill-name` | Repeatable work: SOW, timeline, deck, diagram |
| **MCP server** | Hands for the AI: a connection to a system | `~/.kiro/settings/mcp.json` | When the tool is needed | Google Drive, Gmail, GitHub, AWS Calculator |
| **Hook** | Something that runs automatically on an event | `.kiro/hooks/*.json` (CLI also `~/.kiro/hooks/`) | On events such as file saved, before a tool call, agent finished | Remind to validate, block a risky command |
| **Agent** | A named role with its own prompt, tools and permissions | `~/.kiro/agents/` | When you pick it, or another agent calls it | A reviewer (validator), a researcher |

## How to choose

- It is a rule that should always apply, or background about a customer: **steering**.
- It is "how to do X, step by step, with a template": **skill**.
- The AI must read or write in a system (Drive, mail): **MCP**.
- It must happen every time without anyone remembering: **hook**.
- A second pair of eyes with a different job: **agent**. Several agents checking each other's work is "multi-agent".
- A 400-line steering file is usually a skill in disguise. Move it.

## Why skills trigger without being named

The AI only sees each skill's `name` and `description` until it decides to load one. So the description has to say what the skill does and when to use it, in the words people really type.

Weak: `Helps with PPT.`

Strong: `Build, restyle or review ICS Compute PowerPoint decks ... Use when asked to make or fix a deck, PPT, slides, ... or in Indonesian: bikin PPT, buat slide, rapihin deck.`

The kit also installs one small steering file (`ics-presales-router.md`, `inclusion: always`) that maps task types to skills. That is the safety net for the cases where the description alone is not enough.

## Same ideas in other tools

| Idea | Kiro | ChatGPT | Gemini | Claude |
|---|---|---|---|---|
| Standing rules | steering | Project / custom GPT instructions | Gem instructions | Project instructions |
| Procedures and templates | skills | files in a Project | files in a Gem | Agent Skills or Project files |
| Connections to systems | MCP | connectors / apps | extensions / connectors | MCP / connectors |

Names and availability differ by plan and change often. Check your own account. See `portable/README.md`.
