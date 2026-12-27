---
name: pdf
description: Use for any work with PDF files - read, review and summarise; analyse diagrams, flowcharts and layouts visually; extract text with coordinates, tables (to Excel/CSV/JSON) and images; OCR scanned PDFs; merge, split, reorder, rotate, crop, watermark, paginate, encrypt; create branded PDF reports/proposals/SOPs from Markdown; convert DOCX/PPTX/XLSX/HTML to PDF; compare two PDF versions; list and fill forms; permanently redact sensitive data; preflight and repair; batch-process many PDFs. Trigger whenever a .pdf is given or a PDF must be produced.
---

# PDF skill

Two scripts do nearly everything. Run each with `-h` for every option.

- `scripts/pdftool.py`: inspect, extract, edit, compare, forms, redact, preflight, QA, OCR, batch.
- `scripts/make_pdf.py`: Markdown to a professional PDF. ICS Brand Kit 2026 is the default: Instrument Sans, white page, Bright Red accent, ICS logo, two-digit page numbers.
- `scripts/convert_to_pdf.py`: DOCX/PPTX/XLSX/HTML/TXT to PDF. It uses LibreOffice when installed. Otherwise it converts through Google Drive with the KiroCrew service account and deletes the temporary file afterwards.
- `scripts/check_env.py`: lists which libraries and engines are available.

```
S=~/.kiro/skills/pdf/scripts
python3 $S/pdftool.py <command> ...
```

Page specs are 1-based: `1-3,5,8-`. Coordinates are PDF points with a top-left origin (1 pt = 1/72 inch; A4 = 595 x 842).

## Core principle: text and pixels

Text extraction alone misses diagrams, arrows, colours, scanned pages and layout. For any review or analysis:

1. **Triage**: `pdftool.py info file.pdf`. This gives pages, metadata, TOC, forms, and `likely_scanned_pages`.
2. **Text layer**: `text` (reading order), `text --words` (word boxes), `text --blocks` (font, size, colour per span), `tables`.
3. **Visual layer**: `render --out DIR --dpi 110 --sheet`, then open the PNGs with `read_file` and look. Diagrams need 130–200 dpi. Use `--clip x0,y0,x1,y1` to zoom into a dense area.
4. **Reconcile**: match what you see with the extracted text. Words with coordinates anchor diagram nodes to their labels.
5. **Report**: state what came from the document and what is your inference. Never invent values the PDF does not show, such as runtimes, volumes or internal logic.

Diagram and flowchart work (process chains, architecture, lineage) follows `references/visual-diagram-analysis.md`.

## Command map

| Need | Command |
|---|---|
| Overview, scanned detection | `info FILE [--pages-detail]` |
| Text / words with coords / styled spans | `text FILE [--pages] [--words or --blocks] [--out]` |
| Tables to Excel/CSV/JSON | `tables FILE --out t.xlsx` (add `--text-strategy` for tables without lines) |
| Embedded images | `images FILE --out DIR [--min 40]` |
| Page images, contact sheet | `render FILE --out DIR [--dpi] [--clip] [--sheet]` |
| Merge (with bookmarks) | `merge OUT a.pdf b.pdf --toc` |
| Split | `split FILE --out DIR [--ranges "1-3;4-6;7-"]` |
| Reorder / keep / delete | `select FILE OUT --pages "3,1,2,5-"` · `delete FILE OUT --pages 2` |
| Rotate / crop | `rotate FILE OUT --deg 90 [--pages]` · `crop FILE OUT --margins l,t,r,b` |
| Watermark | `watermark FILE OUT --text DRAFT [--opacity .15 --angle 45 --scale .8]` |
| Page numbers | `paginate FILE OUT --fmt "Page {n} of {N}" --skip 1 --align right` |
| Password | `encrypt FILE OUT --user PW` · `decrypt FILE OUT --password PW` |
| Compare versions | `compare A.pdf B.pdf --out DIR` (text diff patch, red-highlighted visual diffs, JSON report) |
| Forms | `forms list FILE` · `forms fill FILE --out OUT --data values.json [--flatten]` |
| Text on a flat form | `stamp FILE OUT --item "page,x,y,text"` (find x,y with `text --words`) |
| Redaction | `redact FILE OUT --term "Name" --regex "..." --pii email --pii phone_id --pii nik --pii npwp --area page,x0,y0,x1,y1` |
| Preflight / repair | `preflight FILE [--repair OUT]` |
| Layout QA of a generated PDF | `qa FILE --margin 20 --render DIR` (exit 1 on overflow, overlap, unembedded font) |
| OCR (searchable PDF) | `ocr FILE OUT [--lang eng+ind]` |
| Batch | `batch --glob "in/*.pdf" -- info --out "out/{stem}.json"` |

