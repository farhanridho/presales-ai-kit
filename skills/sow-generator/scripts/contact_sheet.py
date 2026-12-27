"""Contact sheets (8 pages per image) from a PDF for visual layout review.
Usage: python3 contact_sheet.py doc.pdf outdir"""
import os
import sys

import pypdfium2 as pdfium
from PIL import Image, ImageDraw

pdf = pdfium.PdfDocument(sys.argv[1])
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
n = len(pdf)
per, cols = 8, 4
for s in range(0, n, per):
    tiles = []
    for i in range(s, min(s + per, n)):
        im = pdf[i].render(scale=0.42).to_pil().convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 30, 16], fill="yellow")
        d.text((3, 2), str(i + 1), fill="black")
        tiles.append(im)
    w, h = tiles[0].size
    sheet = Image.new("RGB", (w * cols + 3 * (cols - 1), h * 2 + 3), "gray")
    for k, t in enumerate(tiles):
        sheet.paste(t, ((k % cols) * (w + 3), (k // cols) * (h + 3)))
    sheet.save(os.path.join(out, f"sheet_{s // per + 1}.png"))
print(n, "pages")
