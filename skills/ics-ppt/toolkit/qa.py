import zipfile, re, collections
from pptx import Presentation
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image
import io

import sys
F = sys.argv[1]  # usage: python qa.py "<deck>.pptx"
z = zipfile.ZipFile(F)
names = z.namelist()
dups = [n for n, c in collections.Counter(names).items() if c > 1]
print("zip test:", z.testzip(), "| duplicates:", dups)

p = Presentation(F)
E = 914400
oob = 0
for i, s in enumerate(p.slides, 1):
    first = ""
    for sh in s.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip() and not first:
            first = sh.text_frame.text.strip().split("\n")[0][:60]
        x, y, w, h = sh.left / E, sh.top / E, sh.width / E, sh.height / E
        if x < -0.01 or y < -0.01 or x + w > 10.01 or y + h > 5.635:
            oob += 1
            print("  OOB slide", i, sh.shape_type, round(x, 2), round(y, 2), round(w, 2), round(h, 2))
        if sh.shape_type == 13:
            blob = sh.image.blob
            im = Image.open(io.BytesIO(blob))
            r_img = im.width / im.height
            r_box = w / h
            if abs(r_img - r_box) / r_img > 0.03:
                print("  RATIO slide", i, "img %.3f box %.3f" % (r_img, r_box), round(w, 2), round(h, 2))
    bg = s._element.find(qn("p:cSld")).find(qn("p:bg"))
    bgs = "-" if bg is None else ((re.search(r'srgbClr val="(\w+)"', etree.tostring(bg).decode()) or [None, "img"])[1])
    print("%2d %-5s %s" % (i, bgs, first))
print("OOB count:", oob)
