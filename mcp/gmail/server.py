"""
Gmail MCP server for Kiro (read + draft + send).

Auth model: OAuth 2.0 (user consent). Gmail does NOT support service-account
access to a personal/Workspace mailbox without domain-wide delegation, so this
server uses a user OAuth flow. You authorize ONCE (via authorize.py on a machine
with a browser), a refresh token is saved to token.json, and this server then
runs headless forever — no browser needed at runtime. Mail is sent as YOUR
account, using your quota — no service-account quota/ownership issues.

Draft-first policy (enforced in code): there is NO one-shot send tool. To send,
you must create_draft(...) then send_draft(draft_id) as a separate explicit step.

Scopes:
  https://www.googleapis.com/auth/gmail.readonly  (read search/messages/labels)
  https://www.googleapis.com/auth/gmail.compose    (create/manage drafts)
  https://www.googleapis.com/auth/gmail.send        (send)

Required env vars:
  GMAIL_OAUTH_KEYS  Absolute path to the OAuth client JSON (Desktop app).
  GMAIL_TOKEN_PATH  Absolute path where the saved user token lives (token.json).
"""

from __future__ import annotations

import base64
import html as _html
import os
import re
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from mcp.server.fastmcp import FastMCP

SCOPES = [
    "https://www.googleapis.com/auth/gmail.readonly",
    "https://www.googleapis.com/auth/gmail.compose",
]

mcp = FastMCP("gmail")

_services: dict[str, Any] = {}


def _token_path() -> str:
    return os.environ.get("GMAIL_TOKEN_PATH", os.path.expanduser("~/.config/ics/gmail/token.json"))


def _get_service():
    """Build (and cache) the Gmail API client from the saved user token."""
    if "gmail" in _services:
        return _services["gmail"]

    token_path = _token_path()
    if not os.path.isfile(token_path):
        raise RuntimeError(
            f"No saved token at {token_path}. Run authorize.py once on a machine "
            "with a browser to create it."
        )

    creds = Credentials.from_authorized_user_file(token_path, SCOPES)
    if not creds.valid:
        if creds.expired and creds.refresh_token:
            creds.refresh(Request())
            with open(token_path, "w", encoding="utf-8") as fh:
                fh.write(creds.to_json())
        else:
            raise RuntimeError(
                "Saved token is invalid and cannot be refreshed. Re-run authorize.py."
            )

    service = build("gmail", "v1", credentials=creds, cache_discovery=False)
    _services["gmail"] = service
    return service


def _header(headers: list[dict], name: str) -> str:
    for h in headers:
        if h.get("name", "").lower() == name.lower():
            return h.get("value", "")
    return ""


def _decode_part(data: str) -> str:
    if not data:
        return ""
    return base64.urlsafe_b64decode(data.encode("utf-8")).decode("utf-8", "replace")


def _extract_body(payload: dict) -> str:
    """Walk the MIME tree, prefer text/plain, fall back to text/html (stripped)."""
    mime = payload.get("mimeType", "")
    body = payload.get("body", {})

    if mime == "text/plain" and body.get("data"):
        return _decode_part(body["data"])

    parts = payload.get("parts", [])
    # First pass: plain text anywhere.
    for p in parts:
        txt = _extract_body(p)
        if txt and p.get("mimeType") == "text/plain":
            return txt
    # Second pass: html fallback.
    for p in parts:
        if p.get("mimeType") == "text/html" and p.get("body", {}).get("data"):
            html = _decode_part(p["body"]["data"])
            return re.sub(r"<[^>]+>", "", html)
    # Deep recurse.
    for p in parts:
        txt = _extract_body(p)
        if txt:
            return txt
    if mime == "text/html" and body.get("data"):
        return re.sub(r"<[^>]+>", "", _decode_part(body["data"]))
    return ""


@mcp.tool()
def whoami() -> str:
    """Return the authorized Gmail address and token status (for debugging)."""
    try:
        service = _get_service()
        profile = service.users().getProfile(userId="me").execute()
    except Exception as e:  # noqa: BLE001
        return f"Not authorized or token error: {e}\nToken path: {_token_path()}"
    return (
        f"Authorized as: {profile.get('emailAddress')}\n"
        f"Total messages: {profile.get('messagesTotal')}\n"
        f"Token path: {_token_path()}\n"
        f"Scope: read-only (gmail.readonly)"
    )


