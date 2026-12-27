"""
One-time OAuth authorization for the Gmail read-only MCP server.

Run this ONCE. It does NOT need a browser on THIS machine — it prints a URL you
open on any device (your laptop), you approve, then paste the resulting code
back here. A refresh token is saved to token.json; the MCP server then runs
headless forever.

Usage:
    GMAIL_OAUTH_KEYS=~/.config/ics/gmail/oauth-keys.json \
    GMAIL_TOKEN_PATH=~/.config/ics/gmail/token.json \
    python authorize.py
"""

import os

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/gmail.readonly"]

keys = os.environ.get("GMAIL_OAUTH_KEYS", os.path.expanduser("~/.config/ics/gmail/oauth-keys.json"))
token_path = os.environ.get("GMAIL_TOKEN_PATH", os.path.expanduser("~/.config/ics/gmail/token.json"))

if not os.path.isfile(keys):
    raise SystemExit(f"OAuth client keys not found at {keys}")

flow = InstalledAppFlow.from_client_secrets_file(keys, SCOPES)

# Headless / console flow: no local browser or callback server needed.
# Uses the out-of-band manual copy-paste redirect.
flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"
auth_url, _ = flow.authorization_url(prompt="consent", access_type="offline")

print("\n" + "=" * 70)
print("1. Open this URL in a browser (your laptop/phone), sign in with your")
print("   WORK Google account, and approve read-only Gmail access:\n")
print(auth_url)
print("\n2. Google shows you a code. Paste it below.")
print("=" * 70 + "\n")

code = input("Paste the authorization code here: ").strip()
flow.fetch_token(code=code)

creds = flow.credentials
with open(token_path, "w", encoding="utf-8") as fh:
    fh.write(creds.to_json())
os.chmod(token_path, 0o600)

print(f"\n✅ Token saved to {token_path}")
print("The Gmail MCP server can now run headless. You can delete oauth-keys.json"
      " if you like (token.json is what the server uses).")
