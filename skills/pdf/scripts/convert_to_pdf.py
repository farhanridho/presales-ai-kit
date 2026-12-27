#!/usr/bin/env python3
"""convert_to_pdf: DOCX/DOC/ODT/RTF/HTML/TXT -> PDF, PPTX/PPT/ODP -> PDF, XLSX/CSV -> PDF.

Engine order: LibreOffice (soffice) if installed, else Google Drive conversion with the
KiroCrew service account (upload as Google Doc/Slides/Sheet, export PDF, delete the temp file).
Markdown goes through make_pdf.py instead. LaTeX needs a TeX install (not on this host).

Usage: python3 convert_to_pdf.py input.docx [output.pdf]
"""
import io, os, shutil, subprocess, sys

SA = os.path.expanduser("~/.config/ics/gdrive-service-account.json")
FOLDER = "1ghk36FCa0XpDlUSmbCQokK36CN2JIbHY"  # ICS Data Analytics > Skills (temp files, deleted after)
GTYPE = {
    ".docx": "document", ".doc": "document", ".odt": "document", ".rtf": "document", ".html": "document",
    ".htm": "document", ".txt": "document",
    ".pptx": "presentation", ".ppt": "presentation", ".odp": "presentation",
    ".xlsx": "spreadsheet", ".xls": "spreadsheet", ".ods": "spreadsheet", ".csv": "spreadsheet",
}
MIME = {
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".doc": "application/msword", ".ppt": "application/vnd.ms-powerpoint", ".xls": "application/vnd.ms-excel",
    ".odt": "application/vnd.oasis.opendocument.text", ".odp": "application/vnd.oasis.opendocument.presentation",
    ".ods": "application/vnd.oasis.opendocument.spreadsheet", ".rtf": "application/rtf",
    ".html": "text/html", ".htm": "text/html", ".txt": "text/plain", ".csv": "text/csv",
}


def via_soffice(src, out):
    exe = shutil.which("soffice") or shutil.which("libreoffice")
    if not exe:
        return False
    outdir = os.path.dirname(os.path.abspath(out))
    subprocess.run([exe, "--headless", "--convert-to", "pdf", "--outdir", outdir, src], check=True, timeout=300)
    produced = os.path.join(outdir, os.path.splitext(os.path.basename(src))[0] + ".pdf")
    if produced != os.path.abspath(out):
        shutil.move(produced, out)
    return True


def via_drive(src, out, ext):
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
    creds = service_account.Credentials.from_service_account_file(SA, scopes=["https://www.googleapis.com/auth/drive"])
    s = build("drive", "v3", credentials=creds)
    body = {"name": f"_pdf-convert-tmp {os.path.basename(src)}", "parents": [FOLDER],
            "mimeType": f"application/vnd.google-apps.{GTYPE[ext]}"}
    f = s.files().create(body=body, media_body=MediaFileUpload(src, mimetype=MIME[ext], resumable=True),
                         fields="id", supportsAllDrives=True).execute()
    try:
        buf = io.BytesIO()
        dl = MediaIoBaseDownload(buf, s.files().export_media(fileId=f["id"], mimeType="application/pdf"))
        done = False
        while not done:
            _, done = dl.next_chunk()
        open(out, "wb").write(buf.getvalue())
    finally:
        try:
            s.files().delete(fileId=f["id"], supportsAllDrives=True).execute()
        except Exception:
            s.files().update(fileId=f["id"], body={"trashed": True}, supportsAllDrives=True).execute()


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = sys.argv[1]
    ext = os.path.splitext(src)[1].lower()
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.splitext(src)[0] + ".pdf"
    if ext == ".md":
        sys.exit("Markdown: use make_pdf.py (branded) instead.")
    if ext == ".tex":
        sys.exit("LaTeX needs pdflatex/tectonic, not installed on this host.")
    if ext not in GTYPE:
        sys.exit(f"unsupported input type {ext}")
    if via_soffice(src, out):
        print(f"wrote {out} (LibreOffice)")
    else:
        via_drive(src, out, ext)
        print(f"wrote {out} (Google Drive conversion; layout follows Google's renderer, check fonts)")


if __name__ == "__main__":
    main()