@mcp.tool()
def search_emails(query: str = "", max_results: int = 20) -> str:
    """
    Search the mailbox using Gmail's search syntax.

    `query` accepts the same operators as the Gmail search box, e.g.
    'from:boss@company.com after:2026/01/01 has:attachment is:unread'.
    Leave empty to list the most recent messages. Returns id, from, subject,
    date, and snippet for each hit.
    """
    service = _get_service()
    max_results = max(1, min(int(max_results), 100))
    try:
        resp = (
            service.users()
            .messages()
            .list(userId="me", q=query, maxResults=max_results)
            .execute()
        )
        ids = [m["id"] for m in resp.get("messages", [])]
    except HttpError as e:
        return f"Gmail API error: {e}"

    if not ids:
        return "No messages matched."

    lines = [f"Found {len(ids)} message(s):", ""]
    for mid in ids:
        try:
            msg = (
                service.users()
                .messages()
                .get(
                    userId="me",
                    id=mid,
                    format="metadata",
                    metadataHeaders=["From", "Subject", "Date"],
                )
                .execute()
            )
        except HttpError:
            continue
        headers = msg.get("payload", {}).get("headers", [])
        lines.append(
            f"- id: {mid}\n"
            f"    from: {_header(headers, 'From')}\n"
            f"    subject: {_header(headers, 'Subject')}\n"
            f"    date: {_header(headers, 'Date')}\n"
            f"    snippet: {msg.get('snippet', '')[:200]}"
        )
    return "\n".join(lines)


@mcp.tool()
def read_email(message_id: str) -> str:
    """
    Read one email's full content by its message id (from search_emails).

    Returns headers (From/To/Subject/Date) plus the message body as text.
    """
    service = _get_service()
    try:
        msg = (
            service.users()
            .messages()
            .get(userId="me", id=message_id.strip(), format="full")
            .execute()
        )
    except HttpError as e:
        return f"Gmail API error for '{message_id}': {e}"

    payload = msg.get("payload", {})
    headers = payload.get("headers", [])
    body = _extract_body(payload) or "(no readable text body)"
    return (
        f"From: {_header(headers, 'From')}\n"
        f"To: {_header(headers, 'To')}\n"
        f"Subject: {_header(headers, 'Subject')}\n"
        f"Date: {_header(headers, 'Date')}\n"
        f"\n{body}"
    )


@mcp.tool()
def list_labels() -> str:
    """List all Gmail labels (system and user-defined) with their ids."""
    service = _get_service()
    try:
        resp = service.users().labels().list(userId="me").execute()
    except HttpError as e:
        return f"Gmail API error: {e}"
    labels = resp.get("labels", [])
    if not labels:
        return "No labels found."
    lines = ["Labels:", ""]
    for lb in sorted(labels, key=lambda x: x.get("name", "")):
        lines.append(f"- {lb.get('name')}  (id: {lb.get('id')}, type: {lb.get('type')})")
    return "\n".join(lines)


# ─────────────────────── compose / send tools (draft-first) ───────────────────────


def _signature_path() -> str:
    return os.environ.get("GMAIL_SIGNATURE_PATH", os.path.expanduser("~/.config/ics/gmail/signature.txt"))


def _load_signature() -> str:
    """Return the plain-text signature, or '' if missing/empty."""
    p = _signature_path()
    if os.path.isfile(p):
        try:
            return open(p, encoding="utf-8").read().rstrip("\n")
        except OSError:
            return ""
    return ""


def _signature_html_path() -> str:
    return os.environ.get(
        "GMAIL_SIGNATURE_HTML_PATH", os.path.expanduser("~/.config/ics/gmail/signature.html")
    )


def _load_signature_html() -> str:
    """Return the HTML signature, or '' if missing/empty."""
    p = _signature_html_path()
    if os.path.isfile(p):
        try:
            return open(p, encoding="utf-8").read().strip()
        except OSError:
            return ""
    return ""


def _text_to_html(text: str) -> str:
    """Escape a plain-text body and turn newlines into <br> for the HTML part."""
    return _html.escape(text).replace("\n", "<br>\n")


def _build_raw(
    to: str, subject: str, body: str, cc: str = "", bcc: str = "", html_body: str = ""
) -> str:
    """
    Build a base64url-encoded RFC822 message. If html_body is given, send a
    multipart/alternative message (plain + HTML) so clients that render HTML
    show the styled version and others fall back to plain text.
    """
    if html_body:
        msg: Any = MIMEMultipart("alternative")
        msg.attach(MIMEText(body, "plain", "utf-8"))
        msg.attach(MIMEText(html_body, "html", "utf-8"))
    else:
        msg = MIMEText(body, "plain", "utf-8")
    msg["To"] = to
    msg["Subject"] = subject
    if cc:
        msg["Cc"] = cc
    if bcc:
        msg["Bcc"] = bcc
    return base64.urlsafe_b64encode(msg.as_bytes()).decode("utf-8")


