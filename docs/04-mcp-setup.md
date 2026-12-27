# MCP setup: Google Drive, Gmail, AWS Calculator

An MCP server is a small program the AI starts to reach a system. The kit ships the source of two servers in `mcp/` and one config example. **Credentials are personal and never go in the repo.**

Config file: `~/.kiro/settings/mcp.json` (all workspaces) or `.kiro/settings/mcp.json` (one project). See `mcp/mcp.example.json`. Use absolute paths. Restart Kiro, or open a new chat, after changing it.

## Google Drive (`mcp/gdrive`)

- Uses a **Google Cloud service account**: a robot identity with its own email. The AI sees only the files and folders you share with that email.
- Create: Google Cloud project > enable Google Drive API > Service account > create a JSON key. Save it outside the repo (for example `~/.config/ics/gdrive-service-account.json`, permissions 600).
- Share your working folders with the service account email (the `whoami` tool prints it).
- **Write limit:** a service account has no storage quota, so uploads only work into a folder inside a **Shared Drive** that the account is a member of, not into My Drive.
- Set `GOOGLE_APPLICATION_CREDENTIALS` to the key path in `mcp.json`.
- Install: `python3 -m pip install -r mcp/gdrive/requirements.txt` (the `mcp` package must stay below version 2).
- Tools: `whoami`, `search_files`, `read_document` (a pasted link works), `create_folder`, `upload_file`, `update_file`.
- Ask the kit owner whether the team shares one service account or each person creates their own. Do not email key files around; use the company secret store.

## Gmail (`mcp/gmail`)

- Uses OAuth for your own mailbox. Run `mcp/gmail/authorize.py` once on a computer with a browser. It writes a `token.json` that stays on that computer.
- Scopes: read mail and compose drafts. Sending uses `send_draft`, which **only sends when called with `confirm=True`**; without it you get a preview. `preview_draft` shows the full headers and body.
- Draft-first is the rule: the AI creates a draft, shows it, and stops. You say "kirim" before it sends. The hook `hooks/ics-email-draft-first.json` repeats this rule to the AI.
- Copy `signature.txt.example` / `signature.html.example` to your config folder and edit them.
- When checking who an email went to, read the raw headers of the whole thread; a plain "read email" view may not show Cc.

## AWS Pricing Calculator (`aws-pricing-calculator`)

- Runs through `npx -y sample-aws-pricing-calculator-mcp@latest` (needs Node). No AWS credentials needed.
- Build the estimate, then **re-open it** and check the service count and key services before you put the link in a document.

## REA, Reverse Engineer Anything (`rea`)

- The skill `reverse-engineer-anything` (in `third-party/skills/`) tells the AI how to inspect a shipped app, binary, Android app, Electron or web app and explain how a feature works, with evidence. Upstream: github.com/morluto/rea, MIT license. Read `third-party/skills/reverse-engineer-anything/DISCLAIMER.md` first: use it only on software you own or are authorized to analyze.
- The skill alone only gives instructions. The tools come from the MCP server `rea`, which runs from npm: `npx -y rea-agents@7.1.0 mcp` (needs Node 20+). The example is in `mcp/mcp.example.json`. Version 7.1.0 is the version pinned by the upstream repo on 27 Dec 2026; check upstream for a newer one.
- Native analysis can use Hopper, Ghidra, IDA or Kuna if you have one installed. They are optional.
- Upstream also offers `npx rea-agents setup`, which edits your agent's MCP configuration (it makes a backup first). The kit does not run it for you. If you prefer it, run it yourself and read the plan it shows.
- The full upstream repository is large (about 224 MB with docs and native code) and is not copied into this kit. Get updates from the upstream repository.

## Safety

- Never paste a key or token into a chat. If you did, revoke it now.
- Do not give `autoApprove` to tools that send or delete.
- Remove access when a person leaves: unshare the service account, delete `token.json`, revoke at Google Account > Security > Third-party access.
