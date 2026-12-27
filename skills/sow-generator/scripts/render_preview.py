"""Render a DOCX the way Google Docs shows it: upload into one reusable preview Google Doc,
export PDF, rasterise pages with pypdfium2. Usage: render_preview.py in.docx outdir [pages] [--gdoc ID]"""
import io, os, sys, json
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload, MediaIoBaseDownload
import pypdfium2 as pdfium
SA = os.path.expanduser("~/.config/ics/gdrive-service-account.json")
STATE = os.path.join(os.path.dirname(os.path.abspath(__file__)), ".preview_doc_id")
FOLDER = "1ghk36FCa0XpDlUSmbCQokK36CN2JIbHY"  # ICS Data Analytics > Skills
DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
def main():
    src, outdir = sys.argv[1], sys.argv[2]
    pages = sys.argv[3] if len(sys.argv) > 3 and not sys.argv[3].startswith("--") else "1-6"
    gdoc = sys.argv[sys.argv.index("--gdoc") + 1] if "--gdoc" in sys.argv else None
    os.makedirs(outdir, exist_ok=True)
    creds = service_account.Credentials.from_service_account_file(SA, scopes=["https://www.googleapis.com/auth/drive"])
    s = build("drive", "v3", credentials=creds)
    if gdoc is None:
        media = MediaFileUpload(src, mimetype=DOCX, resumable=True)
        pid = open(STATE).read().strip() if os.path.exists(STATE) else None
        if pid:
            s.files().update(fileId=pid, media_body=media, supportsAllDrives=True).execute()
        else:
            f = s.files().create(body={"name": "_sow-render-preview (internal, safe to ignore)", "parents": [FOLDER],
                                       "mimeType": "application/vnd.google-apps.document"},
                                 media_body=media, fields="id", supportsAllDrives=True).execute()
            pid = f["id"]; open(STATE, "w").write(pid)
        gdoc = pid
    req = s.files().export_media(fileId=gdoc, mimeType="application/pdf")
    buf = io.BytesIO(); d = MediaIoBaseDownload(buf, req); done = False
    while not done: _, done = d.next_chunk()
    pdf = pdfium.PdfDocument(buf.getvalue())
    print("pages", len(pdf))
    a, b = (int(x) for x in pages.split("-"))
    for n in range(a, min(b, len(pdf)) + 1):
        img = pdf[n - 1].render(scale=0.9).to_pil()
        img.save(os.path.join(outdir, f"p{n:02d}.png"))
    open(os.path.join(outdir, "doc.pdf"), "wb").write(buf.getvalue())
main()