@mcp.tool()
def create_draft(
    to: str, subject: str, body: str, cc: str = "", bcc: str = "",
    include_signature: bool = True,
) -> str:
    """
    Create a Gmail DRAFT (does NOT send). This is always the first step —
    review the draft in Gmail or with read tools, then call send_draft to send.

    `to`, `cc`, `bcc` may be comma-separated addresses. The user's signature is
    appended automatically unless include_signature is false: the HTML signature
    (signature.html) is used for the styled/HTML part and the plain-text one
    (signature.txt) for the fallback. The draft is sent as multipart plain+HTML.
    Returns the draft_id (pass it to send_draft) plus a summary.
    """
    service = _get_service()
    sig_txt = _load_signature() if include_signature else ""
    sig_html = _load_signature_html() if include_signature else ""

    plain_body = f"{body}\n\n{sig_txt}" if sig_txt else body
    # HTML part: escaped body + HTML signature (or escaped plain sig as fallback).
    html_sig = sig_html or (_text_to_html(sig_txt) if sig_txt else "")
    html_body = (
        f'<div style="font-family:Arial,sans-serif;font-size:13px;color:#222;line-height:1.5">'
        f"{_text_to_html(body)}</div><br>\n{html_sig}"
        if html_sig
        else ""
    )
    raw = _build_raw(to, subject, plain_body, cc, bcc, html_body=html_body)
    try:
        draft = (
            service.users()
            .drafts()
            .create(userId="me", body={"message": {"raw": raw}})
            .execute()
        )
    except HttpError as e:
        return f"Gmail API error creating draft: {e}"
    draft_id = draft.get("id")
    return (
        f"Draft created (NOT sent).\n"
        f"  draft_id: {draft_id}\n"
        f"  to: {to}\n"
        f"  cc: {cc or '(none)'}\n"
        f"  subject: {subject}\n\n"
        f"NOT SENT. Await the user's explicit approval, then call "
        f"send_draft('{draft_id}', confirm=True). Use preview_draft('{draft_id}') "
        f"to show the full drafted message first."
    )


@mcp.tool()
def preview_draft(draft_id: str) -> str:
    """
    Show the full content of a draft (headers + body) WITHOUT sending it.
    Use this to let the user review a draft before approving send_draft.
    """
    service = _get_service()
    try:
        d = (
            service.users()
            .drafts()
            .get(userId="me", id=draft_id.strip(), format="full")
            .execute()
        )
    except HttpError as e:
        return f"Gmail API error reading draft '{draft_id}': {e}"
    payload = d.get("message", {}).get("payload", {})
    headers = payload.get("headers", [])
    body = _extract_body(payload) or "(no readable text body)"
    return (
        f"DRAFT {draft_id} (NOT sent)\n"
        f"To: {_header(headers, 'To')}\n"
        f"Cc: {_header(headers, 'Cc') or '(none)'}\n"
        f"Subject: {_header(headers, 'Subject')}\n"
        f"\n{body}"
    )


@mcp.tool()
def send_draft(draft_id: str, confirm: bool = False) -> str:
    """
    Send a draft previously created with create_draft. This is the ONLY send
    path — there is intentionally no one-shot send tool, so every outgoing email
    goes through a draft the user reviews first.

    SAFETY: sending requires confirm=True. Called without it, this tool does
    NOT send — it returns the draft summary and asks for confirmation. Only pass
    confirm=True after the user has explicitly approved sending THIS draft.

    `draft_id` comes from create_draft's output.
    """
    service = _get_service()
    if not confirm:
        # Do not send — show what would be sent and require explicit confirmation.
        preview = preview_draft(draft_id)
        return (
            "NOT SENT — confirmation required.\n"
            "Send only after the user explicitly approves, by calling "
            f"send_draft('{draft_id.strip()}', confirm=True).\n\n"
            f"{preview}"
        )
    try:
        sent = (
            service.users()
            .drafts()
            .send(userId="me", body={"id": draft_id.strip()})
            .execute()
        )
    except HttpError as e:
        return f"Gmail API error sending draft '{draft_id}': {e}"
    return (
        f"✅ Sent. message id: {sent.get('id')}\n"
        f"threadId: {sent.get('threadId')}"
    )


if __name__ == "__main__":
    mcp.run()