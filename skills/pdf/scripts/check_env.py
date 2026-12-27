#!/usr/bin/env python3
"""Report which PDF libraries and engines are available on this host."""
import importlib, shutil

libs = {"pymupdf": "core editing/extraction/render", "pdfplumber": "tables", "pypdf": "structure/forms",
        "pypdfium2": "PDFium render", "reportlab": "PDF creation", "PIL": "images", "openpyxl": "Excel export",
        "rapidocr_onnxruntime": "OCR (optional)", "pytesseract": "OCR (optional)"}
for m, why in libs.items():
    try:
        mod = importlib.import_module(m)
        print(f"OK       {m:22s} {getattr(mod, '__version__', getattr(mod, 'VersionBind', ''))!s:10s} {why}")
    except Exception:
        print(f"missing  {m:22s} {'':10s} {why}")
for b, why in {"soffice": "Office conversion", "tesseract": "OCR", "qpdf": "repair", "pdftoppm": "Poppler",
               "gs": "Ghostscript"}.items():
    print(f"{'OK' if shutil.which(b) else 'missing':8s} {b:22s} {'':10s} {why}")
