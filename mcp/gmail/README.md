# Gmail MCP Server (read + draft + send, draft-first)

A [Model Context Protocol](https://modelcontextprotocol.io) server that lets an
AI assistant read your Gmail and compose/send mail **on your behalf** — with a
built-in **draft-first review gate** so nothing is ever sent without your explicit
approval.

Authentication uses **OAuth 2.0** (a user consent flow). Gmail does not support
service-account access to a personal or Workspace mailbox without domain-wide
delegation, so this server authorizes once as the user and stores a refresh token.
Mail is sent as **your own account**, using your quota — no ownership/quota quirks.

## Tools

| Tool | What it does |
|------|--------------|
| `whoami` | Shows the authorized address + token status. |
| `search_emails` | Search the mailbox with Gmail search syntax (`from:`, `after:`, `is:unread`, …). |
| `read_email` | Read one message's headers + body by id. |
| `list_labels` | List all Gmail labels. |
| `create_draft` | Create a DRAFT (does not send). Auto-appends your signature. Returns a `draft_id`. |
| `preview_draft` | Show a draft's full headers + body without sending. |
| `send_draft` | Send a draft — **requires `confirm=True`**; without it, returns a preview only. |

## Draft-first review gate

Sending deliberately has **no one-shot path**. To send you must:

1. `create_draft(to, subject, body, …)` → returns a `draft_id`
2. review it (`preview_draft`, or open it in Gmail)
3. `send_draft(draft_id, confirm=True)`

`send_draft` refuses to send unless `confirm=True`, so an email cannot go out by
accident. This is the intended workflow — do not add a one-shot send tool.

## Requirements

- Python 3.12+
- A Google Cloud project with the **Gmail API** enabled
- An **OAuth client** (Desktop app) JSON

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

> `mcp` is pinned to `<2` (mcp 2.x renames `FastMCP` → `MCPServer`).

## Setup

1. **Enable the Gmail API** in a Google Cloud project.
2. **OAuth consent screen**: Internal (Workspace) is simplest; External works too
   (add yourself as a Test user).
3. **Create an OAuth client** → Application type **Desktop app** → download the
   JSON and save it as `oauth-keys.json` (see `oauth-keys.json.example`).
4. **Authorize** on a machine with a browser and produce `token.json`:

   ```python
   from google_auth_oauthlib.flow import InstalledAppFlow
   SCOPES = ["https://www.googleapis.com/auth/gmail.readonly",
             "https://www.googleapis.com/auth/gmail.compose"]
   flow = InstalledAppFlow.from_client_secrets_file("oauth-keys.json", SCOPES)
   creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
   open("token.json", "w").write(creds.to_json())
   ```

   (`authorize.py` in this repo does the same via a console flow.) Copy the
   resulting `token.json` next to `server.py`. The server refreshes it
   automatically thereafter.

> **Scopes:** `gmail.readonly` + `gmail.compose`. `compose` covers creating AND
> sending drafts, so a separate `gmail.send` is not required. The server's SCOPES
> list must match what the token was authorized for, or refresh fails with
> `invalid_scope`.

## Signature

`create_draft` sends a **multipart plain + HTML** message and auto-appends your
signature (unless `include_signature=False`):

- `signature.txt` — plain-text fallback
- `signature.html` — styled version (bold, clickable links)

Both are **git-ignored** (they hold personal contact info). Copy the `.example`
files and fill in your details. Overridable via `GMAIL_SIGNATURE_PATH` /
`GMAIL_SIGNATURE_HTML_PATH`. Note: your Gmail-web signature does **not** apply to
API-sent mail, which is why these files exist.

## Running in an MCP client

```json
{
  "mcpServers": {
    "gmail": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["/absolute/path/to/server.py"],
      "env": {
        "GMAIL_OAUTH_KEYS": "/absolute/path/to/oauth-keys.json",
        "GMAIL_TOKEN_PATH": "/absolute/path/to/token.json"
      }
    }
  }
}
```

## Security notes

- `oauth-keys.json` and `token.json` are credentials — keep them local (chmod
  600), never commit. Both are in `.gitignore`.
- Revoke access anytime at Google Account → Security → Third-party access, or by
  deleting `token.json`.

## License

MIT