## Creating PDFs

1. Write the content as Markdown. Supported: `#`/`##`/`###`, bold, italic, code, links, bullets with 2-space nesting, numbered lists, `>` notes, pipe tables, code fences, `![caption](img.png)`, `---`, `<!-- pagebreak -->`.
2. Build it:
   `python3 $S/make_pdf.py doc.md out.pdf --title "..." --subtitle "..." --client "PT X" --date "30 Nov 2026" --doc-type "Technical Proposal" --toc`
   - `--no-cover` drops the cover page; `--landscape` switches orientation.
   - `--no-brand` gives plain Helvetica with no logo. Use it for non-ICS documents. QA will then flag the standard fonts as not embedded, which is expected.
3. **Always QA before delivering**: `pdftool.py qa out.pdf --margin 20 --render qa/`, then open `qa/contact_sheet.png` and every page that looks dense. Fix and rebuild until QA exits 0 and the pages look right (no cut-off text, overlaps, broken tables, orphan headings).
4. Writing rules: content in English unless the user asks otherwise; follow the ICS brand steering (one red focus, black body text, Cool Grey secondary). Never use Unicode sub/superscript characters; use `<sub>`/`<super>` markup.

For SOWs, use the `sow-generator` skill (DOCX template clone), then convert with `convert_to_pdf.py` if a PDF is needed. For decks, use `ics-ppt`.

## Redaction rules

- Redaction is permanent: the text, the image pixels under the box, and the metadata are all removed. Always write to a NEW file; never overwrite the original.
- After `redact`, check the `VERIFY:` line. Then render the affected pages and look. Regex hits only cover the text layer, so text inside images needs `--area` boxes found visually.
- Use `--report hits.json` for an audit list (values are masked unless `--show`).

## Comparison

`compare` pairs pages by index. If pages were inserted or removed, the later pages all show as changed. Read `text_diff.patch` to find the shift, then compare page subsets made with `select`.

## Environment on this host (checked 30 Nov 2026)

- Installed: PyMuPDF 2.2, pdfplumber, pypdf, pypdfium2 (PDFium rendering), ReportLab, Pillow, openpyxl, python-docx, Node (optional).
- Not installed: Poppler CLI, qpdf, Ghostscript, LibreOffice, Tesseract, TeX. PyMuPDF and PDFium cover rendering and text instead of Poppler; Drive covers Office conversion.
- **OCR**: RapidOCR (onnxruntime 1.32 + opencv-python-headless) installed 30 Nov 2026. Do not reinstall plain `opencv-python`: it needs libxcb, which this host lacks.
  - `ocr` adds an invisible text layer, so the PDF becomes searchable and copyable. Pages that already have text are skipped unless `--force` is given.
  - Defaults to 300 dpi. In tests, 200 dpi dropped many spaces between words; one A4 page took about 12 s and peaked near 700 MB RAM. Run large batches only when there is memory headroom.
  - Latin text (English and Indonesian) reads well. Some spaces still go missing (e.g. "IngestSAPand"), so never quote OCR text verbatim in deliverables without checking it against the rendered page.
  - `--lang` only applies to Tesseract, which is not installed.
  - For short or messy scans, handwriting or diagrams, the vision fallback is often better: `render` the page and read it directly.
- JavaScript (pdf-lib, PDF.js) is optional. If ever needed: `cd ~/.kiro/skills/pdf && npm i pdf-lib pdfjs-dist`. The Python tools above already cover the same operations.
- Library snippets for custom work: `references/library-cheatsheet.md`.

## Delivery

- Work in `~/.kiro/ics-scratch` or `~/.kiro/ics-scratch/<task>/`.
- PDFs, images and CSVs can be sent with `file_send`. For Farhan's project files, upload to the Drive Shared Drive "ICS Data Analytics" in the project subfolder, under a new file name (never overwrite). Give the File ID and the pattern `drive.google.com/file/d/<ID>/view`.
- When reporting, say which checks ran (QA exit code, pages looked at) and what was not verified.
