"""
Google Drive MCP server for Kiro (read + write).

Auth model: Google Cloud *service account*. The service account has its own
email address; you share Drive files/folders with that email, and this server
can then read/write exactly those — nothing else. The service account only ever
sees files/folders explicitly shared with its email; it has no view of the rest
of your Drive. (The narrower `drive.file` scope was tried first but cannot see
folders shared through the normal Drive UI — only files it creates or that are
opened via the Google Picker — so full `drive` is required for the
"upload into a folder I shared with you" workflow.) No browser OAuth flow.

Upload/quota note: files the service account creates are OWNED by the service
account. Upload them INTO a folder you shared with it as *Editor* — storage then
counts against the folder owner's quota (yours), not the service account's
0-byte quota, avoiding storageQuotaExceeded.

Required env vars:
  GOOGLE_APPLICATION_CREDENTIALS  Absolute path to the service-account JSON key.

Scopes: https://www.googleapis.com/auth/drive  (read + write, shared files/folders)
"""

from __future__ import annotations

import io
import os
import re
from typing import Any

from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload

from mcp.server.fastmcp import FastMCP

SCOPES = ["https://www.googleapis.com/auth/drive"]

# Preferred export formats per Google-native MIME type.
# Markdown keeps Docs structure (headings, lists, tables) far better than plain text.
EXPORT_MAP = {
    "application/vnd.google-apps.document": "text/markdown",
    "application/vnd.google-apps.spreadsheet": "text/csv",      # NOTE: first sheet only
    "application/vnd.google-apps.presentation": "text/plain",
}

# Uploaded Microsoft Office files (not Google-native) — parsed in-server.
DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
XLSX_MIME = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
PPTX_MIME = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
OFFICE_MIMES = {DOCX_MIME, XLSX_MIME, PPTX_MIME}

mcp = FastMCP("gdrive-readonly")

_services: dict[str, Any] = {}


def _get_service():
    """Build (and cache) the Drive API client from the service-account key."""
    if "drive" in _services:
        return _services["drive"]

    key_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")
    if not key_path:
        raise RuntimeError(
            "GOOGLE_APPLICATION_CREDENTIALS is not set. Point it at the "
            "service-account JSON key file."
        )
    if not os.path.isfile(key_path):
        raise RuntimeError(f"Service-account key file not found: {key_path}")

    creds = service_account.Credentials.from_service_account_file(
        key_path, scopes=SCOPES
    )
    service = build("drive", "v3", credentials=creds, cache_discovery=False)
    _services["drive"] = service
    return service


def _extract_id(file_id_or_url: str) -> str:
    """Accept a raw file ID or any common Google Drive/Docs URL and return the ID."""
    s = file_id_or_url.strip()
    # /d/<id>/  pattern (Docs, Sheets, Slides, Drive file links)
    m = re.search(r"/d/([a-zA-Z0-9_-]+)", s)
    if m:
        return m.group(1)
    # ?id=<id> pattern (open?id=, uc?id=)
    m = re.search(r"[?&]id=([a-zA-Z0-9_-]+)", s)
    if m:
        return m.group(1)
    # Otherwise assume it's already a bare ID.
    return s


