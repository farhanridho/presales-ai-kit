# Google Drive MCP Server (read + write)

A small [Model Context Protocol](https://modelcontextprotocol.io) server that lets
an AI assistant read from and write to Google Drive files/folders you explicitly
share with it. Authentication uses a **Google Cloud service account** — a robot
identity with its own email address. You share files/folders with that email, and
the server can touch exactly those and nothing else.

Why a service account (instead of user OAuth):

- **Least privilege.** It only sees what you share with it, not your whole Drive.
- **No browser flow / no refresh tokens.** Runs headless.
- **Clean grant/revoke.** Unshare the file (or disable the key) to cut access.

## Tools

| Tool | What it does |
|------|--------------|
| `whoami` | Prints the service-account email to share files with. Start here. |
| `search_files` | Lists/searches files shared with the service account. |
| `read_document` | Reads a file by ID or URL. Docs→Markdown, Sheets→CSV, Slides→text; also parses uploaded .docx/.xlsx/.pptx. |
| `create_folder` | Creates a folder (optionally inside a parent). |
| `upload_file` | Uploads a local file into a Drive folder. |
| `update_file` | Replaces the content of an existing Drive file. |

## Requirements

- Python 3.12+
- A Google Cloud project with the **Google Drive API** enabled
- A **service-account** JSON key

Install dependencies:

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
```

> The `mcp` dependency is pinned to `<2` — mcp 2.x renames `FastMCP` to
> `MCPServer`, which this server does not use.

## Setup

1. **Create a Google Cloud project** and **enable the Google Drive API**.
2. **Create a service account** (APIs & Services → Credentials → Create
   credentials → Service account). No IAM roles needed — Drive access comes from
   sharing, not IAM.
3. **Create a JSON key** for it (Keys → Add key → JSON) and save it next to
   `server.py` as `service-account.json`. See `service-account.json.example` for
   the shape. **This file is git-ignored — never commit it.**
4. **Get the service-account email** — run the `whoami` tool, or read the
   `client_email` field of the key.
5. **Share** the Drive files/folders you want accessible with that email.
   - **Viewer** = read only.
   - **Editor / Content manager** = read + write.

## Write access & the Shared Drive requirement

Writing has one important constraint that comes from how service accounts work:

- A service account has **0 bytes of personal Drive quota** and **owns** any file
  it creates. Uploading into a **My Drive** folder therefore fails with
  `storageQuotaExceeded`, even if the folder is shared with the SA as Editor.
- **Uploads must target a folder inside a Shared Drive** (Google Workspace), where
  files are owned by the organization and no personal quota applies. Add the
  service-account email as a member (Content manager) of the Shared Drive.
- The narrower `drive.file` OAuth scope cannot see folders shared through the Drive
  UI (only files it creates or that are opened via the Google Picker), so this
  server requests the full `https://www.googleapis.com/auth/drive` scope. It still
  only ever sees what you explicitly share with the service account.

All Drive API calls pass `supportsAllDrives=True` so Shared Drives are visible.

## Running in an MCP client

Register the server with your MCP client, pointing the command at the venv's
Python and passing the credential path via `GOOGLE_APPLICATION_CREDENTIALS`:

```json
{
  "mcpServers": {
    "gdrive": {
      "command": "/absolute/path/to/.venv/bin/python",
      "args": ["/absolute/path/to/server.py"],
      "env": {
        "GOOGLE_APPLICATION_CREDENTIALS": "/absolute/path/to/service-account.json"
      }
    }
  }
}
```

## Security notes

- `service-account.json` is a credential. Keep it local (chmod 600), never commit
  it. It is listed in `.gitignore`. Revoke it from the Cloud Console if leaked.
- The server can read and write, but only files/folders explicitly shared with the
  service account — it has no view of the rest of your Drive.

## License

MIT
