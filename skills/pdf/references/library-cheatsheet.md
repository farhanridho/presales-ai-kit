# Library cheatsheet (for custom scripts beyond pdftool.py)

## PyMuPDF (`import pymupdf`)

```python
doc = pymupdf.open("in.pdf")
page = doc[0]
page.get_text("text", sort=True)      # reading order
page.get_text("words")                # (x0,y0,x1,y1,word,block,line,wno)
page.get_text("dict")                 # blocks > lines > spans (font, size, color, bbox)
page.search_for("ARPU")               # list of Rects
page.get_drawings()                   # vector paths: lines, rects, curves (diagram edges)
page.get_images(full=True); doc.extract_image(xref)
page.get_pixmap(dpi=150, clip=pymupdf.Rect(0, 0, 300, 300)).save("x.png")
page.find_tables()                    # PyMuPDF table finder; .extract() / .to_pandas()
page.insert_text((x, y), "txt", fontsize=10, fontfile="font.ttf", fontname="F0")
page.insert_htmlbox(rect, "<b>html</b>")   # styled text inside a box
page.show_pdf_page(rect, other_doc, 0)    # overlay or n-up
doc.insert_pdf(other); doc.select([2, 0, 1]); doc.set_toc([[1, "Title", 1]])
page.add_redact_annot(rect); page.apply_redactions()
doc.save("out.pdf", garbage=4, deflate=True)
```

## pdfplumber (best for tables)

```python
with pdfplumber.open("in.pdf") as pdf:
    p = pdf.pages[0]
    p.extract_tables({"vertical_strategy": "lines", "horizontal_strategy": "lines"})
    p.crop((x0, top, x1, bottom)).extract_text()
    p.extract_words(keep_blank_chars=False, extra_attrs=["fontname", "size"])
    p.to_image(resolution=120).debug_tablefinder().save("debug.png")  # see detected cells
```

## pypdf (structure, metadata, low-level)

```python
r = pypdf.PdfReader("in.pdf"); r.metadata; r.outline; r.get_fields()
w = pypdf.PdfWriter(clone_from=r); w.add_metadata({"/Title": "X"}); w.write("out.pdf")
w.update_page_form_field_values(w.pages[0], {"name": "value"}, auto_regenerate=False)
```

## pypdfium2 (PDFium rendering, Chrome's engine)

```python
pdf = pypdfium2.PdfDocument("in.pdf"); img = pdf[0].render(scale=2).to_pil()
```

Use PDFium when PyMuPDF renders something oddly. Cross-checking with a second renderer helps with suspicious PDFs.

## ReportLab

`make_pdf.py` covers documents. For charts, use `reportlab.graphics.charts` (native vector) or matplotlib saved as SVG/PNG and placed as an image. Register TTF fonts before use; built-in fonts lack many glyphs.

## Tables to Excel cleanly

Merge header rows that pdfplumber splits across lines. Strip thousands separators (`1.234,56` Indonesian vs `1,234.56` English) before converting to numbers. Keep the source page number column for traceability.