@mcp.tool()
def read_document(file_id_or_url: str) -> str:
    """
    Read a Google Drive file's contents as text.

    Accepts a bare file ID or a full Drive/Docs/Sheets/Slides URL.
    - Google Docs  -> exported as Markdown
    - Google Sheets -> exported as CSV (first sheet only)
    - Google Slides -> exported as plain text
    - Plain-text / code / CSV / JSON files -> returned as-is
    Binary files (images, archives, etc.) are not returned as text.
    """
    service = _get_service()
    file_id = _extract_id(file_id_or_url)

    try:
        meta = (
            service.files()
            .get(fileId=file_id, fields="id, name, mimeType", supportsAllDrives=True)
            .execute()
        )
    except HttpError as e:
        return _http_error_hint(e, file_id)

    name = meta.get("name", "(unknown)")
    mime = meta.get("mimeType", "")

    try:
        if mime.startswith("application/vnd.google-apps."):
            export_mime = EXPORT_MAP.get(mime, "text/plain")
            request = service.files().export_media(fileId=file_id, mimeType=export_mime)
            data = _download(request)
            text = data.decode("utf-8", errors="replace")
            note = (
                "\n\n> NOTE: Sheets export returns the FIRST sheet only.\n"
                if mime == "application/vnd.google-apps.spreadsheet"
                else ""
            )
            return f"# {name}\n\n{text}{note}"

        # Regular (non-Google) file: download raw bytes.
        request = service.files().get_media(fileId=file_id, supportsAllDrives=True)
        data = _download(request)

        if mime in OFFICE_MIMES or name.lower().endswith((".docx", ".xlsx", ".pptx")):
            return f"# {name}\n\n{_extract_office(data, mime, name)}"

        if _looks_text(mime, name):
            return f"# {name}\n\n{data.decode('utf-8', errors='replace')}"
        return (
            f"# {name}\n\nFile is binary (mimeType={mime}, {len(data)} bytes) and "
            "cannot be returned as text."
        )
    except HttpError as e:
        return _http_error_hint(e, file_id)


@mcp.tool()
def search_files(query: str = "", max_results: int = 20) -> str:
    """
    Search files the service account can access (i.e. files shared with it).

    `query` is matched against file names (substring, case-insensitive).
    Leave empty to list everything accessible. Returns name, id, mimeType,
    owner, and last-modified time.
    """
    service = _get_service()
    max_results = max(1, min(int(max_results), 100))

    q_parts = ["trashed = false"]
    if query.strip():
        safe = query.replace("'", "\\'")
        q_parts.append(f"name contains '{safe}'")
    q = " and ".join(q_parts)

    try:
        resp = (
            service.files()
            .list(
                q=q,
                pageSize=max_results,
                fields="files(id, name, mimeType, modifiedTime, owners(emailAddress))",
                includeItemsFromAllDrives=True,
                supportsAllDrives=True,
                orderBy="modifiedTime desc",
            )
            .execute()
        )
    except HttpError as e:
        return _http_error_hint(e, "(search)")

    files = resp.get("files", [])
    if not files:
        return (
            "No files found. If you expected results, confirm the file/folder is "
            "shared with the service-account email (read-only)."
        )

    lines = [f"Found {len(files)} file(s):", ""]
    for f in files:
        owner = (f.get("owners") or [{}])[0].get("emailAddress", "?")
        lines.append(
            f"- {f['name']}\n    id: {f['id']}\n    type: {f['mimeType']}\n"
            f"    modified: {f.get('modifiedTime', '?')}  owner: {owner}"
        )
    return "\n".join(lines)


@mcp.tool()
def whoami() -> str:
    """Return the service-account email and configured key path (for sharing/debugging)."""
    key_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS", "(unset)")
    email = "(unknown)"
    try:
        creds = service_account.Credentials.from_service_account_file(key_path)
        email = creds.service_account_email
    except Exception as e:  # noqa: BLE001
        return f"Could not load service-account key: {e}\nKey path: {key_path}"
    return (
        f"Service-account email: {email}\n"
        f"Key path: {key_path}\n\n"
        "Share Drive files/folders with this email (Viewer) to grant access."
    )


def _extract_office(data: bytes, mime: str, name: str) -> str:
    """Extract readable text from uploaded .docx / .xlsx / .pptx files."""
    lname = name.lower()
    try:
        if mime == DOCX_MIME or lname.endswith(".docx"):
            return _extract_docx(data)
        if mime == XLSX_MIME or lname.endswith(".xlsx"):
            return _extract_xlsx(data)
        if mime == PPTX_MIME or lname.endswith(".pptx"):
            return _extract_pptx(data)
    except Exception as e:  # noqa: BLE001
        return f"(Failed to parse Office file: {e})"
    return "(Unsupported Office format.)"


def _extract_docx(data: bytes) -> str:
    """Walk the document body in order so paragraphs and tables stay interleaved."""
    import docx
    from docx.document import Document as _Doc
    from docx.oxml.ns import qn
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    doc = docx.Document(io.BytesIO(data))

    def iter_blocks(parent):
        body = parent.element.body
        for child in body.iterchildren():
            if child.tag == qn("w:p"):
                yield Paragraph(child, parent)
            elif child.tag == qn("w:tbl"):
                yield Table(child, parent)

    out: list[str] = []
    for block in iter_blocks(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if not text:
                continue
            style = (block.style.name or "").lower() if block.style else ""
            if style.startswith("heading"):
                level = "".join(c for c in style if c.isdigit()) or "1"
                out.append(f"{'#' * (int(level) + 1)} {text}")
            else:
                out.append(text)
        else:  # Table -> Markdown
            rows = block.rows
            if not rows:
                continue
            md = []
            for i, row in enumerate(rows):
                cells = [c.text.strip().replace("\n", " ") for c in row.cells]
                md.append("| " + " | ".join(cells) + " |")
                if i == 0:
                    md.append("| " + " | ".join(["---"] * len(cells)) + " |")
            out.append("\n".join(md))
    return "\n\n".join(out) if out else "(Document is empty.)"


def _extract_xlsx(data: bytes) -> str:
    """Render every sheet as a labelled CSV block (all tabs, unlike Google export)."""
    import csv
    import openpyxl

    wb = openpyxl.load_workbook(io.BytesIO(data), read_only=True, data_only=True)
    parts: list[str] = []
    for ws in wb.worksheets:
        buf = io.StringIO()
        writer = csv.writer(buf)
        rows = 0
        for row in ws.iter_rows(values_only=True):
            if all(v is None for v in row):
                continue
            writer.writerow(["" if v is None else v for v in row])
            rows += 1
        parts.append(f"## Sheet: {ws.title} ({rows} rows)\n\n```csv\n{buf.getvalue()}```")
    return "\n\n".join(parts) if parts else "(Workbook is empty.)"


def _extract_pptx(data: bytes) -> str:
    """Pull text from every slide's shapes and tables, in slide order."""
    from pptx import Presentation

    prs = Presentation(io.BytesIO(data))
    parts: list[str] = []
    for idx, slide in enumerate(prs.slides, 1):
        lines: list[str] = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    txt = "".join(r.text for r in para.runs).strip()
                    if txt:
                        lines.append(txt)
            if shape.has_table:
                for row in shape.table.rows:
                    cells = [c.text.strip() for c in row.cells]
                    lines.append(" | ".join(cells))
        body = "\n".join(lines) if lines else "(no text)"
        parts.append(f"## Slide {idx}\n\n{body}")
    return "\n\n".join(parts) if parts else "(Presentation is empty.)"


def _download(request) -> bytes:
    buf = io.BytesIO()
    downloader = MediaIoBaseDownload(buf, request)
    done = False
    while not done:
        _, done = downloader.next_chunk()
    return buf.getvalue()


def _looks_text(mime: str, name: str) -> bool:
    if mime.startswith("text/"):
        return True
    if mime in {"application/json", "application/xml", "application/csv"}:
        return True
    text_ext = (
        ".txt", ".md", ".csv", ".json", ".xml", ".yaml", ".yml", ".py", ".js",
        ".ts", ".sql", ".sh", ".ini", ".cfg", ".log", ".html", ".css",
    )
    return name.lower().endswith(text_ext)


def _http_error_hint(e: HttpError, file_id: str) -> str:
    status = getattr(e, "status_code", None) or getattr(e.resp, "status", "?")
    if str(status) in {"403", "404"}:
        return (
            f"Access error ({status}) for '{file_id}'. The service account likely "
            "doesn't have access. Share the file/folder with the service-account "
            "email (run the `whoami` tool to get it), set to Viewer."
        )
    return f"Google API error ({status}) for '{file_id}': {e}"


# ─────────────────────────── write tools (drive.file) ───────────────────────────

import mimetypes  # noqa: E402


@mcp.tool()
def upload_file(local_path: str, folder_id: str, name: str = "") -> str:
    """
    Upload a local file (on this server's filesystem) into a Drive folder.

    The folder must be shared with the service-account email as EDITOR — run the
    `whoami` tool to get that email. `folder_id` is the destination folder's ID
    (from its Drive URL, the /folders/<id> part) or a full folder URL.
    `name` overrides the stored filename (defaults to the local file's name).

    Returns the new file's id, name, and webViewLink. NOTE: the file is owned by
    the service account; storage counts against the folder owner's quota.
    """
    if not os.path.isfile(local_path):
        return f"Local file not found: {local_path}"
    service = _get_service()
    fid = _extract_id(folder_id)
    filename = name.strip() or os.path.basename(local_path)
    mime, _ = mimetypes.guess_type(local_path)

    media = MediaFileUpload(local_path, mimetype=mime, resumable=True)
    metadata = {"name": filename, "parents": [fid]}
    try:
        f = (
            service.files()
            .create(
                body=metadata,
                media_body=media,
                fields="id, name, webViewLink",
                supportsAllDrives=True,
            )
            .execute()
        )
    except HttpError as e:
        return _http_error_hint(e, fid)
    return (
        f"Uploaded '{f.get('name')}'\n"
        f"  id: {f.get('id')}\n"
        f"  link: {f.get('webViewLink')}"
    )


@mcp.tool()
def create_folder(name: str, parent_id: str = "") -> str:
    """
    Create a folder in Drive.

    If `parent_id` is given (a folder ID or URL shared with the service account
    as Editor), the new folder is created inside it; otherwise it is created in
    the service account's own Drive. Returns the new folder's id and link.
    """
    service = _get_service()
    metadata: dict[str, Any] = {
        "name": name.strip(),
        "mimeType": "application/vnd.google-apps.folder",
    }
    if parent_id.strip():
        metadata["parents"] = [_extract_id(parent_id)]
    try:
        f = (
            service.files()
            .create(body=metadata, fields="id, name, webViewLink", supportsAllDrives=True)
            .execute()
        )
    except HttpError as e:
        return _http_error_hint(e, parent_id or "(root)")
    return (
        f"Created folder '{f.get('name')}'\n"
        f"  id: {f.get('id')}\n"
        f"  link: {f.get('webViewLink')}"
    )


@mcp.tool()
def update_file(file_id_or_url: str, local_path: str) -> str:
    """
    Replace the content of an existing Drive file with a local file.

    The target file must have been created by the service account, or shared
    with it as Editor. `file_id_or_url` is the target file; `local_path` is the
    new content on this server's filesystem. Returns the updated file's id/link.
    """
    if not os.path.isfile(local_path):
        return f"Local file not found: {local_path}"
    service = _get_service()
    fid = _extract_id(file_id_or_url)
    mime, _ = mimetypes.guess_type(local_path)
    media = MediaFileUpload(local_path, mimetype=mime, resumable=True)
    try:
        f = (
            service.files()
            .update(
                fileId=fid,
                media_body=media,
                fields="id, name, webViewLink",
                supportsAllDrives=True,
            )
            .execute()
        )
    except HttpError as e:
        return _http_error_hint(e, fid)
    return (
        f"Updated '{f.get('name')}'\n"
        f"  id: {f.get('id')}\n"
        f"  link: {f.get('webViewLink')}"
    )


if __name__ == "__main__":
    mcp.run()
